import os
import pathlib
import pytest

import numpy as np
import xarray as xr
import eccodes as ecc

from gsv import GSVRetriever
from gsv.grids import LonLatGrid, HealpixGrid, UnstructuredGrid


TEST_FILES = pathlib.Path(os.environ["GSV_TEST_FILES"])


@pytest.fixture
def lonlat_grid_r10x10():
    return LonLatGrid(10, 10)


@pytest.fixture
def healpix_grid_hp4r():
    return HealpixGrid(4, False)

@pytest.fixture
def tco_grid_79():
    return UnstructuredGrid("O80", "regular_gg")

@pytest.fixture
def basic_request():
    return {
        "levtype": "sfc",
        "date": ["20050401"],
        "time": ["0000", "0600", "1200", "1800"],
        "step": ["0"],
        "param": ["165", "166", "167"]
    }


@pytest.fixture
def fdb_request():
    return {
        "domain": "g",
        "class": "rd",
        "expver": "hz9n",
        "stream": "lwda",
        "type": "fc",
        "anoffset": 9,
        "date": "20200120",
        "time": "0000",
        "param": ["165", "166", "167"],
        "step": ["0", "6", "12", "18"],
        "levtype": "sfc",
    }


@pytest.fixture
def complete_request_sfc():
    return {
    "levtype": "sfc",
    "step": "0",
    "date": [f"{20050401 + i:8d}" for i in range(5)],
    "time": [f"{100 * i:04d}" for i in range(24)],
    "param":  [
        "sf", "sshf", "slhf", "msl", "tcc", "10u", "10v", "2t",
        "2d", "ssrd", "strd", "ssr", "str", "tsr", "ttr", "10si", "tp",
        "skt", "nsf", "100u", "100v", "100si", "10wdir"
        ]
    }


@pytest.fixture
def complete_request_pl():
    return {
        "levtype": "pl",
        "levelist": ["300", "500", "1000"],
        "step": "0",
        "date": [f"{20050401 + i:8d}" for i in range(5)],
        "time": [f"{100 * i:04d}" for i in range(24)],
        "param": ["z", "r"]
    }

@pytest.fixture
def minimal_reques_sfc():
    return {
        "levtype": "sfc",
        "date": ["20050401"],
        "time": ["0000"],
        "step": "0",
        "param": ["167"]
    }


@pytest.fixture
def minimal_request_pl():
    return {
        "levtype": "pl",
        "levelist": "1000",
        "date": "20050401",
        "time": "0000",
        "step": "0",
        "param": "z"
    }


@pytest.fixture
def request_interp_nn():
    return {
        "levtype": "sfc",
        "date": ["20050401"],
        "time": ["0000", "0600", "1200", "1800"],
        "step": ["0"],
        "param": ["165", "166", "167"],
        "grid": (72.0, 36.0),
        "method": "nn"
    }


@pytest.fixture
def request_interp_con():
    return {
        "levtype": "sfc",
        "date": ["20050401"],
        "time": ["0000", "0600", "1200", "1800"],
        "step": ["0"],
        "param": ["165", "166", "167"],
        "grid": (72.0, 36.0),
        "method": "con"
    }

@pytest.fixture
def fdb_request_area():
    return {
        "class": "rd",
        "stream": "lwda",
        "expver": "hz9n",
        "domain": "g",
        "type": "fc",
        "anoffset": "9",
        "date": "20200120",
        "time": "0000",
        "param": "2t",
        "step": "0",
        "levtype": "sfc",
        "grid": "1.0/1.0",
        "method": "nn",
        "area": "90.0/0.0/-90.0/180.0"
    }

@pytest.fixture
def shortname_request():
    request = {
        "levtype": "sfc",
        "date": ["20050401"],
        "time": ["0000", "0600", "1200", "1800"],
        "step": ["0"],
        "param": ["10u", "10v", "2t"]
    }
    return request


@pytest.fixture
def gsv_with_datareader(grib_file_small):
    gsv = GSVRetriever()
    gsv.datareader = grib_file_small
    gsv._get_input_grid()
    return gsv

@pytest.fixture
def gsv_input_grid():
    gsv = GSVRetriever()
    gsv.input_grid = LonLatGrid(5000, 2500)
    return gsv


@pytest.fixture
def gsv_with_data():
    gsv = GSVRetriever()
    gsv.ds = xr.Dataset()
    gsv.request = basic_request
    gsv.data_variables = {"dummy": xr.Dataset()}
    gsv.weights = {"dummy": xr.Dataset()}
    return gsv

@pytest.fixture
def ds_r180x91():
    return LonLatGrid(180, 91).create_dummy_variable()

@pytest.fixture
def mars_keys():
    return ["date", "time", "levtype", "levelist", "step", "param"]


@pytest.fixture
def lat_coord():
    return xr.DataArray(
        data=np.linspace(90.0, -90.0, 10),
        dims={'lat': 10},
        attrs={
            "standard_name": "latitudes",
            "units": "degrees"
        },
        name="lat"
    )


