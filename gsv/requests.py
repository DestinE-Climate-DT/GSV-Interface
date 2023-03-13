from typing import Dict
from pathlib import Path
import yaml

from gsv.exceptions import MissingKeyError, InvalidKeyError, InvalidValueError

MARS_KEYS = [
    "domain", "levtype", "levelist", "date", 
    "time", "step", "param", "class", "type", 
    "stream", "expver"
]


def count_combinations(request, keys):
    """
    Count combinations of any subset of keys
    in a request.
    """
    combinations = 1
    for key in keys:
        if isinstance(request[key], list):
            combinations *= len(request[key])
    return combinations


def check_request(request: Dict):
    """
    Check user request is valid.

    This feature is still disabled. All request
    will pass the checker
    """

    return 0
    # Check requested keys
    for key in MARS_KEYS:

        # Check all needed keys are present
        if key not in request:
            raise MissingKeyError(key)

        # Check value typing
        value = request[key]
        if isinstance(value, list):
            if not all(isinstance(item, str) for item in value):
                raise InvalidKeyError(
                    key, value,
                    message=f"Invalid type for elements in key {key}'. \
                    Elements of list must be strings"
                    )

        elif not isinstance(value, str):
            raise InvalidValueError(key, value)

    # Check no unexpected keys
    for key in request:
        if key not in MARS_KEYS:
            raise InvalidKeyError(key)


def load_yaml(path):
    """
    Open a YAML file containing a MARS request
    and return it as Python dict
    """
    with open(path) as f:
        request = yaml.load(f, Loader=yaml.loader.SafeLoader)

    return request

def process_request(request):
    """
    Docstrings
    """
    return request

def parse_request(user_request):
    """
    Docstrings
    """
    if isinstance(user_request, str) or isinstance(user_request, Path):
        return load_yaml(user_request)
    elif not isinstance(user_request, dict):
        raise Exception(f"Could not extract request from type {type(user_request)}. Request must be parsed as Python Dict or from a YAML file.")

    return user_request
