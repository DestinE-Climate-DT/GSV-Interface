from typing import Dict, List
import typing as T
from pathlib import Path
from datetime import datetime, timedelta
import yaml
import re
from copy import deepcopy


# shortname2grib = {
#     "z": "129",
#     "sf": "144",
#     "sshf": "146",
#     "slhf": "147",
#     "msl": "151",
#     "r": "157",
#     "tcc": "164",
#     "10u": "165",
#     "10v": "166",
#     "2t": "167",
#     "2d": "168",
#     "ssrd": "169",
#     "strd": "175",
#     "ssr": "176",
#     "str": "177",
#     "tsr": "178",
#     "ttr": "179",
#     "10si": "207",
#     "tp": "228",
#     "skt": "235",
#     "nsf": "150171",
#     "100u": "228246",
#     "100v": "228247",
#     "100si": "228249",
#     "10wdir": "260260"
# }

# IMPLICIT_DATE_PATTERN = r'^(\d{8})(/to/(\d{8})|/to/(\d{8})/by/(\d+))?$'
# IMPLICIT_TIME_PATTERN = r'^(\d{4})(/to/(\d{4})|/to/(\d{4})/by/(\d+))?$'


def expand_request_key(
        request_list: List[Dict], key_to_expand: str
        ) -> List[Dict]:
    """
    Expand a key of a request into different requests.

    Expanding a key refers to taking a dictionary having a list
    of values for a given key and returning a list of request,
    each one having a unique element as a value for that key.
 
    Arguments
    ---------
    request_lsit : list
        List of request to expand. A unique request or
        several requests can be parsed.
    key_to_expand : str
        Key that will be used to expand the request_list
        into a bigger list.

    Returns
    -------
    list
        List of request where the specified key has been expanded
        into different requests.
    """
    new_list = []

    for request in request_list:

        for element in request[key_to_expand]:
            new_request = deepcopy(request)
            new_request[key_to_expand] = element
            new_list.append(new_request)

    return new_list


def split_request(request: Dict, ordered_keys: List) -> List:
    """
    Split a request into a list of requests.

    Keys with more than one value are expanded into different requests,
    each one asking for a single value for that key.The set of keys
    to expand is determined by the user.

    Arguments:
    ----------
    request : dict
        MARS request to split
    ordered_keys : list
        List of keys to expand. Keys of request not present in
        ordered_keys will not be expanded. The order of the keys
        determine the order of the resulting list (first keys
        change slower).

    Returns:
    --------
    list
        List of MARS requets with some (or all) keys expanded into
        different requests.
    """
    request_list = [request]
    for key in ordered_keys:

        if key in request and  isinstance(request[key], list):
            request_list = expand_request_key(request_list, key)

    return request_list


def filter_request(request: Dict, keys: List):
    """
    Filter a request selecting only a subset of keys.

    Arguments:
    ----------
    request : dict
        MARS request to filter
    keys : list[str]
        List of keys to select from request. If some key in
        keys is not present in request, it is just omitted.

    Returns:
    --------
    dict
        Filtered request with only the desired keys.
    """
    return {key: request.get(key, None) for key in request.keys() & keys}


def count_combinations(request: Dict, keys: List[str]):
    """
    Count combinations of any subset of keys in a request.

    Arguments:
    ----------
    request : dict
        Request to count combinations on.
    keys : list[str]
        List of keys to consider when counting combinations. Keys
        that are not in this list will not contribute to the counting.

    Returns:
    --------
    int
        Number of combinations on a given subset of a request
    """
    combinations = 1
    for value in filter_request(request, keys).values():
        if isinstance(value, list):
            combinations *= len(value)
    return combinations


# def check_date_valid(date: str):
#     """
#     Check that a date is valid.

#     Arguments:
#     ----------
#     date : str
#         Date represented as string with format YYYYMMDD.
#     """
#     try:
#         datetime.strptime(date, '%Y%m%d')
#     except ValueError:
#         raise InvalidDateError(
#             date,
#             f"Could not interpret string {date} as a date"
#             "Dates should follow format YYYYMMDD"
#             )


# def check_time_valid(time: str):
#     """
#     Check that a time is valid.

#     Arguments:
#     ----------
#     time : str
#         Time represented as string with format hhmm
#     """
#     try:
#         datetime.strptime(time, '%H%M')
#     except ValueError:
#         raise InvalidTimeError(
#             time,
#             "Could not interpret string {time} as a date"
#             "Dates should follow format YYYYMMDD"
#             )

