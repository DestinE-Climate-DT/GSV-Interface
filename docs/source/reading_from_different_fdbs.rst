Reading from different FDBs
===========================

ClimateDT data can be stored in different places. The GSV Interface can access data from different FDBs. This is achieved by setting the ``FDB_HOME`` environment variable.

In general, the ClimateDT data can be found in three different locations:

 - **Production HPC FDB**: This is where the data from the production and research experiments is stored for a short period of time, before it is transferred to the DataBridge. There is one FDB instance per HPC system (Lumi and Marenostrum5).
 - **Production Databridge FDB**: This is a long-term storage for the production and research data. Periodically, data is transferred from the Production HPC FDB to the Production Databridge FDB. Some data reduction policy may be applied to the data before it is transferred to the bridge. There is one Databridge FDB instance per HPC system (Lumi and Marenostrum5).
 - **Local HPC FDBs**: This are extra FDB instances in the HPC systems, used for testing purposes. Each testing experiment has its own FDB instance in the HPC machine. There can be as many FDB instances as needed.

Reading from Production HPC FDB
-------------------------------

To read data from the Production HPC FDB, the ``FDB_HOME`` environment variable must be set to the path of the production FDB. This paths will depend on the HPC system.

In Lumi:

.. code-block:: bash

    export FDB_HOME=/appl/local/destine

In Marenostrum5:

.. code-block:: bash

    export FDB_HOME=/gpfs/projects/ehpc01/dte/fdb

Two kinds of experiments can be found in the production FDB:

 - ``production``: Main experiments. All production data is tagged with an ``expver`` of ``"0001"``.
 - ``research``: Research experiments. Research experiment have an alphanumeric ``expver`` matching the Autosubmit EXPID of the experiment that generated the data.


Reading from Databridge FDB
---------------------------
To read data from the Databridge FDB, the ``FDB_HOME`` environment variable must be set to the path of the databridge FDB. This paths will depend on the HPC system.

The databridge from **Lumi** can only be accessed from the **Lumi** HPC system, by users with access to the CliamteDT project. The ``FDB_HOME`` environment variable must be set to the path of the databridge FDB:

.. code-block:: bash

    export FDB_HOME=/appl/local/destine

The databridge from **Marenostrum5** cannot be directly accessed from the HPC system, due to security policies. Instead, the data must be accessed through the `datamover` machine (only available for developers). The ``FDB_HOME`` environment variable must be set to the path of the databridge FDB on the datamover machine:

.. code-block:: bash

    export FDB_HOME=/staging/service/databridge

Only ``production`` experiments are transfered to the databridge. These will always contain an ``expver`` of ``"0001"``. Research experiments are not transferred to the databridge, but they can be accessed from the Production HPC FDB as described above.

Reading from local FDBs
-----------------------

To read from local FDBs the only change is to set the ``FDB_HOME`` environment variable to the path of the local FDB. This paths can really be anywhere, but for experiments that ran with the ClimateDT workflw, they are stored in a directory with a common pattern. This pattern depends on the HPC machine.

In Lumi:

.. code-block:: bash

    export FDB_HOME=/scratch/project_465000454/experiments/<expid>/fdb

In Marenostrum5:

    export FDB_HOME=/gpfs/scratch/ehpc01/experiments/<expid>/fdb

Where ``<expid>`` is the Autosubmit EXPID of the experiment that generated the data. The ``expver`` of the data in these FDBs will, in general, match the EXPID of the experiment that generated the data.
