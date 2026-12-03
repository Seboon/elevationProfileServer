Historique des versions
=======================

1.0.0 (2026-12-03)
------------------

* Première version publique, compatible avec QGIS Server 3.34 à 4.x (Qt5 et Qt6).
* Service ``PROFILE`` : ``GetElevationLayers`` et ``GetElevationProfile``.
* Couches d'altitude : les rasters déclarés comme surfaces d'élévation dans QGIS (bande,
  échelle et décalage Z, représentation et couleurs du profil), dans l'ordre de l'arbre des
  couches avec leurs groupes.
* Profils de plusieurs couches aux mêmes points, paramètre ``SAMPLES``, ``CRS`` facultatif,
  distances en mètres.
* Droits des couches par les filtres de contrôle d'accès de QGIS Server (par exemple
  ``lizmap_server``) ; les couches exclues de la publication WMS ne sont jamais exposées.
* Source en ligne Copernicus DEM GLO-30, avec un cache disque partagé.
* Ancien format de requête (``LAYER=nom``) toujours accepté.
