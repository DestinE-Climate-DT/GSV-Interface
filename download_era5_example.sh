#!/bin/bash

# This script will download some GRIB file from CDS
# using cdsapi and upload it to MareNostrum4
# This script cannot be executed in MN4 since there is no
# outwards internet connection to download data from CDS

module load cdsapi/0.2.3-foss-2015a-Python-3.7.3


# Download file with cdsapi
python << EOF

import cdsapi

c = cdsapi.Client()

c.retrieve(
    'reanalysis-era5-single-levels',
    {
        'product_type': 'reanalysis',
        'format': 'grib',
        'variable': [
            '2m_temperature',
        ],
        'year': '2001',
        'month': '01',
        'day': [
            '01', '02', '03',
            '04', '05',
        ],
        'time': [
            '00:00', '01:00', '02:00',
            '03:00', '04:00', '05:00',
            '06:00', '07:00', '08:00',
            '09:00', '10:00', '11:00',
            '12:00', '13:00', '14:00',
            '15:00', '16:00', '17:00',
            '18:00', '19:00', '20:00',
            '21:00', '22:00', '23:00',
        ],
    },
    'era5_t2m.grib')

EOF

# Copy GRIB file to MareNostrum4
MN4_USER=dese28006
scp era5_t2m.grib $MN4_USER@mn1.bsc.es:.
