Spatial Consistency Checker
===========================

The Spatial Consistency Checker checks the spatial metadata such as the grid type, the grid resolution, etc.

How it works
------------

Each grid contains its own set of GRIB keys that need to be checked. Those keys are predefined in ``gsv/dqc/profiles/grids``.

The name of the grid that needs to be checked is defined in the DQC profiles.

For example, the productio data at highest resolution is expected to be in **HEALPix H1024 nested** grid. The keys that are checked in this case are:

.. literalinclude:: ../../gsv/dqc/profiles/grids/healpix_1024_nest.yaml
    :language: yaml

Errors that can be detected
---------------------------

Bla bla bla