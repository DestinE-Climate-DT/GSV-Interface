.. _gsv_request_syntax_file:

GSV Request Syntax
==================

The data is accessed with the GSV Interface via the **GSV Requests**. These requests follow a similar syntax to the ones used by the ECMWF MARS system.

Requesting data with GSVRetriever 
---------------------------------

The main class to handle the data requests is the ``GSVRetriever``. This class needs to be initialized first, and then can be used to retrieve data passing a GSV request.

The syntax for the data request is the following:

.. code-block:: python

    from gsv.retriever import GSVRetriever
    gsv = GSVRetriever()
    gsv.request_data(request)

Here request can be two different types of objects: a Python ``dict`` or a path to a ``yaml`` file.

Requesting with YAML file
_________________________

The easiest way of passing a GSV request is through a YAML file. The YAML file must contain all the MARS keys needed to access the data.

An example of a YAML file for production data is:

.. literalinclude:: ../../request_example.yaml
    :language: yaml

This file then is parsed to the GSV Interface with the following syntax:

.. code-block:: python

    from gsv.retriever import GSVRetriever
    gsv = GSVRetriever()
    gsv.request_data("request.yaml")


Requesting with Python dict
___________________________

The ``GSVRetriever`` accepts also a Python dictionary as input. The dictionary must contain all the MARS keys needed to access the data.

An example of this would be:

.. code-block:: python

    from gsv.retriever import GSVRetriever
    gsv = GSVRetriever()
    request = {
        "class": "d1",
        "dataset": "climate-dt",
        "experiment": "ssp3-7.0",
        "activity": "scenariomip",
        "model": "ifs-nemo",
        "generation": "1",
        "realization": "1",
        "stream": "clte",
        "type": "fc",
        "resolution": "high",
        "expver": "0001",
        "levtype": "sfc",
        "param": ["10u", "10v", "2t", "2d"],
        "date": "20210101/to/20210103",
        "time": "0000/to/2300/by/0100",
    }
    gsv.request_data(request)

The set of keys that have to be specified in order to retrieve data from FDB are called the **MARS keys**. The exact set of MARS keys needed will depend on the dataset. These keys are defined in the **FDB schema** file.

For **ClimateDT data** the set of keys is: ``class``, ``dataset``, ``experiment``, ``activity``, ``model``, ``expver``, ``generation``, ``realization``, ``stream``, ``type``, ``resolution``, ``levtype``, ``levelist`` (optional), ``param``, ``date``, ``time``.

Format of requests
------------------
Data requests through ``pyfdb`` require very specific formats on the requested keys. However, ``gsv`` provides some preprocessing on the requests to enable users to make requests with a more user-friendly input.

This request processing is done in the module [**requests**](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/blob/main/gsv/requests).

Request param
_____________

The ``param`` key refers to the GRIB parameter (variable). These parameters can be asked specifying the **short name** or **GRIB2 code number**. Short names are internally converted to GRIB2 code numbers before parsing to ``pyfdb``.

**Short names** must be parsed as strings. Strings with at least one letter [a-z, A-Z] are interpreted as short names. **GRIB2 codes** can be parsed either as integers or strings. Strings with no letters are interpreted as GRIB2 codes. It is possible to **mix short names and GRIB2 codes** in the same request.

Some valid ``param`` examples:

.. code-block:: yaml

    param: 167  # Integer value for GRIB2 code
    param: "2t"  # String for short name
    param: 2t  # This is also a string in YAML
    param: [165, 166]  # Two variables as GRIB2 codes
    param: ["u10", "v10"]  # Two variables as short names
    param: ["u10", 166]  # List with GRIB2 codes and short names mixed

For more info on requesting params check: [Requesting variables using shortname](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/wikis/Requesting-variables-using-shortname)

Request dates
_____________
Dates are represented with eight digit numbers with format ``YYYYMMDD``. If needed, months and days must be **padded with zeros** to satisfy that format. This is intended to avoid ambiguous dates as ``2005111`` which could be interpreted as ``2005-1-11`` or ``2005-11-1``.

There are two ways of to request a set of dates: **explicit dates** and **implicit dates**. 

With **explicit dates**, all dates are explicitly parsed as a list of dates. This dates can be either strings or integers (providing they have a length of 8 digits/characters).

With **implicit dates** a string based on MARS syntax is used to specify a range of dates:

 - ``YYYYMMDD/to/YYYYMMDD`` can be used to request all dates in a given range.
 - ``YYYYMMDD/to/YYYYMMDD/by/N`` can be used to request dates in a given range with a step of ``N`` days.

Some valid ``date`` examples:

.. code-block:: yaml

    date: 20050401  # Single date as 8-digit integer
    date: "20050401"  # Single date as 8-character string
    date: [20050401, "20050402"]  # Explicit set of dates
    date: "20050401/to/20050405"  # Implicit range of dates with default step of 1 day
    date: "20050401/to/20050405/by/2"  # Implicit range of dates with custom step

Request times
_____________

Times are represented with four digit numbers with format ``hhmm``. If needed, hours and minutes must be **padded with zeros** to satisfy that format. This is intended to avoid ambiguous times as ``130`` which could be interpreted as ``01:30`` or ``13:00``.

