import pytest

from gsv.requests import checker, parser, processor
from gsv.requests.utils import (
    split_request, filter_request, count_combinations, load_yaml,
    convert_to_step_format
)
from gsv.exceptions import InvalidRequestError, InvalidTargetGridError, \
                           InvalidInterpolationMethodError, MissingKeyError, \
                           InvalidKeyError, UnexpectedKeyError, \
                           InvalidTimeError, InvalidDateError, \
                           UnknownVariableError, InvalidLevelError, \
                           InvalidStepError, InvalidAreaError

def test_split_request(basic_request):
    ordered_keys = ["step", "param", "date", "time", "levtype", "levelist"]
    splitted_request = split_request(basic_request, ordered_keys)
    assert len(splitted_request) == 12
    for i, req in enumerate(splitted_request):
        assert req["step"] == "0"
        assert req["date"] == "20050401"
        assert req["levtype"] == "sfc"

        if i < 4:
            assert req["param"] == "165"
        elif i < 8:
            assert req["param"] == "166"
        else:
            assert req["param"] == "167"

        if i%4 == 0:
            assert req["time"] == "0000"
        elif i%4 == 1:
            assert req["time"] == "0600"
        elif i%4 == 2:
            assert req["time"] == "1200"
        else:
            assert req["time"] == "1800"

def test_filter_request(basic_request, request_interp_nn, mars_keys):
    filtered_request = filter_request(request_interp_nn, mars_keys)
    assert filtered_request == basic_request


def test_count_combinations(basic_request, mars_keys):
    combinations = count_combinations(basic_request, mars_keys)
    assert combinations == 12


def test_check_missing_key():
    with pytest.raises(MissingKeyError):
        checker.check_request({"param": "165"})


def test_check_invalid_param():
    incorrect_params = ["dummy", ["dummy", "dummy"], ["167", "dummy"]]
    for param in incorrect_params:
        with pytest.raises(UnknownVariableError):
            checker.check_params(param)


def test_check_invalid_explicit_date():
    incorrect_dates = ["dummy", "2015022", 2015022, "20150431",
                       20150431, ["20050101", "dummy"]]
    for date in incorrect_dates:
        with pytest.raises(InvalidDateError):
            checker.check_dates(date)

def test_check_invalid_implicit_date():
    dates = ["20050101/to/20050105/by/4a", "20050101/by/2",
             "20050101/to/2005011", "20050105/to/20050101",
             "20050431/to/20050501", "20050430/to/20050431"
             ]
    for date in dates:
        with pytest.raises(InvalidDateError):
            checker.check_dates(date)

def test_check_invalid_type_date():
    incorrect_dates = [None, 6.0, False]
    for date in incorrect_dates:
        with pytest.raises(InvalidDateError):
            checker.check_dates(date)

def test_check_invalid_explicit_time():
    incorrect_times = ["dummy", "600", 600, ["0600", 600]]
    for time in incorrect_times:
        with pytest.raises(InvalidTimeError):
            checker.check_times(time)

def test_check_invalid_implicit_time():
    incorrect_times = [
        "0000/to/0600/by/4a", "0000/by/400",
        "0000/to/123", "0600/to/0000",
        "0061/to/0600"
    ]
    for time in incorrect_times:
        with pytest.raises(InvalidTimeError):
            checker.check_times(time)


def test_check_invalid_type_time():
    incorrect_times = [
        None, 60.0, False
    ]
    for time in incorrect_times:
        with pytest.raises(InvalidTimeError):
            checker.check_times(time)

def test_check_invalid_step():
    incorrect_steps = [
        "2a", "2.5", 2.0, [100, 3.5], False, None, -100,
        "0/by/6", "10/to/0", "-100"
    ]
    for step in incorrect_steps:
        with pytest.raises(InvalidStepError):
            checker.check_steps(step)

# Test disabled as feature is disabled since version 0.4.3
# def test_check_invalid_levtype(basic_request):
#     basic_request["levtype"] = "dummy"
#     with pytest.raises(InvalidKeyError):
#         checker.check_request(basic_request)


