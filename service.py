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

import json
import os
import traceback

from typing import Dict, List

from qgis.core import (
    QgsCoordinateReferenceSystem,
    QgsGeometry,
    QgsMapLayer,
    QgsPointXY,
    QgsProject,
)

from qgis.server import (
    QgsServerProjectUtils,
    QgsService,
    QgsServerInterface,
    QgsServerRequest,
    QgsServerResponse
)

from . import copernicus
from .elevation import (
    Chainage,
    elevation_layer_info,
    is_elevation_surface,
    layer_tree_order,
    raster_step,
    sample_points,
    sample_raster,
)
from .logger import Logger

def write_json_response(data: Dict[str, str], response: QgsServerResponse, code: int = 200) -> None:
    """ Write data as json response
    """
    response.setStatusCode(code)
    response.setHeader("Content-Type", "application/json; charset=utf-8")
    response.write(json.dumps(data, ensure_ascii=False))

class ElevationProfileError(Exception):

    def __init__(self, code: int, msg: str, request_id: str) -> None:
        super().__init__(msg)
        self.msg = msg
        self.code = code
        self.request_id = request_id
        Logger().critical(f"Elevation Profile Server request error {code}, X-Request-ID {request_id}: {msg}")

    def format_response(self, response: QgsServerResponse) -> None:
        """ Format error response
        """
        body = {
            'status': 'fail',
            'request_id': self.request_id,
            'message': self.msg,
        }
        response.clear()
        write_json_response(body, response, self.code)


