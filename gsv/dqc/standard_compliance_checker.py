import eccodes as ecc


class StandardComplianceChecker:

    CHECKER_CODE = 2

    STD_KEYS = {
        "editionNumber": 2,
        "centre": "ecmf",
        "tablesVersion": 31,
        "productionStatusOfProcessedData": 12,
        "destineLocalVersion": 1
    }

    def __init__(self, msgid, logger):
        self.status = 0
        self.msgid = msgid
        self.logger = logger
        self.err_msg = None

    def run(self):
        for key, ref_value in self.STD_KEYS.items():
            grib_value = ecc.codes_get(self.msgid, key)

            if grib_value != ref_value:
                self.err_msg = (
                    f"Standard Compliance: Missmatch between obtained "
                    f"and expected {key} value: {grib_value} was obtanied, "
                    f"but {ref_value} was expected."
                )
                # self.logger.error(self.err_msg)  # This err_msg does not whow. Why??
                self.status = 1