def test_check_multiple_levtypes(basic_request):
    basic_request["levtype"] = ["sfc", "pl"]
    with pytest.raises(NotImplementedError):
        checker.check_request(basic_request)


def test_check_levtype_aslist(basic_request):
    basic_request["levtype"] = ["sfc"]
    checker.check_request(basic_request)


def test_check_unexpected_levelist(basic_request):
    basic_request["levelist"] = ["0"]
    with pytest.raises(UnexpectedKeyError):
        checker.check_request(basic_request)


def test_check_missing_levelist(basic_request):
    basic_request["levtype"] = "pl"
    with pytest.raises(MissingKeyError):
        checker.check_request(basic_request)


def test_check_invalid_levelist(basic_request):
    basic_request["levtype"] = "pl"
    incorrect_levelists = [
        "2a", "2.5", 2.0, [100, 3.5], False, None, "-100"
    ]
    for levelist in incorrect_levelists:
        basic_request["levelist"] = levelist
        with pytest.raises(InvalidLevelError):
            checker.check_request(basic_request)


def test_check_correct_levelsits(basic_request):
    basic_request["levtype"] = "pl"
    correct_levelists = [
        100, "100", [100, 300], ("100", "300"), (100, "300")
    ]
    for levelist in correct_levelists:
        basic_request["levelist"] = levelist
        checker.check_request(basic_request)


def test_check_incorrect_target_grid(basic_request):
    incorrect_grids = [
        ("dummy", "dummy"), (1.0, 1.0, 1.0),
        (1.0, -1.0), ("dummy", 1.0), ["dummy"],
        "0.1/0.1/0.1", "-0.1/0.1", "0.1b/0.1",
        10, None, False
    ]

    for grid in incorrect_grids:
        basic_request["grid"] = grid
        with pytest.raises(InvalidTargetGridError):
            checker.check_request(basic_request)


def test_check_method_without_grid(basic_request):
    basic_request["method"] = "nn"
    with pytest.raises(UnexpectedKeyError):
        checker.check_request(basic_request)


def test_check_incorrect_interpolation_method(request_interp_nn):
    request_interp_nn["method"] = "dummy"

    with pytest.raises(InvalidInterpolationMethodError):
        checker.check_request(request_interp_nn)

def test_check_area_correct(request_interp_nn):
    correct_areas = [
        [90.0, 10.0, -90.0, 40.0],
        [90.0, "10.0", -90.0, 40.0],
        "90.0/0.0/-90.0/360.0"
    ]

    for area in correct_areas:
        request_interp_nn["area"] = area
        checker.check_request(request_interp_nn)


def test_check_area_invalid(request_interp_nn):
    invalid_areas = [
        [90.0, -90.0, 0.0],
        ["dummy", 0.0, 0.0, 360.0],
        [91.0, 0.0, -90.0, 360.0],
        ["91.0", 0.0, -90.0, 360.0],
        "90.0/-90.0/360.0",
        "dummy/0.0/0.0/360.0"
        "91.0/0.0/-90.0/360.0",
        True,
        None,
        "Dummy"
    ]

    for area in invalid_areas:
        request_interp_nn["area"] = area
        with pytest.raises(InvalidAreaError):
            checker.check_request(request_interp_nn)

def test_check_area_witohut_interpolation(basic_request):
    basic_request["area"] = [90.0, 0.0, -90.0 ,360.0]
    with pytest.raises(UnexpectedKeyError):
        checker.check_request(basic_request)

def test_render_param():
    short_names = ["10u", "10v", "2t"]
    params = ["165", "166", "167"]
    assert processor._render_params(short_names) == params

    # Check one element creates list
    assert processor._render_params('2d') == ["168"]


def test_render_implicit_dates():
    implicit_dates = "20050401/to/20050405/by/2"
    explicit_dates = ["20050401", "20050403", "20050405"]
    assert processor._render_dates(implicit_dates) == explicit_dates


def test_render_explicit_dates():
    explicit_dates = ["20050401", "20050403", 20050405]
    expected_dates = ["20050401", "20050403", "20050405"]
    assert processor._render_dates(explicit_dates) == expected_dates
    assert processor._render_dates(20050401) == ["20050401"]


