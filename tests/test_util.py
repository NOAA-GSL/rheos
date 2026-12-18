import json
from pathlib import Path

from pytest import mark

from rheos import util

# Tests


@mark.parametrize("as_path", [False, True])
def test_driver_schema(as_path, tmp_path):
    module_file = tmp_path / "foo.py"
    text = '{\n  "type": "object"\n}\n'
    (tmp_path / "foo.jsonschema").write_text(text)
    assert util.driver_schema(module_file if as_path else str(module_file)) == text


def test_pkgname():
    assert util.pkgname == "rheos"


@mark.parametrize("relpath", ["info.json", Path("info.json")])
def test_resource(relpath):
    assert json.loads(util.resource(relpath))["version"]


@mark.parametrize("relpath", ["info.json", Path("info.json")])
def test_resource_path(relpath):
    path = util.resource_path(relpath)
    assert path.name == "info.json"
    assert path.is_file()
