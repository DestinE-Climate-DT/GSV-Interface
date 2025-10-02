Data Availability Checker
=========================

The Data Availability Checker ensures that all the expected data is available in the FDB.

The expected data is defined in the DQC profiles. When run within the workflow, the profiles will be automatically generated based on the Data Portfolio repository.

Note: this check cannot be disabled through the API.

How it works
------------

The ``GSVRetriever`` contains a ``check_messages_in_fdb`` ensures that all messages in a given request are available in the FDB.

Errors that can be detected
---------------------------

Missing data in the FDB
_______________________

The Data Availability Checker will detect any message that is not in the FDB. This is typically due to a variable or level not being outputed for some reason. 

The error message should look like this:

.. code-block:: text

    FAILED Data Availability Checker for profile <profile_name>. Some messages are not available in FDB and request cannot be fulfilled. <n_expected_messages> were requested in request <request> but only <n_gsv_messages> were found on FDB.


Data available in fdb-list but not readable with fdb-read
_________________________________________________________

The Data Availability Checker will ensure that all the messages in the FDB are readable. This is very uncommon but it can happen due to missconfiguration on the fdb writing stage.

The error message should look like this:

.. code-block:: text

    FAILED Data Availability Checker for profile <profile_name>. <n_requested_messages> were detected by fdb-list but only <n_checked_messages> were retrieved by fdb-read.