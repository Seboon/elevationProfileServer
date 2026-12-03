Changelog
=========

1.0.0 (2026-12-03)
------------------

* First public release, compatible with QGIS Server 3.34 to 4.x (Qt5 and Qt6).
* ``PROFILE`` service: ``GetElevationLayers`` and ``GetElevationProfile``.
* Elevation layers: the rasters declared as elevation surfaces in QGIS (band, Z scale and
  offset, profile representation and colours), in the order of the layer tree with their
  groups.
* Multi-layer profiles at the same points, ``SAMPLES`` parameter, optional ``CRS``,
  distances in metres.
* Layer rights through the QGIS Server access control filters (e.g. ``lizmap_server``); the
  layers excluded from the WMS publication are never exposed.
* Online source Copernicus DEM GLO-30, with a shared disk cache.
* Original request format (``LAYER=name``) still accepted.
