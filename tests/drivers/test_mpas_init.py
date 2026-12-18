from pathlib import Path

from pytest import fixture, mark
from uwtools.api.config import NMLConfig

from rheos.drivers import mpas_init

# Fixtures


@fixture
def config(tmp_path):
    return {
        "mpas_init": {
            "boundary_conditions": {
                "interval_hours": 6,
                "length": 6,
                "offset": 0,
                "path": str(tmp_path / "ungrib"),
            },
            "execution": {"executable": "init_atmosphere_model.x"},
            "namelist": {"update_values": {"nhyd_model": {"config_init_case": 7}}},
            "rundir": str(tmp_path / "run"),
            "streams": {
                "output": {
                    "filename_template": "init.nc",
                    "mutable": False,
                    "output_interval": "initial_only",
                    "type": "output",
                }
            },
        }
    }


@fixture
def cycle(utc):
    return utc(2026, 12, 10, 6)


# Tests


@mark.parametrize("batch", [False, True])
@mark.parametrize("key_path", [None, ["x"]])
def test_mpas_init___init__(batch, config, cycle, key_path):
    obj = mpas_init.MPASInit(
        cycle=cycle, config={"x": config} if key_path else config, key_path=key_path, batch=batch
    )
    assert obj.cycle == cycle
    assert obj._batch is batch
    assert obj.schema_file == Path(mpas_init.__file__).with_suffix(".jsonschema")
    assert obj.schema_file.is_file()


def test_mpas_init_provisioned_rundir(config, cycle, tmp_path):
    ungrib = tmp_path / "ungrib"
    ungrib.mkdir()
    for fn in ("FILE:2026-12-10_06", "FILE:2026-12-10_12"):
        (ungrib / fn).touch()
    driverobj = mpas_init.MPASInit(cycle=cycle, config=config)
    driverobj.provisioned_rundir()
    rundir = driverobj.rundir
    for fn in ("FILE:2026-12-10_06", "FILE:2026-12-10_12"):
        assert (rundir / fn).is_symlink()
        assert (rundir / fn).resolve() == ungrib / fn
    nml = NMLConfig(rundir / "namelist.init_atmosphere")
    assert (
        nml["nhyd_model"]["config_init_case"]
        == config["mpas_init"]["namelist"]["update_values"]["nhyd_model"]["config_init_case"]
    )
    assert nml["nhyd_model"]["config_start_time"] == "2026-12-10_06:00:00"
    assert nml["nhyd_model"]["config_stop_time"] == "2026-12-10_12:00:00"
    assert (rundir / "streams.init_atmosphere").is_file()
    assert "init_atmosphere_model.x" in (rundir / "runscript.mpas_init").read_text()


# Schema tests


def test_mpas_init_schema(config, logcap, tmp_path, validator, with_set):
    ok = validator(mpas_init, tmp_path)
    # Valid config passes:
    assert ok(config)
    # Top-level mpas_init key is required:
    assert not ok({})
    assert "'mpas_init' is a required property" in logcap.text
    logcap.clear()
    # Expecting an object:
    assert not ok(with_set(config, [], "mpas_init"))
    assert "is not of type 'object'" in logcap.text


@mark.parametrize("key", ["execution", "namelist", "rundir", "streams"])
def test_mpas_init_schema_required(config, key, logcap, tmp_path, validator, with_del):
    ok = validator(mpas_init, tmp_path, "properties", "mpas_init")
    assert not ok(with_del(config["mpas_init"], key))
    assert f"'{key}' is a required property" in logcap.text


@mark.parametrize("key", ["interval_hours", "length", "offset", "path"])
def test_mpas_init_schema_boundary_conditions_required(
    config, key, logcap, tmp_path, validator, with_del
):
    ok = validator(mpas_init, tmp_path, "properties", "mpas_init")
    assert not ok(with_del(config["mpas_init"], "boundary_conditions", key))
    assert f"'{key}' is a required property" in logcap.text


@mark.parametrize(
    ("keys", "val", "msg"),
    [
        (["boundary_conditions", "interval_hours"], 0, "is less than the minimum of 1"),
        (["boundary_conditions", "length"], -1, "is less than the minimum of 0"),
        (["boundary_conditions", "offset"], -1, "is less than the minimum of 0"),
        (["boundary_conditions", "path"], 42, "is not of type 'string'"),
        (["foo"], "bar", "Additional properties are not allowed"),
        (["namelist"], {}, "is not valid under any of the given schemas"),
        (["namelist", "validate"], "yes", "is not of type 'boolean'"),
        (["rundir"], 42, "is not of type 'string'"),
    ],
)
def test_mpas_init_schema_bad(config, keys, logcap, msg, tmp_path, val, validator, with_set):
    ok = validator(mpas_init, tmp_path, "properties", "mpas_init")
    assert not ok(with_set(config["mpas_init"], val, *keys))
    assert msg in logcap.text
