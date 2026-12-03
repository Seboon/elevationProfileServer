Installation
============

Configuration requise
---------------------

* **QGIS Server 3.34** ou plus récent, y compris **QGIS 4** (Qt6). Le même plugin fonctionne
  dans les deux versions.
* Aucune bibliothèque à installer : le plugin utilise ce que fournit QGIS (GDAL, NumPy).
* Pour la source Copernicus, QGIS Server doit pouvoir accéder à Internet.

Depuis le dépôt officiel des plugins
------------------------------------

Le plugin est publié sur `plugins.qgis.org <https://plugins.qgis.org>`_. Sur le serveur,
installez-le avec `qgis-plugin-manager <https://github.com/3liz/qgis-plugin-manager>`_, dans
le dossier des plugins de QGIS Server :

.. code-block:: bash

   cd /chemin/des/plugins/de/qgis-server
   qgis-plugin-manager init
   qgis-plugin-manager update
   qgis-plugin-manager install "Elevation Profile Server"

Le gestionnaire d'extensions de QGIS Desktop ne sert pas ici : il installe les plugins de
QGIS Desktop, pas ceux du serveur.

Depuis un fichier ZIP
---------------------

#. Téléchargez le fichier ZIP de la dernière version (page *Releases* du dépôt GitHub, ou
   plugins.qgis.org).
#. Décompressez-le dans le dossier des plugins de QGIS Server : vous obtenez un dossier
   ``elevationProfileServer``.

Le dossier doit s'appeler exactement ``elevationProfileServer``. N'en gardez qu'un exemplaire :
deux copies du plugin déclareraient deux fois le service ``PROFILE``.

Dossier des plugins
-------------------

C'est le dossier indiqué par la variable d'environnement ``QGIS_PLUGINPATH`` de QGIS
Server, ou par la configuration de py-qgis-server. Exemples courants :

* ``/srv/qgis/plugins`` ;
* ``/usr/share/qgis/python/plugins`` (installation par paquets).

Redémarrer et vérifier
----------------------

Redémarrez QGIS Server (ou py-qgis-server), puis vérifiez ses journaux. Ils doivent
contenir :

.. code-block:: text

   Init server version "1.0.0"

Testez ensuite le service, avec un projet qui a une couche d'altitude :

.. code-block:: bash

   curl "http://localhost/qgis/?MAP=/srv/projets/site.qgs&SERVICE=PROFILE&REQUEST=GetElevationLayers"

La réponse est la liste des couches d'altitude, au format JSON.

Mettre à jour
-------------

``qgis-plugin-manager upgrade``, ou remplacez le dossier ``elevationProfileServer`` par celui de
la nouvelle version, puis redémarrez QGIS Server.
