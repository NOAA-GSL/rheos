from pathlib import Path

from pytest import fixture, mark
from uwtools.api.config import NMLConfig

from rheos.drivers import mpas

# Fixtures


@fixture
def config(tmp_path):
    return {
        "mpas": {
            "domain": "regional",
            "execution": {"executable": "atmosphere_model.x"},
            "lateral_boundary_conditions": {
                "interval_hours": 6,
                "offset": 0,
                "path": str(tmp_path / "boundary"),
            },
            "length": 6,
            "namelist": {"update_values": {"nhyd_model": {"config_dt": 60}}},
            "rundir": str(tmp_path / "run"),
            "streams": {
                "input": {
                    "filename_template": "init.nc",
                    "input_interval": "initial_only",
                    "mutable": False,
                    "type": "input",
                },
                "output": {
                    "filename_template": "history.$Y-$M-$D_$h.$m.$s.nc",
                    "mutable": False,
                    "output_interval": "06:00:00",
                    "type": "output",
                },
            },
        }
    }


@fixture
def cycle(utc):
    return utc(2026, 12, 10, 6)


# Tests


@mark.parametrize("batch", [False, True])
@mark.parametrize("key_path", [None, ["x"]])
def test_mpas___init__(batch, config, cycle, key_path):
    obj = mpas.MPAS(
        cycle=cycle, config={"x": config} if key_path else config, key_path=key_path, batch=batch
    )
    assert obj.cycle == cycle
    assert obj._batch is batch
    assert obj.schema_file == Path(mpas.__file__).with_suffix(".jsonschema")
    assert obj.schema_file.is_file()


def test_mpas_provisioned_rundir(config, cycle, tmp_path):
    boundary = tmp_path / "boundary"
    boundary.mkdir()
    for fn in ("lbc.2026-12-10_06.00.00.nc", "lbc.2026-12-10_12.00.00.nc"):
        (boundary / fn).touch()
    driverobj = mpas.MPAS(cycle=cycle, config=config)
    driverobj.provisioned_rundir()
    rundir = driverobj.rundir
    for fn in ("lbc.2026-12-10_06.00.00.nc", "lbc.2026-12-10_12.00.00.nc"):
        assert (rundir / fn).is_symlink()
        assert (rundir / fn).resolve() == boundary / fn
    nml = NMLConfig(rundir / "namelist.atmosphere")
    assert (
        nml["nhyd_model"]["config_dt"]
        == config["mpas"]["namelist"]["update_values"]["nhyd_model"]["config_dt"]
    )
    assert nml["nhyd_model"]["config_start_time"] == "2026-12-10_06:00:00"
    assert nml["nhyd_model"]["config_run_duration"] == "06:00:00"
    assert (rundir / "streams.atmosphere").is_file()
    assert "atmosphere_model.x" in (rundir / "runscript.mpas").read_text()


# Schema tests


def test_mpas_schema(config, logcap, tmp_path, validator, with_set):
    ok = validator(mpas, tmp_path)
    # Valid config passes:
    assert ok(config)
    # Top-level mpas key is required:
    assert not ok({})
    assert "'mpas' is a required property" in logcap.text
    logcap.clear()
    # Expecting an object:
    assert not ok(with_set(config, [], "mpas"))
    assert "is not of type 'object'" in logcap.text


@mark.parametrize("key", ["domain", "execution", "length", "namelist", "rundir", "streams"])
def test_mpas_schema_required(config, key, logcap, tmp_path, validator, with_del):
    ok = validator(mpas, tmp_path, "properties", "mpas")
    assert not ok(with_del(config["mpas"], key))
    assert f"'{key}' is a required property" in logcap.text


@mark.parametrize("key", ["interval_hours", "offset", "path"])
def test_mpas_schema_lateral_boundary_conditions_required(
    config, key, logcap, tmp_path, validator, with_del
):
    ok = validator(mpas, tmp_path, "properties", "mpas")
    assert not ok(with_del(config["mpas"], "lateral_boundary_conditions", key))
    assert f"'{key}' is a required property" in logcap.text


@mark.parametrize(
    ("keys", "val", "msg"),
    [
        (["domain"], "other", "is not one of ['global', 'regional']"),
        (["length"], 0, "is less than or equal to the minimum of 0"),
        (["lateral_boundary_conditions", "interval_hours"], 0, "is less than the minimum of 1"),
        (["lateral_boundary_conditions", "offset"], -1, "is less than the minimum of 0"),
        (["lateral_boundary_conditions", "path"], 42, "is not of type 'string'"),
        (["foo"], "bar", "Additional properties are not allowed"),
        (["namelist"], {}, "is not valid under any of the given schemas"),
        (["namelist", "validate"], "yes", "is not of type 'boolean'"),
        (["rundir"], 42, "is not of type 'string'"),
    ],
)
def test_mpas_schema_bad(config, keys, logcap, msg, tmp_path, val, validator, with_set):
    ok = validator(mpas, tmp_path, "properties", "mpas")
    assert not ok(with_set(config["mpas"], val, *keys))
    assert msg in logcap.text


def test_mpas_schema_regional_requires_lateral_boundary_conditions(
    config, logcap, tmp_path, validator, with_del
):
    ok = validator(mpas, tmp_path, "properties", "mpas")
    assert not ok(with_del(config["mpas"], "lateral_boundary_conditions"))
    assert "'lateral_boundary_conditions' is a required property" in logcap.text


def test_mpas_schema_global_does_not_require_lateral_boundary_conditions(
    config, tmp_path, validator, with_del, with_set
):
    ok = validator(mpas, tmp_path, "properties", "mpas")
    cfg = with_del(config["mpas"], "lateral_boundary_conditions")
    assert ok(with_set(cfg, "global", "domain"))
