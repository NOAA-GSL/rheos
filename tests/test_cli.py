import sys
from argparse import ArgumentParser, Namespace
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, cast
from unittest.mock import patch

from pytest import fixture, mark, raises

from rheos import cli

if TYPE_CHECKING:
    from uwtools.api.driver import Assets

# Fixtures


@fixture
def version():
    with patch.object(cli, "_version", return_value="version 1.2.3 build 4"):
        yield


# Tests


@mark.parametrize(
    ("action", "extra", "expected"),
    [
        ("cat", {"key_path": "x/y/b.yaml"}, "c: 2\n"),
        (
            "compose",
            {
                "configs": ["a.yaml", "x/y/b.yaml"],
                "cycle": None,
                "leadtime": None,
                "realize": False,
            },
            "a: 1\nb: '{{ a }}'\nc: 2\n",
        ),
        ("ls", {}, "a.yaml\nx/y/b.yaml\n"),
    ],
)
@mark.usefixtures("config_root")
def test_main(action, capsys, expected, extra):
    argv = ["rheos", "config", action, "-d"]
    namespace = Namespace(action=action, debug=True, mode="config", **extra)
    with (
        patch.object(cli, "_parse_args", return_value=namespace) as parse_args,
        patch.object(cli, "use_uwtools_logger") as use_logger,
        patch.object(sys, "argv", argv),
    ):
        cli.main()
    parse_args.assert_called_once_with(argv)
    use_logger.assert_called_once_with(verbose=True)
    assert expected in capsys.readouterr().out


@mark.parametrize(
    ("args", "expected"),
    [
        (["cat", "a.yaml"], "a: 1\nb: '{{ a }}'\n"),
        (["cat", "x/y/b.yaml"], "c: 2\n"),
        (["ls"], "a.yaml\nx/y/b.yaml\n"),
    ],
)
@mark.usefixtures("config_root")
def test_main_config(args, capsys, expected):
    with (
        patch.object(cli, "use_uwtools_logger"),
        patch.object(sys, "argv", ["rheos", "config", *args]),
    ):
        cli.main()
    assert capsys.readouterr().out == expected


@mark.usefixtures("config_root")
def test_main_config_compose_cycle_leadtime(capsys, tmp_path):
    path = tmp_path / "config.yaml"
    path.write_text("c: '{{ cycle }}'\nl: '{{ leadtime }}'\n")
    argv = ["rheos", "config", "compose", "--realize", "--cycle", "2026-12-11T06"]
    argv.extend(["--leadtime", "3", str(path)])
    with patch.object(cli, "use_uwtools_logger"), patch.object(sys, "argv", argv):
        cli.main()
    assert capsys.readouterr().out == "c: '2026-12-11 06:00:00'\nl: '3:00:00'\n"


@mark.parametrize("debug", [False, True])
def test_main_error_logging(debug):
    argv = ["rheos", "config", "ls"] + (["--debug"] if debug else [])
    with (
        patch.object(cli, "use_uwtools_logger"),
        patch.object(cli.config, "catalog", side_effect=ValueError("config error")),
        patch.object(cli.logging, "error") as log_error,
        patch.object(sys, "argv", argv),
        raises(SystemExit) as exc,
    ):
        cli.main()
    assert exc.value.code == 1
    messages = [call.args[0] for call in log_error.call_args_list]
    if debug:
        assert messages[0] == "Traceback (most recent call last):"
        assert messages[-1] == "ValueError: config error"
        assert len(messages) > 1
    else:
        assert messages == ["config error"]


def test__modes():
    modes = cli._modes()
    assert cli._modes() is modes
    assert list(modes) == ["config", "run"]
    assert list(modes["config"]) == ["cat", "compose", "ls"]
    assert list(modes["run"]) == sorted(modes["run"])


