Sécurité et droits
==================

Droits des couches
------------------

Pour chaque couche, les deux requêtes vérifient d'abord qu'elle n'est pas exclue de la
publication WMS du projet, puis interrogent le contrôle d'accès de QGIS Server
(``accessControls().layerReadPermission()``), qui réunit tous les filtres de contrôle
d'accès enregistrés, par exemple celui du plugin ``lizmap_server``.

* ``GetElevationLayers`` n'affiche pas les couches que l'utilisateur ne peut pas lire.
* ``GetElevationProfile`` répond ``403`` pour une telle couche.
* Sans aucun filtre de contrôle d'accès (plugin utilisé sans Lizmap), rien n'est restreint
  en dehors des couches exclues du WMS.
* Si la vérification elle-même échoue, la couche est refusée et l'erreur est journalisée.

QGIS Server doit rester privé
-----------------------------

Avec Lizmap, ``lizmap_server`` reconnaît l'utilisateur grâce aux en-têtes
``X-Lizmap-User`` et ``X-Lizmap-User-Groups``, ajoutés **uniquement** par le proxy de Lizmap.
Une requête envoyée directement à QGIS Server n'a pas ces en-têtes : ``lizmap_server``
applique alors les droits par défaut, et **toutes les couches sont lisibles**.

C'est pourquoi Lizmap exige que l'adresse de QGIS Server reste privée, accessible seulement
depuis Lizmap (voir la documentation de Lizmap, *Pré-requis*). Les requêtes du profil
doivent passer par Lizmap (voir :doc:`lizmap`).

Serveur public
--------------

Sur un QGIS Server accessible depuis Internet :

* n'y publiez que des projets dont toutes les couches d'altitude peuvent être lues par tous,
  ou excluez les autres de la publication WMS ;
* limitez ``ELEVATIONPROFILE_MAX_SAMPLES`` ;
* désactivez Copernicus si vous ne voulez pas que le serveur télécharge des données à la
  demande (``ELEVATIONPROFILE_COPERNICUS=0``).
