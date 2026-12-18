from importlib import resources
from pathlib import Path
from typing import cast

pkgname = __name__.split(".", maxsplit=1)[0]


def driver_schema(module_file: str | Path) -> str:
    """
    Return the schema for the driver defined in the given module file.

    :param module_file: Path to the driver module, which must have a sibling .jsonschema file.
    """
    return Path(module_file).with_suffix(".jsonschema").read_text()


def resource(relpath: str | Path) -> str:
    return resource_path(relpath).read_text()


def resource_path(relpath: str | Path) -> Path:
    return cast("Path", resources.files(f"{pkgname}.resources").joinpath(str(relpath)))
