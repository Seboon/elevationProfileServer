Avec une autre application
==========================

Le plugin est un plugin QGIS Server standard : toute application qui peut envoyer une
requête HTTP à QGIS Server peut l'utiliser (OpenLayers, Leaflet, MapLibre, une application
mobile, un script…).

Premières requêtes
------------------

QGIS Server a besoin du projet, avec ``MAP=`` (sauf s'il est fixé par
``QGIS_PROJECT_FILE``) :

.. code-block:: bash

   # Couches d'altitude du projet
   curl "https://exemple.org/qgis/?MAP=/srv/projets/site.qgs&SERVICE=PROFILE&REQUEST=GetElevationLayers"

   # Profil le long d'une ligne de deux segments, en Lambert-93, sur deux couches
   curl "https://exemple.org/qgis/?MAP=/srv/projets/site.qgs&SERVICE=PROFILE&REQUEST=GetElevationProfile&LAYERS=mnt_d609de4c,copernicus_glo30&CRS=EPSG:2154&GEOMETRY=652000,6862000;653500,6862000;654000,6863000"

Le détail des paramètres et des réponses est dans :doc:`api`.

En JavaScript
-------------

Le paramètre ``GEOMETRY`` peut être long : les requêtes sont aussi acceptées en ``POST``,
avec les paramètres dans un corps ``application/x-www-form-urlencoded``.

.. code-block:: js

   const response = await fetch('https://exemple.org/qgis/', {
     method: 'POST',
     body: new URLSearchParams({
       MAP: '/srv/projets/site.qgs',
       SERVICE: 'PROFILE',
       REQUEST: 'GetElevationProfile',
       LAYERS: 'mnt_d609de4c',
       CRS: 'EPSG:3857',
       // coordonnées d'une LineString OpenLayers [[x, y], ...] -> "x1,y1;x2,y2;..."
       GEOMETRY: line.getCoordinates().map((c) => c.join(',')).join(';'),
     }),
   });
   const data = await response.json();
   if (!response.ok) {
     throw new Error(data.message);
   }
   // data.x : distances en mètres ; data.profiles[0].y : altitudes (null = pas de valeur)
   // -> à tracer avec Chart.js, Plotly, D3…

Plusieurs couches en plusieurs fois
-----------------------------------

``SAMPLES`` impose le nombre de points : pour la même ligne, le même nombre donne exactement
les mêmes points. Un client peut ainsi demander d'abord les couches du projet (rapide), puis
Copernicus (plus lent) avec ``SAMPLES`` = nombre de points de la première réponse, et
superposer les courbes.

.. figure:: ../_static/img/two_steps_fr.png
   :alt: Les couches du projet s'affichent d'abord ; Copernicus suit, calculé aux mêmes points
   :width: 100%

   Les couches du projet s'affichent d'abord ; Copernicus suit, calculé aux mêmes points.

À savoir depuis un navigateur
-----------------------------

* **CORS** : si la page n'est pas servie par le même domaine que QGIS Server, le serveur web
  placé devant QGIS Server (nginx, Apache) doit envoyer l'en-tête
  ``Access-Control-Allow-Origin``. Le plugin ne l'ajoute pas.
* **Droits** : ils ne s'appliquent que si un filtre de contrôle d'accès est enregistré dans
  QGIS Server. Sans filtre, toutes les couches d'altitude du projet sont lisibles par
  quiconque atteint QGIS Server (voir :doc:`security`).
* **Copernicus** : chaque profil dans une nouvelle zone fait télécharger des données à QGIS
  Server. Sur un serveur public, gardez ``ELEVATIONPROFILE_MAX_SAMPLES`` raisonnable, ou
  désactivez la source.
