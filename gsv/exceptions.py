class MissingKeyError(Exception):

    def __init__(self, key, message=None):
        self.key = key
        self.message = message if message \
            else f"Missing key '{self.key}' in request"
        super().__init__(self.message)


class InvalidKeyError(Exception):

    def __init__(self, key, message=None):
        self.key = key
        self.message = message if message \
            else f"Invalid key '{key}' in request"
        super().__init__(self.message)


class InvalidValueError(Exception):

    def __init__(self, key, value, message=None):
        self.key = key
        self.value = value
        self.message = message if message \
            else f"Invalid type '{key}'. " \
                 "Requested values must be either 'str' or 'List[str]'"
        super().__init__(self.message)


class InvalidShapeError(Exception):

    def __init__(self, grid, grid_shape, value_shape, message=None):
        self.grid = grid
        self.grid_shape = grid_shape
        self.value_shape = value_shape
        self.message = message if message \
            else f"Cannot reshape values for xarray.\n" \
                 "Grid: {grid}\n. Grid shape: {grid_shape}.\n" \
                 "Values shape: {value_shape}.\n" \
                 "Grid and values shapes must be equal"


class UnknownVariableError(Exception):

    def __init__(self, variable, message=None):
        self.variable = variable
        self.message = message if message \
            else f"Variable {variable} is not recognised " \
                 "and cannot be interpolated."
        super().__init__(self.message)


class InvalidInterpolationMethodError(Exception):

    def __init__(self, method, message=None):
        self.method = method
        self.message = message if message \
            else f"Invalid interpolation method '{method}'. " \
                 "Method must be either 'nn' (nearest neighbor) or " \
                 "'con' (first-order conservative)."


class MissingDatasetError(Exception):

    def __init__(self, gsv, message=None):
        self.gsv = gsv
        self.message = message if message \
            else f"There is no data to write in object: {gsv}. " \
                 "Try to .request_data() first and then .to_netcdf()"
