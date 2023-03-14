from typing import Dict
from pathlib import Path
import yaml


def count_combinations(request, keys):
    """
    Count combinations of any subset of keys in a request.

    Arguments:
    ----------
    request : dict
        MARS request to count combinations on.
    keys : list[str]
        List of keys to consider when counting combinations.
    """
    combinations = 1
    for key in keys:
        if isinstance(request[key], list):
            combinations *= len(request[key])
    return combinations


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
    pass


def load_yaml(path) -> Dict:
    """
    Read a MARS request from a YAML file.

    Arguments:
    ----------
    path : str
        Path to a YAML file containing the MARS request

    Returns:
    --------
    dict:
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
        raise Exception(f"Could not extract request from type {type(user_request)}. Request must be parsed as Python Dict or from a YAML file.")

    return process_request(user_request)
