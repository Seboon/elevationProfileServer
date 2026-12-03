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


from qgis.server import QgsServerFilter

class ElevationProfileFilter(QgsServerFilter):

    def __init__(self, server_iface):
        super().__init__(server_iface)
        self.server_iface = server_iface

    def requestReady(self):

        handler = self.server_iface.requestHandler()
        params = handler.parameterMap()

        service = params.get('SERVICE')
        if not service:
            return

        if service.lower() != 'wms':  
            return        

        if 'REQUEST' not in params:
            return

        if params['REQUEST'].lower() not in ('getelevationprofile','getelevationlayers'):
            return

        request = params['REQUEST'].lower()
        
        # Rewrite the service
        handler.setParameter('SERVICE', 'PROFILE')
        handler.setParameter('VERSION', '1.0.0')
        
        # Rewrite the request
        if request == 'getelevationprofile':
            handler.setParameter('REQUEST', 'GetElevationProfile')

        elif request == 'getelevationlayers':
            handler.setParameter('REQUEST', 'GetElevationLayers')

