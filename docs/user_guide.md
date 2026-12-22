# User Guide

[← Back to Index](index.md)

## Ursa Demo

### Build

[This build script](https://gist.github.com/maddenp-cu/76787ddcb5fd86157185829d44067ff9) can be used to build the WPS `ungrib` utility and the MPAS init and atmosphere components. It works on NOAA's RDHPCS system Ursa, but can likely be easily modified to work on other systems. Note the required settings and caveats near the top of the script.

Place the script in an empty directory, make it executable, and run it. It will create three subdirectories:

- `work`, containing source files, `out.*` log files from various build steps, and build output.
- `inst`, containing all installation files from the build.
- `mpas`, containing a minimal set of executables and libraries.

When the build completes successfully, the resulting `mpas` directory can be used as-is, or copied/moved elsewhere on the system. Everything else can be deleted if desired. The file `mpas/etc/modules` lists the modules used during the build, which can be used to establish a compatibile run-time environment.

### Run

0. Start with an active virtual environment with `rheos` on the path, an `mpas` directory built by the script above at `$HOME/mpas/`, [MPAS meshes](https://mpas-dev.github.io/atmosphere/atmosphere_meshes.html) downloaded and extracted to `$HOME/meshes/`, and user config file

`user.yaml`

```yaml
app:
  dir:
    base: '{{ "HOME" | env }}'
    bin: '{{ app.dir.base }}/mpas/bin'
    run: '{{ app.dir.base }}/rheos/run/{{ app.time.yyyymmdd }}/{{ app.time.hh }}'
    static: '{{ app.dir.base }}/mpas/etc/static'
  modules: intel-oneapi-compilers/2025.3.1 intel-oneapi-mpi/2021.13.1 # from mpas/etc/modules
  mpas:
    cores: 4
    envcmds:
      - module load {{ app.modules }}
  time:
    hh: '{{ cycle.strftime("%H") }}'
    yyyymmdd: '{{ cycle.strftime("%Y%m%d") }}'
data:
  files_to_copy:
    ? '{{ app.time.yyyymmdd }}/gfs.t{{ app.time.hh }}z.pgrb2.0p25.f000'
    : https://noaa-gfs-bdp-pds.s3.amazonaws.com/gfs.{{ app.time.yyyymmdd }}/{{ app.time.hh }}/atmos/gfs.t{{ app.time.hh }}z.pgrb2.0p25.f000
  rundir: '{{ app.dir.run }}/data'
mpas:
  execution:
    batchargs:
      cores: !int '{{ app.mpas.cores }}'
      walltime: '00:10:00'
    envcmds: !list '{{ app.mpas.envcmds }}'
    executable: '{{ app.dir.bin }}/atmosphere_model'
    mpicmd: srun
  files_to_link:
    GENPARM.TBL: '{{ app.dir.static }}/GENPARM.TBL'
    LANDUSE.TBL: '{{ app.dir.static }}/LANDUSE.TBL'
    OZONE_DAT.TBL: '{{ app.dir.static }}/OZONE_DAT.TBL'
    OZONE_LAT.TBL: '{{ app.dir.static }}/OZONE_LAT.TBL'
    OZONE_PLEV.TBL: '{{ app.dir.static }}/OZONE_PLEV.TBL'
    RRTMG_LW_DATA: '{{ app.dir.static }}/RRTMG_LW_DATA'
    RRTMG_SW_DATA: '{{ app.dir.static }}/RRTMG_SW_DATA'
    SOILPARM.TBL: '{{ app.dir.static }}/SOILPARM.TBL'
    VEGPARM.TBL: '{{ app.dir.static }}/VEGPARM.TBL'
    graph.info.part.{{ app.mpas.cores }}: '{{ app.dir.base }}/meshes/x1.2562.graph.info.part.{{ app.mpas.cores }}'
    init.nc: '{{ app.dir.run }}/mpas_init/init.nc'
  length: 6
  rundir: '{{ app.dir.run }}/mpas'
mpas_init:
  execution:
    batchargs:
      cores: !int '{{ app.mpas.cores }}'
      walltime: '00:01:00'
    envcmds: !list '{{ app.mpas.envcmds }}'
    executable: '{{ app.dir.bin }}/init_atmosphere_model'
    mpicmd: srun
  files_to_link:
    graph.info.part.{{ app.mpas.cores }}: '{{ app.dir.base }}/meshes/x1.2562.graph.info.part.{{ app.mpas.cores }}'
    static.nc: '{{ app.dir.base }}/meshes/x1.2562.static.nc'
  rundir: '{{ app.dir.run }}/mpas_init'
platform:
  account: gsd-hpcs # use your own batch account here
ungrib:
  execution:
    envcmds:
      - module load {{ app.modules }}
    executable: '{{ app.dir.bin }}/ungrib'
  rundir: '{{ app.dir.run }}/ungrib'
```

1. Compose and realize the application config:

```text
rheos config compose --cycle 2026-12-12T00 --realize base.yaml user.yaml >config.yaml
```

2. Run the `data` driver:

```text
rheos run data --task run --config config.yaml --cycle 2026-12-12T00
```

```text
[2026-12-22T20:53:59]     INFO HTTP https://noaa-gfs-bdp-pds.s3.amazonaws.com/gfs.20261212/00/atmos/gfs.t00z.pgrb2.0p25.f000 -> /home/Paul.Madden/rheos/run/20261212/00/data/20261212/gfs.t00z.pgrb2.0p25.f000: Executing
[2026-12-22T20:54:07]     INFO HTTP https://noaa-gfs-bdp-pds.s3.amazonaws.com/gfs.20261212/00/atmos/gfs.t00z.pgrb2.0p25.f000 -> /home/Paul.Madden/rheos/run/20261212/00/data/20261212/gfs.t00z.pgrb2.0p25.f000: Ready
[2026-12-22T20:54:07]     INFO File copies: Ready
[2026-12-22T20:54:07]     INFO 20261212 00Z data files copied: Ready
[2026-12-22T20:54:07]     INFO 20261212 00Z data files staged: Ready
```

Inspect the `data` driver run directory:

```text
tree --noreport ~/rheos/run/20261212/00/data/
```

```text
/home/Paul.Madden/rheos/run/20261212/00/data/
└── 20261212
    └── gfs.t00z.pgrb2.0p25.f000
```

3. Run the `ungrib` driver:

```text
rheos run ungrib --task run --config config.yaml --cycle 2026-12-12T00
```

```text
[2026-12-22T20:55:50]     INFO 20261212 00Z ungrib /home/Paul.Madden/rheos/run/20261212/00/ungrib/GRIBFILE.AAA: Executing
[2026-12-22T20:55:50]     INFO 20261212 00Z ungrib /home/Paul.Madden/rheos/run/20261212/00/ungrib/GRIBFILE.AAA: Ready
[2026-12-22T20:55:50]     INFO 20261212 00Z ungrib /home/Paul.Madden/rheos/run/20261212/00/ungrib/namelist.wps: Executing
[2026-12-22T20:55:50]     INFO 20261212 00Z ungrib /home/Paul.Madden/rheos/run/20261212/00/ungrib/namelist.wps: Ready
[2026-12-22T20:55:50]     INFO 20261212 00Z ungrib runscript.ungrib: Executing
[2026-12-22T20:55:50]     INFO 20261212 00Z ungrib runscript.ungrib: Ready
[2026-12-22T20:55:50]     INFO 20261212 00Z ungrib /home/Paul.Madden/rheos/run/20261212/00/ungrib/Vtable: Executing
[2026-12-22T20:55:50]     INFO 20261212 00Z ungrib /home/Paul.Madden/rheos/run/20261212/00/ungrib/Vtable: Ready
[2026-12-22T20:55:50]     INFO 20261212 00Z ungrib GRIB files: Ready
[2026-12-22T20:55:50]     INFO 20261212 00Z ungrib provisioned run directory: Ready
[2026-12-22T20:55:50]     INFO 20261212 00Z ungrib run via local execution: Executing
[2026-12-22T20:55:50]     INFO 20261212 00Z ungrib run via local execution: Running: ./runscript.ungrib >>runscript.ungrib.out 2>&1
[2026-12-22T20:55:50]     INFO 20261212 00Z ungrib run via local execution:   in directory
[2026-12-22T20:55:50]     INFO 20261212 00Z ungrib run via local execution:     /home/Paul.Madden/rheos/run/20261212/00/ungrib
[2026-12-22T20:55:55]     INFO 20261212 00Z ungrib run via local execution: Ready
[2026-12-22T20:55:55]     INFO 20261212 00Z ungrib run: Ready
```

Inspect the `run/` directory:

```text
tree --noreport ~/rheos/run/20261212/00/ungrib/
```

```text
/home/Paul.Madden/rheos/run/20261212/00/ungrib/
├── FILE:2026-12-12_00
├── GRIBFILE.AAA -> /home/Paul.Madden/rheos/run/20261212/00/data/20261212/gfs.t00z.pgrb2.0p25.f000
├── namelist.wps
├── runscript.ungrib
├── runscript.ungrib.done
├── runscript.ungrib.out
├── ungrib.log
└── Vtable
```

4. Run the `mpas_init` driver (note the addition `--batch` switch, which runs the driver via a batch job):

```text
rheos run mpas_init --task run --config config.yaml --cycle 2026-12-12T00 --batch
```

```text
[2026-12-22T20:56:50]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas_init/FILE:2026-12-12_00 -> /home/Paul.Madden/rheos/run/20261212/00/ungrib/FILE:2026-12-12_00: Executing
[2026-12-22T20:56:50]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas_init/FILE:2026-12-12_00 -> /home/Paul.Madden/rheos/run/20261212/00/ungrib/FILE:2026-12-12_00: Ready
[2026-12-22T20:56:50]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas_init/graph.info.part.4 -> /home/Paul.Madden/meshes/x1.2562.graph.info.part.4: Executing
[2026-12-22T20:56:50]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas_init/graph.info.part.4 -> /home/Paul.Madden/meshes/x1.2562.graph.info.part.4: Ready
[2026-12-22T20:56:50]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas_init/static.nc -> /home/Paul.Madden/meshes/x1.2562.static.nc: Executing
[2026-12-22T20:56:50]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas_init/static.nc -> /home/Paul.Madden/meshes/x1.2562.static.nc: Ready
[2026-12-22T20:56:50]     INFO 20261212 00Z mpas_init namelist.init_atmosphere: Executing
[2026-12-22T20:56:50]     INFO 20261212 00Z mpas_init namelist.init_atmosphere: Ready
[2026-12-22T20:56:50]     INFO 20261212 00Z mpas_init runscript.mpas_init: Executing
[2026-12-22T20:56:50]     INFO 20261212 00Z mpas_init runscript.mpas_init: Ready
[2026-12-22T20:56:50]     INFO 20261212 00Z mpas_init streams.init_atmosphere: Executing
[2026-12-22T20:56:50]     INFO 20261212 00Z mpas_init streams.init_atmosphere: Ready
[2026-12-22T20:56:50]     INFO 20261212 00Z mpas_init boundary files: Ready
[2026-12-22T20:56:50]     INFO File links: Ready
[2026-12-22T20:56:50]     INFO 20261212 00Z mpas_init files linked: Ready
[2026-12-22T20:56:50]     INFO 20261212 00Z mpas_init provisioned run directory: Ready
[2026-12-22T20:56:50]     INFO 20261212 00Z mpas_init run via batch submission: Executing
[2026-12-22T20:56:50]     INFO Running: set -o pipefail && sbatch runscript.mpas_init 2>&1 | tee runscript.mpas_init.submit
[2026-12-22T20:56:50]     INFO   in directory
[2026-12-22T20:56:50]     INFO     /home/Paul.Madden/rheos/run/20261212/00/mpas_init
[2026-12-22T20:56:50]     INFO 20261212 00Z mpas_init run via batch submission: Ready
[2026-12-22T20:56:50]     INFO 20261212 00Z mpas_init run: Ready
```

Once the batch job (its ID can be found in the `runscript.mpas_init.submit` file in the driver's run directory) completes:

```text
tree --noreport ~/rheos/run/20261212/00/mpas_init/
```

```text
/home/Paul.Madden/rheos/run/20261212/00/mpas_init/
├── FILE:2026-12-12_00 -> /home/Paul.Madden/rheos/run/20261212/00/ungrib/FILE:2026-12-12_00
├── graph.info.part.4 -> /home/Paul.Madden/meshes/x1.2562.graph.info.part.4
├── init.nc
├── log.init_atmosphere.0000.out
├── namelist.init_atmosphere
├── runscript.mpas_init
├── runscript.mpas_init.done
├── runscript.mpas_init.out
├── runscript.mpas_init.submit
├── static.nc -> /home/Paul.Madden/meshes/x1.2562.static.nc
└── streams.init_atmosphere
```

5. Run the MPAS Atmosphere driver, which links the initialized state into its run directory:

```text
rheos run mpas --task run --config config.yaml --cycle 2026-12-12T00 --batch
```

```text
[2026-12-22T20:57:43]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas/GENPARM.TBL -> /home/Paul.Madden/mpas/etc/static/GENPARM.TBL: Executing
[2026-12-22T20:57:43]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas/GENPARM.TBL -> /home/Paul.Madden/mpas/etc/static/GENPARM.TBL: Ready
[2026-12-22T20:57:43]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas/LANDUSE.TBL -> /home/Paul.Madden/mpas/etc/static/LANDUSE.TBL: Executing
[2026-12-22T20:57:43]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas/LANDUSE.TBL -> /home/Paul.Madden/mpas/etc/static/LANDUSE.TBL: Ready
[2026-12-22T20:57:43]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas/OZONE_DAT.TBL -> /home/Paul.Madden/mpas/etc/static/OZONE_DAT.TBL: Executing
[2026-12-22T20:57:43]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas/OZONE_DAT.TBL -> /home/Paul.Madden/mpas/etc/static/OZONE_DAT.TBL: Ready
[2026-12-22T20:57:43]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas/OZONE_LAT.TBL -> /home/Paul.Madden/mpas/etc/static/OZONE_LAT.TBL: Executing
[2026-12-22T20:57:43]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas/OZONE_LAT.TBL -> /home/Paul.Madden/mpas/etc/static/OZONE_LAT.TBL: Ready
[2026-12-22T20:57:43]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas/OZONE_PLEV.TBL -> /home/Paul.Madden/mpas/etc/static/OZONE_PLEV.TBL: Executing
[2026-12-22T20:57:43]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas/OZONE_PLEV.TBL -> /home/Paul.Madden/mpas/etc/static/OZONE_PLEV.TBL: Ready
[2026-12-22T20:57:43]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas/RRTMG_LW_DATA -> /home/Paul.Madden/mpas/etc/static/RRTMG_LW_DATA: Executing
[2026-12-22T20:57:43]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas/RRTMG_LW_DATA -> /home/Paul.Madden/mpas/etc/static/RRTMG_LW_DATA: Ready
[2026-12-22T20:57:43]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas/RRTMG_SW_DATA -> /home/Paul.Madden/mpas/etc/static/RRTMG_SW_DATA: Executing
[2026-12-22T20:57:43]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas/RRTMG_SW_DATA -> /home/Paul.Madden/mpas/etc/static/RRTMG_SW_DATA: Ready
[2026-12-22T20:57:43]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas/SOILPARM.TBL -> /home/Paul.Madden/mpas/etc/static/SOILPARM.TBL: Executing
[2026-12-22T20:57:43]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas/SOILPARM.TBL -> /home/Paul.Madden/mpas/etc/static/SOILPARM.TBL: Ready
[2026-12-22T20:57:43]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas/VEGPARM.TBL -> /home/Paul.Madden/mpas/etc/static/VEGPARM.TBL: Executing
[2026-12-22T20:57:43]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas/VEGPARM.TBL -> /home/Paul.Madden/mpas/etc/static/VEGPARM.TBL: Ready
[2026-12-22T20:57:43]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas/graph.info.part.4 -> /home/Paul.Madden/meshes/x1.2562.graph.info.part.4: Executing
[2026-12-22T20:57:43]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas/graph.info.part.4 -> /home/Paul.Madden/meshes/x1.2562.graph.info.part.4: Ready
[2026-12-22T20:57:43]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas/init.nc -> /home/Paul.Madden/rheos/run/20261212/00/mpas_init/init.nc: Executing
[2026-12-22T20:57:43]     INFO Symlink /home/Paul.Madden/rheos/run/20261212/00/mpas/init.nc -> /home/Paul.Madden/rheos/run/20261212/00/mpas_init/init.nc: Ready
[2026-12-22T20:57:43]     INFO 20261212 00Z mpas /home/Paul.Madden/rheos/run/20261212/00/mpas/namelist.atmosphere: Executing
[2026-12-22T20:57:43]     INFO 20261212 00Z mpas /home/Paul.Madden/rheos/run/20261212/00/mpas/namelist.atmosphere: Ready
[2026-12-22T20:57:43]     INFO 20261212 00Z mpas runscript.mpas: Executing
[2026-12-22T20:57:43]     INFO 20261212 00Z mpas runscript.mpas: Ready
[2026-12-22T20:57:43]     INFO 20261212 00Z mpas streams.atmosphere: Executing
[2026-12-22T20:57:43]     INFO 20261212 00Z mpas streams.atmosphere: Ready
[2026-12-22T20:57:43]     INFO File links: Ready
[2026-12-22T20:57:43]     INFO 20261212 00Z mpas files linked: Ready
[2026-12-22T20:57:43]     INFO 20261212 00Z mpas provisioned run directory: Ready
[2026-12-22T20:57:43]     INFO 20261212 00Z mpas run via batch submission: Executing
[2026-12-22T20:57:43]     INFO Running: set -o pipefail && sbatch runscript.mpas 2>&1 | tee runscript.mpas.submit
[2026-12-22T20:57:43]     INFO   in directory
[2026-12-22T20:57:43]     INFO     /home/Paul.Madden/rheos/run/20261212/00/mpas
[2026-12-22T20:57:43]     INFO 20261212 00Z mpas run via batch submission: Ready
[2026-12-22T20:57:43]     INFO 20261212 00Z mpas run: Ready
```

Once the batch job (its ID can be found in the `runscript.mpas.submit` file in the driver's run directory) completes:

```text
tree --noreport ~/rheos/run/20261212/00/mpas/
```

```text
/home/Paul.Madden/rheos/run/20261212/00/mpas/
├── GENPARM.TBL -> /home/Paul.Madden/mpas/etc/static/GENPARM.TBL
├── graph.info.part.4 -> /home/Paul.Madden/meshes/x1.2562.graph.info.part.4
├── history.2026-12-12_00.00.00.nc
├── history.2026-12-12_06.00.00.nc
├── init.nc -> /home/Paul.Madden/rheos/run/20261212/00/mpas_init/init.nc
├── LANDUSE.TBL -> /home/Paul.Madden/mpas/etc/static/LANDUSE.TBL
├── log.atmosphere.0000.err
├── log.atmosphere.0000.out
├── log.atmosphere.0001.err
├── log.atmosphere.0002.err
├── log.atmosphere.0003.err
├── namelist.atmosphere
├── OZONE_DAT.TBL -> /home/Paul.Madden/mpas/etc/static/OZONE_DAT.TBL
├── OZONE_LAT.TBL -> /home/Paul.Madden/mpas/etc/static/OZONE_LAT.TBL
├── OZONE_PLEV.TBL -> /home/Paul.Madden/mpas/etc/static/OZONE_PLEV.TBL
├── RRTMG_LW_DATA -> /home/Paul.Madden/mpas/etc/static/RRTMG_LW_DATA
├── RRTMG_SW_DATA -> /home/Paul.Madden/mpas/etc/static/RRTMG_SW_DATA
├── runscript.mpas
├── runscript.mpas.done
├── runscript.mpas.out
├── runscript.mpas.submit
├── SOILPARM.TBL -> /home/Paul.Madden/mpas/etc/static/SOILPARM.TBL
├── streams.atmosphere
└── VEGPARM.TBL -> /home/Paul.Madden/mpas/etc/static/VEGPARM.TBL
```

[← Back to Index](index.md)

<!--

## Build Procedure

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
