# GSV interface
A tool for accessing the GSV data from `FDB` and converting it to `xarray` format.

**Disclaimer:** This software is in a very preliminar development phase. Most of the implementations may change in the future.

## Core idea
The current approach can be summarized in three steps:

 1. Use `pyfdb` to request data from the FDB. This will return a `pyfdb.Dataretriever` obejct, which is a file-like object from which you can read the byte stream if all matching GRIB messages concatenated.

 2. Use `eccodes-python` to decode the necessary information of each GRIB message (data, coordinates, attributes...). A custom iterator (`MessageIterator`) is  used to iterate over each message in the `pyfdb.DataRetriever` object.

 3. Construct an `xarray.Dataset` using the information decoded form the GRIB messages.

 ## Dependencies
 This tool depends on the following modules:
  - eccodes-python
  - pyfdb
  - numpy
  - xarray

A Python installation with all the needed dependencies can be found in Marenostrum4 at: /apps/PYTHON/3.10.2/GCC/bin/python

All dependencies (ecCodes and FDB5 included) can be loaded sourcing a bash script for each machine;.

For MareNostrum4:
```
source load_modules_mn4.sh
```

For Lumi:
```
source load_modules_lumi.sh
```
This will load the modules and also configure FDB5 to work with the data prepared for testing purposes. It will also prepend the src/ directory of the repository to your PYTHONPATH, so you will be able to import different functions.

## Data in FDB5
In order to retrieve data from FDB, some data must be written in a FDB database. For testing purposes a small GRIB file have been written into an FDB. All the data and config files are located in the following directories:

In MareNostrum4:
`/gpfs/scratch/dese28/dese28006/fdb-example`.

In Lumi:
`/scratch/project_462000048/igonzalez/fdb-example`

The data existing in those databases corresponds to the following MARS request:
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
```
**Note:** This the MARS request translated into a Python. Note that, for requesting several values of a field, a full list of strings must be provided (compacting the list using list comprehension is also possible). At the moment special MARS syntax like (0/to/24/by/6) is not supported.

## Usage example:
As BSC GitLab cannot be accessed from MN4 nor Lumi, you must previously clone the repository and scp it to one of the HPCs. Once logged into it. cd to the `gsv_interface` directory and load the modules as mentioned above.

The basic API syntax to request data from FDB is:
```
from gsv_retriever import GSVRetriever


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


gsv = GSVRetriever()
ds = gsv.request_data(request)
print(gsv.ds)
```
This should return as `ds` the `xarray.Dataset` with the requested variables (`param`) as `xarray.DataArray`s, and the correspondig timesteps. This example can be found as a script in `script.py`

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

The `script.py` file contians a working example, very similar to the example above. 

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

gsv = GSVRetriever()
ds = gsv.request_data(request, interpolate)
```

**Note:** At the moment, only reading GRIB data in regular lon/lat is supported. The interpolation also works only for regular lon/lat grids as target grids. This will be extended to reading from Healpix grid (which is the grid in which GSV is going to be stored at FDB) and interpolating it to regular lon/lat (and also HealPix, if needed).

**Another note:** At the moment, the interpolation method used to regrid from regular_ll to regular_ll is based on `scipy.Interpolate.RegularGridInterpoaltor` which uses a bilinear interpolation. This might not be suitable for conserving quantities as total precipitation or fluxes. Support for conserving interpolation methods is being developed.