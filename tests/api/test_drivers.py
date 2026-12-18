from pytest import mark

from rheos.api import drivers
from rheos.drivers.data import Data
from rheos.drivers.mpas_init import MPASInit
from rheos.drivers.ungrib import Ungrib

# Tests


def test_all():
    assert drivers.__all__ == ["Data", "MPASInit", "Ungrib"]


@mark.parametrize(("name", "cls"), [("Data", Data), ("MPASInit", MPASInit), ("Ungrib", Ungrib)])
def test_driver(cls, name):
    assert getattr(drivers, name) is cls
