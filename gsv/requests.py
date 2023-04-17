from typing import Dict, List
from pathlib import Path
from datetime import datetime, timedelta
import yaml
import re
from copy import deepcopy

from gsv.exceptions import InvalidRequestError, InvalidTargetGridError, \
                           InvalidInterpolationMethodError, MissingKeyError, \
                           InvalidKeyError, UnexpectedKeyError, \
                           InvalidTimeValueError, InvalidDateValueError, \
                           UnknownVariableError


shortname2grib = {
    "z": "129",
    "sf": "144",
    "sshf": "146",
    "slhf": "147",
    "msl": "151",
    "r": "157",
    "tcc": "164",
    "10u": "165",
    "10v": "166",
    "2t": "167",
    "2d": "168",
    "ssrd": "169",
    "strd": "175",
    "ssr": "176",
    "str": "177",
    "tsr": "178",
    "ttr": "179",
    "10si": "207",
    "tp": "228",
    "skt": "235",
    "nsf": "150171",
    "100u": "228246",
    "100v": "28247",
    "100si": "228249",
    "10wdir": "260260"
}

IMPLICIT_DATE_PATTERN = r'^(\d{8})(/to/(\d{8})|/to/(\d{8})/by/(\d+))?$'
IMPLICIT_TIME_PATTERN = r'^(\d{4})(/to/(\d{4})|/to/(\d{4})/by/(\d+))?$'



def split_requests_one_key(request_list, key_to_expand):
    """
    IMPROVE
    Take a list of requests and a specific key with more than
    one value, and return a bigger list with that key splitted
    in different requets, taking into account all the combinations.
    """
    new_list = []

    for request in request_list:

        for element in request[key_to_expand]:
            new_request = deepcopy(request)
            new_request[key_to_expand] = element
            new_list.append(new_request)

    return new_list


def split_request(request, ordered_keys):
    """
    IMPROVE
    Take a request with some keys with multiples values, and split it
    into different request, each one with only one value on those keys.

    The list of requests is ordered according to a hierarchy which is
    specified in the ordered_keys list.
    """
    # Search for keys to expands
    keys_to_expand = []
    for key in ordered_keys:
        if key in request and  isinstance(request[key], list):
            keys_to_expand.append(key)

    request_list = [request]
    for key in keys_to_expand:
        request_list = split_requests_one_key(request_list, key)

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


