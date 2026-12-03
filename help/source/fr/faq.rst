Questions fréquentes
====================

Le service PROFILE n'existe pas
-------------------------------

QGIS Server répond que le service est inconnu :

* le dossier du plugin doit s'appeler exactement ``elevationProfileServer`` et se trouver dans le
  dossier des plugins de QGIS Server ;
* QGIS Server doit avoir été redémarré ;
* les journaux doivent contenir ``Init server version "…"`` ; sinon ils indiquent l'erreur
  de chargement.

La liste des couches est vide
-----------------------------

* Le projet n'a pas de couche raster déclarée comme surface d'élévation (voir
  :doc:`qgis_project`).
* L'utilisateur n'a le droit de lire aucune d'elles, ou elles sont exclues de la publication
  WMS.
* Avec Lizmap : la requête n'est pas passée par Lizmap, ou Lizmap ne la relaie pas (voir
  :doc:`lizmap`).

Une couche est refusée (403)
----------------------------

L'utilisateur n'a pas le droit de lire la couche, ou elle est exclue de la publication WMS
du projet, directement ou par l'un de ses groupes.

Le profil est vide (que des null)
---------------------------------

* La ligne est en dehors de l'emprise de la couche.
* ``CRS`` ne correspond pas aux coordonnées de ``GEOMETRY`` (par exemple des coordonnées
  Lambert-93 avec le SCR du projet en EPSG:3857). Précisez ``CRS``.
* En EPSG:4326, ``GEOMETRY`` doit être en ``longitude,latitude``.

Copernicus ne répond pas
------------------------

* QGIS Server doit accéder à Internet ; derrière un proxy, définissez ``GDAL_HTTP_PROXY``.
* Regardez les lignes ``Copernicus`` des journaux.
* En mer, il n'y a pas de tuile : pas de valeur.

Les altitudes de Copernicus diffèrent de mon MNT
------------------------------------------------

C'est normal : modèle de surface, résolution de 30 m, et altitudes rapportées au géoïde
EGM2008 (voir :doc:`copernicus`).

Le cache Copernicus se vide à chaque redémarrage
------------------------------------------------

Il est probablement dans ``/tmp``, en mémoire sur certains systèmes. Indiquez un dossier
dédié avec ``ELEVATIONPROFILE_COPERNICUS_CACHE_DIR`` (voir :doc:`configuration`).

Le navigateur bloque la requête (CORS)
--------------------------------------

La page et QGIS Server ne sont pas sur le même domaine : le serveur web devant QGIS Server
doit envoyer ``Access-Control-Allow-Origin`` (voir :doc:`webgis`).
