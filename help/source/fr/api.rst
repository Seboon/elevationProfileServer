Requêtes et réponses
====================

Le service s'appelle ``PROFILE``. Les requêtes sont acceptées en ``GET`` et en ``POST``
(paramètres dans un corps ``application/x-www-form-urlencoded``). Les noms des paramètres
ne tiennent pas compte de la casse.

``SERVICE=WMS`` est aussi accepté pour ces deux requêtes : le filtre du plugin le change en
``PROFILE`` (voir :doc:`lizmap`).

GetElevationLayers
------------------

.. code-block:: text

   SERVICE=PROFILE
   REQUEST=GetElevationLayers
   MAP=<projet>               (si QGIS Server n'a pas de projet par défaut)

Réponse ``200``, ``application/json`` : les couches d'altitude lisibles par l'utilisateur,
dans l'ordre de l'arbre des couches, puis Copernicus s'il est activé.

.. code-block:: json

   {
     "result": true,
     "layers": [
       {
         "id": "mnt_d609de4c_...",
         "name": "mnt",
         "title": "MNT 1 m",
         "group": ["Relief", "Détail"],
         "type": "raster",
         "source": "project",
         "default_visible": true,
         "symbology": "fill_below",
         "line_color": "rgba(0,0,255,1)",
         "fill_color": "rgba(140,221,204,1)",
         "nom": "mnt",
         "has_elevation": true
       },
       {
         "id": "copernicus_glo30",
         "name": "copernicus_glo30",
         "title": "Copernicus GLO-30 (DSM, online)",
         "group": [],
         "type": "raster",
         "source": "online",
         "default_visible": false,
         "symbology": "fill_below",
         "line_color": "rgba(214,39,40,1)",
         "fill_color": "rgba(214,39,40,1)",
         "attribution": "© DLR e.V. 2010-2014 and ..."
       }
     ]
   }

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Champ
     - Sens
   * - ``result``
     - ``true`` s'il y a au moins une couche.
   * - ``id``
     - Identifiant de la couche, à passer dans ``LAYERS``.
   * - ``name``, ``title``
     - Nom de la couche ; titre à afficher (titre de la couche, ou son nom dans l'arbre).
   * - ``group``
     - Chemin de ses groupes dans l'arbre des couches.
   * - ``source``
     - ``project`` (couche du projet) ou ``online`` (Copernicus).
   * - ``default_visible``
     - *Afficher par défaut dans les graphiques de profil* de QGIS. Pour Copernicus :
       ``true`` seulement si le projet n'a pas de couche d'altitude.
   * - ``symbology``
     - Représentation du profil dans QGIS : ``line``, ``fill_below`` ou ``fill_above``.
   * - ``line_color``, ``fill_color``
     - Couleurs de la ligne et du remplissage, ``rgba(r,g,b,a)``, ou ``null``.
   * - ``attribution``
     - Sources en ligne : attribution exigée par la licence, **à afficher** par le client.
   * - ``nom``, ``has_elevation``
     - Anciens champs, gardés pour la compatibilité avec d'anciens clients.

GetElevationProfile
-------------------

.. code-block:: text

   SERVICE=PROFILE
   REQUEST=GetElevationProfile
   GEOMETRY=x1,y1;x2,y2;...;xn,yn
   LAYERS=<id>,<id>,...        (identifiants donnés par GetElevationLayers)
   CRS=EPSG:2154               (facultatif : SCR de GEOMETRY, par défaut celui du projet)
   SAMPLES=537                 (facultatif : nombre de points, au lieu du pas)
   MAP=<projet>

* ``GEOMETRY`` : la polyligne, au moins deux points, toujours en ``x,y`` : est, nord, ou
  ``longitude,latitude`` en EPSG:4326.
* Toutes les couches demandées sont échantillonnées aux **mêmes points**. Le pas est la taille
  de pixel de la couche la plus fine, convertie dans les unités de ``CRS`` (un raster en
  degrés dans un projet en mètres est bien géré), dans la limite de
  ``ELEVATIONPROFILE_MAX_SAMPLES`` points.
* ``SAMPLES`` impose le nombre de points (au moins 2) : pour la même ligne, le même nombre
  donne exactement les mêmes points.

.. figure:: ../_static/img/sampling_fr.png
   :alt: Toutes les couches sont échantillonnées aux mêmes points de la ligne : leurs courbes se superposent exactement
   :width: 100%

   Toutes les couches sont échantillonnées aux mêmes points de la ligne : leurs courbes se superposent exactement.

Réponse ``200``, ``application/json`` :

.. code-block:: json

   {
     "x": [0, 7.86, 15.72],
     "coords": [[652000, 6862000], [652007.86, 6862000], [652015.72, 6862000]],
     "vertices": [0, 1500, 2609.1],
     "distance": "planar",
     "profiles": [
       {"id": "mnt_d609...", "name": "mnt", "title": "MNT 1 m", "y": [245.0, 245.4, null]}
     ]
   }

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Champ
     - Sens
   * - ``x``
     - Distance de chaque point depuis le début de la ligne, en **mètres**, mesurée le long
       de la ligne.
   * - ``distance``
     - Mode de calcul des distances : ``planar`` dans un SCR projeté (comme QGIS Desktop),
       ``ellipsoidal`` en SCR géographique et en Pseudo-Mercator (EPSG:3857), dont les
       distances planes sont très étirées loin de l'équateur.
   * - ``coords``
     - Les points, dans ``CRS``.
   * - ``vertices``
     - Distance de chaque sommet de ``GEOMETRY``.
   * - ``profiles[].y``
     - Altitude de chaque point (``null`` là où la couche n'a pas de valeur), bande,
       échelle et décalage Z appliqués.

**Ancien format** : avec ``LAYER=<nom de couche>`` au lieu de ``LAYERS``, la réponse est
``{"x": [...], "y": [...], "coords": [...]}`` pour cette couche.

Erreurs
-------

Tout échec renvoie un code autre que ``200``, avec un corps JSON :

.. code-block:: json

   {"status": "fail", "request_id": "...", "message": "raison lisible"}

.. list-table::
   :header-rows: 1
   :widths: 15 85

   * - Code
     - Cas
   * - ``400``
     - Paramètre manquant ou invalide (``GEOMETRY``, ``CRS``, ``SAMPLES``, ``REQUEST``), ou
       couche qui n'est pas une couche d'altitude.
   * - ``403``
     - Accès refusé à la couche (droits, ou couche exclue de la publication WMS).
   * - ``404``
     - Couche introuvable.
   * - ``500``
     - Erreur interne (détail dans les journaux de QGIS Server).

``request_id`` reprend l'en-tête ``X-Request-ID`` de la requête, s'il est fourni.