def count_combinations(request, keys):
    """
    Count combinations of any subset of keys in a request.

    Arguments:
    ----------
    request : dict
        Request to count combinations on.
    keys : list[str]
        List of keys to consider when counting combinations.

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


def check_date_valid(date: str, date_format='%Y%m%d'):
    """
    Docstrings
    """
    try:
        datetime.strptime(date, date_format)
    except ValueError:
        raise InvalidDateValueError(
            date,
            "Could not interpret string {date} as a date" \
            "Dates should follow format YYYYMMDD"
            )


def check_time_valid(time: str, time_format='%H%M'):
    """
    Docstrings
    """
    try:
        datetime.strptime(time, time_format)
    except ValueError:
        raise InvalidTimeValueError(
            time,
            "Could not interpret string {time} as a date" \
            "Dates should follow format YYYYMMDD"
            )

def check_params(params):
    """
    Docstrings
    """
    # Create list for consistency
    if not isinstance(params, list):
        params = [params]

    for param in params:
        # Check for unknown GRIB2 codes
        if not re.search('[a-zA-Z]', str(param)) and str(param) not in shortname2grib.values():
            raise UnknownVariableError(
                variable=param,
                message=f"Unknown variable with GRIB2 code {param}."
            )
        # Check for unknown shortnames
        elif re.search('[a-zA-Z]', str(param)) and str(param) not in shortname2grib:
            raise UnknownVariableError(
                variable=param,
                message=f"Unknown variable with short name {param}. " \
                    f"GRIB key shortName must be used."
            )

def check_dates(dates):
    """
    Docstrings
    """
    # Explicit date as int
    if isinstance(dates, int):  # Explicit date as int
        dates = [dates]

    # Explicit dates as list or tuple
    if isinstance(dates, list) or isinstance(dates, tuple):  # Explicit dates list
        for date in dates:
            if len(str(date)) !=8 or not re.search('\d{8}', str(date)):
                raise InvalidDateValueError(date ,"Dates do not contain 8 digits")  # Improve msg
            check_date_valid(str(date))

    # Implicit dates as MARS-like string
    elif isinstance(dates, str):  # Implicit dates as MARS-like string
        match = re.match(
            IMPLICIT_DATE_PATTERN, dates
            )

        if match is None:
            raise InvalidDateValueError(dates, "No mathing with regex")  # Improve msg

        start_date = match.group(1)
        end_date = match.group(3) or match.group(4)

        check_date_valid(start_date)

        if end_date is not None:
            check_date_valid(end_date)

            if int(start_date) > int(end_date):
                raise InvalidDateValueError(end_date, "end date must be bigger thatn start date") # Improve msg

    else:
        raise InvalidDateValueError("Wrong type for dates...") # Imporove msg


def check_times(times):
    """
    Docstrings
    """
    # Explicit time as int
    if isinstance(times, int):
        times = [times]

    # Explicit times as list or tuple
    if isinstance(times, list) or isinstance(times, tuple):  # Explicit dates list
        for time in times:
            if len(str(time)) !=4 or not re.search('\d{4}', str(time)):
                raise InvalidTimeValueError(time ,"Times do not contain 4 digits")  # Improve msg
            check_time_valid(str(time))

    # Implicit times as MARS-like string
    elif isinstance(times, str):  # Implicit dates as MARS-like string
        match = re.match(
            IMPLICIT_TIME_PATTERN, times
            )

        if match is None:
            raise InvalidTimeValueError(times, "No matching with regex")  # Improve msg

        start_time = match.group(1)
        end_time = match.group(3) or match.group(4)

        check_time_valid(start_time)

        if end_time is not None:
            check_time_valid(end_time)

            if int(start_time) > int(end_time):
                raise InvalidTimeValueError(end_time, "end time must be bigger thatn start time") # Improve msg

    else:
        raise InvalidTimeValueError("Wrong type for times...") # Imporove msg

def check_request(request: Dict):
    """
    Check validity of MARS request.

    Note: Currently this check is skipped as the actual
    logic will depend a lot on the final schema structure
    for FDB data.

    Arguments:
    ----------
    request : dict
        MARS request to check
    """
    # Check compulsory fields
    COMPULSORY_KEYS = ["date", "time", "param", "step", "levtype"]
    for key in COMPULSORY_KEYS:
        if key not in request:
            raise MissingKeyError(key)


    check_params(request["param"])
    check_dates(request["date"])
    check_times(request["time"])


    # Check levtype
    levtype = request["levtype"]
    if isinstance(levtype, list):
        if len(levtype) > 1:
            raise NotImplementedError(
                f"Requesting more than one 'levtype' is not supported. " \
                "Please, specify a unique 'levtype': 'sfc' or'pl'."
            )
        else:
            levtype = levtype[0]

    if levtype not in {"sfc", "pl"}:
        raise InvalidKeyError(
            levtype,
            f"Invalid value \'{request['levtype']}\' for key 'levtype'. " \
            "'levtype' must be 'sfc' (surface) or 'pl' (pressure levels)."
        )

    # Check levelist absent for sfc variables
    if levtype == "sfc" and "levelist" in request:
        raise UnexpectedKeyError(
            key="levelist",
            message="Unexpected key 'levelist' for variable with  " \
                "'levtype': 'sfc'."
        )

    # Check levelist present for pl variables
    if levtype == "pl" and "levelist" not in request:
        raise MissingKeyError(
            key="levelist",
            message="Missing key 'levelist' for variable with " \
                "'levtype': 'pl'. List of pressure levels must be provided."
        )

    # Check output grid
    if "grid" in request:
        grid = request["grid"]

        if isinstance(grid, str):
            grid = grid.split("/")

        if isinstance(grid, tuple) or isinstance(grid, list):
            if len(grid) != 2:
                raise InvalidTargetGridError(
                    grid,
                    f"Unexpected number of values for key 'grid': {grid}. " \
                    f"{len(grid)} were given (2 were expected)."
                )

        try:
            grid = float(grid[0]), float(grid[1])
        except ValueError:
            raise InvalidTargetGridError(
                grid,
                f"Could not interpret key 'grid': {grid}. Grid must " \
                "parsed as a string with format '1.0/1.0' or as tuple of " \
                "floats."
            )

        if grid[0] < 0 or grid[1] < 0:
            raise InvalidTargetGridError(
                grid,
                f"Invalid value for key 'grid': {grid}. " \
                "Grid values must be positive"
            )

    # Check interpolation method
    if "method" in request:
        method = request["method"]

        if method not in {'nn', 'con'}:
            raise InvalidInterpolationMethodError(method)


def _render_params(params: List | str) -> List:
    """
    Convert shortnames into GRIB parameter numbers
    if needed.

    Arguments:
    ----------
    params : list[str] | str
        Parameter or list of parameters to render. If parameters are
        short_names they are converted into GRIB parameters.
        If parameters are GRIB parameters they are kept as they are.
        If only one parameter is passed, a list containing the rendered
        parameter is returned.

    Returns:
    --------
    list[str]
        List of parameters as GRIB parameter numbers.
    """
    if not isinstance(params, list):
        params = [params]

    return list(map(
        lambda param: shortname2grib[param] \
            if re.search('[a-zA-Z]', str(param)) \
            else param,
            params
        ))


def _render_dates(dates):
    """
    Docsrings
    """
    # Explicit date as int
    if isinstance(dates, int):
        return [str(dates)]

    # Explicit dates as list or tuple
    if isinstance(dates, list) or isinstance(dates, tuple):
        return [str(date) for date in dates]

    # Implicit dates as MARS-like string
    if isinstance(dates, str):
        match = re.match(IMPLICIT_DATE_PATTERN, dates)
        start_date = match.group(1)
        end_date = match.group(3) or match.group(4)
        end_date = end_date if end_date else start_date
        step_date = int(match.group(5)) if match.group(5) else 1

        date_list = [start_date]

        while True:
            last_date =date_list[-1]
            next_date = datetime.strftime(
                datetime.strptime(last_date, '%Y%m%d')
                + timedelta(days=step_date),
                "%Y%m%d")

            if int(next_date) > int(end_date):
                break

            date_list.append(next_date)

        return date_list

def _render_times(times):
    """
    Docsrings
    """
    # Explicit date as int
    if isinstance(times, int):
        return [str(times)]

    # Explicit dates as list or tuple
    if isinstance(times, list) or isinstance(times, tuple):
        return [str(time) for time in times]

    # Implicit dates as MARS-like string
    if isinstance(times, str):
        match = re.match(IMPLICIT_TIME_PATTERN, times)
        start_time = match.group(1)
        end_time = match.group(3) or match.group(4)
        end_time = end_time if end_time else start_time
        step_time = int(match.group(5)) if match.group(5) else 100  # 1h? Ensure which will be the default timestep

        step_hours = step_time // 100
        step_minutes = step_time % 100
        end_time = datetime.strptime(end_time, '%H%M')
        time_list = [start_time]

        while True:
            last_time = datetime.strptime(time_list[-1], '%H%M')
            next_time = last_time \
                + timedelta(hours=step_hours, minutes=step_minutes)

            if next_time > end_time or next_time > datetime(year=1900, month=1, day=2):
                break

            time_list.append(datetime.strftime(next_time, '%H%M'))

        return time_list



def _render_grid(grid):
    """
    Convert grid key requested by user to a tuple of floats
    representing spacing in degrees in each dimension.
    """
    if isinstance(grid, str):
        grid = tuple(grid.split('/'))

    return float(grid[0]), float(grid[1])


def load_yaml(path) -> Dict:
    """
    Read a MARS request from a YAML file.

    Arguments:
    ----------
    path : str
        Path to a YAML file containing the MARS request

    Returns:
    --------
    dict
        MARS request in a Python dict format a read from a YAML file
    """
    with open(path) as f:
        request = yaml.load(f, Loader=yaml.loader.SafeLoader)

    return request


def process_request(user_request: Dict) -> Dict:
    """
    Process user-friendly MARS request to pyfdb-readable syntax.

    Note: Support for "user-friendly" MARS syntax is not
    currently implemented, so user_request must be already
    in a format pyfdb can read. In the meantime, this functions
    just returns the user_request without further processing,
    acting as a placeholder.

    Arguments:
    ----------
    user_request : dict
        MARS request in user-friendly dict format

    Returns:
    --------
    dict
        MARS request in pyfdb-readable format
    """
    # Render params shortNames to GRIB2 codes
    user_request["param"] = _render_params(user_request["param"])
    user_request["date"] = _render_dates(user_request["date"])
    user_request["time"] = _render_times(user_request["time"])

    # Render output grid specification
    if "grid" in user_request:
        user_request["grid"] = _render_grid(user_request["grid"])

    return user_request


def parse_request(user_request):
    """
    Interpret user request and convert it to pyfdb-readable dict.

    Arguments:
    ----------
    user_request : str or dict
        If str, a path to YAML file is interpreted. This file is
        opened to obtain a dict and then processed
        If dict, request in dict form is interpreted, and is
        directly processed.

    Returns:
    --------
    dict
        Dictionary contian MARS request in pyfdb-readable format. 
    """
    if isinstance(user_request, str) or isinstance(user_request, Path):
        user_request =  load_yaml(user_request)
    elif not isinstance(user_request, dict):
        raise InvalidRequestError(user_request)

    check_request(user_request)

    return process_request(user_request)
