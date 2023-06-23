# GSV interface
A tool for accessing the GSV data from `FDB` and converting it to `xarray`.

**Disclaimer:** The `gsv` package is in a preliminary development phase and the **public API can suffer from compatibility-breaking changes** in the first releases. Furthermore, some expected features are not implemented yet, and bugs are expected to occur. For any report feel free to open an issue at the GitLab repository:
https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface

The **latest released version** can be found at branch [main](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/tree/main) (currently [0.4.0](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/tree/v0.4.0))

The **most recent features** can be found at branch [develop](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/tree/develop) (this branch can have some non-tested features)

**Differences between versions** can be tracked through the [changelog.md](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/blob/main/changelog.md)

## Core idea
The current approach can be summarized in three steps:

 1. Use `pyfdb` to request data from the `FDB`. This will return a `pyfdb.Dataretriever` file-like object from which you can read all GRIB messages matching a given request.

 2. Use `eccodes-python` to decode the necessary information of each GRIB message (data, coordinates, attributes...). A custom iterator (`MessageIterator`) is  used to iterate over each message in the `pyfdb.DataRetriever` object.

 3. If requested by the user, interpolate the result to a regular LonLat grid of choice.

 All requested messages are packed in a single `xarray.Dataset` object and returned to the user.

## Installation instructionss
Since version `0.2.2` the `gsv` package can be installed through pip in Lumi with the following steps:

1. Clone the repository from LINK
2. Checkout to desired release (`main` for latest release)
3. Run `source load_modules_lumi.sh`. This will load some dependencies that are not pip installable, and set the needed enrironment variables.
4. Run `pip install .` inside the root directory. This will create a local installation of the `gsv` package.

## Checking installation
Top check the installation was succesfull run Python and try to import `gsv`.
```
>>> import gsv
>>> gsv.__version__
```
This should print the version number of the chosen release.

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

All dependencies can be loaded sourcing a bash script.

For **Lumi**:
```
source load_modules_lumi.sh
```

**Note:** Some of these dependencies cannot be correctly installed from PyPI, and must be loaded from Lumi preinstalled software stack. This is the reason `load_modules_lumi.sh` must be source before pip installing `gsv`.

## Data in fdb-test
A `FDB` database has been set up with data requested by the different use-cases and AQUA, in **Lumi**. I will refer to this database as `fdb-test`. The location of the `FDB` is in these directories:

In **MareNostrum4**:
`/gpfs/scratch/dese28/dese28006/fdb-test`

In **Lumi**:
`/scratch/project_465000454/igonzalez/fdb-test`

All the needed configuration for `FDB` to work with `fdb-test` is automatically done when executing `load_moduleslumi.sh`.

**Note:** As there is no current standardization for Healpix in GRIB tables, we cannot provide any `FDB` instance with Healpix data. Therefore, the data in this particular `FDB` is in regular LonLat grid (5000 x 2500).

## Getting started
A quick start guide can be found at the GitLab Wiki page: [Quick start](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/wikis/Quick-start)

Specifications about how requests are expected to be parsed can be found at:
[GSV request syntax](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/wikis/GSV-request-syntax)


For more information about what variables, timesteps, etc.  are available on `fdb-test` refer to wiki page: [Specification of fdb-test](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/wikis/Specification-of-fdb-test)
