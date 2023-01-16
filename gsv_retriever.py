import xarray as xr

from message_iterator import MessageIterator
from xrutils import create_2d_array


def count_requested_fields(request, field):
    if isinstance(request[field], list):
        return len(request[field])

    return 1


def check_request(request):
    """
    Set of checks on to assert quality
    of MARS request
    """
    # Check only one level is requeested
    n_levels = count_requested_fields(request, "levelist")
    if n_levels > 1:
        raise NotImplementedError("3D MARS requests are not supported")


class GSVRetriever:

    def __init__(self):
        self.data_variables = {}

    def count_requested_fields(request, field):
        if isinstance(request[field], list):
            return len(request[field])

        return 1

    def _retrieve(self):
        import pyfdb
        fdb = pyfdb.FDB()
        return fdb.retrieve(self.request)

    def _add_message(self, da):
        name = da.name
        if name in self.data_variables:
            old_da = self.data_variables[name]
            new_da = xr.concat([old_da, da], dim='datetime')
            self.data_variables[da.name] = new_da
        else:
            self.data_variables[name] = da

    def _decode_messages(self):
        iterator = MessageIterator(self.datareader)

        for message in iterator:
            da = create_2d_array(message)
            self._add_message(da)

    def _create_dataset(self):
        self.ds = xr.Dataset()

        for name, da in self.data_variables.items():
            self.ds[name] = da
        
    def request_data(self, request):
        check_request(request)
        self.request = request
        self.datareader = self._retrieve()
        self._decode_messages()
        self._create_dataset()
        
        return self.ds
