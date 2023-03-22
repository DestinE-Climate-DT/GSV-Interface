import numpy as np
import xarray as xr
import pytest
import eccodes as ecc

from gsv.decoder import decode_message
from gsv.interpolate import weights, smmregrid
from gsv.grids import LonLatGrid
from gsv.exceptions import UnknownVariableError, InvalidInterpolationMethodError


def test_weight_name_nn_atmos():
    da = xr.DataArray(name='2t', dims={'height': 1}, coords={'height': [0]})
    input_grid = LonLatGrid(10, 10)
    output_grid = LonLatGrid(5, 5)
    method = 'nn'
    weights_name = weights.get_weights_name(da, input_grid, output_grid, method)
    assert weights_name == 'weights_nn_r10x10_r5x5_atmos'


def test_weight_name_con_ocean():
    da = xr.DataArray(name='sst', dims={'height': 1}, coords={'height': [0]})
    input_grid = LonLatGrid(10, 10)
    output_grid = LonLatGrid(5, 5)
    method = 'con'
    weights_name = weights.get_weights_name(da, input_grid, output_grid, method)
    assert weights_name == 'weights_con_r10x10_r5x5_ocean_0'


def test_weight_name_unknown_variable():
    da = xr.DataArray(name='dummy', dims={'height': 1}, coords={'height': [0]})
    input_grid = LonLatGrid(10, 10)
    output_grid = LonLatGrid(5, 5)
    method = 'nn'
    with pytest.raises(UnknownVariableError):
        weights.get_weights_name(da, input_grid, output_grid, method)


def test_weight_invalid_method():
    da = xr.DataArray(name='sst', dims={'height': 1}, coords={'height': [0]})
    input_grid = LonLatGrid(10, 10)
    output_grid = LonLatGrid(5, 5)
    method = 'dummy'
    with pytest.raises(InvalidInterpolationMethodError):
        weights.get_weights(da, input_grid, output_grid, method)


def test_weights_filename():
    da = xr.DataArray(name='2t', dims={'height': 1}, coords={'height': [0]})
    input_grid = LonLatGrid(10, 10)
    output_grid = LonLatGrid(5, 5)
    method = 'nn'
    weights_filename = weights.get_weights_filename(da, input_grid, output_grid, method)
    assert weights_filename == "/gpfs/scratch/dese28/dese28006/gsv_weights/weights_nn_r10x10_r5x5_atmos.nc"


def test_weights_from_file():
    da = xr.DataArray(name='2t', dims={'height': 1}, coords={'height': [0]})
    input_grid = LonLatGrid(5000, 2500)
    output_grid = LonLatGrid(3600, 1800)
    method = 'con'

    # If file is not found, this step will fail as da is not correctly formatted
    weights.get_weights(da, input_grid, output_grid, method)


def test_interp_masked():
    input_grid = LonLatGrid(180, 91)
    output_grid = LonLatGrid(90, 45)
    filename = "tfiles/sst_small.grb"
    with open(filename, 'rb') as f:
        msgid = ecc.codes_new_from_file(f, 0)
        msg = ecc.codes_get_message(msgid)
        da = decode_message(msg, input_grid)
        weights_ds = weights.get_weights(da, input_grid, output_grid, 'nn')
        da_out = smmregrid.regrid(da, weights=weights_ds)
        assert np.isnan(da_out.values).any()