class ElevationProfileService(QgsService):

    def __init__(self, server_iface: QgsServerInterface):
        super().__init__()
        self.logger = Logger()
        # Kept to query the access rights per layer (see _layer_is_readable)
        # without ever depending on a patch of the Lizmap core: the
        # lizmap_server plugin (LizmapAccessControlFilter) computes these
        # rights, they are only read here.
        self.server_iface = server_iface

    # QgsService inherited

    def name(self):
        return "PROFILE"

    def version(self):
        return "1.0.0"

    # noinspection PyMethodMayBeStatic
    def allowMethod(self, method: QgsServerRequest.Method)-> bool:
        """ Check supported HTTP methods
        """
        return method in (
            QgsServerRequest.Method.GetMethod, QgsServerRequest.Method.PostMethod)

    def executeRequest(
            self, request: QgsServerRequest, response: QgsServerResponse,
            project: QgsProject) -> None:
        """ Execute a 'PROFILE' request
        """
        headers = request.headers()
        request_id = headers.get('X-Request-Id', 'ND')
        params = request.parameters()

        try:
            request_param = params.get('REQUEST', '').lower()
            if request_param == 'getelevationprofile':
                self.get_elevation_profile(params, response, project, request_id)
            elif request_param == 'getelevationlayers':
                self.get_elevation_layers(params, response, project, request_id)
            else:
                raise ElevationProfileError(
                    400,
                    f"Invalid REQUEST parameter: must be one of 'GetElevationProfile' or 'GetElevationLayers'. "
                    f"Request-ID {request_id}, found '{request_param}'",
                    request_id,
                )
        except ElevationProfileError as err:
            err.format_response(response)
        except Exception:
            self.logger.critical(f"Unhandled exception:\n{traceback.format_exc()}, X-Request-ID {request_id}")
            err = ElevationProfileError(500, "Internal 'Elevation Profile Server' service error", request_id)
            err.format_response(response)

    @staticmethod
    def _is_wms_restricted(layer: QgsMapLayer, project: QgsProject) -> bool:
        """ The layer is excluded from the WMS publication of the project
        (Project Properties > QGIS Server > WMS > Exclude layers), directly
        or through one of its parent groups. QGIS Server then hides it from
        GetCapabilities and refuses it in GetMap: it must not be exposed by
        the PROFILE service either.
        """
        restricted = set(QgsServerProjectUtils.wmsRestrictedLayers(project))
        if not restricted:
            return False
        if layer.name() in restricted:
            return True
        node = project.layerTreeRoot().findLayer(layer.id())
        parent = node.parent() if node is not None else None
        while parent is not None and parent.parent() is not None:
            if parent.name() in restricted:
                return True
            parent = parent.parent()
        return False

    def _layer_is_readable(self, layer: QgsMapLayer, project: QgsProject) -> bool:
        """ Checks the read permission on a layer.

        A layer excluded from the WMS publication of the project (see
        _is_wms_restricted) is never readable.

        No rights logic is reimplemented here: the native aggregator of
        QGIS Server (server_iface.accessControls()) is queried; it combines
        ALL the QgsAccessControlFilter filters registered with the server --
        including LizmapAccessControlFilter, registered by the
        lizmap_server plugin. It is the mechanism QGIS Server itself uses
        for GetMap/GetFeatureInfo.

        The aggregator (QgsAccessControl) exposes layerReadPermission(layer)
        (layerPermissions() only exists on each QgsAccessControlFilter).

        - No access filter registered (plugin used without Lizmap): no
          restriction.
        - Error during the check: access denied (fail-closed), and the error
          is logged.

        IMPORTANT: LizmapAccessControlFilter identifies the user with the
        X-Lizmap-User / X-Lizmap-User-Groups headers, added by the OGC proxy
        of Lizmap (Proxy::userHttpHeader). A request sent directly to QGIS
        Server, without going through Lizmap, has no such headers:
        lizmap_server then applies the default rights (everything is
        readable). The client must therefore go through the Lizmap proxy
        (SERVICE=WMS, renamed into PROFILE by filter.py), and the QGIS
        Server URL must not be public (see README).
        """
        try:
            if self._is_wms_restricted(layer, project):
                return False
        except Exception:
            self.logger.critical(
                f"Could not read the WMS restricted layers, "
                f"denying layer '{layer.name()}':\n{traceback.format_exc()}"
            )
            return False

        try:
            access_controls = self.server_iface.accessControls()
        except Exception:
            self.logger.critical(
                f"Could not obtain server_iface.accessControls(), "
                f"denying layer '{layer.name()}':\n{traceback.format_exc()}"
            )
            return False

        if not access_controls:
            return True

        try:
            return bool(access_controls.layerReadPermission(layer))
        except Exception:
            self.logger.critical(
                f"Could not resolve access rights for layer '{layer.name()}', "
                f"denying it:\n{traceback.format_exc()}"
            )
            return False

    # =================================================
    # GetElevationLayers
    # =================================================

    def get_elevation_layers(
            self,
            params: Dict[str, str],
            response: QgsServerResponse,
            project: QgsProject,
            request_id: str,
        ) -> None:
        """ List of the elevation layers of the project, in the order of the
        layer tree, including those hidden in the WebGIS, each with its
        title, groups, profile symbology and "shown by default in elevation
        profile plots" state. The layers the user is not allowed to read are
        left out. The online Copernicus source is added at the end (checked
        by default only when the project has no elevation layer).
        """
        _ = params

        try:
            layers = [
                elevation_layer_info(item)
                for item in layer_tree_order(project)
                if is_elevation_surface(item['layer']) and self._layer_is_readable(item['layer'], project)
            ]

            if copernicus.enabled():
                layers.append(copernicus.layer_info(default_visible=not layers))

        except Exception:
            self.logger.critical(f"Unhandled exception:\n{traceback.format_exc()}")
            raise ElevationProfileError(500, "Internal 'Elevation Profile Server' service error", request_id)

        write_json_response({'result': bool(layers), 'layers': layers}, response)

    # =================================================
    # GetElevationProfile
    # =================================================

    def _max_samples(self) -> int:
        try:
            return max(2, int(os.environ.get('ELEVATIONPROFILE_MAX_SAMPLES', '2000')))
        except ValueError:
            return 2000

    def _parse_geometry(self, geometry: str, request_id: str) -> List[QgsPointXY]:
        points = []
        for pair in geometry.split(';'):
            if ',' not in pair:
                continue
            try:
                x, y = map(float, pair.split(','))
            except ValueError:
                raise ElevationProfileError(400, f"Invalid GEOMETRY coordinates: '{pair}'", request_id)
            points.append(QgsPointXY(x, y))
        if len(points) < 2:
            raise ElevationProfileError(400, 'GEOMETRY must contain at least two points', request_id)
        return points

    def _requested_layers(self, params: Dict[str, str], project: QgsProject, request_id: str) -> list:
        """ Requested layers: LAYERS (ids, separated by commas) or, for the
        original client, LAYER (name of a layer). Each layer must be an
        elevation layer readable by the user. Returns tuples (id, QGIS layer,
        or None for Copernicus).
        """
        requested = []

        ids = [i.strip() for i in params.get('LAYERS', '').split(',') if i.strip()]
        if ids:
            for layer_id in ids:
                if layer_id == copernicus.LAYER_ID:
                    if not copernicus.enabled():
                        raise ElevationProfileError(404, f"Layer '{layer_id}' not found", request_id)
                    requested.append((layer_id, None))
                    continue
                layer = project.mapLayer(layer_id)
                if layer is None:
                    raise ElevationProfileError(404, f"Layer '{layer_id}' not found", request_id)
                requested.append((layer_id, layer))
        else:
            name = params.get('LAYER', '')
            if not name:
                raise ElevationProfileError(400, 'Missing LAYERS parameter', request_id)
            layer = next((lyr for lyr in project.mapLayersByName(name) if is_elevation_surface(lyr)), None)
            if layer is None:
                raise ElevationProfileError(404, f"Elevation layer '{name}' not found", request_id)
            requested.append((layer.id(), layer))

        for layer_id, layer in requested:
            if layer is None:
                continue
            if not is_elevation_surface(layer):
                raise ElevationProfileError(400, f"Layer '{layer_id}' is not an elevation layer", request_id)
            if not self._layer_is_readable(layer, project):
                raise ElevationProfileError(403, f"Access denied to layer '{layer_id}'", request_id)

        return requested

    def get_elevation_profile(
            self,
            params: Dict[str, str],
            response: QgsServerResponse,
            project: QgsProject,
            request_id: str,
            ) -> None:
        """ Profile of one or several elevation layers along a line.

        All the layers are sampled at the SAME points (step of the finest
        raster, capped to ELEVATIONPROFILE_MAX_SAMPLES points), so that their
        curves can be superposed and their elevations read at the same
        place. Each layer is read with its band, Z scale and Z offset (QGIS
        elevation properties).

        Parameters: GEOMETRY (x1,y1;x2,y2;...), LAYERS (ids from
        GetElevationLayers) or LAYER (former client: name of a layer), CRS
        (CRS of GEOMETRY, default: the project one), SAMPLES (imposed number
        of points instead of the step: for the same line, the same number
        gives the same points, so layers can be requested in several times,
        e.g. the project layers first and Copernicus, slower, afterwards).
        """
        geometry = params.get('GEOMETRY')
        if not geometry:
            raise ElevationProfileError(400, "Missing GEOMETRY parameter", request_id)

        vertices = self._parse_geometry(geometry, request_id)
        requested = self._requested_layers(params, project, request_id)

        count = None
        if params.get('SAMPLES'):
            try:
                count = int(params['SAMPLES'])
            except ValueError:
                raise ElevationProfileError(400, f"Invalid SAMPLES '{params['SAMPLES']}'", request_id)
            if count < 2:
                raise ElevationProfileError(400, "SAMPLES must be at least 2", request_id)

        crs = project.crs()
        if params.get('CRS'):
            crs = QgsCoordinateReferenceSystem(params['CRS'])
            if not crs.isValid():
                raise ElevationProfileError(400, f"Invalid CRS '{params['CRS']}'", request_id)

        try:
            line = QgsGeometry.fromPolylineXY(vertices)

            # Sampling step: the one of the finest layer, in project units.
            steps = []
            for layer_id, layer in requested:
                if layer is None:
                    step = copernicus.step_in_project_units(vertices[0], crs, project)
                else:
                    step = raster_step(layer, vertices[0], crs, project)
                if step:
                    steps.append(step)
            step = min(steps) if steps else line.length() / 500

            points, planar_positions = sample_points(line, step, self._max_samples(), count)

            chainage = Chainage(crs, project)
            vertex_distances = chainage.cumulative(vertices)
            distances = chainage.along(vertices, vertex_distances, points, planar_positions)

            profiles = []
            for layer_id, layer in requested:
                if layer is None:
                    values = copernicus.sample(points, crs, project)
                    name = title = copernicus.TITLE
                else:
                    values = sample_raster(layer, points, crs, project)
                    name = layer.name()
                    title = layer.title() or layer.name()
                profiles.append({'id': layer_id, 'name': name, 'title': title, 'y': values})

        except ElevationProfileError:
            raise
        except Exception:
            self.logger.critical(f"Unhandled exception:\n{traceback.format_exc()}")
            raise ElevationProfileError(500, "Internal 'Elevation Profile Server' service error", request_id)

        coords = [[p.x(), p.y()] for p in points]

        if not params.get('LAYERS'):
            # Former format (original client, a single layer).
            body = {'x': distances, 'y': profiles[0]['y'], 'coords': coords}
        else:
            body = {
                'x': distances,
                'coords': coords,
                'vertices': vertex_distances,
                'distance': 'ellipsoidal' if chainage.ellipsoidal else 'planar',
                'profiles': profiles,
            }

        write_json_response(body, response)
