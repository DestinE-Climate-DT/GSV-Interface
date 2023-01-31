from typing import Dict
import yaml


MARS_KEYS = [
    "domain", "levtype", "levelist", "date", 
    "time", "step", "param", "class", "type", 
    "stream", "expver"
]

def check_request(request: Dict):

    # Check requested keys
    for key in MARS_KEYS:

        # Check all needed keys are present
        if key not in request:
            raise Exception(f"Missing key '{key}' in request")

        # Check value typing
        value = request[key]
        if isinstance(value, list):
            if not all(isinstance(item, str) for item in value):
                raise Exception(f"Requested values must be either 'str' or 'List[str]'")

        elif not isinstance(value, str):
            raise Exception(f"Requested valeus must be either str or 'List[str]'")

    # Check no unexpected keys
    for key in request:
        if key not in MARS_KEYS:
            raise Exception(f"Unexpected key '{key}' in request")


def load_yaml(path):
    """
    Open a YAML file containing a MARS request
    and return it as Python dict
    """
    with open(path) as f:
        request = yaml.load(f, Loader=yaml.loader.SafeLoader)

    return request