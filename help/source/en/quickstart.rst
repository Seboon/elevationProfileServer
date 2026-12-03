First profile
=============

.. note::

   The pictures show the tool at the bottom of the map, as with the module for the official
   Lizmap. With the fork, the content is the same, in a window docked at the bottom of the map,
   which can be undocked by dragging its title bar.

#. Open a Lizmap map whose project has at least one elevation layer (see
   :doc:`qgis_project`), or any map if Copernicus is offered.
#. Open the profile tool:

   * with the **fork** Seboon/lizmap-web-client: :guilabel:`Measure` menu, arrow next to it,
     then :guilabel:`Measure Elevation Profile`;

     .. figure:: ../_static/img/t_menu_en.png
        :alt: The fork
        :width: 60%

        The fork: Measure menu, then Measure Elevation Profile.

   * with the **module** for the official Lizmap: :guilabel:`Elevation profile` button of the
     left menu.

   The profile panel opens at the bottom of the map, with the list of the elevation layers.

   .. figure:: ../_static/img/t_open_en.png
      :alt: The tool open
      :width: 100%

      The tool open: the layers on the left, the graph waits for a line.

#. On the map, click to set the first point of the line, then one click per vertex.
   **Double-click** to finish.
#. The profile is shown: first the one of the project layers, then the one of Copernicus if
   it is checked.
#. Hover the graph: the matching point appears on the line, and the elevation of each checked
   layer is shown at the cursor. Hover the line on the map: the cursor of the graph follows.

.. figure:: ../_static/img/t_overview_en.png
   :alt: The profile of the line drawn
   :width: 100%

   The profile of the line drawn, hovered on the graph. Tabo archaeological site (Sudan).

To close the tool, close the profile window (fork) or click the :guilabel:`Elevation profile`
button again (module): the lines are removed from the map.

Going further: :doc:`panel`, :doc:`graph` and :doc:`lines`.
