import xarray as xr
from pathlib import Path

from interpolate import smmregrid


def get_weights_filename(input_grid, output_grid, method):
    return f"weights_{method}_{input_grid.grid_id}_{output_grid.grid_id}.nc"


def compute_weights(input_grid, output_grid, method):
    """
    Use smmregrid to compute the interpolation weights
    for a given input/output grid and method
    """
    src_ds = input_grid.create_dummy_variable()
    trg_name = output_grid.grid_id
    return smmregrid.cdo_generate_weights(src_ds, trg_name, method)


def get_weights(input_grid, output_grid, method='nn'):
    """
    Check if weights file exist in storage.
    If not, create a weights dataset with smmregrid
    """

    if method not in ['nn', 'con']:
        raise Exception("INterpolation method must be either 'nn' or 'con'")
        
    weights_file = get_weights_filename(input_grid, output_grid, method)
    
    if not Path(weights_file).is_file():
        return compute_weights(
            input_grid, output_grid, method
        )
        
    return xr.open_dataset(weights_file)
