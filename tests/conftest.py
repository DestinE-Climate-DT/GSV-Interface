import pytest

import xarray as xr

from gsv import GSVRetriever
from gsv import requests
from gsv.grids import LonLatGrid, HealpixGrid


@pytest.fixture
def lonlat_grid_r10x10():
    return LonLatGrid(10, 10)


@pytest.fixture
def healpix_grid_hp4r():
    return HealpixGrid(4, False)


@pytest.fixture
def basic_request():
    return {
        "levtype": "sfc",
        "date": ["20050401"],
        "time": ["0000", "0600", "1200", "1800"],
        "step": "0",
        "param": ["165", "166", "167"]
    }

@pytest.fixture
def request_interp_nn():
    return {
        "levtype": "sfc",
        "date": ["20050401"],
        "time": ["0000", "0600", "1200", "1800"],
        "step": "0",
        "param": ["165", "166", "167"],
        "grid": (5, 5),
        "method": "nn"
    }

@pytest.fixture
def request_interp_con():
    return {
        "levtype": "sfc",
        "date": ["20050401"],
        "time": ["0000", "0600", "1200", "1800"],
        "step": "0",
        "param": ["165", "166", "167"],
        "grid": (5, 5),
        "method": "con"
    }

@pytest.fixture
def shortname_request():
    request = {
        "levtype": "sfc",
        "date": ["20050401"],
        "time": ["0000", "0600", "1200", "1800"],
        "step": "0",
        "param": ["10u", "10v", "2t"]
    }
    return request

@pytest.fixture
def gsv_input_grid():
    gsv = GSVRetriever()
    gsv._get_input_grid()
    return gsv

@pytest.fixture
def gsv_with_data():
    gsv = GSVRetriever()
    gsv.ds = xr.Dataset()
    gsv.request = basic_request
    gsv.data_variables = {"dummy": xr.Dataset}
    gsv.weights = {"dummy": xr.Dataset()}
    return gsv

@pytest.fixture
def mars_keys():
    return ["date", "time", "levtype", "levelist", "step", "param"]