#!/usr/bin/env python3
"""Copies the pages of the documentation of the Lizmap module (lizmap-elevationprofile-module)
that describe the profile tool into this documentation, adapted to both ways of opening the
tool (Lizmap fork or module): why, quickstart, panel, graph, lines, and the t_* screenshots.

    python help/sync_tool_pages.py <path of a clone of lizmap-elevationprofile-module>

Edit these pages in the module documentation, then run this script.
"""
import glob, os, re, shutil, sys
M = os.path.join(sys.argv[1], "help", "source")
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "source")
PAGES = ["why", "quickstart", "panel", "graph", "lines"]

T = {
 "fr": {
  "open_step": """#. Ouvrez l'outil de profil :

   * avec le **fork** Seboon/lizmap-web-client : menu :guilabel:`Mesurer`, flèche à côté, puis
     :guilabel:`Mesurer un profil d'élévation` ;
   * avec le **module** pour Lizmap officiel : bouton :guilabel:`Profil d'élévation` du menu de
     gauche.

   Le panneau du profil s'ouvre en bas de la carte, avec la liste des couches d'altitude.
""",
  "close": """Pour fermer l'outil, fermez la fenêtre du profil (fork) ou cliquez de nouveau sur le bouton
:guilabel:`Profil d'élévation` (module) : les lignes sont retirées de la carte.
""",
  "note": """.. note::

   Les illustrations montrent l'outil dans le bas de la carte, comme avec le module pour Lizmap
   officiel. Avec le fork, le contenu est le même, dans une fenêtre ancrée en bas de la carte
   que l'on peut détacher en faisant glisser sa barre de titre.

""",
  "panel_intro": """Le panneau s'ouvre en bas de la carte : à gauche, les couches d'altitude et les options ; à
droite, le graphique (voir :doc:`graph`).

* Avec le **fork**, il est dans une fenêtre ancrée en bas de la carte ; faites glisser sa barre
  de titre (ou double-cliquez dessus) pour la détacher.
* Avec le **module**, il est dans le bas de la carte de Lizmap ; le bouton :guilabel:`Agrandir`
  l'affiche sur toute la hauteur.
""",
  "module_word": ("pas de connexion à une base à configurer dans le module", "pas de connexion à une base à configurer dans Lizmap"),
 },
 "en": {
  "open_step": """#. Open the profile tool:

   * with the **fork** Seboon/lizmap-web-client: :guilabel:`Measure` menu, arrow next to it,
     then :guilabel:`Measure Elevation Profile`;
   * with the **module** for the official Lizmap: :guilabel:`Elevation profile` button of the
     left menu.

   The profile panel opens at the bottom of the map, with the list of the elevation layers.
""",
  "close": """To close the tool, close the profile window (fork) or click the :guilabel:`Elevation profile`
button again (module): the lines are removed from the map.
""",
  "note": """.. note::

   The pictures show the tool at the bottom of the map, as with the module for the official
   Lizmap. With the fork, the content is the same, in a window docked at the bottom of the map,
   which can be undocked by dragging its title bar.

""",
  "panel_intro": """The panel opens at the bottom of the map: on the left, the elevation layers and the options;
on the right, the graph (see :doc:`graph`).

* With the **fork**, it is in a window docked at the bottom of the map; drag its title bar (or
  double-click it) to undock it.
* With the **module**, it is in the bottom of the Lizmap map; the :guilabel:`Maximize` button
  shows it on the whole height.
""",
  "module_word": ("no database connection to configure in the module", "no database connection to configure in Lizmap"),
 },
}

MENU = {
    "fr": (":guilabel:`Mesurer un profil d'élévation` ;\n", "Le fork : menu Mesurer, puis Mesurer un profil d'élévation."),
    "en": (":guilabel:`Measure Elevation Profile`;\n", "The fork: Measure menu, then Measure Elevation Profile."),
}

