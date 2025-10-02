Standard Compliance Checker
===========================

The Standard Compliance Checker checks the correctness of various GRIB keys in the data.

How it works
------------


General keys
____________

Some basic general keys are defined in the `standard_compliance_checker.py` file  itself. This keys must have the same value for all the ClimateDT data.

Currently, this are the general keys that are checked:

.. literalinclude:: ../../gsv/dqc/standard_compliance_checker.py
    :language: python
    :start-after: STD_KEYS = {
    :end-before: }

This keys are defined in the ``STD_KEYS`` class variable in the ``StandardComplianceChecker`` class.

Parameter dependent keys
________________________

In addition to those keys, variable-dependent keys are also checked. These keys are taken from the ecCodes definitions. Examples of parameter dependent keys are:

 - ``discipline``
 - ``parameterCategory``
 - ``parameterNumber``
 - ``typeOfFirstFixedSurface``
 - ``typeOfStatisticalProcessing``

Errors that can be detected
---------------------------

GRIB value not matching reference value
_______________________________________

The Standard Compliance Checker will detect any missmatch between the reference key/value pairs and the actual metadata in the GRIB message.

The error message should look like this:

.. code-block:: text

    FAILED Standard Compliance checker for profile <profile>. Standard Compliance: Missmatch between obtained and expected <key> value: <grib_value> was obtanied, but <ref_value> was expected.
