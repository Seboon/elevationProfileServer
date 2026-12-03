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
"""

import traceback

from qgis.core import Qgis, QgsMessageLog

DEBUG = False


class Logger:

    def __init__(self):
        self.plugin = 'Elevation Profile Server'

    def debug(self, message):
        if not DEBUG:
            return
        QgsMessageLog.logMessage(f'DEBUG : {message}', self.plugin, Qgis.MessageLevel.Info)

    def info(self, message):
        QgsMessageLog.logMessage(message, self.plugin, Qgis.MessageLevel.Info)

    def warning(self, message):
        QgsMessageLog.logMessage(message, self.plugin, Qgis.MessageLevel.Warning)

    def critical(self, message):
        QgsMessageLog.logMessage(message, self.plugin, Qgis.MessageLevel.Critical)

    @staticmethod
    def log_exception(e: BaseException):
        """ Log a Python exception. """
        Logger().critical(
            "Critical exception:\n{e}\n{traceback}".format(
                e=e,
                traceback=traceback.format_exc(),
            ),
        )
