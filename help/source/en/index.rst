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

Why this plugin?
----------------

* **No database import**: the DEMs are read directly from the QGIS project, in their original
  format (GeoTIFF, COG, VRT, any GDAL raster). No ``raster2pgsql``, no PostGIS raster tables, no
  SQL functions.
* **The settings of QGIS Desktop**: band, Z scale and offset, profile representation and colours
  come from the elevation properties of the layers.
* **Several DEMs compared** at the same points, at the step of the finest DEM, plus **Copernicus
  GLO-30** worldwide, with no account nor API key.
* **Polylines** with as many vertices as needed, with exact distances (planar or ellipsoidal).
* **The rights** of QGIS Server and Lizmap apply; the layers excluded from the WMS are never
  exposed.
* **A simple API** (two requests, JSON), usable by Lizmap as by any other WebGIS, with QGIS
  Server 3.34 to 4.x.

Where to start?
---------------

* Install the plugin: :doc:`installation`.
* Prepare a QGIS project: :doc:`qgis_project`.
* Use it with Lizmap: :doc:`lizmap`.
* Use it with another application: :doc:`webgis`.
* The details of the requests and answers: :doc:`api`.

.. toctree::
   :caption: Getting started
   :hidden:

   installation
   qgis_project
   configuration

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
