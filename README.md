# GSV interface
A tool for accessing the GSV data from `FDB` and converting it to `xarray`.

**Disclaimer:** The `gsv` package is in a preliminary development phase and the **public API can suffer from compatibility-breaking changes** in the first releases. Furthermore, some expected features are not implemented yet, and bugs are expected to occur. For any report feel free to open an issue at the GitLab repository:
https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface

The **latest released version** can be found at branch [main](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/tree/main) (currently [0.2.0](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/tree/v0.2.0))

The **most recent features** can be found at branch [develop](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/tree/develop) (this branch can have some non-tested features)

**Differences between versions** can be tracked through the [changelog.md](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/blob/main/changelog.md)

## Core idea
The current approach can be summarized in three steps:

 1. Use `pyfdb` to request data from the `FDB`. This will return a `pyfdb.Dataretriever` file-like object from which you can read all GRIB messages matching a given request.

 2. Use `eccodes-python` to decode the necessary information of each GRIB message (data, coordinates, attributes...). A custom iterator (`MessageIterator`) is  used to iterate over each message in the `pyfdb.DataRetriever` object.

 3. If requested by the user, interpolate the result to a regular LonLat grid of choice.

 All requested messages are packed in a single `xarray.Dataset` object and returned to the user.

## Getting the source
As there is currently no package-based installation for `fdb` the source must be obtained.

In **Lumi** this can be easily done cloning the repository directly:

```
git clone https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface.git
cd gsv_interface
git checkout main
```

In **MareNostrum4** there is no outwards internet connection, so the code must be first cloned locally and then uploaded to the HPC.


 ## Dependencies
 This tool depends on the following modules:
  - `ecCodes`
  - `CDO`
  - `FDB`
  - `eccodes-pytohn`
  - `pyfdb`
  - `numpy`
  - `xarray`
  - `healpy`
  - `sparse`
  - `dask.array`

All dependencies can be loaded sourcing a bash script for each machine.

For **MareNostrum4**
```
source load_modules_mn4.sh
```

For **Lumi**:
```
source load_modules_lumi.sh
```
**Note:** This script needs to be executed from the root directory of the repository, otherwise the `gsv` package path won't be correctly added to `PYTHONPATH`. This step will be skipped in future by providing some more automatic way of loading the `gsv` package.

**Note about new LUMI project:** Currently, all `gsv` dependencies as well as data on `fdb-test` are located into directories inside the old LUMI project `project_462000048`. This means that users without access to the old project cannot test the `gsv` interface on Lumi. This issue is being addressed and there is ongoing work to reinstall dependencies on the new project `project_465000454`.


## Data in fdb-test
A `FDB` database has been set up with data requested by the different use-cases and AQUA, in both machines. I will refer to this database as `fdb-test`. The location of the `FDB` is in these directories:

In **MareNostrum4**:
`/gpfs/scratch/dese28/dese28006/fdb-test`

In **Lumi**:
`/scratch/project_462000048/igonzalez/fdb-test`

All the needed configuration for `FDB` to work with `fdb-test` is automatically done when executing `load_modules_mn4.sh`/`load_moduleslumi.sh`.

**Note:** As there is no current standardization for Healpix in GRIB tables, we cannot provide any `FDB` instance with Healpix data. Therefore, the data in this particular `FDB` is in regular LonLat grid (5000 x 2500).

## Getting started
A quick start guide can be found at the GitLab Wiki page: [Quick start](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/wikis/Quick-start)

Specifications about how requests are expected to be parsed can be found at:
[GSV request syntax](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/wikis/GSV-request-syntax)


For more information about what variables, timesteps, etc.  are available on `fdb-test` refer to wiki page: [Specification of fdb-test](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/wikis/Specification-of-fdb-test)