for lang, t in T.items():
    for page in PAGES:
        s = open(f"{M}/{lang}/{page}.rst", encoding="utf-8").read()
        if page == "why":
            s = s.replace(*t["module_word"])
        if page == "quickstart":
            # step 2 (open the tool) and its figure kept; closing sentence; note on the pictures
            s = re.sub(r"#\. (Cliquez sur le bouton|Click the) :guilabel:`[^`]+` (du menu de gauche|button of the left menu)\. .*?\n\n", t["open_step"] + "\n", s, count=1, flags=re.S)
            s = re.sub(r"(Pour fermer l'outil|To close the tool).*?\n\n", t["close"] + "\n", s, count=1, flags=re.S)
            title_end = s.index("\n\n") + 2
            s = s[:title_end] + t["note"] + s[title_end:]
            # screenshot of the fork's Measure menu, under the fork bullet
            anchor, cap = MENU[lang]
            fig = (f"\n     .. figure:: ../_static/img/t_menu_{lang}.png\n        :alt: {cap.split(':')[0]}\n"
                   f"        :width: 60%\n\n        {cap}\n\n")
            s = s.replace(anchor, anchor + fig, 1)
        if page == "panel":
            s = re.sub(r"(Le panneau s'ouvre en bas de la carte|The panel opens at the bottom of the map).*?\n\n", t["panel_intro"] + "\n", s, count=1, flags=re.S)
        open(f"{P}/{lang}/{page}.rst", "w", encoding="utf-8").write(s)

for f in glob.glob(f"{M}/_static/img/t_*.png"):
    shutil.copy(f, f"{P}/_static/img/")

# index: the "why" section becomes the shared page, and the usage pages are added
for lang in ("fr", "en"):
    p = f"{P}/{lang}/index.rst"
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"(Pourquoi ce plugin \?|Why this plugin\?)\n-+\n.*?(?=(Par où commencer|Where to start))", "", s, count=1, flags=re.S)
    if ":doc:`why`" in s:
        open(p, "w", encoding="utf-8").write(s)
        continue
    if lang == "fr":
        s = s.replace("* Installer le plugin : :doc:`installation`.", "* Ce que l'outil apporte : :doc:`why`.\n* Installer le plugin : :doc:`installation`.")
        s = s.replace("* Le détail des requêtes et des réponses : :doc:`api`.", "* Utiliser l'outil de profil : :doc:`quickstart`, :doc:`panel`, :doc:`graph`, :doc:`lines`.\n* Le détail des requêtes et des réponses : :doc:`api`.")
        s = s.replace(".. toctree::\n   :caption: Prise en main\n   :hidden:\n\n   installation", ".. toctree::\n   :caption: Prise en main\n   :hidden:\n\n   why\n   installation")
        s = s.replace(".. toctree::\n   :caption: Utilisation\n   :hidden:\n\n   lizmap", ".. toctree::\n   :caption: L'outil de profil\n   :hidden:\n\n   quickstart\n   panel\n   graph\n   lines\n\n.. toctree::\n   :caption: Utilisation\n   :hidden:\n\n   lizmap")
    else:
        s = s.replace("* Install the plugin: :doc:`installation`.", "* What the tool brings: :doc:`why`.\n* Install the plugin: :doc:`installation`.")
        s = s.replace("* The details of the requests and answers: :doc:`api`.", "* Using the profile tool: :doc:`quickstart`, :doc:`panel`, :doc:`graph`, :doc:`lines`.\n* The details of the requests and answers: :doc:`api`.")
        s = s.replace(".. toctree::\n   :caption: Getting started\n   :hidden:\n\n   installation", ".. toctree::\n   :caption: Getting started\n   :hidden:\n\n   why\n   installation")
        s = s.replace(".. toctree::\n   :caption: Usage\n   :hidden:\n\n   lizmap", ".. toctree::\n   :caption: The profile tool\n   :hidden:\n\n   quickstart\n   panel\n   graph\n   lines\n\n.. toctree::\n   :caption: Usage\n   :hidden:\n\n   lizmap")
    open(p, "w", encoding="utf-8").write(s)
print("ok")
