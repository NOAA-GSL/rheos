import json
from inspect import getfile

from pytest import mark

from rheos.api import drivers
from rheos.drivers.data import Data
from rheos.drivers.mpas_init import MPASInit
from rheos.drivers.ungrib import Ungrib
from rheos.util import driver_schema

# Tests


def test_all():
    assert drivers.__all__ == ["Data", "MPASInit", "Ungrib"]


@mark.parametrize(("name", "cls"), [("Data", Data), ("MPASInit", MPASInit), ("Ungrib", Ungrib)])
def test_driver(cls, name):
    assert getattr(drivers, name) is cls


@mark.parametrize(("cls", "key"), [(Data, "data"), (MPASInit, "mpas_init"), (Ungrib, "ungrib")])
def test_driver_schema(cls, key):
    schema = cls.schema()
    assert schema == driver_schema(getfile(cls))
    assert json.loads(schema)["required"] == [key]
