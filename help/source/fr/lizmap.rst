Avec Lizmap
===========

Dans Lizmap, le navigateur ne peut pas interroger QGIS Server directement : QGIS Server doit
rester privé, et seul Lizmap sait qui est l'utilisateur (il l'indique à QGIS Server par les
en-têtes ``X-Lizmap-User`` et ``X-Lizmap-User-Groups``, que le plugin ``lizmap_server``
utilise pour les droits des couches). Les requêtes du profil passent donc par Lizmap.

.. figure:: ../_static/img/architecture_lizmap_fr.png
   :alt: Le trajet des requêtes : le navigateur n'interroge jamais QGIS Server directement
   :width: 100%

   Le trajet des requêtes : le navigateur n'interroge jamais QGIS Server directement.

Pour que le plugin passe par le proxy de Lizmap, qui ne relaie que WMS, WFS et WMTS, les
requêtes peuvent être envoyées avec ``SERVICE=WMS`` : le filtre du plugin les renomme en
``SERVICE=PROFILE`` côté QGIS Server (seulement ``GetElevationLayers`` et
``GetElevationProfile``).

Ce qu'il faut installer dépend de votre Lizmap :

.. list-table::
   :header-rows: 1
   :widths: 30 25 45

   * - Votre Lizmap
     - Sur QGIS Server
     - Dans Lizmap
   * - Le fork Seboon/lizmap-web-client
     - ce plugin
     - rien : l'outil de profil est intégré au fork (menu *Mesurer*). Le module est
       **inutile**.
   * - Lizmap Web Client officiel 3.9 / 3.10
     - ce plugin
     - le module ``lizmap-elevationprofile-module`` (outil de profil dans le bottom dock).

N'installez pas le module dans le fork : vous auriez deux outils de profil.

Le fork Seboon/lizmap-web-client
--------------------------------

Le fork `Seboon/lizmap-web-client <https://github.com/Seboon/lizmap-web-client>`_ relaie
les deux requêtes et contient l'outil de profil complet dans son menu *Mesurer* : plusieurs
courbes superposées, symbologie de QGIS, Copernicus, plusieurs lignes, édition des sommets,
synchronisation entre la carte et le graphique.

Le module pour Lizmap officiel
------------------------------

Le module `lizmap-elevationprofile-module
<https://github.com/Seboon/lizmap-elevationprofile-module>`_ apporte le même outil à
**Lizmap Web Client 3.9 et 3.10** officiels, dans le bottom dock. Il ajoute son propre relais
(``index.php/elevationprofile/service``), avec les mêmes contrôles que la carte : accès au
projet et identité de l'utilisateur. Voir sa
`documentation <https://seboon.github.io/lizmap-elevationprofile-module/>`_.

.. figure:: ../_static/img/lizmap_tool_fr.png
   :alt: L'outil de profil dans Lizmap (module ou fork)
   :width: 100%

   L'outil de profil dans Lizmap (module ou fork). Données de démonstration.

Votre propre code
-----------------

Pour écrire votre propre outil (JavaScript d'un projet, autre module), envoyez les requêtes
au proxy de Lizmap s'il les relaie, ou au relais du module. Elles ont la forme décrite dans
:doc:`api`, avec ``repository`` et ``project`` en plus :

.. code-block:: js

   const body = new URLSearchParams({
     repository: lizUrls.params.repository,
     project: lizUrls.params.project,
     SERVICE: 'WMS',
     VERSION: '1.3.0',
     REQUEST: 'GetElevationLayers',
   });
   const layers = await (await fetch(lizUrls.wms, { method: 'POST', body })).json();

Lizmap officiel ne relaie pas encore ces requêtes : une proposition a été faite à 3Liz pour
qu'il le fasse comme pour ``GetStyles``.

Vérifier les droits
-------------------

#. Dans l'administration de Lizmap, retirez à un groupe le droit de voir une couche
   d'altitude.
#. Connecté avec un utilisateur de ce groupe, ouvrez l'outil : la couche n'est pas listée,
   et une requête ``GetElevationProfile`` sur elle répond ``403``.

QGIS Server doit rester inaccessible depuis Internet : voir :doc:`security`.
