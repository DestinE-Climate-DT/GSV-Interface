import xarray as xr
import pytest

from gsv.interpolate import weights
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