def test__parse_args_help_strips_option_description_punctuation(capsys):
    with raises(SystemExit) as exc:
        cli._parse_args(["rheos", "run", "ungrib", "--help"])
    assert exc.value.code == 0
    output = capsys.readouterr().out
    assert "The cycle, in ISO8601 format (e.g. yyyy-mm-ddThh)\n" in output
    assert "The cycle, in ISO8601 format (e.g. yyyy-mm-ddThh).\n" not in output
    assert "Run component via the batch system\n" in output
    assert "Run component via the batch system?\n" not in output
    assert cli._modes()["run"]["ungrib"][1]["--cycle"]["help"].endswith("hh).")
    assert cli._modes()["run"]["ungrib"][1]["--batch"]["help"].endswith("?")


def test__show_tasks_without_docstring(capsys):
    class FakeDriver:
        @classmethod
        def driver_name(cls):
            return "fake"

        def undocumented(self):
            return None

    parser = ArgumentParser()
    action = cli._ShowTasks(["--show"], "show", driver=cast("type[Assets]", FakeDriver))
    with patch.object(cli, "tasknames", return_value=["undocumented"]), raises(SystemExit) as exc:
        action(parser, Namespace(), None)
    assert exc.value.code == 0
    assert capsys.readouterr().out == "Tasks in fake:\n  undocumented\n"


@mark.parametrize(
    ("hint", "expected"),
    [
        (bool, {"action": "store_true", "help": "h"}),
        (datetime, {"help": "h", "type": datetime.fromisoformat}),
        (timedelta, {"help": "h", "type": cli._timedelta_from_str}),
    ],
)
def test__arg(expected, hint):
    assert cli._arg(hint, help="h") == expected


def test__arg_override():
    assert cli._arg(bool, action="store_false") == {"action": "store_false"}


@mark.parametrize(
    ("hint", "value", "expected"),
    [
        (datetime, "2026-12-11T06", datetime(2026, 12, 11, 6, tzinfo=UTC).replace(tzinfo=None)),
        (list | None, "a.b.c", ["a", "b", "c"]),
        (timedelta, "3:15", timedelta(hours=3, minutes=15)),
    ],
)
def test__driver_arguments_type(expected, hint, value):
    class TypedDriver:
        def __init__(self, x) -> None:
            """
            A typed driver.

            :param x: A value.
            """

    TypedDriver.__init__.__annotations__ = {"return": None, "x": hint}
    arguments = cli._driver_arguments(cast("type[Assets]", TypedDriver))
    assert arguments["--x"]["type"](value) == expected


def test__driver_arguments_multiline_docstring():
    class DocumentedDriver:
        def __init__(self, cycle: datetime) -> None:
            """
            A documented driver.

            :param cycle: The cycle, in ISO8601 format.
                It may span multiple lines.
            """

    arguments = cli._driver_arguments(cast("type[Assets]", DocumentedDriver))
    assert arguments["--cycle"]["help"] == (
        "The cycle, in ISO8601 format.\nIt may span multiple lines."
    )


def test__driver_arguments_unsupported_type():
    class UnsupportedDriver:
        def __init__(self, value: int) -> None:
            """
            An unsupported driver.

            :param value: An unsupported value.
            """

    with raises(TypeError, match="Unsupported type <class 'int'>"):
        cli._driver_arguments(cast("type[Assets]", UnsupportedDriver))


@mark.parametrize(
    ("action", "argv", "expected"),
    [
        ("cat", ["a/b.yaml"], {"key_path": "a/b.yaml"}),
        (
            "compose",
            ["a.yaml"],
            {"configs": ["a.yaml"], "cycle": None, "leadtime": None, "realize": False},
        ),
        ("compose", ["a.yaml", "b.yaml"], {"configs": ["a.yaml", "b.yaml"], "realize": False}),
        ("compose", ["--realize", "a.yaml"], {"configs": ["a.yaml"], "realize": True}),
        (
            "compose",
            ["--cycle", "2026-12-11T06", "a.yaml"],
            {"cycle": datetime.fromisoformat("2026-12-11T06")},
        ),
        ("compose", ["--leadtime", "3", "a.yaml"], {"leadtime": timedelta(hours=3)}),
        ("compose", ["--leadtime", "3:15", "a.yaml"], {"leadtime": timedelta(hours=3, minutes=15)}),
        (
            "compose",
            ["--leadtime", "3:15:30", "a.yaml"],
            {"leadtime": timedelta(hours=3, minutes=15, seconds=30)},
        ),
        ("ls", [], {}),
    ],
)
@mark.parametrize("debug", [[], ["-d"], ["--debug"]])
@mark.usefixtures("version")
def test__parse_args(action, argv, debug, expected):
    args = cli._parse_args(["rheos", "config", action, *argv, *debug])
    assert args.mode == "config"
    assert args.action == action
    assert args.debug is bool(debug)
    for k, v in expected.items():
        assert getattr(args, k) == v


