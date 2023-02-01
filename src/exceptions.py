class MissingKeyError(Exception):

    def __init__(self, key, message=None):
        self.key = key
        self.message = message if message else f"Missing key '{self.key}' in request"
        super().__init__(self.message)


class InvalidKeyError(Exception):

    def __init__(self, key, message=None):
        self.key = key
        self.message = message if message else f"Invalid key '{key}' in request"
        super().__init__(self.message)


class InvalidValueError(Exception):

    def __init__(self, key, value, message=None):
        self.key = key
        self.value = value
        self.message = message if message else f"Invalid type '{key}'. Requested values must be either 'str' or 'List[str]'"
        super().__init__(self.message)