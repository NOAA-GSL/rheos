import json
import logging
import sys
import traceback
from argparse import SUPPRESS, Action, ArgumentParser, HelpFormatter, Namespace, _ArgumentGroup
from collections.abc import Callable, Sequence
from datetime import datetime, timedelta
from functools import cache
from inspect import Parameter, signature
from pathlib import Path
from typing import Any, NoReturn, get_type_hints

from docstring_parser import parse
from iotaa import ready, tasknames
from uwtools.api.driver import Assets
from uwtools.api.logging import use_uwtools_logger
from uwtools.cli import LEADTIME_DESC, _timedelta_from_str

from rheos.api import config, drivers
from rheos.util import pkgname, resource

# Mapping of type hints to ArgumentParser.add_argument() keyword arguments.

_TYPES: dict[Any, dict[str, Any]] = {
    bool: {"action": "store_true"},
    datetime: {"type": datetime.fromisoformat},
    list | None: {"metavar": "KEY[.KEY...]", "type": lambda s: s.split(".")},
    timedelta: {"type": _timedelta_from_str},
}

# Public functions


def main() -> None:
    args = _parse_args(sys.argv)
    use_uwtools_logger(verbose=args.debug)
    function, arguments = _modes()[args.mode][args.action]
    dests = [
        kwargs.get("dest", name.lstrip("-"))
        for name, kwargs in arguments.items()
        if kwargs.get("default") != SUPPRESS
    ]
    try:
        function(**{dest: getattr(args, dest) for dest in dests})
    except Exception as e:  # noqa: BLE001
        lines = traceback.format_exc().splitlines() if args.debug else [str(e)]
        for line in lines:
            logging.error(line)
        sys.exit(1)


# Private classes


class _HelpFormatter(HelpFormatter):
    def _get_help_string(self, action: Action) -> str | None:
        help_string = super()._get_help_string(action)
        return help_string.rstrip(".?!") if help_string else help_string


class _Parser(ArgumentParser):
    """
    An ArgumentParser listing available choices (modes or actions) in its help and errors.
    """

    def __init__(self, *args: Any, choices: list[str], label: str, **kwargs: Any) -> None:
        kwargs.setdefault("add_help", False)
        kwargs.setdefault("formatter_class", _formatter)
        super().__init__(*args, **kwargs)
        self.choices = choices
        self.label = label

    def error(self, message: str) -> NoReturn:
        self.print_help(sys.stderr)
        self.exit(2, f"\n{self.prog}: error: {message}\n")

    def format_help(self) -> str:
        lines = [f"Available {self.label}:", *[f"  {x}" for x in self.choices], ""]
        return super().format_help() + "\n" + "\n".join(lines)


class _ShowTasks(Action):
    """
    An argparse action that shows a driver's tasks and exits, ignoring any other arguments.
    """

    def __init__(self, *args: Any, driver: type[Assets], **kwargs: Any) -> None:
        kwargs["nargs"] = 0
        super().__init__(*args, **kwargs)
        self.driver = driver

    def __call__(
        self,
        parser: ArgumentParser,
        namespace: Namespace,  # noqa: ARG002
        values: str | Sequence[Any] | None,  # noqa: ARG002
        option_string: str | None = None,  # noqa: ARG002
    ) -> None:
        print("Tasks in %s:" % self.driver.driver_name())
        for name in tasknames(self.driver):
            print("  %s" % name)
            if doc := getattr(self.driver, name).__doc__:
                print("    %s" % doc.strip().split("\n")[0].rstrip(".!?"))
        parser.exit()


# Private functions


def _add_common_args(parser: ArgumentParser, argv0: str, *, debug: bool = False) -> _ArgumentGroup:
    optional = parser.add_argument_group("Optional arguments")
    if debug:
        optional.add_argument(
            "-d",
            "--debug",
            action="store_true",
            help="Log all messages",
        )
    optional.add_argument(
        "-h",
        "--help",
        action="help",
        help="Show help and exit",
    )
    optional.add_argument(
        "-v",
        "--version",
        action="version",
        help="Show version and exit",
        version=f"{Path(argv0).name} {_version()}",
    )
    return optional


def _arg(hint: Any, **kwargs: Any) -> dict[str, Any]:
    """
    Return ArgumentParser.add_argument() keyword arguments for the given type hint.
    """
    return {**_TYPES[hint], **kwargs}


