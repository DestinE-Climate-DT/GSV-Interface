#module load ...
#export ...

python << EOF

import cdsapi

...

EOF

grib_set -s edition=2 $in.grb $out.grb

cdo remapcon,rXxY out.grb out2.grb

fdb-write out2.grb
