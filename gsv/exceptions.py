

class MissingKeyError(Exception):

    def __init__(self, key, message=None):
        self.key = key
        self.message = message if message else (
            f"Missing key '{self.key}' in request."
        )
        super().__init__(self.message)


class InvalidKeyError(Exception):

    def __init__(self, key, message=None):
        self.key = key
        self.message = message if message else (
            f"Invalid key '{key}' in request."
        )
        super().__init__(self.message)


class UnexpectedKeyError(Exception):

    def __init__(self, key, message=None):
        self.key = key
        self.message = message if message else (
            f"Unexpected key '{key}' in request."
        )
        super().__init__(self.message)


class InvalidValueError(Exception):

    def __init__(self, key, value, message=None):
        self.key = key
        self.value = value
        self.message = message if message else (
            f"Invalid type '{key}'. Requested values must "
            f"be either 'str' or 'List[str]'."
        )
        super().__init__(self.message)


class InvalidDateError(InvalidValueError):

    def __init__(self, value, message=None):
        self.value = value
        self.message = message if message else (
            f"Invalid valie '{value}' for key 'date'. "
            f"'date' must be a eight-digit number with format 'YYYYMMDD'."
        )
        super().__init__('date', self.value, self.message)


class InvalidTimeError(InvalidValueError):

    def __init__(self, value, message=None):
        self.value = value
        self.message = message if message else (
            f"Invalid value {value} for key 'time'. "
            f"'time' must be a four-digit string with format 'hhmm'."
        )
        super().__init__('time', self.value, self.message)


class InvalidMonthError(InvalidValueError):

    def __init__(self, value, message=None):
        self.value = value
        self.message = message if message else (
            f"Invalid value {value} for key 'month'. "
            f"'Month' must be an integer between 1 and 12."
        )
        super().__init__('month', self.value, self.message)


class InvalidYearError(InvalidValueError):

    def __init__(self, value, message=None):
        self.value = value
        self.message = message if message else (
            f"Invalid value {value} for key 'year'. "
            f"'year' must be an integer between 1 and 9999."
        )
        super().__init__('month', self.value, self.message)


class InvalidStepError(InvalidValueError):

    def __init__(self, value, message=None):
        self.value = value
        self.message = message if message else (
            f"Invalid value {value} for key 'step'. "
            f"'step' must be a positive integer."
        )
        super().__init__('step', self.value, self.message)


class InvalidLevelError(InvalidValueError):

    def __init__(self, value, message=None):
        self.value = value
        self.message = message if message else (
            f"Invalid value {value} for key 'levelist'."
        )
        super().__init__('levelist', self.value, self.message)


class InvalidShapeError(Exception):

    def __init__(self, grid_id, grid_points, value_points, message=None):
        self.grid_id = grid_id
        self.grid_shape = grid_points
        self.value_shape = value_points
        self.message = message if message else (
            f"Cannot reshape values for xarray.\n"
            f"Expected  input grid: {grid_id}\n."
            f"Number of grid points: {grid_points}.\n"
            f"Number of values to reshape: {value_points}.\n"
            f"Number of grid points and values must be equal."
        )
        super().__init__(self.message)


class UnknownVariableError(Exception):

    def __init__(self, variable, message=None):
        self.variable = variable
        self.message = message if message else (
            f"Variable {variable} is not recognised "
            f"and cannot be interpolated."
        )
        super().__init__(self.message)


class InvalidInterpolationMethodError(Exception):

    def __init__(self, method, message=None):
        self.method = method
        self.message = message if message else (
            f"Invalid interpolation method '{method}'. "
            f"Method must be either 'nn' (nearest neighbor) or "
            f"'con' (first-order conservative)."
        )
        super().__init__(self.message)


class MissingDatareaderError(Exception):

    def __init__(self, gsv, message=None):
        self.gsv = gsv
        self.message = message if message else (
            f"No data has been requested to FDB. "
            f"Cannot get source grid."
        )
        super().__init__(self.message)


class MissingDatasetError(Exception):

    def __init__(self, gsv, message=None):
        self.gsv = gsv
        self.message = message if message else (
            f"There is no dataset stored in object: {gsv}. "
            f"Try to .request_data() first."
        )
        super().__init__(self.message)


