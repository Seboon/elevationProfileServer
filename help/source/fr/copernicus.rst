Copernicus GLO-30
=================

En plus des couches du projet, le plugin propose **Copernicus DEM GLO-30**, un modèle
d'élévation mondial et gratuit, à 30 m. Il est lu à la demande dans ses tuiles publiques
(1° × 1°, GeoTIFF optimisés pour le cloud) par GDAL (``/vsicurl/``) : seuls les octets utiles
sont téléchargés.

Il est toujours listé (sauf s'il est désactivé), et coché par défaut seulement si le projet
n'a pas de couche d'altitude.

À savoir
--------

* C'est un **modèle numérique de surface** (bâtiments et végétation compris), pas un modèle
  de terrain.
* Ses altitudes se réfèrent au **géoïde EGM2008**, pas à un système national (en France,
  NGF-IGN69) : attendez-vous à quelques décimètres d'écart avec un MNT local.
* Il n'y a pas de tuile en mer (pas de valeur).
* Sa licence exige une attribution, renvoyée dans le champ ``attribution`` de
  ``GetElevationLayers``, que le client doit afficher :
  *© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under
  COPERNICUS by the European Union and ESA; all rights reserved*.
* QGIS Server doit pouvoir accéder à Internet (``GDAL_HTTP_PROXY`` derrière un proxy).

Cache disque
------------

Les tuiles sont faites de blocs internes de 1024 × 1024 pixels : lire une seule altitude
oblige à télécharger et décompresser tout le bloc qui la contient (1 à 3 Mo). Chaque bloc lu
est donc gardé dans un **cache disque partagé par tous les processus de QGIS Server**
(py-qgis-server en lance plusieurs), et conservé entre deux redémarrages. Un profil dans une
zone déjà vue ne télécharge plus rien, pas même l'en-tête de la tuile : sur une ligne de
3,6 km, 0,02 s au lieu de 0,8 s avec une connexion rapide (mesuré avec une liaison simulée à
4 Mo/s).

* **Emplacement** : ``ELEVATIONPROFILE_COPERNICUS_CACHE_DIR``, par défaut
  ``~/.cache/elevationprofile-copernicus`` de l'utilisateur qui fait tourner QGIS Server, ou
  le dossier temporaire s'il n'est pas accessible en écriture. Sous Debian 13, ``/tmp`` est en
  mémoire et vidé à chaque redémarrage : préférez un dossier dédié, par exemple
  ``/var/cache/elevationprofile``, appartenant à l'utilisateur de QGIS Server.
* **Taille** : ``ELEVATIONPROFILE_COPERNICUS_CACHE_MB`` (2048 par défaut). Un bloc couvre
  environ 1000 km² (4 Mo) : 2 Go suffisent pour environ la surface de la France
  métropolitaine. Les blocs les moins récemment utilisés sont supprimés en premier. ``0``
  désactive le cache.

Miroir local
------------

Pour lire les tuiles depuis votre propre serveur (réseau fermé, performances), copiez-les en
gardant leur organisation, et indiquez leur adresse avec ``ELEVATIONPROFILE_COPERNICUS_URL``,
où ``{name}`` est le nom de la tuile, par exemple :

.. code-block:: text

   ELEVATIONPROFILE_COPERNICUS_URL=https://miroir.exemple.org/copernicus/{name}/{name}.tif