# # Note: this logic is exactly the same as check_level_valid
# # Some refactoring is needed
# def check_step_valid(step: str):
#     """
#     Check vailidity of a given step.

#     Arguments
#     ---------
#     step : str
#         Step to be checked. Step must be parsed as str
#         representing a positive integer.
#     """
#     try:
#         step = int(step)
#     except ValueError:
#         raise InvalidStepError(
#             step,
#             f"Invalid value in 'step': '{step}'. "
#             "Steps must be integers or strings representing "
#             "positive integer numbers."
#         )
#     else:
#         if step < 0:
#             raise InvalidStepError(
#                 step,
#                 f"Invalid value in 'step': '{step}'. "
#                 "Steps must be positive integers."
#             )

# def check_level_valid(level: str):
#     """
#     Check vailidity of a given level.

#     Arguments
#     ---------
#     level : str
#         Level to be checked. Level must be parsed  as str
#         representing a positive integer.
#     """
#     try:
#         level = int(level)
#     except ValueError:
#         raise InvalidLevelError(
#             level,
#             f"Invalid value in 'levelist': '{level}'. "
#             "Levels must be integers or strings representing "
#             "positive integer numbers."
#         )
#     else:
#         if level < 0:
#             raise InvalidLevelError(
#                 level,
#                 f"Invalid value in 'levelsit': '{level}'. "
#                 "Pressure levels must be positive integers."
#             )


# def check_params(params: List[str | int]):
#     """
#     Check `param` key of request.

#     Params can be either GRIB2 codes or GRIB short names.

#     Strings with no alphanumeric characters are interpreted as
#     GRIB2 codes. GRIB2 can be either parsed either as strings
#     or integers. Accepted GRIB2 codes are those in shortname2grib
#     values.

#     Strings with at least one alphanumeric character are interpreted as
#     short names. Short names must be parsed as strings. Accepted
#     short names are those in shortname2grib keys.

#     Arguments:
#     ----------
#     params : list[str | int]
#     """
#     # Create list for consistency
#     if not isinstance(params, list):
#         params = [params]

#     for param in params:
#         # Check for unknown GRIB2 codes
#         if not re.search('[a-zA-Z]', str(param)) \
#         and str(param) not in shortname2grib.values():
#             raise UnknownVariableError(
#                 variable=param,
#                 message=f"Unknown variable with GRIB2 code {param}."
#             )
#         # Check for unknown shortnames
#         elif re.search('[a-zA-Z]', str(param)) \
#         and str(param) not in shortname2grib:
#             raise UnknownVariableError(
#                 variable=param,
#                 message=f"Unknown variable with short name {param}. "
#                     f"GRIB key shortName must be used."
#             )


# def check_dates(dates: List | str | int):
#     """
#     Check `date` key of request.

#     Dates can be parsed as explicit dates or implicit dates.

#     Explicit dates must specify all the requested dates in a list
#     or a tuple. Dates can be either integer or string. In both cases
#     the number of digits must be exactly 8. Dates must follow
#     format YYYYMMDD.

#     Implicit dates are parsed as strings following a MARS-like syntax:
#       - `20050401/to/20050405` will request all dates from `20050401`
#       to `20050405`
#       - `20050401/to/20050405/by/2` will request dates from `20050401`
#       to `20050405` with a timestep of 2 days.
#       - To specify a non-equally-spaced set of dates use explicit
#       request.

#     Arguments:
#     ----------
#     dates : list | str | int
#         Set of dates to check parsed as either explicit or implcit
#         dates.
#     """
#     # Unique explicit date as int
#     if isinstance(dates, int):  # Explicit date as int
#         dates = [dates]

#     # Explicit dates as list or tuple
#     if isinstance(dates, list) or isinstance(dates, tuple):
#         for date in dates:
#             if len(str(date)) !=8 or not re.search('\d{8}', str(date)):
#                 raise InvalidDateError(
#                     date,
#                     f"Cannot interpret date string {date}. Date must be "
#                     "an 8-digit number with format YYYYMMDD."
#                     )
#             check_date_valid(str(date))

#     # Implicit dates as MARS-like string
#     elif isinstance(dates, str):
#         match = re.match(
#             IMPLICIT_DATE_PATTERN, dates
#             )

