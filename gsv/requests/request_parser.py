from pathlib import Path
import typing as T

from gsv.requests import load_yaml


def parse_request(request: str | T.Dict[str, T.Any]) -> T.Dict[str, T.Any]:
    """
    Interpret user request and convert it to pyfdb-readable dict.

    Arguments:
    ----------
    request : str or dict
        If str, a path to YAML file is interpreted. This file is
        opened to obtain a dict and then processed
        If dict, request in dict form is interpreted, and is
        directly processed.

    Returns:
    --------
    dict
        Dictionary containing MARS request in pyfdb-readable format.
    """
    parser = _get_parser(request)
    return parser(request)


def _get_parser(request):
    if isinstance(request, str) or isinstance(request, Path):
        return _parse_from_yaml
    elif isinstance(request, dict):
        return _parse_from_dict


def _parse_from_yaml(request):
    request = load_yaml(request)
    return request


def _parse_from_dict(request):
    return request