import xarray as xr
from pathlib import Path

from gsv.interpolate import smmregrid
from gsv.exceptions import UnknownVariableError, \
                           InvalidInterpolationMethodError


VARIABLE_TYPES = {
    "2d": "atmos",
    "2t": "atmos",
    "c": "atmos",
    "e": "atmos",
    "ewss": "atmos",
    "lsm": "atmos",
    "lsp": "atmos",
    "mn2t": "atmos",
    "msl": "atmos",
    "mx2t": "atmos",
    "nsss": "atmos",
    "pt": "atmos",
    "q": "atmos",
    "rsn": "atmos",
    "sf": "atmos",
    "skt": "atmos",
    "slhf": "atmos",
    "sshf": "atmos",
    "ssr": "atmos",
    "ssrd": "atmos",
    "sst": "ocean",
    "str": "atmos",
    "strd": "atmos",
    "tcc": "atmos",
    "tcw": "atmos",
    "tcwv": "atmos",
    "tisr": "atmos",
    "tp": "atmos",
    "tsr": "atmos",
    "ttr": "atmos",
    "10u": "atmos",
    "10v": "atmos",
}

def get_variable_type(variable):
    if variable not in VARIABLE_TYPES:
        raise UnknownVariableError(variable)

    return VARIABLE_TYPES[variable]


def get_weights_name(da, input_grid, output_grid, method):
    """
    Get the unique identifier of the weights dataset
    needed for a given interpolation
    
    The weights dataset depends on the interpolation method,
    input grid, output grid and on the mask.

    For atmospheric variables, no mask is needed. A mask
    id 'atmos' is defined for all atmospheric variables.

    For oceanic variables, the mask will depend on the
    depth of the field. The mask is extracted from the
    data array itself. A mask id 'ocean_{depth}' is assigned
    to each of the ocean levels.
    """
    vartype = get_variable_type(da.name)
    level = da.coords["height"].values[0]
    mask_id = f"ocean_{level}" if vartype == "ocean" else "atmos"

    return f"weights_{method}_{input_grid.grid_id}_{output_grid.grid_id}_{mask_id}"


def get_weights_filename(da, input_grid, output_grid, method):
    weights_name = get_weights_name(da, input_grid, output_grid, method)
    return f"{weights_name}.nc"


def compute_weights(src_da, output_grid, method):
    """
    Use smmregrid to compute the interpolation weights
    for a given input/output grid and method.
    """
    trg_name = output_grid.grid_id
    return smmregrid.cdo_generate_weights(src_da, trg_name, method)


def get_weights(da, input_grid, output_grid, method='nn'):
    """
    Check if weights file exist in storage.
    If not, create a weights dataset with smmregrid
    """
    if method not in ['nn', 'con']:
        raise InvalidInterpolationMethodError(method)

    weights_file = get_weights_filename(da, input_grid, output_grid, method)
    
    if not Path(weights_file).is_file():
        print(f"Missing weights file {weights_file}. Computing weights")
        return compute_weights(
            da.isel(time=0, height=0), output_grid, method
        )
        
    print(f"Loading weights file: {weights_file}")
    return xr.open_dataset(weights_file)