#         if match is None:
#             raise InvalidDateError(
#                 dates,
#                 f"Could not interpret implicit dates request {dates}. "
#                 "Use format YYYYMMDD to ask for a unique date. "
#                 "Use YYYYMMDD/to/YYYYMMDD to ask for a range of dates. "
#                 "Use YYYYMMDD/to/YYYYMMDD/by/N to ask for a range of dates "
#                 "with a timestep of N days."
#                 )

#         start_date = match.group(1)
#         end_date = match.group(3) or match.group(4)

#         check_date_valid(start_date)

#         if end_date is not None:
#             check_date_valid(end_date)

#             if int(start_date) > int(end_date):
#                 raise InvalidDateError(
#                     dates,
#                     f"Invalid implicit date {dates}. Start date cannot be "
#                     "larger than end date."
#                     )

#     else:
#         raise InvalidDateError(
#             dates,
#             "Wrong type for key 'date'. Use list of strings for explicit "
#             "dates request or a string for implicit dates request."
#         )


# def check_times(times: List | str | int):
#     """
#     Check `time` key of request.

#     Times are parsed as explicit times or implicit times.

#     Explicit times must specify all the requested times in a list
#     or a tuple. Times can be either integer or string. In both cases
#     the number of digits must be exactly 4. Dates must follow
#     format hhmm.

#     Implicit times are parsed as strings following a MARS-like syntax:
#       - `0000/to/1800` will request times from `0000`
#       to `1800` with the default timestep of 1 hour
#       - `0000/to/1800/by/0600` will request dates from `0000`
#       to `1800` with a timestep of 6 hours.
#       - To specify a non-equally-spaced set of times use explicit
#       request.

#     Note: The use of integers to specify times is highly discouraged,
#     as integers with three digits will fail the check. This is
#     intended to avoid ambigous strings as '120' which could be
#     interpreted either as '01:20' or '12:00'.

#     Arguments:
#     ----------
#     times : list | str | int
#         Set of dates to check parsed as either explicit or implcit
#         dates.
#     """
#     # Explicit time as int
#     if isinstance(times, int):
#         times = [times]

#     # Explicit times as list or tuple
#     if isinstance(times, list) or isinstance(times, tuple):
#         for time in times:
#             if len(str(time)) !=4 or not re.search('\d{4}', str(time)):
#                 raise InvalidTimeError(
#                     time,
#                     f"Cannot interpret time string {time}. Time must be " \
#                     "a 4-digit number with format hhmm."
#                     )
#             check_time_valid(str(time))

#     # Implicit times as MARS-like string
#     elif isinstance(times, str):  # Implicit dates as MARS-like string
#         match = re.match(
#             IMPLICIT_TIME_PATTERN, times
#             )

#         if match is None:
#             raise InvalidTimeError(
#                 times,
#                 f"Could not interpret implicit times request {times}. " \
#                 "Use format hhmm to ask for a unique time. "
#                 "Use hhmm/to/hhmm to ask for a range of times. " \
#                 "Use hhmm/to/hhmm/by/hhmm to ask for a range of times " \
#                 "with a timestep of hh hours and mm minutes."
#                 )

#         start_time = match.group(1)
#         end_time = match.group(3) or match.group(4)

#         check_time_valid(start_time)

#         if end_time is not None:
#             check_time_valid(end_time)

#             if int(start_time) > int(end_time):
#                 raise InvalidTimeError(
#                     end_time,
#                     f"Invalid implicit time {times}. Start time cannot be "
#                     "larger than end time."
#                     )

#     else:
#         raise InvalidTimeError(
#             times,
#             "Wrong type for key 'time'. Use list of strings for explicit "
#             "times request or a string for implicit times request."
#             )


# def check_levtype(levtype: str):
#     """
#     Check validity of key 'levtype'.

#     Arguments
#     ---------
#     levtype : str
#         Type of level for the requested variable(s). Levtype must be
#         either 'sfc' or 'pl'.
#     """
#     # Check only one element is provided
#     if isinstance(levtype, list):
#         if len(levtype) > 1:
#             raise NotImplementedError(
#                 f"Requesting more than one 'levtype' is not supported. " \
#                 "Please, specify a unique 'levtype': 'sfc' or'pl'."
#             )
#         else:
#             levtype = levtype[0]

