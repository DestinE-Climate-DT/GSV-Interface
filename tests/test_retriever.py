import numpy as np
import pytest

from gsv.retriever import GSVRetriever
from gsv.grids import LonLatGrid
from gsv.exceptions import InvalidInterpolationMethodError


request = {
    "time": ["0000"],
    "date": ["20050401"],
    "levtype": "sfc",
    "param": ["167", "165"],
    "step": "0"
}

# def test_count_timesteps():
#     assert gsv.ntimesteps == 4 * 2


# def test_count_levels():
#     assert gsv.nlevels == 1


def test_message_decoding():
    gsv = GSVRetriever()
    filename = "tfiles/sst_small.grb"
    with open(filename, 'rb') as f:
        gsv.input_grid = LonLatGrid(180, 91)

        # Equivalent to .request_data(), bypassing pyfdb.retrieve()
        gsv.datareader = f
        gsv.output_grid = gsv.input_grid
        gsv._decode_messages()
        gsv._create_dataset()

        assert gsv.output_grid.grid_id == "r180x91"
        assert 'sst' in gsv.data_variables
        assert set(gsv.ds.data_vars) == {"sst"}


def test_data_request():
    gsv = GSVRetriever()
    gsv.request_data(request)

    assert gsv.output_grid.grid_id == "r5000x2500"
    assert '10u' in gsv.data_variables
    assert '2t' in gsv.data_variables
    assert set(gsv.ds.data_vars) == {"10u", "2t"}
    assert not np.isnan(gsv.ds["10u"].values).any()
    assert not np.isnan(gsv.ds["2t"].values).any()

def test_data_request_interpolation():
    gsv = GSVRetriever()
    interpolate = (180, 91)
    gsv.request_data(request, interpolate, method='nn')

    assert gsv.output_grid.grid_id == "r180x91"
    assert gsv.interpolation_method == 'nn'
    assert '10u' in gsv.data_variables
    assert '2t' in gsv.data_variables
    assert set(gsv.ds.data_vars) == {"10u", "2t"}
    assert "weights_nn_r5000x2500_r180x91_atmos" in gsv.weights
    assert not np.isnan(gsv.ds["10u"].values).any()
    assert not np.isnan(gsv.ds["2t"].values).any()

    # # This part of the test is veeery time consuming. Uncomment to enable
    # # This block alsom checks resetting
    # gsv.request_data(request, interpolate, method='con')
    # assert gsv.interpolation_method == 'con'
    # assert 'sst' in gsv.data_variables
    # assert '2t' in gsv.data_variables
    # assert set(gsv.ds.data_vars) == {"sst", "2t"}
    # assert "weights_nn_r2560x1280_r180x91_atmos" in gsv.weights
    # assert "weights_nn_r2560x1280_r180x91_ocean_0" in gsv.weights


def test_no_datareader_fails():
    gsv = GSVRetriever()

    with pytest.raises(Exception):
        gsv._decode_messages()


def test_invalid_method_fail():
    gsv = GSVRetriever()
    interpolate = (180, 91)
    method = 'dummy'

    with pytest.raises(InvalidInterpolationMethodError):
        gsv.request_data(request, interpolate, method)