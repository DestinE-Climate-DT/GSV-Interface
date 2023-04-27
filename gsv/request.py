from typing import List, Dict
from copy import deepcopy

from gsv.grids import LonLatGrid
from gsv.requests.requests import check_request, process_request

class Request:

    MARS_KEYS = ["levtype", "levelsit", "date", "time", "step", "param"]

    def _init__(self, request):
        check_request(request)
        self.content = process_request(request)
        self.raw_request = request

    @property
    def mars_request(self):
        return self.filter_request(self.request, self.MARS_KEYS)
    
    @property
    def target_grid(self):
        if 'grid' not in self.request:
            return None
        
        deg_lon, deg_lat = self.request["grid"]
        ni = int(360.0 / deg_lon)
        nj = int(180.0 / deg_lat)
        return LonLatGrid(ni, nj)
    
    @property
    def interpolation_method(self):
        if 'grid' not in self.request:
            return None
        
        return self.request.get('method')

    def split_request(self, ordered_keys: List) -> List:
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
        request_list = [self.request]
        for key in ordered_keys:

            if key in self.request and  isinstance(self.request[key], list):
                request_list = expand_request_key(request_list, key)

        return request_list


    def filter_request(self, keys: List):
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
        return {key: self.request.get(key, None) for key in self.request.keys() & keys}


    def count_combinations(self, keys: List[str]):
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
        for value in self.filter_request(self.request, keys).values():
            if isinstance(value, list):
                combinations *= len(value)
        return combinations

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