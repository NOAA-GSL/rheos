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

#### Manual Driver Execution

Start with an active conda environment with `rheos` on the path, an `mpas` directory built by the script above at `$HOME/mpas/`, and [MPAS meshes](https://mpas-dev.github.io/atmosphere/atmosphere_meshes.html) downloaded and extracted to `$HOME/meshes/`.

##### Compose and realize the application config

```text
rheos config compose --realize --cycle 2026-12-12T00 base.yaml mpas-global-coldstart-ursa.yaml >config.yaml
```

##### Run the `data` driver

```text
rheos run data --task run --config config.yaml --cycle 2026-12-12T00
```

<details>
<summary>(show more)</summary><br>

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

</details>

##### Run the `ungrib` driver

```text
rheos run ungrib --task run --config config.yaml --cycle 2026-12-12T00
```

<details>
<summary>(show more)</summary><br>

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

</details>

##### Run the `mpas_init` driver

Note the `--batch` switch, which runs the driver via a batch job.

```text
rheos run mpas_init --task run --config config.yaml --cycle 2026-12-12T00 --batch
```

<details>
<summary>(show more)</summary><br>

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

</details>

##### Run the MPAS Atmosphere driver

Note the `--batch` switch, which runs the driver via a batch job.

```text
rheos run mpas --task run --config config.yaml --cycle 2026-12-12T00 --batch
```

<details>
<summary>(show more)</summary><br>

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

</details>

#### Rocoto Workflow Execution

Start with an active conda environment with `rheos` on the path, an `mpas` directory built by the script above at `$HOME/mpas/`, and [MPAS meshes](https://mpas-dev.github.io/atmosphere/atmosphere_meshes.html) downloaded and extracted to `$HOME/meshes/`.

##### Compose and realize the application config

```text
rheos config compose --realize --cycle 2026-12-12T00 base.yaml mpas-global-coldstart-ursa.yaml >config.yaml
```

##### Realize the Rocoto XML workflow document with `uwtools`

```text
uw rocoto realize -c config.yaml >rocoto.xml
```

##### Load Ursa's `rocoto` module

```text
module load rocoto
```

##### Iterate the workflow with `uwtools`

```text
uw rocoto iterate --all --cycle 2026-12-12T00 --database rocoto.db --workflow rocoto.xml
```

<details>
<summary>(show more)</summary><br>

```text
[2026-12-23T00:45:11]     INFO Iterating workflow
[2026-12-23T00:45:45]     INFO Tasks for cycle 2026-12-12 00:00:00: active
[2026-12-23T00:45:45]     INFO CYCLE                    TASK                       JOBID               STATE         EXIT STATUS     TRIES      DURATION
[2026-12-23T00:45:45]     INFO ================================================================================================================================
[2026-12-23T00:45:45]     INFO 202612120000                    data    druby://10.212.21.11:44781          SUBMITTING                   -         0           0.0
[2026-12-23T00:45:45]     INFO 202612120000                  ungrib                           -                   -                   -         -             -
[2026-12-23T00:45:45]     INFO 202612120000               mpas_init                           -                   -                   -         -             -
[2026-12-23T00:45:45]     INFO 202612120000                    mpas                           -                   -                   -         -             -
[2026-12-23T00:45:55]     INFO Iterating workflow
[2026-12-23T00:46:26]     INFO Tasks for cycle 2026-12-12 00:00:00: active
[2026-12-23T00:46:27]     INFO CYCLE                    TASK                       JOBID               STATE         EXIT STATUS     TRIES      DURATION
[2026-12-23T00:46:27]     INFO ================================================================================================================================
[2026-12-23T00:46:27]     INFO 202612120000                    data                    29846544           SUCCEEDED                   0         1          12.0
[2026-12-23T00:46:27]     INFO 202612120000                  ungrib    druby://10.212.21.11:42425          SUBMITTING                   -         0           0.0
[2026-12-23T00:46:27]     INFO 202612120000               mpas_init                           -                   -                   -         -             -
[2026-12-23T00:46:27]     INFO 202612120000                    mpas                           -                   -                   -         -             -
[2026-12-23T00:46:37]     INFO Iterating workflow
[2026-12-23T00:47:07]     INFO Tasks for cycle 2026-12-12 00:00:00: active
[2026-12-23T00:47:08]     INFO CYCLE                    TASK                       JOBID               STATE         EXIT STATUS     TRIES      DURATION
[2026-12-23T00:47:08]     INFO ================================================================================================================================
[2026-12-23T00:47:08]     INFO 202612120000                    data                    29846544           SUCCEEDED                   0         1          12.0
[2026-12-23T00:47:08]     INFO 202612120000                  ungrib                    29846562           SUCCEEDED                   0         1           9.0
[2026-12-23T00:47:08]     INFO 202612120000               mpas_init    druby://10.212.21.11:38479          SUBMITTING                   -         0           0.0
[2026-12-23T00:47:08]     INFO 202612120000                    mpas                           -                   -                   -         -             -
...
[2026-12-23T00:47:41]     INFO Iterating workflow
[2026-12-23T00:47:41]     INFO Tasks for cycle 2026-12-12 00:00:00: active
[2026-12-23T00:47:42]     INFO CYCLE                    TASK                       JOBID               STATE         EXIT STATUS     TRIES      DURATION
[2026-12-23T00:47:42]     INFO ================================================================================================================================
[2026-12-23T00:47:42]     INFO 202612120000                    data                    29846544           SUCCEEDED                   0         1          12.0
[2026-12-23T00:47:42]     INFO 202612120000                  ungrib                    29846562           SUCCEEDED                   0         1           9.0
[2026-12-23T00:47:42]     INFO 202612120000               mpas_init                    29846578             RUNNING                   -         0           0.0
[2026-12-23T00:47:42]     INFO 202612120000                    mpas                           -                   -                   -         -             -
[2026-12-23T00:47:52]     INFO Iterating workflow
[2026-12-23T00:48:23]     INFO Tasks for cycle 2026-12-12 00:00:00: active
[2026-12-23T00:48:23]     INFO CYCLE                    TASK                       JOBID               STATE         EXIT STATUS     TRIES      DURATION
[2026-12-23T00:48:23]     INFO ================================================================================================================================
[2026-12-23T00:48:23]     INFO 202612120000                    data                    29846544           SUCCEEDED                   0         1          12.0
[2026-12-23T00:48:23]     INFO 202612120000                  ungrib                    29846562           SUCCEEDED                   0         1           9.0
[2026-12-23T00:48:23]     INFO 202612120000               mpas_init                    29846578           SUCCEEDED                   0         1           6.0
[2026-12-23T00:48:23]     INFO 202612120000                    mpas    druby://10.212.21.11:36329          SUBMITTING                   -         0           0.0
...
[2026-12-23T00:49:19]     INFO Iterating workflow
[2026-12-23T00:49:19]     INFO Tasks for cycle 2026-12-12 00:00:00: active
[2026-12-23T00:49:20]     INFO CYCLE                    TASK                       JOBID               STATE         EXIT STATUS     TRIES      DURATION
[2026-12-23T00:49:20]     INFO ================================================================================================================================
[2026-12-23T00:49:20]     INFO 202612120000                    data                    29846544           SUCCEEDED                   0         1          12.0
[2026-12-23T00:49:20]     INFO 202612120000                  ungrib                    29846562           SUCCEEDED                   0         1           9.0
[2026-12-23T00:49:20]     INFO 202612120000               mpas_init                    29846578           SUCCEEDED                   0         1           6.0
[2026-12-23T00:49:20]     INFO 202612120000                    mpas                    29846579             RUNNING                   -         0           0.0
[2026-12-23T00:49:30]     INFO Iterating workflow
[2026-12-23T00:49:31]     INFO Tasks for cycle 2026-12-12 00:00:00: inactive
[2026-12-23T00:49:31]     INFO CYCLE                    TASK                       JOBID               STATE         EXIT STATUS     TRIES      DURATION
[2026-12-23T00:49:31]     INFO ================================================================================================================================
[2026-12-23T00:49:31]     INFO 202612120000                    data                    29846544           SUCCEEDED                   0         1          12.0
[2026-12-23T00:49:31]     INFO 202612120000                  ungrib                    29846562           SUCCEEDED                   0         1           9.0
[2026-12-23T00:49:31]     INFO 202612120000               mpas_init                    29846578           SUCCEEDED                   0         1           6.0
[2026-12-23T00:49:31]     INFO 202612120000                    mpas                    29846579           SUCCEEDED                   0         1          42.0
```

```text
tree --noreport ~/rheos/run/
```

```text
/home/Paul.Madden/rheos/run/
└── 20261212
    └── 00
        ├── data
        │   ├── 20261212
        │   │   └── gfs.t00z.pgrb2.0p25.f000
        │   └── log
        ├── mpas
        │   ├── GENPARM.TBL -> /home/Paul.Madden/mpas/etc/static/GENPARM.TBL
        │   ├── graph.info.part.4 -> /home/Paul.Madden/meshes/x1.2562.graph.info.part.4
        │   ├── history.2026-12-12_00.00.00.nc
        │   ├── history.2026-12-12_06.00.00.nc
        │   ├── init.nc -> /home/Paul.Madden/rheos/run/20261212/00/mpas_init/init.nc
        │   ├── LANDUSE.TBL -> /home/Paul.Madden/mpas/etc/static/LANDUSE.TBL
        │   ├── log
        │   ├── log.atmosphere.0000.err
        │   ├── log.atmosphere.0000.out
        │   ├── log.atmosphere.0001.err
        │   ├── log.atmosphere.0002.err
        │   ├── log.atmosphere.0003.err
        │   ├── namelist.atmosphere
        │   ├── OZONE_DAT.TBL -> /home/Paul.Madden/mpas/etc/static/OZONE_DAT.TBL
        │   ├── OZONE_LAT.TBL -> /home/Paul.Madden/mpas/etc/static/OZONE_LAT.TBL
        │   ├── OZONE_PLEV.TBL -> /home/Paul.Madden/mpas/etc/static/OZONE_PLEV.TBL
        │   ├── RRTMG_LW_DATA -> /home/Paul.Madden/mpas/etc/static/RRTMG_LW_DATA
        │   ├── RRTMG_SW_DATA -> /home/Paul.Madden/mpas/etc/static/RRTMG_SW_DATA
        │   ├── runscript.mpas
        │   ├── runscript.mpas.done
        │   ├── runscript.mpas.out
        │   ├── SOILPARM.TBL -> /home/Paul.Madden/mpas/etc/static/SOILPARM.TBL
        │   ├── streams.atmosphere
        │   └── VEGPARM.TBL -> /home/Paul.Madden/mpas/etc/static/VEGPARM.TBL
        ├── mpas_init
        │   ├── FILE:2026-12-12_00 -> /home/Paul.Madden/rheos/run/20261212/00/ungrib/FILE:2026-12-12_00
        │   ├── graph.info.part.4 -> /home/Paul.Madden/meshes/x1.2562.graph.info.part.4
        │   ├── init.nc
        │   ├── log
        │   ├── log.init_atmosphere.0000.out
        │   ├── namelist.init_atmosphere
        │   ├── runscript.mpas_init
        │   ├── runscript.mpas_init.done
        │   ├── runscript.mpas_init.out
        │   ├── static.nc -> /home/Paul.Madden/meshes/x1.2562.static.nc
        │   └── streams.init_atmosphere
        ├── ungrib
        │   ├── FILE:2026-12-12_00
        │   ├── GRIBFILE.AAA -> /home/Paul.Madden/rheos/run/20261212/00/data/20261212/gfs.t00z.pgrb2.0p25.f000
        │   ├── log
        │   ├── namelist.wps
        │   ├── runscript.ungrib
        │   ├── runscript.ungrib.done
        │   ├── runscript.ungrib.out
        │   ├── ungrib.log
        │   └── Vtable
        └── workflow.log
```

</details>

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
