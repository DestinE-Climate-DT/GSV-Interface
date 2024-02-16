from gsv import GSVRetriever


class DataAvailableChecker:

    def __init__(self, request):
        self.status = 0
        self.request = request
        self.err_msg = None
    
    def run(self):
        gsv = GSVRetriever()
        try:
            gsv.check_messages_in_fdb(self.request, process_request=True)
        except Exception as e:
            self.status = 1
            self.err_msg = e.message