@pytest.fixture
def lon_coord():
    return xr.DataArray(
        data=np.linspace(0.0, 360.0, 10, endpoint=False),
        dims={'lon': 10},
        attrs={
            "standard_name": "longitude",
            "units": "degrees"
        },
        name="lon"
    )


@pytest.fixture
def da_sfc_atmos(lat_coord, lon_coord):
    return xr.DataArray(
        name='2t', dims={'time': 1, 'lat':10, 'lon':10},
        coords={
            'time': [0],
            'lat': lat_coord,
            'lon': lon_coord
            },
        data=np.random.rand(1, 10 ,10)
    )


@pytest.fixture
def da_pl_atmos(lat_coord, lon_coord):
    return xr.DataArray(
        name='2t', dims={'time': 1, 'level': 1, 'lat':10, 'lon':10},
        coords={
            'time': [0],
            'level': [0],
            'lat': lat_coord,
            'lon': lon_coord
            },
        data=np.random.rand(1, 1, 10 ,10)
    )


@pytest.fixture
def da_sfc_ocean(lat_coord, lon_coord):
    array =  xr.DataArray(
        name='sst', dims={'time': 1, 'lat':10, 'lon':10},
        coords={
            'time': [0],
            'lat': lat_coord,
            'lon': lon_coord
            },
        data=np.random.rand(1, 10 ,10)
    )
    array.values[:, :, 0] = np.nan
    return array


@pytest.fixture
def da_pl_ocean(lat_coord, lon_coord):
    array = xr.DataArray(
        name='sst', dims={'time': 1, 'level': 1, 'lat':10, 'lon':10},
        coords={
            'time': [0],
            'level': [0],
            'lat': lat_coord,
            'lon': lon_coord
            },
        data=np.random.rand(1, 1, 10 ,10)
    )
    array.values[:, :, :, 0] = np.nan
    return array


@pytest.fixture
def grib_file_small():
    filename = TEST_FILES / "sst_small.grb"
    with open(filename, 'rb') as f:
        yield f


@pytest.fixture
def grib_file_trailling():
    filename = TEST_FILES / "sst_small_trailling.grb"
    with open(filename, 'rb') as f:
        yield f


@pytest.fixture
def grib_file_invertlat():
    filename = TEST_FILES / "sst_small_invertlat.grb"
    with open(filename, 'rb') as f:
        yield f


@pytest.fixture
def grib2_file():
    filename = TEST_FILES / "sst_small_grb2.grb"
    with open(filename, 'rb') as f:
        yield f


@pytest.fixture
def grib_file_tco399():
    filename = TEST_FILES / "ssrdc_tco399.grb"
    with open(filename, 'rb') as f:
        yield f

@pytest.fixture
def grib_file_pl():
    filename = TEST_FILES / "small_t_pl.grb"
    with open(filename, 'rb') as f:
        yield f

@pytest.fixture
def grib_file_o3d():
    filename = TEST_FILES / "ocean_3d.grb"
    with open(filename, 'rb') as f:
        yield f

@pytest.fixture
def eccodes_msgid(grib_file_small):
        msgid = ecc.codes_new_from_file(grib_file_small, 0)
        yield msgid
        ecc.codes_release(msgid)


@pytest.fixture
def eccodes_msgid_invertlat(grib_file_invertlat):
        msgid = ecc.codes_new_from_file(grib_file_invertlat, 0)
        yield msgid
        ecc.codes_release(msgid)


@pytest.fixture
def eccodes_msgid_tco399(grib_file_tco399):
    msgid = ecc.codes_new_from_file(grib_file_tco399, 0)
    yield msgid
    ecc.codes_release(msgid)

@pytest.fixture
def eccodes_msgid_pl(grib_file_pl):
    msgid = ecc.codes_new_from_file(grib_file_pl, 0)
    yield msgid
    ecc.codes_release(msgid)

@pytest.fixture
def eccodes_msgid_o3d(grib_file_o3d):
    msgid = ecc.codes_new_from_file(grib_file_o3d, 0)
    yield msgid
    ecc.codes_release(msgid)

@pytest.fixture
def grib_message(eccodes_msgid):
        return ecc.codes_get_message(eccodes_msgid)


@pytest.fixture
def grib_message_invertlat(eccodes_msgid_invertlat):
        return ecc.codes_get_message(eccodes_msgid_invertlat)

@pytest.fixture
def grib_message_tco399(eccodes_msgid_tco399):
    return ecc.codes_get_message(eccodes_msgid_tco399)

@pytest.fixture
def grib_message_pl(eccodes_msgid_pl):
    return ecc.codes_get_message(eccodes_msgid_pl)

@pytest.fixture
def grib_message_o3d(eccodes_msgid_o3d):
    return ecc.codes_get_message(eccodes_msgid_o3d)