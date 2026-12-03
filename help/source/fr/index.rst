ElevationProfile
================

*English version:* `documentation in English <../en/index.html>`_

**ElevationProfile** est un plugin pour **QGIS Server** qui calcule des **profils
altimétriques** le long d'une ligne, à partir des couches d'altitude d'un projet QGIS et du
modèle mondial **Copernicus GLO-30**, lu en ligne.

Il ajoute à QGIS Server un service ``PROFILE`` avec deux requêtes :

* **GetElevationLayers** : la liste des couches d'altitude du projet que l'utilisateur peut
  lire, avec leur symbologie de profil ;
* **GetElevationProfile** : le profil d'une ou de plusieurs couches le long d'une polyligne,
  toutes échantillonnées aux mêmes points.

.. figure:: ../_static/img/architecture_full_fr.png
   :alt: Le service PROFILE dans QGIS Server, appelé par Lizmap ou par une autre application
   :width: 100%

   Le service PROFILE dans QGIS Server, appelé par Lizmap ou par une autre application.

Le plugin :

* reprend les **propriétés d'élévation** des couches définies dans QGIS Desktop (bande,
  échelle et décalage Z, représentation et couleurs du profil) ;
* respecte les **droits des couches** de QGIS Server (par exemple ceux de Lizmap) et les
  couches exclues de la publication WMS ;
* fonctionne avec **QGIS Server 3.34 à 4.x** (Qt5 et Qt6).

C'est un plugin serveur : il n'ajoute rien à QGIS Desktop. Il a été écrit pour
**Lizmap Web Client**, mais il peut servir à n'importe quel WebSIG qui s'appuie sur QGIS
Server.

Pourquoi ce plugin ?
--------------------

* **Pas d'import en base** : les MNT sont lus directement dans le projet QGIS, dans leur format
  d'origine (GeoTIFF, COG, VRT, tout raster GDAL). Pas de ``raster2pgsql``, pas de tables raster
  PostGIS, pas de fonctions SQL.
* **Les réglages de QGIS Desktop** : bande, échelle et décalage Z, représentation et couleurs du
  profil sont repris des propriétés d'élévation des couches.
* **Plusieurs MNT comparés** aux mêmes points, au pas du MNT le plus fin, plus **Copernicus
  GLO-30** dans le monde entier, sans compte ni clé d'API.
* **Des polylignes** d'autant de sommets que nécessaire, avec des distances exactes (planes ou
  ellipsoïdales).
* **Les droits** de QGIS Server et de Lizmap s'appliquent ; les couches exclues du WMS ne sont
  jamais exposées.
* **Une API simple** (deux requêtes, JSON), utilisable par Lizmap comme par tout autre WebSIG,
  avec QGIS Server 3.34 à 4.x.

Par où commencer ?
------------------

* Installer le plugin : :doc:`installation`.
* Préparer un projet QGIS : :doc:`qgis_project`.
* L'utiliser avec Lizmap : :doc:`lizmap`.
* L'utiliser avec une autre application : :doc:`webgis`.
* Le détail des requêtes et des réponses : :doc:`api`.

.. toctree::
   :caption: Prise en main
   :hidden:

   installation
   qgis_project
   configuration

.. toctree::
   :caption: Utilisation
   :hidden:

   lizmap
   webgis
   api

.. toctree::
   :caption: Pour aller plus loin
   :hidden:

   security
   copernicus

.. toctree::
   :caption: Aide
   :hidden:

   faq
   changelog
