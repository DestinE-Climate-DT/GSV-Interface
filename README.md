# GSV interface
A tool for accessing the GSV data from `FDB` and converting it to `xarray` format.

**Disclaimer:** This software is in a very preliminar development phase. Some expected features are not implemented yet, and bugs are expected to occur. For any report feel free to open an issue at the GitLab repository:
https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface


## Core idea
The current approach can be summarized in three steps:

 1. Use `pyfdb` to request data from the FDB. This will return a `pyfdb.Dataretriever` obejct, which is a file-like object from which you can read the byte stream which contains all the matching GRIB messages concatenated.

 2. Use `eccodes-python` to decode the necessary information of each GRIB message (data, coordinates, attributes...). A custom iterator (`MessageIterator`) is  used to iterate over each message in the `pyfdb.DataRetriever` object.

 3. If requested by the user, interpolate the result to a regular LonLat grid of choice.

 All requested messages are packed in a single `xarray.Dataset` object and returned to the user.

 ## Dependencies
 This tool depends on the following modules:
  - `ecCodes`
  - `CDO`
  - `FDB`
  - `eccodes-python`
  - `pyfdb`
  - `numpy`
  - `xarray`
  - `healpy`
  - `sparse`
  - `dask.array`

A Python installation with all the needed dependencies can be found in Marenostrum4 at: `/apps/PYTHON/3.10.2/GCC/bin/python`

All dependencies can be loaded sourcing a bash script for each machine;.

For MareNostrum4:
```
source load_modules_mn4.sh
```

**Note:** At this moment all dependencies are not available in Lumi, and therefore the GSV interface cannot work there. This issue is being adressed and would become fixed soon.

## Data in FDB5
In order to retrieve data from FDB, some data must be written in a FDB database. For testing purposes an IFS experiment GRIB file has been written into an FDB. All the data and config files are located in the following directories:

In MareNostrum4:
`/gpfs/scratch/dese28/dese28006/fdb-ifs`.

As there is no current standarization for Healpix in GRIB tables, we cannot provide any `FDB` instance with Healpix data. Therefore, the data in this particular `FDB` is in regular LonLat grid (2560 x 1280).

## Usage example:
As BSC GitLab cannot be accessed from MN4 nor Lumi, you must previously clone the repository and scp it to MN4. Once logged into it, cd to the `gsv_interface` directory and load the modules as mentioned above.

To request GSV data, a `GSVRetriever` must be initialized with a request. The request is just a Python dict with the MARS keys to request. Requested values must be either strings or lists of strings. Once initialized, the `GSVRetriever.request_data()` will manage the FDB request and will store the data in `gsv.ds` as an `xarray.Dataset`.

As an example:
```
from gsv import GSVRetriever

request = {
  MISSING REQUEST
}
gsv = GSVRetriever(request)
gsv.request_data()
print(gsv.ds)
```
This should print as `gsv.ds` the `xarray.Dataset` with the requested variables.

The print output should be something similar to:
```
<xarray.Dataset>
Dimensions:   (lon: 1440, lat: 721, height: 2, time: 24)
Coordinates:
  * lon       (lon) float64 0.0 0.25 0.5 0.75 1.0 ... 359.0 359.2 359.5 359.8
  * lat       (lat) float64 90.0 89.75 89.5 89.25 ... -89.25 -89.5 -89.75 -90.0
  * height     (height) int64 1 2
  * time  (time) datetime64[ns] 1979-01-01 ... 1979-01-06T18:00:00
Data variables:
    u         (height, time, lat, lon) float64 -0.001221 ... -0.001251
    v         (height, time, lat, lon) float64 -0.0008545 ... 0.0005493


```

### Loading from YAML
Instead of writing a Python dict, it is also possible to initialize the `GSVRetriever` from YAML file.

```
import yaml

from gsv_retriever import GSVRetriever


gsv = GSVRetriever.from_yaml("request.yaml")
gsv.request_data()
print(gsv.ds)
```

The `script.py` file contians a working example, very similar to the example above. A sample `request.yaml` can be found at the root of the repository.

## Regridding data to regular lon lat
Data can be requested in a different grid than the one stored in FDB.
The interface will compute the interpolation to the target grid and output the result as a dataest.

The regridding is specified along the request:

```
request = {
        "domain": "g",
        "levtype": "pl",
        "levelist": ["1", "2"],
        "date": ["19790101", "19790102", "19790103", "19790104", "19790105", "19790106"],
        "time":  ["0000", "0600", "1200", "1800"],
        "step": "0",
        "param": ["131.128", "132.128"],
        "class": "ea",
        "type": "an",
        "stream": "oper",
        "expver": "0001"
}
interpolate = (360, 181)

gsv = GSVRetriever(request)
ds = gsv.request_data(interpolate)
```

The interpolation method used is based on weights calculated by `CDO`. As `healpix` is an unstructured grid, the available `CDO` interpolation methods are `nearest neighbor` (`remapnn`) and `first-order conservative` (`remapcon`). Bilinear interpolation (`remapbil`) is not supported in `CDO` for unstructured grids, it cannot be used to regrid from Healpix.

The interpolation method can be specified when requesting data:
```
ds = gsv.request_data(interpolate, method='con')
```

If not specified, method defaults to "nn".

**Note:** At the moment, only reading GRIB data in regular lon/lat or Healpix (not tessted) are supported. The interpolation works only for regular lon/lat grids as target grids.

## Saving to netCDF
`xarray.Dataset` objects can be directly dumped to netCDF files. However, GSV offers an option to save data in different netCDF files splitted by variable:

```
gsv.to_netcdf("path_to_files")
```
This will create the directory `path_to_files` if it does not exist, and will create there one file per variable stored in `gsv.ds`.