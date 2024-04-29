import numpy as np
import xarray as xr
import pytest
import eccodes as ecc
import smmregrid

from gsv.decoder import decode_message
from gsv.interpolate import weights
from gsv.grids import LonLatGrid
from gsv.exceptions import UnknownVariableError, InvalidInterpolationMethodError


def test_weight_name_nn_atmos(da_sfc_atmos, da_pl_atmos):
    input_grid = LonLatGrid(10, 10)
    output_grid = LonLatGrid(5, 5)
    method = 'nn'
    for da in (da_sfc_atmos, da_pl_atmos):
        weights_name = weights.get_weights_name(da, input_grid, output_grid, method)
        assert weights_name == 'weights_nn_r10x10_r5x5_atmos'

def test_weight_name_con_atmos(da_sfc_atmos, da_pl_atmos):
    input_grid = LonLatGrid(10, 10)
    output_grid = LonLatGrid(5, 5)
    method = 'con'
    for da in (da_sfc_atmos, da_pl_atmos):
        weights_name = weights.get_weights_name(da, input_grid, output_grid, method)
        assert weights_name == 'weights_con_r10x10_r5x5_atmos'

def test_weight_name_nn_ocean(da_sfc_ocean, da_pl_ocean):
    input_grid = LonLatGrid(10, 10)
    output_grid = LonLatGrid(5, 5)
    method = 'nn'

    weights_name = weights.get_weights_name(da_sfc_ocean, input_grid, output_grid, method)
    assert weights_name == 'weights_nn_r10x10_r5x5_ocean_sfc'

    weights_name = weights.get_weights_name(da_pl_ocean, input_grid, output_grid, method)
    assert weights_name == 'weights_nn_r10x10_r5x5_ocean_0'

def test_weight_name_con_ocean(da_sfc_ocean, da_pl_ocean):
    input_grid = LonLatGrid(10, 10)
    output_grid = LonLatGrid(5, 5)
    method = 'con'

    weights_name = weights.get_weights_name(da_sfc_ocean, input_grid, output_grid, method)
    assert weights_name == 'weights_con_r10x10_r5x5_ocean_sfc'

    weights_name = weights.get_weights_name(da_pl_ocean, input_grid, output_grid, method)
    assert weights_name == 'weights_con_r10x10_r5x5_ocean_0'

def test_weight_name_unknown_variable_atmos(da_sfc_atmos, da_pl_atmos):
    input_grid = LonLatGrid(10, 10)
    output_grid = LonLatGrid(5, 5)
    method = 'nn'
    for da in (da_sfc_atmos, da_pl_atmos):
        da.name = "dummy"
        weights_name = weights.get_weights_name(da, input_grid, output_grid, method)
        assert weights_name == 'weights_nn_r10x10_r5x5_atmos'

def test_weight_name_unknown_variable_ocean(da_sfc_ocean, da_pl_ocean):
    input_grid = LonLatGrid(10, 10)
    output_grid = LonLatGrid(5, 5)
    method = 'nn'
    
    da = da_sfc_ocean
    da.name = "dummy"
    weights_name = weights.get_weights_name(da, input_grid, output_grid, method)
    assert weights_name == 'weights_nn_r10x10_r5x5_ocean_sfc'

    da = da_pl_ocean
    da.name = "dummy"
    weights_name = weights.get_weights_name(da, input_grid, output_grid, method)
    assert weights_name == 'weights_nn_r10x10_r5x5_ocean_0'

def test_weight_invalid_method(da_sfc_atmos, da_pl_atmos, debug_logger):
    input_grid = LonLatGrid(10, 10)
    output_grid = LonLatGrid(5, 5)
    method = 'dummy'
    logger = debug_logger
    for da in (da_sfc_atmos, da_pl_atmos):
        with pytest.raises(InvalidInterpolationMethodError):
            weights.get_weights(da, input_grid, output_grid, method, logger)

def test_weights_filename(da_sfc_atmos):  # Cannot test this as expected answer depends on machine
    pass
    # input_grid = LonLatGrid(10, 10)
    # output_grid = LonLatGrid(5, 5)
    # method = 'nn'
    # weights_filename = weights.get_weights_filename(da_sfc_atmos, input_grid, output_grid, method)
    # assert weights_filename == "/gpfs/scratch/dese28/dese28006/gsv_weights/weights_nn_r10x10_r5x5_atmos.nc"

def test_weights_from_file(debug_logger):
    da = xr.DataArray(name='2t', dims={'level': 1}, coords={'level': [0]})
    input_grid = LonLatGrid(5000, 2500)
    output_grid = LonLatGrid(3600, 1800)
    method = 'con'

    # If file is not found, this step will fail as da is not correctly formatted
    weights.get_weights(da, input_grid, output_grid, method, debug_logger)

def test_interp_atmos(da_sfc_atmos, da_pl_atmos, debug_logger):
    input_grid = LonLatGrid(10, 10)
    output_grid = LonLatGrid(5, 5)
    for da in (da_sfc_atmos, da_pl_atmos):
        weights_ds = weights.get_weights(
            da, input_grid, output_grid, 'nn', debug_logger)
        da_out = smmregrid.regrid(da, weights=weights_ds)
    assert not np.isnan(da_out.values).any()


def test_interp_ocean(da_sfc_ocean, da_pl_ocean, debug_logger):
    input_grid = LonLatGrid(10, 10)
    output_grid = LonLatGrid(5, 5)
    for da in (da_sfc_ocean, da_pl_ocean):
        weights_ds = weights.get_weights(
            da, input_grid, output_grid, 'nn', debug_logger)
        da_out = smmregrid.regrid(da, weights=weights_ds)
    assert np.isnan(da_out.values).any()


def test_interp_atmos_no_logger(da_sfc_atmos, da_pl_atmos):
    input_grid = LonLatGrid(10, 10)
    output_grid = LonLatGrid(5, 5)
    for da in (da_sfc_atmos, da_pl_atmos):
        weights_ds = weights.get_weights(
            da, input_grid, output_grid, 'nn')
        da_out = smmregrid.regrid(da, weights=weights_ds)
    assert not np.isnan(da_out.values).any()