There are two ways to request a set of times: **explicit times** and **implicit times**.

With **explicit times**, all times are explicitly parsed as a list of times. These times must be strings of four characters. Although parsing times as integers is possible in some cases, it is highly discouraged as three digit integers like ``600`` will cause errors in pyfdb.

With **implicit times** a string based on MARS syntax is used to specify a range of times:

 - ``hhmm/to/hhmm`` can be used to request times in a given range with a default timestep of 1 hour.
 - ``hhmm/to/hhmm/by/hhmm`` can be used to request times in a given range with a timestep of ``hh`` hours and ``mm`` minutes.

Some valid ``time`` examples:

.. code-block:: yaml

    time: "1200"  # Single time as 4-character string
    time: ["0000", "0600", "1200", "1800"]  # Explicit set of times
    time: "0000/to/2300"  # Implicit range of dates with default timestep of 1 hour
    time: "0000/to/2300/by/6"  # Implicit range of dates with custom timestep


Request levtype and levelist
____________________________

The vertical dimension is requested through the `levtype` and `levelist` keys.

The ``levtype`` key can have one of two values: ``sfc`` or ``pl`` (for "surface" and "pressure levels", respectively). ``levtype`` must be parsed as a string. **Asking for both sfc and pl in the same request is not supported**.

If ``levtype`` is ``sfc`` or ``o2d``, ``levelist`` key cannot be present in the request.

If ``levtype`` is ``pl``, ``o3d``, ``hl`` or ``sol``, ``levelist`` key must be specified in the request.  A single level can be requested parsing a single number identifying level. 

Depending on the type of level, levels can represent pressure levels (in hPa) or model level numbers. The number can be **parsed both as string or as integer**. A set of levels can be parsed as a list of levels.

**Note:** implicit levelist request is not supported. This is intended as pressure levels are not equally spaced, and therefore, it is not straightforward to see how many levels an implicit request makes reference to. 

Some valid ``levelist`` values for ``levtype: pl``:

.. code-block:: yaml

    levelist: 1000  # Single level parsed as integer
    levelist: "1000"  # Single level parsed as str
    levelist: [500, 1000]  # Set of levels as int
    levleist: ["500", "1000"]  # Set of levels as str
    levelist: ["500", 1000]  # Set of levels mixing str and int


Request step
____________

Some pre-production datasets are encoded in "step format". This means that the ``date`` and ``time`` keys are fixed to the start date of the simulation, and that the valid time is encoded with the ``step`` key, representing the number of hours since the start date.

The `step` key can also be requested with implicit or explicit 

```
step: [0, 12, 24, 36, 48]  # Explicit step request
step: 0/to/48/by/12  # Implicit step request
```

Post-processing request
-----------------------
The ``gsv`` allows for some post-processing on the requested data. The post-processing parameters are also parsed in the same request (``dict`` or ``yaml``).

Currently the unique supported post-processing feature is interpolation to lon/lat.

Interpolation
_____________

Two keys define the interpolation: ``grid`` and ``method``

The ``grid`` key indicates the target grid resolution in degrees. A list of two float numbers is expected. Alternatively, a MARS-like string of format ``deg/deg`` can be used.

Some valid ``grid`` examples are:
```
grid: [0.1, 0.1]
grid: "0.1/0.1"
```

The ``method`` key indicates the interpolation method used. It can take one of two possible values: ``nn`` (for "nearest neighbor") or ``con`` (for "first order conservative").

```
method: nn  # Nearest neighbor
method: con  # First-order conservative
```

The ``method`` key is optional, if none is provided, the interpolation is done with ``nn``.

If no ``grid`` is specified, no interpolation is performed.

Area selection
______________

It is possible to crop a rectangular area of the requested data. This is done with the ``area`` keyword. Due to current limitations of `gsv`, only data that has been interpolated to ``lonlat`` with ``gsv`` can be cropped.

For more information about how to select rectangular areas check: [Area selection](https://earth.bsc.es/gitlab/digital-twins/de_340/gsv_interface/-/wikis/Area-selection)

Reading derived variables
-------------------------

Since ``gsv/v2.9.0`` it is possible to request derived variables. These are variables that are not directly stored in the database, but can be calculated from the stored variables. The derived variables are calculated on-the-fly during the request.

The default recipes for the derived variables are defined in [derived_variables.yaml](https://earth.bsc.es/gitlab/digital-twins/de_340-2/gsv_interface/-/blob/main/gsv/derived/derived_variables.yaml).


If some variable in the derived_variables.yaml is requested, the GSV Interface will, by default, look for the components and calcualte the variable.

Disabling derived variables
___________________________

It possible to disable the calculation of derived variables by setting the ``process_derived_variables`` key to ``False`` in the gsv request:

.. code-block:: yaml

    from gsv.retriever import GSVRetriever
    gsv = GSVRetriever()
    gsv.request_data(request, process_derived_variables=False)

This will completely omit the ``derived_variables.yaml`` file and treat all variables if they should be store in the database.

User defined derived variables
______________________________

(expand on this)