class InvalidRequestError(Exception):

    def __init__(self, request, message=None):
        self.request = request
        self.message = message if message else (
            f"Could not extract request from {request}. "
            f"Request must be parsed as Python dict or from YAML file."
        )
        super().__init__(self.message)


class InvalidSourceGridError(Exception):

    def __init__(self, grid, message=None):
        self.grid = grid
        self.message = message if message else (
            f"Cannot decode message with gridType {grid}."
            f"Suported grid types are r'regular_ll', 'healpix', "
            "'reduced_gg' and 'unstructured_grid'."
        )
        super().__init__(self.message)


class UnsupportedUnstructuredGridError(Exception):

    def __init__(self, grid_name, supported_grids, message=None):
        self.grid_name = grid_name
        self.message = message if message else (
            f"Cannot decode GRIB message with grid {grid_name}. "
            f"Supported unstructured grids are: {supported_grids}."
        )
        super().__init__(message)


class InvalidTargetGridError(Exception):

    def __init__(self, grid, message=None):
        self.grid = grid
        self.message = message if message else (
            f"Could not interpret target grid {grid}. "
            f"'Grid' field in request must be a list of two integers "
            f"representing number of points along x and y direction."
        )
        super().__init__(self.message)


class MissingGSVMessageError(Exception):

    def __init__(self, request, message=None):
        self.request = request
        self.message = message if message else (
            f"Could not find any GRIB message matching request {request}."
        )
        super().__init__(self.message)


class MissingGridDefinitionPathError(Exception):

    def __init__(self, message=None):
        self.message = message if message else (
            f"Environment variable `GRID_DEFINITION_PATH` is not "
            f"set. This variable must point to the location of "
            f"grid-defining netCDF files. Without this path "
            f"Unstructured Grids cannot be decoded."
        )
        super().__init__(self.message)


class UnsupportedTypeOfLevelError(Exception):

    def __init__(self, type_of_level, message=None):
        self.message = message if message else (
            f"GRIB TypeOfLevel '{type_of_level}' is not supported. "
            f"Supported values are 'isobaricInhPa' and 'surface'."
        )
        super().__init__(self.message)


class InvalidAreaError(Exception):

    def __init__(self, area, message=None):
        self.message = message if message else (
            f"Invalid area {area}. Please introduce a vaid region "
            f"in N/W/S/E format."
        )
        super().__init__(self.message)

class InvalidLoggingLevelError(Exception):

    def __init__(self, log_level, message=None):
        self.message = message if message else (
            f"Invalid logging level {log_level}. Valid options are "
            f"'DEBUG', 'INFO', 'WARNING', 'ERROR' and 'CRITICAL'."
        )
        super().__init__(self.message)

class DQCFailedError(Exception):

    def __init__(self, message=None):
        self.message = message if message else(
            f"Checker stopped after checking all GRIB messages. "
            f"Check ERROR messages in logs for more detailed info."
        )

class DQCDataAvailableError(Exception):

    def __init__(self, message=None):
        self.message = message if message else(
            f"DQC: DataAvailableChecker FAILED."
        )
        super().__init__(self.message)

class DQCStandardComplianceError(Exception):

    def __init__(self, message=None):
        self.message = message if message else(
            f"DQC: StandardComplianceChecker FAILED"
        )
        super().__init__(self.message)

class DQCSpatialConsistencyError(Exception):

    def __init__(self, message=None):
        self.message = message if message else(
            f"DQC: SpatialConsistencyChecker FAILED"
        )
        super().__init__(self.message)

class DQCSpatialCompletenessError(Exception):

    def __init__(self, message=None):
        self.message = message if message else(
            f"DQC: SpatialCompletenessChecker FAILED"
        )

class DQCPhysicalPlausibilityError(Exception):

    def __init__(self, message=None):
        self.message = message if message else(
            f"DQC: PhysicalPlausibility FAILED"
        )

class InvalidShortNameDefinitionPath(Exception):

    def __init__(self, def_file, message=None):
        self.def_file = def_file
        self.message = message if message else (
            f"Cannot find any file in {def_file}. Please specify a "
            f"valid definitions file or use the default short name "
            f"table, by not specifying any definitions."
        )

class DQCInvalidHaltModeError(Exception):

    def __init__(self, halt_mode, message=None):
        self.halt_mode = halt_mode
        self.message = message if message else(
            f"Invalid value for 'halt_mode': {halt_mode}. "
            f"Valid options are: 'always, 'end' and 'off'."
        )
