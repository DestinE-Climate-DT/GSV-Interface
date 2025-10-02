Spatial Completeness Checker
============================

The Spatial Completeness Checker checks the presence or absence of masked values at the ocean.

How it works
------------

Masked values are represented in GRIB with the ``bitMapIndicator`` key. This key can have the following values (check `ecCodes code table 6.0 <https://codes.ecmwf.int/grib/format/grib2/ctables/6/0/>`_):

 - **0**:	A bit map applies to this product and is specified in this Section
 - **1**:	A bit map pre-determined by the originating/generating centre applies to this product and is not specified in this Section
 - **254**:	A bit map defined previously in the same GRIB message applies to this product
 - **255**:	A bit map does not apply to this product

For climateDT data, we wexpect ``bitMapIndicator`` to be **255 for atmospheric variables** and **0 for oceanic variables**.

Atmospheric and oceanic variables are distinguished by the ``levtype`` MARS key:

 - **Atmospheric** if ``levtype`` equals: ``sfc``, ``pl``, ``hl`` or ``sol``.
 - **Oceanic** if ``levtype`` equals: ``o2d`` or ``o3d``.


Errors that can be detected
---------------------------

Unexpected masked values in atmospheric variables
_________________________________________________

If any cell is masked in for an atmospheric variable, the Spatial Completeness Checker will raise an error.

The error message should look like this:

.. code-block:: text

    FAILED Spatial Completeness Checker for profile <profile>. Spatial Completeness: Unexpected value for bitMapIndicator 0 for atmospheric variable. Atmospheric variables should have bitMapIndicator=255 (no bitMap present).


No mask present in oceanic variables
____________________________________

Oceanic varaibles should have the land regions masked. If no mask is present, the Spatial Completeness Checker will raise an error.

**Note: the Spatial Completeness Checker does not check the correctness of the mask, only its presence. Future releases may contain this feature.**

The error message should look like this:

.. code-block:: text

    FAILED Spatial Completeness Checker for profile <profile>. Spatial Completeness: Unexpected value for bitMapIndicator 255 for oceanic variable. Oceanic variables should have bitMapIndicator=0 (bitMap present and specified in section 6).
