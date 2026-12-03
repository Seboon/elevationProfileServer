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
import configparser

from pathlib import Path

from qgis.server import QgsServerInterface
from qgis.core import Qgis, QgsMessageLog
from .service import ElevationProfileService
from .filter import ElevationProfileFilter
from .logger import Logger


def version() -> str:
    """ Returns the Lizmap current version. """
    file_path = Path(__file__).parent.joinpath('metadata.txt')
    config = configparser.ConfigParser()
    try:
        config.read(file_path, encoding='utf8')
    except UnicodeDecodeError:
        # Issue LWC https://github.com/3liz/lizmap-web-client/issues/1908
        # Maybe a locale issue ?
        # Do not use logger here, circular import
        # noinspection PyTypeChecker
        QgsMessageLog.logMessage(
            "Error, an UnicodeDecodeError occurred while reading the metadata.txt. Is the locale "
            "correctly set on the server ?",
            "Elevation Profile Server", Qgis.MessageLevel.Critical)
        return 'NULL'
    else:
        return config["general"]["version"]



class ElevationProfileServer:

    def __init__(self, server_iface: QgsServerInterface):

        self.server_iface = server_iface
        self.logger = Logger()
        self.logger.info(f'Init server version "{version()}"')

        # Register service
        # NB: server_iface is given to the service so that it can query the
        # access rights per layer with server_iface.accessControls() (QGIS
        # Server aggregator of the registered QgsAccessControlFilter
        # filters, including the one of the lizmap_server plugin). See
        # service.py -> ElevationProfileService._layer_is_readable().
        try:
            reg = server_iface.serviceRegistry()
            reg.registerService(ElevationProfileService(server_iface))
        except Exception as e:
            self.logger.critical(f'Error loading Elevation Profile Server service : {e}')
            raise

        # Add filter
        try:
            server_iface.registerFilter(ElevationProfileFilter(server_iface), 50)
        except Exception as e:
            self.logger.critical(f'Error loading Elevation Profile Server filter : {e}')
            raise
