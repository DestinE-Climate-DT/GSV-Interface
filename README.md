# GSV interface
A tool for accessing the GSV data from `FDB` and converting it to `xarray`.

**Disclaimer:** The `gsv` package is in a preliminary development phase and the **public API can suffer from compatibility-breaking changes** in the first releases. Furthermore, some expected features are not implemented yet, and bugs are expected to occur. For any report feel free to open an issue at the GitLab repository:
https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface

The **latest released version** can be found at branch [main](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/tree/main) (currently [0.14.2](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/tree/v0.14.2))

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

1. Clone the repository from https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface.git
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

## Data in fdb-long
An FDB dataset with **4 years of hourly data** has been set up in order to test applications. The specifications of the dataset can be found at  [Specifications of fdb-long](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/wikis/Specifications-of-fdb-long)

The database is located in Lumi in:

```
/scratch/project_465000454/igonzalez/fdb-long
```

**Note:** `gsv` version `0.4.0` or higher is needed to decode this dataset.


## Getting started
A quick start guide can be found at the GitLab Wiki page: [Quick start](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/wikis/Quick-start)

Specifications about how requests are expected to be parsed can be found at:
[GSV request syntax](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/wikis/GSV-request-syntax)


For more information about what variables, timesteps, etc.  are available on `fdb-long` refer to wiki page: [Specifications of fdb-long](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/wikis/Specifications-of-fdb-long)

For information about grids supported by `GSV` refer to [Supported grids](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/wikis/Supported-grids)

For examples and limitations of **area selection** feature refer to [Area selection](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/wikis/Area-selection)

For checking how request variables with short names not in the default list refer to[Requesting variables using short names](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/wikis/Requesting-variables-using-shortname)