Introduction
============

About the GSV Interface
-----------------------

The GSV Interface is the tool developed within Destination Earth to access and read Climate DT data.

**GSV** stands for **Generic State Vector**, which refers to the common format used to store data comming from different model. The GSV Interface is a library that provides a set of functions to access the data stored in GSV files.

The GSV Interface is written in Python. It has been developed in the **Barcelona Supercomputing Center (BSC-CNS)**.

The source code is hosted in the `BSC Gitlab repository <https://earth.bsc.es/gitlab/digital-twins/de_340-2/gsv_interface/>`_.

For contacting the developers: iker.gonzalez@bsc.es

Installation
------------

Using preinstalled ClimateDT containers (recommended for internal users)
________________________________________________________________________

Users **internal to ClimateDT** can directly use the ClimateDT containers deployed in the HPC system to use the GSV Interface. The containers have preinstalled all the requirements and a specific version of the GSV Interface.

The containers can be found in the following paths:

In Lumi:

.. code-block:: bash

    /project/project_465000454/containers/gsv

In Marenostrum5:

.. code-block:: bash

    /gpfs/projects/ehpc01/containers/gsv

The containers follow the following naming convention:

.. code-block:: bash

    gsv_<version>.sif


In order to be able to read data from the containers, some paths need to be binded when launching the containers. For a quick start, the following coomands can be used:

In Lumi:

.. code-block:: bash

    Not available in maintenance

In Marenostrum5:

.. code-block:: bash

    module load singularity
    singularity exec \
        --bind /gpfs/projects/ehpc01 \
        --bind /gpfs/scratch/ehpc01 \
        --env FDB_HOME=/gpfs/projects/ehpc01/dte/fdb \
        -c \
        /gpfs/projects/ehpc01/containers/gsv/gsv_2.6.0.sif \
        bash

With this command, the container will be launched interactively and the user will still have access to the needed files in the HPC.

Installing with pip (recommended for external users)
____________________________________________________

The GSV Interface can be installed using pip. The command to install the GSV Interface is:

.. code-block:: bash

    pip install gsv-interface

(extend on dependencies like ecCodes, eckit, metkit, fdb, cdo...)


Installing from source
______________________

(expand on this)

Requesting data with GSVRetriever
---------------------------------

Basic request example
_____________________

The ``GSVRetriever`` is the main entrypoint to request data from ClimateDT. It provides a simple syntax to request data:

.. code-block:: python

    from gsv.retriever import GSVRetriever
    gsv = GSVRetriever()
    gsv.request_data("request.yaml")

This will return a ``xarray.Dataset`` object with the defined in the ``request.yaml`` file.

The ``request.yaml`` file must contain all the MARS keys needed to access the data. An example of a YAML file for production data is:

.. code-block:: yaml

    class: d1
    dataset: climate-dt
    experiment: ssp3-7.0
    activity: scenariomip
    model: ifs-fesom
    generation: 1
    realization: 1
    stream: clte
    type: fc
    resolution: high
    expver: "0001"
    levtype: sfc
    param: [10u, 10v, 2t]
    date: 20200101/to/20200105
    time: 0000/to/2300/by/0600

It is also possible to pass directy the content of the request to the ``GSVRetriever`` as a dictionary:

.. code-block:: python

    from gsv.retriever import GSVRetriever
    gsv = GSVRetriever()
    request = {
        "class": "d1",
        "dataset": "climate-dt",
        "experiment": "ssp3-7.0",
        "activity": "scenariomip",
        "model": "ifs-fesom",
        "generation": "1",
        "realization": "1",
        "stream": "clte",
        "type": "fc",
        "resolution": "high",
        "expver": "0001",
        "levtype": "sfc",
        "param": ["10u", "10v", "2t"],
        "date": "20200101/to/20200105",
        "time": "0000/to/2300/by/0600",
    }
    gsv.request_data(request)

For more information on the request syntax, see :ref:`gsv_request_syntax_file`.

Requesting interpolation
_________________________

Appart from the MARS keys needed to access the data, the ``request.yaml`` file can also contain the information needed to interpolate the data. This is done by adding the ``grid`` and ``method`` keys.

An example of this would be:

.. code-block:: yaml

    class: d1
    dataset: climate-dt
    experiment: ssp3-7.0
    activity: scenariomip
    model: ifs-fesom
    generation: 1
    realization: 1
    stream: clte
    type: fc
    resolution: high
    expver: "0001"
    levtype: sfc
    param: [10u, 10v, 2t]
    date: 20200101/to/20200105
    time: 0000/to/2300/by/0600
    grid: 0.1/0.1
    method: nn