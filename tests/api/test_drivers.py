import json
from inspect import getattr_static, getfile
from pathlib import Path

from pytest import mark

from rheos.api import drivers
from rheos.drivers.data import Data
from rheos.drivers.mpas import MPAS
from rheos.drivers.mpas_init import MPASInit
from rheos.drivers.rheos import RheosDriver
from rheos.drivers.ungrib import Ungrib

# Tests


def test_all():
    assert drivers.__all__ == ["Data", "MPAS", "MPASInit", "Ungrib"]


@mark.parametrize(
    ("name", "cls"), [("Data", Data), ("MPAS", MPAS), ("MPASInit", MPASInit), ("Ungrib", Ungrib)]
)
def test_driver(cls, name):
    assert getattr(drivers, name) is cls


@mark.parametrize(
    ("cls", "key"),
    [(Data, "data"), (MPAS, "mpas"), (MPASInit, "mpas_init"), (Ungrib, "ungrib")],
)
def test_driver_schema(cls, key):
    schema = cls.schema()
    assert issubclass(cls, RheosDriver)
    assert getattr_static(cls, "schema") is getattr_static(RheosDriver, "schema")
    assert schema == json.loads(Path(getfile(cls)).with_suffix(".jsonschema").read_text())
    assert schema["required"] == [key]
