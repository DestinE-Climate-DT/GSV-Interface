from typing import Dict, List
import yaml
from copy import deepcopy
from datetime import datetime, timedelta

import numpy as np


shortname2grib = {
    "sro": "8",
    "ssro": "9",
    "ci": "31",
    "rsn": "33",
    "sst": "34",
    "swvl1": "39",
    "swvl2": "40",
    "swvl3": "41",
    "swvl4": "42",
    "tclw": "78",
    "tciw": "79",
    "z": "129",
    "t": "130",
    "u": "131",
    "v": "132",
    "q": "133",
    "sp": "134",
    "w": "135",
    "tcwv": "137",
    "stl1": "139",
    "sd": "141",
    "sf": "144",
    "sshf": "146",
    "slhf": "147",
    "chnk": "148",
    "msl": "151",
    "r": "157",
    "blh": "159",
    "tcc": "164",
    "10u": "165",
    "10v": "166",
    "2t": "167",
    "2d": "168",
    "ssrd": "169",
    "stl2": "170",
    "lsm": "172",
    "strd": "175",
    "ssr": "176",
    "str": "177",
    "tsr": "178",
    "ttr": "179",
    "ewss": "180",
    "nsss": "181",
    "e": "182",
    "stl3": "183",
    "lcc": "186",
    "mcc": "187",
    "hcc": "188",
    "lgws": "195",
    "mgws": "196",
    "10si": "207",
    "tisr": "212",
    "tp": "228",
    "skt": "235",
    "stl4": "236",
    "nsf": "150171",
    "so": "151130",
    "ocu": "151131",
    "ocv": "151132",
    "zos": "151145",
    "t20d": "151163",
    "tav300": "151164",
    "sav300": "151175",
    "sithick": "174098",
    "fdir": "228021",
    "i10fg": "228029",
    "tcrw": "228089",
    "tcsw": "228090",
    "ssrdc": "228129",
    "100u": "228246",
    "100v": "228247",
    "100si": "228249",
    "tprate": "260048",
    "10wdir": "260260"
}

IMPLICIT_DATE_PATTERN = r'^(\d{8})(/to/(\d{8})|/to/(\d{8})/by/(\d+))?$'
IMPLICIT_TIME_PATTERN = r'^(\d{4})(/to/(\d{4})|/to/(\d{4})/by/(\d+))?$'
IMPLICIT_STEP_PATTERN = r'^(\d+)(/to/(\d+)|/to/(\d+)/by/(\d+))?$'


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


def convert_to_step_format(request, start_date, start_time):
    """
    Convert a request from 'datetime format' to 'step' format.

    In 'datetime format', the `date` and `time` keys, refer
    to the simulated date and time respectively (and the `step` is
    typically set to 0).

    In the 'step' format, the `date` and `time` are fixed to
    the `start_date` and `start_time` of the simulation, and
    the simulated datetime is encoded in  the `step` key.

    Each integer increment in `step` means one hour from the
    simulation starting point.

    Arguments
    ---------
    request : dict
        Request for the gsv interface in 'datetime format'.
        Request must be a Python dict in explicit form.
    start_date : str
        String representation of the start_date. Format must be
        'YYYYMMDD
    start_time : str
        String representation of the start_time. Format must be
        'hhmm'

    Returns
    ------
    dict
        Request for the gsv interface in 'step' format, already
        processed.
    """
    start_dt = datetime.strptime(
        f"{start_date}:{start_time}", "%Y%m%d:%H%M"
        )

    # Make combinations of date and time
    date, time = request["date"], request["time"]
    combinations = np.array(np.meshgrid(date, time)).T.reshape(-1, 2)

    # Compute step for each combinations
    explicit_steps = []
    dt = [datetime.strptime(f"{date}:{time}", "%Y%m%d:%H%M")
          for date, time in combinations
        ]
    explicit_steps = [
        str(int((current_dt - start_dt).total_seconds() // 3600))
        for current_dt in dt
    ]

    # Update request
    request["date"] = start_date
    request["time"] = start_time
    request["step"] = explicit_steps

    return request
