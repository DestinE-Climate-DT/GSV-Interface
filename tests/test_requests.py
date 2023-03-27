import pytest

from gsv import requests
from gsv.exceptions import InvalidRequestError

def test_shortname2param():
    short_names = ["10u", "10v", "2t"]
    params = ["165", "166", "167"]
    assert requests._render_params(short_names) == params
    assert requests._render_params('tp') == ["228"]

def test_load_yaml():
    yaml_path = "request.yaml"
    expected_request = {
        "levtype": "sfc",
        "date": ["20050401"],
        "time": ["0000", "0600", "1200", "1800"],
        "step": "0",
        "param": ["165", "166", "167"]
    }
    loaded_request = requests.load_yaml(yaml_path)
    assert loaded_request == expected_request

def test_parse_request_dict():
    request = {
        "levtype": "sfc",
        "date": ["20050401"],
        "time": ["0000", "0600", "1200", "1800"],
        "step": "0",
        "param": ["165", "166", "167"]
    }
    assert requests.parse_request(request) == request

def test_parse_request_yaml():
    request = {
        "levtype": "sfc",
        "date": ["20050401"],
        "time": ["0000", "0600", "1200", "1800"],
        "step": "0",
        "param": ["165", "166", "167"]
    }
    yaml_path = "request.yaml"
    assert requests.parse_request(yaml_path) == request

def test_parse_request_incorrect():
    request = 5
    with pytest.raises(InvalidRequestError):
        requests.parse_request(request)