#     # Check element is either 'sfc' or 'pl'
#     if levtype not in {"sfc", "pl"}:
#         raise InvalidKeyError(
#             levtype,
#             f"Invalid value '{levtype}' for key 'levtype'. " \
#             "'levtype' must be 'sfc' (surface) or 'pl' (pressure levels)."
#         )


# def check_levelist(levelist: list | str | int):
#     """
#     Check validity of the 'levleist' key.

#     Arguments
#     ---------
#     levelsit : list | str | int
#         Level or set of levels to request. A single level can be
#         parsed either as string or integer. A set of discrete
#         levels can be parsed as list (or tuple) of integers or
#         strings. Mixed lists of strings and integers are also
#         allowed. Implicit level requests are not supported.
#     """
#     # Ensure single level in list
#     if isinstance(levelist, int) or isinstance(levelist, str):
#         levelist = [levelist]

#     # Explicit levels as list
#     if isinstance(levelist, list) or isinstance(levelist, tuple):
#         for level in levelist:
#             check_level_valid(str(level))

#     else:
#         raise InvalidLevelError(
#             levelist,
#             f"Invalid value {levelist} of type {type(levelist)} "
#             "for key 'levelist'. "
#             "Levels must be parsed as integer or strings. "
#             "A set of discrete levels can be specified with a list "
#             "(or tuple) of either integers or strings."
#         )


# # Note: this logic is basically the same as check_levelist.
# # Some refactoring needed here.
# def check_steps(steps: list | str | int):
#     """
#     Check validity of the 'step' key.

#     Arguments
#     ---------
#     steps : list | str | int
#         Step or set of steps to request. A single step can be
#         parsed either as string or integer. A set of discrete
#         steps can be parsed as list (or tuple) of integers or
#         strings. Mixed lists of strings and integers are also
#         allowed. Implicit steps requests are not supported.
#     """
#     # Ensure single step in list
#     if isinstance(steps, int) or isinstance(steps, str):
#         steps = [steps]

#     # Explicit steps as list
#     if isinstance(steps, list) or isinstance(steps, tuple):
#         for step in steps:
#             check_step_valid(str(step))

#     else:
#         raise InvalidStepError(
#             steps,
#             f"Invalid value {steps} of type {type(steps)} "
#             "for key 'levelist'. "
#             "Levels must be parsed as integer or strings. "
#             "A set of discrete levels can be specified with a list "
#             "(or tuple) of either integers or strings."
#         )


# def check_output_grid(grid: str | List):
#     """
#     Check validity of key 'grid'

#     Arguments
#     ---------
#     grid : str | list
#         Pair of float numbers describing resolution of the target grid
#         in degrees. If parsed as string, format must be '0.1/0.1'.
#         Lists are also allowed (e.g. [0.1, 0.1]).
#         """

#     # Convert MARS-like string to list
#     if isinstance(grid, str):
#         grid = list(grid.split("/"))

#     # Check length of list is 2
#     if  isinstance(grid, list) or isinstance(grid, tuple):
#         if len(grid) != 2:
#             raise InvalidTargetGridError(
#                 grid,
#                 f"Unexpected number of values for key 'grid': {grid}. "
#                 f"{len(grid)} were given (2 were expected)."
#             )

#     else:
#         raise InvalidTargetGridError(
#             grid,
#             f"Invalid value {grid} of type {type(grid)} for key 'grid' "
#             "in request. Use list of two float values, or MARS-like string "
#             "with format 0.1/0.1."
#         )

#     # Ensure list elements are (or can be converted to) float
#     try:
#         grid = float(grid[0]), float(grid[1])
#     except ValueError:
#         raise InvalidTargetGridError(
#             grid,
#             f"Could not interpret key 'grid': {grid}. Grid must "
#             "parsed as a string with format '1.0/1.0' or as tuple of "
#             "floats."
#         )

#     # Exclude negative resolutions
#     if grid[0] <= 0 or grid[1] <= 0:
#         raise InvalidTargetGridError(
#             grid,
#             f"Invalid value for key 'grid': {grid}. "
#             "Grid values must be positive"
#         )


# def check_method(method: str):
#     """
#     Check validity of key 'method'.

#     Arguments
#     ---------
#     method : str
#         Description of requested interpolation method.
#         Options are: 'nn' (nearest neighbor) and 'con'
#         (first order conservative).
#     """
#     if method not in {'nn', 'con'}:
#         raise InvalidInterpolationMethodError(method)


# def check_requested_levels(request: dict):
#     """
#     Check if requested 'levtype' and 'levelist' keys are coherent.

