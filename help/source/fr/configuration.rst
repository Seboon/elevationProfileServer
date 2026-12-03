Configuration
=============

Le plugin se règle par des **variables d'environnement** de QGIS Server (ou de
py-qgis-server). Toutes sont facultatives.

.. list-table::
   :header-rows: 1
   :widths: 35 25 40

   * - Variable
     - Défaut
     - Rôle
   * - ``ELEVATIONPROFILE_COPERNICUS``
     - ``1``
     - ``0`` désactive la source Copernicus.
   * - ``ELEVATIONPROFILE_COPERNICUS_URL``
     - tuiles publiques (AWS)
     - Modèle d'URL des tuiles (``{name}`` : nom de la tuile), par exemple pour un miroir
       local.
   * - ``ELEVATIONPROFILE_COPERNICUS_CACHE_DIR``
     - ``~/.cache/elevationprofile-copernicus``
     - Dossier du cache disque de Copernicus.
   * - ``ELEVATIONPROFILE_COPERNICUS_CACHE_MB``
     - ``2048``
     - Taille maximale du cache, en Mo (``0`` : pas de cache).
   * - ``ELEVATIONPROFILE_MAX_SAMPLES``
     - ``2000``
     - Nombre maximal de points d'un profil.

L'URL par défaut des tuiles Copernicus est
``https://copernicus-dem-30m.s3.amazonaws.com/{name}/{name}.tif``.

Où les définir ?
----------------

* **py-qgis-server** : dans l'environnement du service (fichier ``.env``, unité systemd,
  ``docker-compose.yml``…).
* **QGIS Server en FastCGI** : dans la configuration du serveur web, par exemple
  ``fastcgi_param`` (nginx) ou ``FcgidInitialEnv`` (Apache).

Exemple pour une unité systemd :

.. code-block:: ini

   [Service]
   Environment=ELEVATIONPROFILE_COPERNICUS_CACHE_DIR=/var/cache/elevationprofile
   Environment=ELEVATIONPROFILE_COPERNICUS_CACHE_MB=4096

Redémarrez QGIS Server après un changement.

Proxy
-----

Si QGIS Server sort sur Internet par un proxy, définissez ``GDAL_HTTP_PROXY`` (et si besoin
``GDAL_HTTP_PROXYUSERPWD``) : Copernicus est lu par GDAL.

Journaux
--------

Les messages du plugin sont écrits dans les journaux de QGIS Server, sous le nom
``Elevation Profile Server``, avec l'en-tête ``X-Request-ID`` de la requête quand il est fourni.
Chaque lecture de Copernicus est journalisée avec sa durée et la provenance des blocs, par
exemple :

.. code-block:: text

   Copernicus: 537 points, 2 blocks (1 from the disk cache, 1 downloaded) in 1.35 s
