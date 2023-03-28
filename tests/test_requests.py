import pytest

from gsv import requests
from gsv.exceptions import InvalidRequestError, InvalidTargetGridError, \
                           InvalidInterpolationMethodError


def test_filter_request(basic_request, request_interp_nn, mars_keys):
    filtered_request = requests.filter_request(request_interp_nn, mars_keys)
    assert filtered_request == basic_request


def test_count_combinations(basic_request, mars_keys):
    combinations = requests.count_combinations(basic_request, mars_keys)
    assert combinations == 12


def test_check_incorrect_target_grid(basic_request):
    incorrect_grids = ["dummy", ("dummy", "dummy"), (3, 5.5)]

    for grid in incorrect_grids:
        basic_request["grid"] = grid
        with pytest.raises(InvalidTargetGridError):
            requests.check_request(basic_request)

    basic_request["grid"] = (3.5, 7.5)
    with pytest.raises(InvalidTargetGridError):
        requests.check_request(basic_request)


def test_check_incorrect_interpolation_method(request_interp_nn):
    request_interp_nn["method"] = "dummy"

    with pytest.raises(InvalidInterpolationMethodError):
        requests.check_request(request_interp_nn)


def test_render_param():
    short_names = ["10u", "10v", "2t"]
    params = ["165", "166", "167"]
    assert requests._render_params(short_names) == params

    # Check one element creates list
    assert requests._render_params('tp') == ["228"]


def test_load_yaml(basic_request):
    yaml_path = "request.yaml"
    loaded_request = requests.load_yaml(yaml_path)
    assert loaded_request == basic_request


def test_process_request(basic_request, shortname_request):
    request = requests.process_request(shortname_request)
    assert request == basic_request




def test_parse_request_dict(basic_request):
    assert requests.parse_request(basic_request) == basic_request

def test_parse_request_yaml(basic_request):
    yaml_path = "request.yaml"
    assert requests.parse_request(yaml_path) == basic_request

def test_parse_request_incorrect():
    request = 5
    with pytest.raises(InvalidRequestError):
        requests.parse_request(request)