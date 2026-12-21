# User Guide

[← Back to Index](index.md)

## Build Procedure

The script below can be used to build the WPS `ungrib` utility and the MPAS init and atmosphere components. It has been tested on the Ursa NOAA RDHPCS, but can likely be easily modified to work on other systems.

Please the script in an empty directory, make it executable, and run it. It will create three directories:

- `work`, containing source files, `out.*` log files from various build steps, and build output.
- `inst`, containing all installation files from the build.
- `mpas`, containing a minimal set of executables and libraries.

When the build completes successfully, the `mpas` directory can be used as-is, or moved elsewhere on the system. Everything else can be deleted if desired. `mpas/etc/modules` lists the modules used during the build, to be used at run time, too.

<details>
  <summary>Build script (click to expand)</summary>
  <script src="https://gist.github.com/maddenp-cu/76787ddcb5fd86157185829d44067ff9.js"></script>
</details>

<!--

`rheos` requires users to provide executables for the components they intend to run. This procedure describes how to build those executables from the `rrfs-mpas-jedi` branch of the `rrfs-workflow` repository on Ursa.

### 1. Clone the repository

Clone the `rrfs-mpas-jedi` branch and initialize its submodules:

```text
git clone -b rrfs-mpas-jedi https://github.com/NOAA-EMC/rrfs-workflow
cd rrfs-workflow
git submodule update --init --recursive
```

Some nested submodules are configured with `update = none` and will be skipped during initialization.

### 2. Build the components

The following components have been successfully built on Ursa:

| Component    | Build command     | Executable(s)                                   |
|--------------|-------------------|-------------------------------------------------|
| WPS (ungrib) | `./build.wps`     | `ungrib.x`                                      |
| MPAS         | `./build.mpas`    | `init_atmosphere_model.x`, `atmosphere_model.x` |
| MPASSIT      | `./build.mpassit` | `mpassit.x`                                     |
| UPP          | `./build.upp`     | `upp.x`                                         |

All build commands should be executed from the `rrfs-workflow/sorc` directory:

```text
cd sorc/
./build.wps
./build.mpas
./build.mpassit
./build.upp
```

Each build script automatically configures its required environment. No manual module loading is necessary before building.

The resulting executables are placed in `rrfs-workflow/exec`.

### 3. Configure the runtime environment

The following commands load the module environments for running the executables on Ursa. Execute them from the repository root.

WPS and MPAS:

```text
module purge
module use $PWD/modulefiles
module load ursa.intel
```

MPASSIT:

```text
module purge
module use $PWD/sorc/MPASSIT/modulefiles
module load build.ursa.intel
```

UPP:

```text
module purge
module use $PWD/sorc/UPP/modulefiles
module load ursa_intel
```

-->

## Execution Demo on Ursa

Given an `rrfs-workflow` build as described above under `/scratch4/BMC/gsd-hpcs/Paul.Madden/rrfs-workflow`, this repository cloned at `/scratch4/BMC/gsd-hpcs/Paul.Madden/rheos`, and `user.yaml`:

```yaml
app:
  bindir: /scratch4/BMC/gsd-hpcs/Paul.Madden/rrfs-workflow/exec
  rundir: /scratch4/BMC/gsd-hpcs/Paul.Madden/rheos/run/{{ time.yyyymmdd }}/{{ time.hh }}
ungrib:
  execution:
    envcmds:
      - module use /scratch4/BMC/gsd-hpcs/Paul.Madden/rrfs-workflow/modulefiles/rrfs
      - module load ursa.intel
```

Compose and realize the application config:

```text
rheos config compose --cycle 2026-12-12T00 --realize base.yaml user.yaml >config.yaml
```

Run the `Data` driver manually:

```text
rheos run data --task run --config config.yaml --cycle 2026-12-12T00
```