#     For 'levtype'='sfc', no 'levelist' can be requsted.
#     For 'levtype'='pl', a 'levelist' key must be provided. In this
#     case, validity of 'levelist' key is also checked.

#     Arguments
#     ---------
#     request : dict
#         Request to check.
#     """
#     # Check levelist absent for sfc variables
#     if request["levtype"] == "sfc":
#         if "levelist" in request:
#             raise UnexpectedKeyError(
#                 key="levelist",
#                 message="Unexpected key 'levelist' for variable with  "
#                     "'levtype': 'sfc'."
#             )

#     # Check levelist for pressure levels
#     elif request["levtype"] == "pl":

#         if "levelist" not in request:
#             raise MissingKeyError(
#                 key="levelist",
#                 message="Missing key 'levelist' for variable with "
#                     "'levtype': 'pl'. List of pressure levels must be provided."
#             )
#         check_levelist(request["levelist"])


# def check_requested_interpolation(request):
#     """
#     Check if requested 'grid' and 'method' are coherent.

#     If no 'grid' is requested, 'method' cannot be requested.
#     If 'grid' is requested, 'method' is optional. In case it is not
#     requested, default value is 'nn'.

#     Arguments
#     ---------
#     request : dict
#         Request to check
#     """
#     if "grid" in request:
#         check_output_grid(request["grid"])

#         # Check interpolation method
#         if "method" in request:
#             check_method(request["method"])

#     elif "method" in request:
#         raise UnexpectedKeyError(
#             "method",
#             f"Interpolation method {request['method']} was requested "
#             "without requested any target grid. Please specify 'grid' "
#             "key in request for interpolation."
#         )


# def check_request(request: Dict):
#     """
#     Check validity of request.

#     Arguments:
#     ----------
#     request : dict
#         MARS request to check
#     """
#     # Check compulsory fields
#     COMPULSORY_KEYS = ["date", "time", "step", "param", "levtype"]
#     for key in COMPULSORY_KEYS:
#         if key not in request:
#             raise MissingKeyError(key)

#     check_params(request["param"])
#     check_dates(request["date"])
#     check_times(request["time"])
#     check_steps(request["step"])
#     check_levtype(request["levtype"])

#     # Check levtype and levelist
#     check_requested_levels(request)

#     # Check output grid and interpolation method
#     check_requested_interpolation(request)


# def _render_params(params: List[str | int] | str) -> List[str]:
#     """
#     Convert shortnames into GRIB parameter numbers
#     if needed.

#     Arguments:
#     ----------
#     params : list[str] | str
#         Parameter or list of parameters to render. If parameters are
#         short_names they are converted into GRIB parameters.
#         If parameters are GRIB parameters they are kept as they are.
#         If only one parameter is passed, a list containing the rendered
#         parameter is returned.

#     Returns:
#     --------
#     list[str]
#         List of parameters as GRIB parameter numbers.
#     """
#     if not isinstance(params, list):
#         params = [params]

#     return list(map(
#         lambda param: shortname2grib[param] \
#             if re.search('[a-zA-Z]', str(param)) \
#             else param,
#             params
#         ))


# def _render_dates(dates: List | str | int) -> List[str]:
#     """
#     Convert dates into list of explicit dates if needed.

#     Arguments:
#     ----------
#     dates : List | str | int
#         Set of dates parsed as either explicit or implcit dates.
#         Explicit dates are converted to a list of strings
#         for consistency. Implcit dates are first converted to
#         explicit dates and returned as list of strings.

#     Returns:
#     --------
#     list[str]
#         Set of dates as list of strings.
#     """
#     # Explicit date as int
#     if isinstance(dates, int):
#         return [str(dates)]

#     # Explicit dates as list or tuple
#     if isinstance(dates, list) or isinstance(dates, tuple):
#         return [str(date) for date in dates]

#     # Implicit dates as MARS-like string
#     if isinstance(dates, str):
#         match = re.match(IMPLICIT_DATE_PATTERN, dates)
#         start_date = match.group(1)
#         end_date = match.group(3) or match.group(4)
#         end_date = end_date if end_date else start_date
#         step_date = int(match.group(5)) if match.group(5) else 1

#         date_list = [start_date]

#         while True:
#             last_date =date_list[-1]
#             next_date = datetime.strftime(
#                 datetime.strptime(last_date, '%Y%m%d')
#                 + timedelta(days=step_date),
#                 "%Y%m%d")

