from datetime import datetime

import numpy as np
import xarray as xr
import eccodes as ecc


def get_datetime(date: str, time: str):
    dt = datetime(
        year=int(date[0:4]), month=int(date[4:6]), day=int(date[6:8]),
        hour=int(time[0:2]), minute=int(time[2:4]), second=0
    )

    return dt


def create_2d_array(message):
    """
    Create a 2D xarray.DataArray with the information
    contained in the GRIB message
    """
    # Create ecCodes msgid
    msgid = ecc.codes_new_from_message(message)

    # Get parameter number
    param = ecc.codes_get(msgid, "param")
    short_name = ecc.codes_get(msgid, "shortName")

    # Get values
    values = ecc.codes_get_array(msgid, "values")

    # Get dimensions
    ni = ecc.codes_get_array(msgid, "Ni")[0]  # lon
    nj = ecc.codes_get_array(msgid, "Nj")[0]  # lat

    # Get coordinates
    longitudes = ecc.codes_get_array(msgid, "longitudes")
    latitudes = ecc.codes_get_array(msgid, "latitudes")
    date_str = f"{ecc.codes_get(msgid, 'date'):08d}"
    time_str = f"{ecc.codes_get(msgid, 'time'):04d}"
    datetime = get_datetime(date_str, time_str)
    level = ecc.codes_get(msgid, 'levelist')

    # Reshape
    values = values.reshape(ni, nj, 1, 1, order='F')
    longitudes = longitudes.reshape(ni, nj, order='F')[:,0]
    latitudes = latitudes.reshape(ni, nj, order='F')[0,:]

    # Create 2D xarray.DataArray
    coords = {
    "lon": longitudes,
    "lat": latitudes,
    "level": [level],
    "datetime": [datetime]
}

    da = xr.DataArray(data=values, dims=["lon", "lat", "level", "datetime"], coords=coords, name=short_name)    

    # Release handle
    ecc.codes_release(msgid)

    # Return DataArray
    return da
