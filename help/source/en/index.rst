ElevationProfile
================

*Version française :* `documentation en français <../fr/index.html>`_

**ElevationProfile** is a **QGIS Server** plugin computing **elevation profiles** along a
line, from the elevation layers of a QGIS project and from the worldwide **Copernicus
GLO-30** model, read online.

It adds a ``PROFILE`` service to QGIS Server, with two requests:

* **GetElevationLayers**: the elevation layers of the project the user may read, with their
  profile symbology;
* **GetElevationProfile**: the profile of one or several layers along a polyline, all
  sampled at the same points.

.. figure:: ../_static/img/architecture_full_en.png
   :alt: The PROFILE service in QGIS Server, called by Lizmap or by another application
   :width: 100%

   The PROFILE service in QGIS Server, called by Lizmap or by another application.

The plugin:

* uses the **elevation properties** of the layers set in QGIS Desktop (band, Z scale and
  offset, profile representation and colours);
* follows the **layer rights** of QGIS Server (e.g. those of Lizmap) and the layers excluded
  from the WMS publication;
* works with **QGIS Server 3.34 to 4.x** (Qt5 and Qt6).

It is a server plugin: it adds nothing to QGIS Desktop. It was written for **Lizmap Web
Client**, but any WebGIS built on QGIS Server can use it.

Where to start?
---------------

* What the tool brings: :doc:`why`.
* What the tool brings: :doc:`why`.
* Install the plugin: :doc:`installation`.
* Prepare a QGIS project: :doc:`qgis_project`.
* Use it with Lizmap: :doc:`lizmap`.
* Use it with another application: :doc:`webgis`.
* Using the profile tool: :doc:`quickstart`, :doc:`panel`, :doc:`graph`, :doc:`lines`.
* Using the profile tool: :doc:`quickstart`, :doc:`panel`, :doc:`graph`, :doc:`lines`.
* The details of the requests and answers: :doc:`api`.

.. toctree::
   :caption: Getting started
   :hidden:

   why
   installation
   qgis_project
   configuration

.. toctree::
   :caption: The profile tool
   :hidden:

   quickstart
   panel
   graph
   lines

.. toctree::
   :caption: The profile tool
   :hidden:

   quickstart
   panel
   graph
   lines

.. toctree::
   :caption: Usage
   :hidden:

   lizmap
   webgis
   api

.. toctree::
   :caption: Going further
   :hidden:

   security
   copernicus

.. toctree::
   :caption: Help
   :hidden:

   faq
   changelog
