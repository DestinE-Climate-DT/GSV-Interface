#!/bin/bash

# This script contains an example of the processing pipeline of a GRIB
# file before write it in FDB.
# The script is intended to be executed on MN4. The FDB used is fdb-test (the same used by applications to test GSV interface)
# An input filename must be provided as argument.

# Load modules
module purge
module load mkl gcc/8.1.0 openmpi/4.0.2 python/3.10.2 hdf5/1.10.1-ts netcdf/4.6.1 eccodes/2.22.1-gcc-openmpi cmake/3.23.2 lapack/3.8.0 ecbuild/3.7.0 openblas/0.3.6 eckit/1.20.2 metkit/1.9.2 fdb/5.10.8 multio
module load intel/2017.4 udunits/2.2.25
module load CDO/1.9.3

# Config FDB5
export FDB5_CONFIG_FILE=/gpfs/scratch/dese28/dese28006/fdb-test/config.yaml

# Input filename
FILE_IN=$1

# Convert to GRIB2
grib_set -s edition=2 $FILE_IN tmp.grb

# Remap to r5000x2500
cdo remapbil,r5000x2500 tmp.grb output.grb

# Write to FDB
fdb-write output.grb

# Clean files
rm tmp.grb
rm output.grb