```text
[2026-12-12T21:24:12]     INFO HTTP https://noaa-gfs-bdp-pds.s3.amazonaws.com/gfs.20261209/00/atmos/gfs.t00z.pgrb2.0p25.f000 -> /scratch4/BMC/gsd-hpcs/Paul.Madden/rheos/run/20261209/00/data/20261209/gfs.t00z.pgrb2.0p25.f000: Executi
ng
[2026-12-12T21:24:18]     INFO HTTP https://noaa-gfs-bdp-pds.s3.amazonaws.com/gfs.20261209/00/atmos/gfs.t00z.pgrb2.0p25.f000 -> /scratch4/BMC/gsd-hpcs/Paul.Madden/rheos/run/20261209/00/data/20261209/gfs.t00z.pgrb2.0p25.f000: Ready
[2026-12-12T21:24:18]     INFO File copies: Ready
[2026-12-12T21:24:18]     INFO 20261212 00Z data files copied: Ready
[2026-12-12T21:24:18]     INFO 20261212 00Z data files staged: Ready
```

Inspect the `run/` directory:

```text
tree run/
```

```text
run
└── 20261209
    └── 00
        └── data
            └── 20261209
                └── gfs.t00z.pgrb2.0p25.f000

5 directories, 1 file
```

Run the `Ungrib` driver manually:

```text
rheos run ungrib --task run --config config.yaml --cycle 2026-12-12T00
```

```text
2026-12-12T21:25:01]     INFO 20261212 00Z ungrib /scratch4/BMC/gsd-hpcs/Paul.Madden/rheos/run/20261209/00/ungrib/GRIBFILE.AAA: Executing
[2026-12-12T21:25:01]     INFO 20261212 00Z ungrib /scratch4/BMC/gsd-hpcs/Paul.Madden/rheos/run/20261209/00/ungrib/GRIBFILE.AAA: Ready
[2026-12-12T21:25:01]     INFO 20261212 00Z ungrib /scratch4/BMC/gsd-hpcs/Paul.Madden/rheos/run/20261209/00/ungrib/namelist.wps: Executing
[2026-12-12T21:25:01]     INFO 20261212 00Z ungrib /scratch4/BMC/gsd-hpcs/Paul.Madden/rheos/run/20261209/00/ungrib/namelist.wps: Ready
[2026-12-12T21:25:01]     INFO 20261212 00Z ungrib runscript.ungrib: Executing
[2026-12-12T21:25:01]     INFO 20261212 00Z ungrib runscript.ungrib: Ready
[2026-12-12T21:25:01]     INFO 20261212 00Z ungrib /scratch4/BMC/gsd-hpcs/Paul.Madden/rheos/run/20261209/00/ungrib/Vtable: Executing
[2026-12-12T21:25:01]     INFO 20261212 00Z ungrib /scratch4/BMC/gsd-hpcs/Paul.Madden/rheos/run/20261209/00/ungrib/Vtable: Ready
[2026-12-12T21:25:01]     INFO 20261212 00Z ungrib GRIB files: Ready
[2026-12-12T21:25:01]     INFO 20261212 00Z ungrib provisioned run directory: Ready
[2026-12-12T21:25:01]     INFO 20261212 00Z ungrib run via local execution: Executing
[2026-12-12T21:25:01]     INFO 20261212 00Z ungrib run via local execution: Running: ./runscript.ungrib >>runscript.ungrib.out 2>&1
[2026-12-12T21:25:01]     INFO 20261212 00Z ungrib run via local execution:   in directory
[2026-12-12T21:25:01]     INFO 20261212 00Z ungrib run via local execution:     /scratch4/BMC/gsd-hpcs/Paul.Madden/rheos/run/20261209/00/ungrib
[2026-12-12T21:25:07]     INFO 20261212 00Z ungrib run via local execution: Ready
[2026-12-12T21:25:07]     INFO 20261212 00Z ungrib run: Ready
```

Inspect the `run/` directory:

```text
tree run/
```

```text
run
└── 20261209
    └── 00
        ├── data
        │   └── 20261209
        │       └── gfs.t00z.pgrb2.0p25.f000
        └── ungrib
            ├── FILE:2026-12-09_00
            ├── GRIBFILE.AAA -> /scratch4/BMC/gsd-hpcs/Paul.Madden/rheos/run/20261209/00/data/20261209/gfs.t00z.pgrb2.0p25.f000
            ├── namelist.wps
            ├── runscript.ungrib
            ├── runscript.ungrib.done
            ├── runscript.ungrib.out
            ├── ungrib.log
            └── Vtable

6 directories, 9 files
```

[← Back to Index](index.md)