#             if int(next_date) > int(end_date):
#                 break

#             date_list.append(next_date)

#         return date_list


# def _render_times(times: List | str | int) -> List[str]:
#     """
#     Convert time into list of explicit times if needed.

#     Arguments:
#     ----------
#     times : List | str | int
#         Set of times parsed as either explicit or implcit times.
#         Explicit times are converted to a list of strings
#         for consistency. Implcit times are first converted to
#         explicit times and returned as list of strings.

#     Returns:
#     --------
#     list[str]
#         Set of times as list of strings.
#     """
#     # Explicit date as int
#     if isinstance(times, int):
#         return [str(times)]

#     # Explicit dates as list or tuple
#     if isinstance(times, list) or isinstance(times, tuple):
#         return [str(time) for time in times]

#     # Implicit dates as MARS-like string
#     if isinstance(times, str):
#         match = re.match(IMPLICIT_TIME_PATTERN, times)
#         start_time = match.group(1)
#         end_time = match.group(3) or match.group(4)
#         end_time = end_time if end_time else start_time
#         step_time = int(match.group(5)) if match.group(5) else 100 # Otherwise?

#         step_hours = step_time // 100
#         step_minutes = step_time % 100
#         end_time = datetime.strptime(end_time, '%H%M')
#         time_list = [start_time]

#         while True:
#             last_time = datetime.strptime(time_list[-1], '%H%M')
#             next_time = last_time \
#                 + timedelta(hours=step_hours, minutes=step_minutes)

#             if (next_time > end_time or
#                    next_time > datetime(year=1900, month=1, day=2)
#             ):
#                 break

#             time_list.append(datetime.strftime(next_time, '%H%M'))

#         return time_list


# def _render_grid(grid: str | List):
#     """
#     Convert grid specification to list of floats, if needed.

#     Arguments:
#     ----------
#     grid : str | list
#         Pair of float numbers describing resolution of the target grid
#         in degrees. If parsed as string, format must be '0.1/0.1'.
#         Lists are also allowed (e.g. [0.1, 0.1]).
#     """
#     if isinstance(grid, str):
#         grid = grid.split('/')

#     return list((float(grid[0]), float(grid[1])))


def load_yaml(path) -> Dict:
    """
    Read request from YAML file.

    Arguments:
    ----------
    path : str
        Path to YAML file containing the request

    Returns:
    --------
    dict
        Request in a Python dict format
    """
    with open(path) as f:
        request = yaml.load(f, Loader=yaml.loader.SafeLoader)

    return request


# def process_request(user_request: Dict[str, T.Any]) -> Dict[str, T.Any]:
#     """
#     Process user-friendly MARS request to pyfdb-readable syntax.

#     Params are converted to list of strings containing GRIB2 codes.
#     Dates are converted to explicit list of dates as strings.
#     Times are converted to explicit list of times as strings.
#     Output grid is converted to a tuple of two float numbers
#     representing the resolution in degrees along dimensions lon and lat
#     respectively.

#     Arguments:
#     ----------
#     user_request : dict
#         Request in user-friendly dict format

#     Returns:
#     --------
#     dict
#         Request in pyfdb-readable format
#     """
#     user_request["param"] = _render_params(user_request["param"])
#     user_request["date"] = _render_dates(user_request["date"])
#     user_request["time"] = _render_times(user_request["time"])

#     # Render output grid specification
#     if "grid" in user_request:
#         user_request["grid"] = _render_grid(user_request["grid"])
#         user_request["method"] = user_request.get("method", "nn")

#     return user_request


# def parse_request(user_request: str | Dict[str, T.Any]) -> Dict[str, T.Any]:
#     """
#     Interpret user request and convert it to pyfdb-readable dict.

#     Arguments:
#     ----------
#     user_request : str or dict
#         If str, a path to YAML file is interpreted. This file is
#         opened to obtain a dict and then processed
#         If dict, request in dict form is interpreted, and is
#         directly processed.

#     Returns:
#     --------
#     dict
#         Dictionary containing MARS request in pyfdb-readable format.
#     """
#     if isinstance(user_request, str) or isinstance(user_request, Path):
#         user_request = load_yaml(user_request)
#     elif not isinstance(user_request, dict):
#         raise InvalidRequestError(user_request)

#     check_request(user_request)

#     return process_request(user_request)
