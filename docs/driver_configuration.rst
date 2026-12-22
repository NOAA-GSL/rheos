Driver configuration
====================

.. contents:: On this page
   :local:
   :depth: 1

This page describes the configuration options supported by the public driver classes. The tables are rendered from the JSON Schema files used to define those options.

An *object* value matching ``urn:uwtools:<name>`` refers to ``<name>.jsonschema`` `here <https://github.com/ufs-community/uwtools/tree/main/src/uwtools/resources/jsonschema>`_.

.. _data-driver-configuration:

Data driver
-----------

The ``data`` configuration block supports the following options:

.. jsonschema:: ../src/rheos/drivers/data.jsonschema#/properties/data

.. _mpas-driver-configuration:

MPAS driver
-----------

The ``mpas`` configuration block supports the following options:

.. jsonschema:: ../src/rheos/drivers/mpas.jsonschema#/properties/mpas

.. _mpas-init-driver-configuration:

MPASInit driver
---------------

The ``mpas_init`` configuration block supports the following options:

.. jsonschema:: ../src/rheos/drivers/mpas_init.jsonschema#/properties/mpas_init

.. _ungrib-driver-configuration:

Ungrib driver
-------------

The ``ungrib`` configuration block supports the following options:

.. jsonschema:: ../src/rheos/drivers/ungrib.jsonschema#/properties/ungrib
