Préparer le projet QGIS
=======================

Couches d'altitude
------------------

Le plugin utilise les couches **raster** déclarées comme surfaces d'élévation dans QGIS
Desktop, avec les mêmes réglages que l'outil de profil de QGIS :

#. Ouvrez les propriétés de la couche (MNT, MNS…), onglet :guilabel:`Élévation`.
#. Choisissez le mode :guilabel:`Représente une surface d'élévation` (avant QGIS 3.38 :
   cochez :guilabel:`Représente une surface d'élévation`).
#. Réglez si besoin :

   * la **bande** qui contient l'altitude ;
   * l'**échelle Z** et le **décalage Z** (par exemple, un MNT stocké en centimètres :
     échelle 0,01) ;
   * la **représentation du profil** (ligne, remplissage dessous, remplissage dessus) et ses
     **couleurs** : elles sont renvoyées au client, qui peut les reprendre ;
   * :guilabel:`Afficher par défaut dans les graphiques de profil` : renvoyé au client
     (``default_visible``) pour cocher la couche à l'ouverture.

#. Enregistrez le projet.

.. figure:: ../_static/img/symbology_fr.png
   :alt: Les trois représentations de QGIS : ligne, remplissage dessous, remplissage dessus
   :width: 100%

   Les trois représentations de QGIS : ligne, remplissage dessous, remplissage dessus.

Seules les couches raster sont prises en charge pour l'instant. Les autres modes
d'élévation des rasters (plages d'altitude par bande, par exemple) sont ignorés.

Ordre et groupes
----------------

Les couches sont listées dans l'ordre de l'arbre des couches du projet, avec le chemin de
leurs groupes. Les couches masquées dans la légende d'un WebSIG sont listées aussi, si
l'utilisateur a le droit de les lire.

Couches à ne pas exposer
------------------------

Une couche exclue de la publication WMS du projet (:menuselection:`Propriétés du projet -->
Serveur QGIS --> WMS --> Exclure des couches`), directement ou par l'un de ses groupes,
n'est jamais listée ni interrogée. C'est le moyen le plus simple de garder un MNT pour un
usage interne. Pour des droits par utilisateur, voir :doc:`security`.

Unités
------

* Les **altitudes** sont renvoyées dans l'unité des valeurs de la couche, après échelle et
  décalage Z (en général des mètres).
* Les **distances** le long de la ligne sont toujours en mètres (voir :doc:`api`).
