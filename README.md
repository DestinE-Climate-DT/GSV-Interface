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

All dependencies (ecCodes and FDB included) can be loaded with the following commands:

```
module purge
module load mkl gcc/8.1.0 openmpi/4.0.2 python/3.10.2 hdf5/1.10.1-ts netcdf/4.6.1 eccodes/2.22.1-gcc-openmpi cmake/3.23.2 lapack/3.8.0 ecbuild/3.7.0 openblas/0.3.6 eckit/1.20.2 metkit/1.9.2 fdb/5.10.8 multio
```

## Configuration of FDB5
In order to retrieve data from FDB, some data must be written in a FDB database. For testing purposes a small GRIB file have been written into an FDB. All the data and config files are located in `/gpfs/scratch/dese28/dese28006/fdb-example`.

To correctly set up FD5, an environment variable must be set up (after loading FDB):
```
export FDB5_CONFIG_FILE=/gpfs/scratch/dese28/dese28006/fdb-example/config.yaml
```

This will indicate FDB to use the database created for this purposes. The data existing in that database corresponds to the following mars request:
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

**Note:** Currently, the tool does not support MARS requests with more than one "levelist" field, so this full MARS request will cause an error. Use instead only one of the levels mentioned above.


## Usage example:
As GitLab cannot be accessed from MN4, you must previously clone the repository and scp it to MN4. Once logged into MN4, cd to the `gsv_interface` directory (or prepend it to PYTHONPATH).

The basic API syntax to request data from FDB :
```
from gsv_retriever import GSVRetriever


request = {
        "domain": "g",
        "levtype": "pl",
        "levelist": "1",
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
Dimensions:   (lon: 1440, lat: 721, level: 1, datetime: 24)
Coordinates:
  * lon       (lon) float64 0.0 0.25 0.5 0.75 1.0 ... 359.0 359.2 359.5 359.8
  * lat       (lat) float64 90.0 89.75 89.5 89.25 ... -89.25 -89.5 -89.75 -90.0
  * level     (level) int64 1
  * datetime  (datetime) datetime64[ns] 1979-01-01 ... 1979-01-06T18:00:00
Data variables:
    u         (lon, lat, level, datetime) float64 -0.001221 ... -0.001709
    v         (lon, lat, level, datetime) float64 -0.0008545 ... -0.001572

```
