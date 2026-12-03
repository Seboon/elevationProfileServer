Premier profil
==============

.. note::

   Les illustrations montrent l'outil dans le bas de la carte, comme avec le module pour Lizmap
   officiel. Avec le fork, le contenu est le même, dans une fenêtre ancrée en bas de la carte
   que l'on peut détacher en faisant glisser sa barre de titre.

#. Ouvrez une carte de Lizmap dont le projet a au moins une couche d'altitude (voir
   :doc:`qgis_project`), ou n'importe quelle carte si Copernicus est proposé.
#. Ouvrez l'outil de profil :

   * avec le **fork** Seboon/lizmap-web-client : menu :guilabel:`Mesurer`, flèche à côté, puis
     :guilabel:`Mesurer un profil d'élévation` ;

     .. figure:: ../_static/img/t_menu_fr.png
        :alt: Le fork 
        :width: 60%

        Le fork : menu Mesurer, puis Mesurer un profil d'élévation.

   * avec le **module** pour Lizmap officiel : bouton :guilabel:`Profil d'élévation` du menu de
     gauche.

   Le panneau du profil s'ouvre en bas de la carte, avec la liste des couches d'altitude.

   .. figure:: ../_static/img/t_open_fr.png
      :alt: L'outil ouvert 
      :width: 100%

      L'outil ouvert : les couches à gauche, le graphique attend une ligne.

#. Sur la carte, cliquez pour poser le premier point de la ligne, puis un clic par sommet.
   **Double-cliquez** pour terminer.
#. Le profil s'affiche : d'abord celui des couches du projet, puis celui de Copernicus s'il
   est coché.
#. Survolez le graphique : le point correspondant apparaît sur la ligne, et l'altitude de
   chaque couche cochée s'affiche au curseur. Survolez la ligne sur la carte : le curseur du
   graphique suit.

.. figure:: ../_static/img/t_overview_fr.png
   :alt: Le profil de la ligne tracée
   :width: 100%

   Le profil de la ligne tracée, survolé sur le graphique. Site archéologique de Tabo (Soudan).

Pour fermer l'outil, fermez la fenêtre du profil (fork) ou cliquez de nouveau sur le bouton
:guilabel:`Profil d'élévation` (module) : les lignes sont retirées de la carte.

Pour aller plus loin : :doc:`panel`, :doc:`graph` et :doc:`lines`.
