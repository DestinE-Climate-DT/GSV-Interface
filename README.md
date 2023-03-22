# GSV interface
A tool for accessing the GSV data from `FDB` and converting it to `xarray`.

**Disclaimer:** The `gsv` package is in a preliminar development phase. Some expected features are not implemented yet, and bugs are expected to occur. For any report feel free to open an issue at the GitLab repository:
https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface

The current released version can be found at tag: `v0.1.0`

## Core idea
The current approach can be summarized in three steps:

 1. Use `pyfdb` to request data from the `FDB`. This will return a `pyfdb.Dataretriever` file-like object from which you can read all GRIB messages mathcing a given request.

 2. Use `eccodes-python` to decode the necessary information of each GRIB message (data, coordinates, attributes...). A custom iterator (`MessageIterator`) is  used to iterate over each message in the `pyfdb.DataRetriever` object.

 3. If requested by the user, interpolate the result to a regular LonLat grid of choice.

 All requested messages are packed in a single `xarray.Dataset` object and returned to the user.

## Getting the source
As there is currently no package-based installation for `fdb` the source must be obtained.

In **Lumi** this can be easily done cloning the repository directly:

```
git clone https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface.git
cd gsv_interface
git checkout v0.1.0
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

For MareNostrum4 (until MareNostrum5 is operational):
```
source load_modules_mn4.sh
```

For Lumi:
```
source load_modules_lumi.sh
```
**Note:** This script needs to be executed from the root directory of the repository, otherwise the `gsv` package path won't be correctly added to `PYTHONPATH`. This step will be skipped in future by providing some more automatic way of loading the `gsv` package 


## Data in fdb-test
A `FDB` database has been set up with data requested by the different use-cases and AQUA, in both machines. I will refer to this database as `fdb-test`. The location of the `FDB` is in these directories:

In **MareNostrum4**:
`/gpfs/scratch/dese28/dese28006/fdb-test`

In **Lumi**:
`/scratch/project_462000048/igonzalez/fdb-test`

All the needed configuration for `FDB` to work with `fdb-test` is automatically done when executing `load_modules_mn4.sh`/`load_moduleslumi.sh`.

For more information about what variables, timesteps, etc.  are available on `fdb-test` refer to wiki page: [specification of fdb-test](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/wikis/Specification-of-fdb-test)

**Note:** As there is no current standarization for Healpix in GRIB tables, we cannot provide any `FDB` instance with Healpix data. Therefore, the data in this particular `FDB` is in regular LonLat grid (5000 x 2500).

## Getting started
A quick start guide can be found at the GitLab Wiki page: [Quick start](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/wikis/Quick-start)
