from datetime import datetime, timedelta

import eccodes as ecc


def read_datetime(msgid: int) -> datetime:
    """
    Read date and time from GRIB message.


    Arguments:
    ----------
    msgid : int
        ecCodes message handle.

    Returns:
    --------
    datetime
        Date and time of the GRIB message in Python datetime format.
    """
    year = int(ecc.codes_get(msgid, 'year'))
    month = int(ecc.codes_get(msgid, 'month'))
    day = int(ecc.codes_get(msgid, 'day'))
    hour = int(ecc.codes_get(msgid, 'hour'))
    minute = int(ecc.codes_get(msgid, 'minute'))
    second = int(ecc.codes_get(msgid, 'second'))
    ecc.codes_set(msgid, 'stepUnits', 'h')
    step = int(ecc.codes_get(msgid, 'step'))
    # step_units = ecc.codes_get(msgid, 'stepUnits')  # Not used

    start_date = datetime(
        year=year, month=month, day=day, hour=hour, minute=minute, second=second
    )
    return start_date + timedelta(hours=step)