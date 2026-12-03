# -*- coding: utf-8 -*-

"""
/***************************************************************************
    QGIS Server Plugin : Get an elavation profile from a DEM
    ---------------------
    Date                 : May 2026
    Copyright            : (C) 2026 by Sébastien Poudroux - Kheper 3D
    Email                : sebastien.poudroux@kheper3d.com
 ***************************************************************************/

/***************************************************************************
 *                                                                         *
 *   This program is free software; you can redistribute it and/or modify  *
 *   it under the terms of the GNU General Public License as published by  *
 *   the Free Software Foundation; either version 2 of the License, or     *
 *   (at your option) any later version.                                   *
 *                                                                         *
 ***************************************************************************/
 This script initializes the plugin, making it known to QGIS and QGIS Server.
"""


def classFactory(iface):
    from qgis.PyQt.QtWidgets import QMessageBox

    class Nothing:

        def __init__(self, iface):
            self.iface = iface

        def initGui(self):
            QMessageBox.warning(
                self.iface.mainWindow(),
                'ElevationProfile plugin',
                'ElevationProfile is plugin for QGIS Server. There is nothing in QGIS Desktop.',
            )

        def unload(self):
            pass

    return Nothing(iface)


def serverClassFactory(server_iface):
    from .server import ElevationProfileServer
    return ElevationProfileServer(server_iface)