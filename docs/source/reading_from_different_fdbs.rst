Reading from different FDBs
===========================

ClimateDT data can be stored in different places. The GSV Interface can access data from different FDBs. This is achieved by setting the ``FDB_HOME`` environment variable.

In general, the ClimateDT data can be found in three different locations:

 - **Production HPC FDB**: This is where the data from the production and research experiments is stored for a short period of time, before it is transferred to the DataBridge.
 - **Production Databridge FDB**: This is a long-term storage for the production and research data. Periodically, data is transferred from the Production HPC FDB to the Production Databridge FDB. Some data reduction policy may be applied to the data before it is transferred to the bridge.
 - **Local HPC FDBs**: This are extra FDB instances in the HPC systems, used for testing purposes. Each testing experiment has its own FDB instance in the HPC machine.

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

 - ``production``: Main experiments. All production data is tagged with an ``expver`` of ``"0001"``
 - ``research``: Research experiments. Research experiment have an alphanumeric ``expver`` matching the Autosubmit EXPID of the experiment that generated the data.


Reading from Databridge FDB
---------------------------

(expand on this)

Reading from local FDBs
-----------------------

(expand on this)