def test_render_implicit_times():
    implicit_times = "0000/to/1800/by/600"
    explicit_times = ["0000", "0600", "1200", "1800"]
    assert processor._render_times(implicit_times) == explicit_times


def test_render_explicit_times():
    explicit_times = ["0600", "1200", 1800]
    expected_times = ["0600", "1200", "1800"]
    assert processor._render_times(explicit_times) == expected_times
    assert processor._render_times(1200) == ["1200"]


def test_render_implicit_steps():
    implicit_steps = "0/to/9/by/2"
    explicit_steps = ["0", "2", "4", "6", "8"]

    assert processor._render_steps(implicit_steps) == explicit_steps

def test_render_explicit_steps():
    explicit_steps = [0, 1, "2"]
    expected_steps = ["0", "1", "2"]
    assert processor._render_steps(explicit_steps) == expected_steps
    assert processor._render_steps(5) == ["5"]


def test_render_grid_str():
    user_grid  = "72.0/36.0"
    grid = processor._render_grid(user_grid)
    assert grid == [72.0, 36.0]


def test_render_grid_tuple():
    user_grid = (72.0, 36.0)
    grid = processor._render_grid(user_grid)
    assert grid == [72.0, 36.0]

    user_grid = ("72.0", "36.0")
    grid = processor._render_grid(user_grid)
    assert grid == [72.0, 36.0]


def test_render_grid_list():
    user_grid = [72.0, 36.0]
    grid = processor._render_grid(user_grid)
    assert grid == [72.0, 36.0]

    user_grid = ["72.0", "36.0"]
    grid = processor._render_grid(user_grid)
    assert grid == [72.0, 36.0]

def test_render_area_string():
    user_area = "90.0/0.0/-90.0/360.0"
    area = processor._render_area(user_area)
    assert area == [90.0, 0.0, -90.0 ,360.0]

    user_area = "90/0/-90/360"
    area = processor._render_area(user_area)
    assert area == [90.0, 0.0, -90.0 ,360.0]

def test_render_area_list():
    user_area = [90.0 ,0.0, -90.0, 360.0]
    area = processor._render_area(user_area)
    assert area == [90.0, 0.0, -90.0 ,360.0]

    user_area = ["90.0", "0.0", "-90.0", 360.0]
    area = processor._render_area(user_area)
    assert area == [90.0, 0.0, -90.0, 360.0]

def test_render_area_tuple():
    user_area = (90.0 ,0.0, -90.0, 360.0)
    area = processor._render_area(user_area)
    assert area == [90.0, 0.0, -90.0 ,360.0]

    user_area = ("90.0", "0.0", "-90.0", 360.0)
    area = processor._render_area(user_area)
    assert area == [90.0, 0.0, -90.0, 360.0]


def test_load_yaml(basic_request):
    yaml_path = "tests/request_testing.yaml"
    loaded_request = load_yaml(yaml_path)
    assert loaded_request == basic_request


def test_process_request(basic_request, shortname_request):
    request = processor.process_request(shortname_request)
    assert request == basic_request

def test_process_request_area(request_interp_nn):
    request_interp_nn["area"] = [90.0, 0.0, -90.0, 360.0]
    request = processor.process_request(request_interp_nn)
    assert request["area"] == [90.0, 0.0, -90.0, 360.0]


def test_parse_request_dict(basic_request):
    assert parser.parse_request(basic_request, check_and_process=False) == basic_request


def test_parse_request_yaml(basic_request):
    yaml_path = "tests/request_testing.yaml"
    assert parser.parse_request(yaml_path, check_and_process=False) == basic_request


def test_parse_request_incorrect():
    request = 5
    with pytest.raises(InvalidRequestError):
        parser.parse_request(request)

def test_convert_to_steps(basic_request):
    start_date = "20050101"
    start_time = "0000"
    expected_steps = ["2160", "2166", "2172", "2178"]
    step_request = convert_to_step_format(
        basic_request, start_date=start_date, start_time=start_time
    )
    assert expected_steps == step_request["step"]
