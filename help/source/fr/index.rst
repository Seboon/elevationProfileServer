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

Par où commencer ?
------------------

* Ce que l'outil apporte : :doc:`why`.
* Ce que l'outil apporte : :doc:`why`.
* Installer le plugin : :doc:`installation`.
* Préparer un projet QGIS : :doc:`qgis_project`.
* L'utiliser avec Lizmap : :doc:`lizmap`.
* L'utiliser avec une autre application : :doc:`webgis`.
* Utiliser l'outil de profil : :doc:`quickstart`, :doc:`panel`, :doc:`graph`, :doc:`lines`.
* Utiliser l'outil de profil : :doc:`quickstart`, :doc:`panel`, :doc:`graph`, :doc:`lines`.
* Le détail des requêtes et des réponses : :doc:`api`.

.. toctree::
   :caption: Prise en main
   :hidden:

   why
   installation
   qgis_project
   configuration

.. toctree::
   :caption: L'outil de profil
   :hidden:

   quickstart
   panel
   graph
   lines

.. toctree::
   :caption: L'outil de profil
   :hidden:

   quickstart
   panel
   graph
   lines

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