def _driver_arguments(driver: type[Assets]) -> dict[str, dict[str, Any]]:
    """
    Return CLI arguments derived from a driver's constructor signature and docstring.
    """
    init = driver.__init__  # type: ignore[misc]
    docs = {param.arg_name: param.description for param in parse(init.__doc__).params}
    hints = get_type_hints(init)
    arguments: dict[str, dict[str, Any]] = {}
    for name, param in signature(init).parameters.items():
        if name == "self":
            continue
        kwargs: dict[str, Any] = {"dest": name, "help": docs[name]}
        if name == "config":
            kwargs.update(type=Path)
        elif hints[name] in _TYPES:
            kwargs.update(_TYPES[hints[name]])
        else:
            msg = "Unsupported type %s for argument '%s' of driver %s"
            raise TypeError(msg % (hints[name], name, driver.__name__))
        if param.default is Parameter.empty:
            kwargs["required"] = True
        arguments["--%s" % name.replace("_", "-")] = kwargs
    arguments["--show"] = {
        "action": _ShowTasks,
        "default": SUPPRESS,
        "driver": driver,
        "help": "Show available tasks and exit",
    }
    arguments["--partial"] = {
        "action": "store_true",
        "help": "Treat partial execution as success",
    }
    arguments["--task"] = {
        "choices": tasknames(driver),
        "help": "Task to execute",
        "required": True,
    }
    return dict(sorted(arguments.items()))


def _formatter(prog: str) -> HelpFormatter:
    return _HelpFormatter(prog, max_help_position=6)


@cache
def _modes() -> dict[str, dict[str, tuple[Callable[..., None], dict[str, dict[str, Any]]]]]:
    """
    Return a mapping of modes to actions, and of actions to functions plus their arguments.

    Arguments map names to ArgumentParser.add_argument() keyword arguments, where names starting
    with "-" are optional and others are required. The "run" mode's actions, one per driver, are
    derived from the drivers exposed via the API.
    """
    run = {
        driver.driver_name(): (
            lambda driver=driver, **kwargs: _run(driver, **kwargs),
            _driver_arguments(driver),
        )
        for driver in [getattr(drivers, name) for name in drivers.__all__]
    }
    return {
        "config": {
            "cat": (
                lambda key_path: print(config.read(key_path.split("/")), end=""),
                {
                    "key_path": {
                        "help": "Slash-separated path to config resource",
                        "metavar": "KEY_PATH",
                    }
                },
            ),
            "compose": (
                lambda configs, cycle, leadtime, realize: print(
                    config.compose(configs, cycle=cycle, leadtime=leadtime, realize=realize)
                ),
                {
                    "--cycle": _arg(
                        datetime, help="The cycle in ISO8601 format (e.g. yyyy-mm-ddThh)"
                    ),
                    "--leadtime": _arg(timedelta, help=f"The leadtime as {LEADTIME_DESC}"),
                    "--realize": _arg(bool, help="Realize the composed config"),
                    "configs": {
                        "help": "Config files, or config resource key paths, to compose",
                        "metavar": "CONFIG",
                        "nargs": "+",
                    },
                },
            ),
            "ls": (
                lambda: print("".join(f"{x}\n" for x in config.catalog()), end=""),
                {},
            ),
        },
        "run": dict(sorted(run.items())),
    }


def _parse_args(argv: list[str]) -> Namespace:
    parser = _Parser(description=pkgname, choices=list(_modes()), label="modes")
    _add_common_args(parser, argv[0])
    modes = parser.add_subparsers(dest="mode", metavar="MODE", parser_class=_Parser, required=True)
    for mode, actions in _modes().items():
        mode_parser = modes.add_parser(mode, choices=list(actions), label="actions")
        _add_common_args(mode_parser, argv[0])
        actions_subparsers = mode_parser.add_subparsers(
            dest="action", metavar="ACTION", parser_class=ArgumentParser, required=True
        )
        for action, (_, arguments) in actions.items():
            action_parser = actions_subparsers.add_parser(
                action, add_help=False, formatter_class=_formatter
            )
            requireds = {
                k: v for k, v in arguments.items() if not k.startswith("-") or v.get("required")
            }
            if requireds:
                required = action_parser.add_argument_group("Required arguments")
                for name, kwargs in requireds.items():
                    required.add_argument(name, **kwargs)
            optional = _add_common_args(action_parser, argv[0], debug=True)
            for name, kwargs in arguments.items():
                if name not in requireds:
                    optional.add_argument(name, **kwargs)
    args = argv[1:]
    if not args or (len(args) == 1 and args[0] in _modes()):
        args.append("--help")
    return parser.parse_args(args)


def _run(driver: type[Assets], task: str, *, partial: bool, **kwargs: Any) -> None:
    """
    Instantiate the given driver and execute the given task, exiting with error status if the task
    did not complete, unless partial execution is acceptable.
    """
    node = getattr(driver(**kwargs), task)()
    if not (partial or ready(node)):
        sys.exit(1)


def _version() -> str:
    info = json.loads(resource("info.json"))
    return "version %s" % info["version"]