@mark.parametrize("argv", [["--cycle", "foo"], ["--leadtime", "foo"]])
@mark.usefixtures("version")
def test__parse_args_compose_bad_value(argv):
    with raises(SystemExit) as e:
        cli._parse_args(["rheos", "config", "compose", *argv, "a.yaml"])
    assert e.value.code


@mark.parametrize(("action", "metavar"), [("cat", "KEY_PATH"), ("compose", "CONFIG")])
@mark.parametrize("code", [2])
@mark.usefixtures("version")
def test__parse_args_missing_positional(action, capsys, code, metavar):
    with raises(SystemExit) as e:
        cli._parse_args(["rheos", "config", action])
    assert e.value.code == code
    assert metavar in capsys.readouterr().err


@mark.parametrize(
    ("argv", "code", "expected"),
    [
        ([], 0, "Available modes:"),
        (["-h"], 0, "Available modes:"),
        (["--help"], 0, "Available modes:"),
        (["foo"], 2, "Available modes:"),
        (["config"], 0, "Available actions:"),
        (["config", "-h"], 0, "Available actions:"),
        (["config", "--help"], 0, "Available actions:"),
        (["config", "foo"], 2, "Available actions:"),
    ],
)
@mark.usefixtures("version")
def test__parse_args_help(argv, capsys, code, expected):
    with raises(SystemExit) as e:
        cli._parse_args(["rheos", *argv])
    assert e.value.code == code
    captured = capsys.readouterr()
    output = captured.out + captured.err
    assert expected in output
    assert output.index("usage:") < output.index(expected)
    modes = cli._modes()
    choices = modes["config"] if expected == "Available actions:" else list(modes)
    for choice in choices:
        assert f"  {choice}\n" in output


@mark.parametrize(
    "argv",
    [
        ["-v"],
        ["--version"],
        ["config", "-v"],
        ["config", "ls", "-h"],
        ["config", "ls", "--version"],
    ],
)
@mark.usefixtures("version")
def test__parse_args_exit(argv):
    with raises(SystemExit) as e:
        cli._parse_args(["rheos", *argv])
    assert e.value.code == 0


def test__parse_args_run_show(capsys):
    with raises(SystemExit) as exc:
        cli._parse_args(["rheos", "run", "ungrib", "--show", "--task", "run"])
    assert exc.value.code == 0
    output = capsys.readouterr().out
    assert "Tasks in ungrib:\n" in output
    assert "  vtable\n    The Vtable file\n" in output
    assert "  run\n    A run\n" in output


@mark.parametrize(
    ("partial", "complete", "exit_code"),
    [(False, False, 1), (False, True, None), (True, False, None)],
)
def test__run_exit_status(complete, exit_code, partial):
    class FakeDriver:
        def run(self):
            return object()

    with patch.object(cli, "ready", return_value=complete):
        if exit_code is None:
            cli._run(cast("type[Assets]", FakeDriver), "run", partial=partial)
        else:
            with raises(SystemExit) as exc:
                cli._run(cast("type[Assets]", FakeDriver), "run", partial=partial)
            assert exc.value.code == exit_code


def test__version():
    with patch.object(cli, "resource", return_value='{"version": "1.2.3", "buildnum": "4"}'):
        assert cli._version() == "version 1.2.3"
