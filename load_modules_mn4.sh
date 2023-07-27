#!/bin/bash

# Load modules
module purge
module load mkl gcc/8.1.0 openmpi/4.0.2 python/3.10.2 hdf5/1.10.1-ts netcdf/4.6.1 eccodes/2.22.1-gcc-openmpi cmake/3.23.2 lapack/3.8.0 ecbuild/3.7.0 openblas/0.3.6 eckit/1.20.2 metkit/1.9.2 fdb/5.11.17 multio
module load intel udunits
module load CDO

# Extra workaround for MN4 modules
export PATH=/apps/FDB/5.11.17/GCC/OPENMPI/bin:$PATH
export LD_LIBRARY_PATH=/apps/FDB/5.11.17/GCC/OPENMPI/lib64:$LD_LIBRARY_PATH

# Config FDB5
export FDB5_CONFIG_FILE=/gpfs/scratch/dese28/dese28006/fdb-long/config.yaml

# GSV Config
export GSV_WEIGHTS_PATH=/gpfs/scratch/dese28/dese28006/gsv_weights
export GSV_TEST_FILES=/gpfs/scratch/dese28/dese28006/gsv_test_files
export GRID_DEFINITION_PATH=/gpfs/scratch/dese28/dese28006/grid_definitions
