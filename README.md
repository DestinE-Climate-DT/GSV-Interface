# GSV interface
A tool for accessing the GSV data from `FDB` and converting it to `xarray`.

**Disclaimer:** The `gsv` package is in a very preliminar development phase. Some expected features are not implemented yet, and bugs are expected to occur. For any report feel free to open an issue at the GitLab repository:
https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface


## Core idea
The current approach can be summarized in three steps:

 1. Use `pyfdb` to request data from the `FDB`. This will return a `pyfdb.Dataretriever` file-like object from which you can read all the matching GRIB messages.

 2. Use `eccodes-python` to decode the necessary information of each GRIB message (data, coordinates, attributes...). A custom iterator (`MessageIterator`) is  used to iterate over each message in the `pyfdb.DataRetriever` object.

 3. If requested by the user, interpolate the result to a regular LonLat grid of choice.

 All requested messages are packed in a single `xarray.Dataset` object and returned to the user.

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


**Note:** At this moment all dependencies are not available in Lumi, and therefore `gsv` cannot work there. This issue is being adressed and would become fixed soon.

## Data in FDB5
In order to retrieve data from FDB, some data must be written in a FDB database. For testing purposes an IFS experiment GRIB file has been written into an FDB. All the data and config files are located in the following directories:

In MareNostrum4:
`/gpfs/scratch/dese28/dese28006/fdb-ifs`.

As there is no current standarization for Healpix in GRIB tables, we cannot provide any `FDB` instance with Healpix data. Therefore, the data in this particular `FDB` is in regular LonLat grid (2560 x 1280).

## Getting 
As BSC GitLab cannot be accessed from MN4 nor Lumi, you must previously clone the repository and scp it to MN4. Once logged into it, cd to the `gsv_interface` directory and load the modules as mentioned above.

## Quick start

### GSVRetriever
The main class to manage the data requests is `GSVRetriever`. This object must be initialized once, and then can be used to make different requests.

As an example:
```
from gsv import GSVRetriever

gsv = GSVRetriever() 
request = {
  "date": "20141002",
  "time": ["0000", "0600", "1200", "1800"]
  "levtype": "sfc",
  "param": ["165", "166", "167"] 
}
gsv.request_data(return)
```
This will return a `xarray.Dataset` containing the requested data. The `Dataset` is also stored in attribute `gsv.ds`. More insight about attributes methods can be obtained by typing `help(GSVRetriever)`


### Loading from YAML
Instead of writing a Python dict, it is also possible to parse a request from a YAML file:

```
import yaml

from gsv_retriever import GSVRetriever


gsv = GSVRetriever()
gsv.request_data("request.yaml")
print(gsv.ds)
```

The `script.py` file contians a working example, very similar to the example above. A example of `request.yaml` can be found at the root of the repository.

## Inteprolation to LonLatGrid
Data can be requested in a different grid than the one stored in `FDB`.
The interface will compute the interpolation to the target grid and output the result as a dataest.

Only interpolation to regular LonLat is supported. The target grid is specified by providing the number of points along x-direction and y-direction as a tuple (Ni, Nj):

```
gsv = GSVRetriever()
interpolate = (3600, 1800)
ds = gsv.request_data("request.yaml", interpolate)
```
This will return the dataest in `r3600x1800` grid. 


The interpolation method used is based on weights calculated by `CDO`. As `healpix` is an unstructured grid, the available `CDO` interpolation methods are `nearest neighbor` (`remapnn`) and `first-order conservative` (`remapcon`). Bilinear interpolation (`remapbil`) is not supported in `CDO` for unstructured grids, it cannot be used to regrid from Healpix.

The interpolation method can be specified when requesting data:
```
ds = gsv.request_data(interpolate, method='con')
```

If not specified, method defaults to `nn`.

**Note:** At the moment we cannot encode Healpix gridded data in GRIB, therefore, the `FDB` has been set up in regular LonLat grid. This will
change in the future, and source data will be in Healpix grid.

## Saving to netCDF
`xarray.Dataset` objects can be directly dumped to `netCDF` files. However, `gsv` offers an option to save data in different `netCDF` files splitted by variable:

```
gsv.to_netcdf("path_to_files")
```
This will create the directory `path_to_files` if it does not exist, and will create there one file per variable stored in `gsv.ds`.