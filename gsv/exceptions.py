

class MissingKeyError(Exception):

    def __init__(self, key, message=None):
        self.key = key
        self.message = message if message \
            else f"Missing key '{self.key}' in request."
        super().__init__(self.message)


class InvalidKeyError(Exception):

    def __init__(self, key, message=None):
        self.key = key
        self.message = message if message \
            else f"Invalid key '{key}' in request."
        super().__init__(self.message)


class UnexpectedKeyError(Exception):

    def __init__(self, key, message=None):
        self.key = key
        self.message = message if message \
            else f"Unexpected key '{key}' in request."
        super().__init__(self.message)


class InvalidValueError(Exception):

    def __init__(self, key, value, message=None):
        self.key = key
        self.value = value
        self.message = message if message \
            else f"Invalid type '{key}'. " \
                 "Requested values must be either 'str' or 'List[str]'"
        super().__init__(self.message)


class InvalidDateError(InvalidValueError):

    def __init__(self, value, message=None):
        self.value = value
        self.message = message if message \
            else f"Invalid valie '{value}' for key 'date'. " \
                "'date' must be a eight-digit number with format 'YYYYMMDD'."
        super().__init__('date', self.value, self.message)


class InvalidTimeError(InvalidValueError):

    def __init__(self, value, message=None):
        self.value = value
        self.message = message if message \
            else f"Invalid value {value} for key 'time'. " \
                "'time' must be a four-digit string with format 'hhmm'."
        super().__init__('time', self.value, self.message)


class InvalidStepError(InvalidValueError):

    def __init__(self, value, message=None):
        self.value = value
        self.message = message if message \
            else f"Invalid value {value} for key 'step'. " \
                "'step' must be a positive integer."
        super().__init__('step', self.value, self.message)


class InvalidLevelError(InvalidValueError):

    def __init__(self, value, message=None):
        self.value = value
        self.message = message if message \
            else f"Invalid value {value} for key 'levelist'."
        super().__init__('levelist', self.value, self.message)


class InvalidShapeError(Exception):

    def __init__(self, grid_id, grid_points, value_points, message=None):
        self.grid_id = grid_id
        self.grid_shape = grid_points
        self.value_shape = value_points
        self.message = message if message \
            else f"Cannot reshape values for xarray.\n" \
                 "Expected  input grid: {grid_id}\n." \
                 "Number of grid points: {grid_shape}.\n" \
                 "Number of values to reshape: {value_shape}.\n" \
                 "Number of grid points and values must be equal"
        super().__init__(self.message)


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
        super().__init__(self.message)


class MissingDatareaderError(Exception):

    def __init__(self, gsv, message=None):
        self.gsv = gsv
        self.message = message if message \
            else f"No data has been requested to FDB. " \
                 "Cannot get source grid."
        super().__init__(self.message)


class MissingDatasetError(Exception):

    def __init__(self, gsv, message=None):
        self.gsv = gsv
        self.message = message if message \
            else f"There is no dataset stored in object: {gsv}. " \
                 "Try to .request_data() first."
        super().__init__(self.message)


class InvalidRequestError(Exception):

    def __init__(self, request, message=None):
        self.request = request
        self.message = message if message \
            else f"Could not extract request from {request}. " \
                 "Request must be parsed as Python dict or from YAML file."
        super().__init__(self.message)


class InvalidSourceGridError(Exception):

    def __init__(self, grid, message=None):
        self.grid = grid
        self.message = message if message \
            else f"Cannot decode message with gridType {grid}." \
                 f"Suported grid types are r'regular_ll' and 'healpix'."
        super().__init__(self.message)


class UnsupportedUnstructuredGridError(Exception):

    def __init__(self, grid_name, supported_grids, message=None):
        self.grid_name = grid_name
        self.message = message if message \
            else f"Cannot decode GRIB message with grid {grid_name}. " \
                 f"Supported unstructured grids are: {supported_grids}."
        super().__init__(message)


class InvalidTargetGridError(Exception):

    def __init__(self, grid, message=None):
        self.grid = grid
        self.message = message if message \
            else f"Could not interpret target grid {grid}. " \
                 f"'Grid' field in request must be a list of two integers " \
                 f"Representing number of points along x and y direction."
        super().__init__(self.message)


class MissingGSVMessageError(Exception):

    def __init__(self, request, message=None):
        self.request = request
        self.message = message if message \
            else f"Could not find any GRIB message matching request " \
                f"{request}"
        super().__init__(self.message)


class MissingGridDefinitionPathError(Exception):

    def __init__(self, message=None):
        self.message = message if message \
            else f"Environment variable `GRID_DEFINITION_PATH` is not " \
                 f"set. This variable must point to the location of " \
                 f"grid-defining netCDF files. Without this path " \
                 f"Unstructured Grids cannot be decoded."


class UnsupportedTypeOfLevelError(Exception):

    def __init__(self, type_of_level, message=None):
        self.message = message if message \
            else f"GRIB TypeOfLevel '{type_of_level}' is not supported. " \
                 f"Supported values are 'isobaricInhPa' and 'surface'."

class InvalidAreaError(Exception):

    def __init__(self, area, message=None):
        self.message = message if message \
            else f"Invalid area {area}. Please introduce a vaid region " \
                 f"in N/W/S/E format."