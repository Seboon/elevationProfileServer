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

 Elevation layers of the project and computation of the profile.

 A layer is an "elevation layer" when it is declared as such in its QGIS
 elevation properties (Layer Properties > Elevation, "Represents Elevation
 Surface"). The settings of the QGIS Desktop elevation profile tool are
 then applied: band, Z scale, Z offset, profile colors and symbology.
"""

import math

from typing import Dict, List, Optional

from qgis.core import (
    Qgis,
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsDistanceArea,
    QgsGeometry,
    QgsLayerTree,
    QgsPointXY,
    QgsProject,
    QgsRasterLayer,
    QgsUnitTypes,
)


# =====================================================
# COLORS AND SYMBOLOGY
# =====================================================

def color_to_rgba(color) -> Optional[str]:
    """ Qt color -> 'rgba(r,g,b,a)', readable as is by the client. """
    if color is None or not color.isValid():
        return None
    return f"rgba({color.red()},{color.green()},{color.blue()},{round(color.alphaF(), 3):g})"


def profile_symbology(properties) -> Dict[str, Optional[str]]:
    """ Profile symbology as defined in QGIS: 'line', 'fill_below' or
    'fill_above', with the colors of the line and of the fill.
    """
    symbology = 'line'
    try:
        value = properties.profileSymbology()
        if value == Qgis.ProfileSurfaceSymbology.FillBelow:
            symbology = 'fill_below'
        elif value == Qgis.ProfileSurfaceSymbology.FillAbove:
            symbology = 'fill_above'
    except AttributeError:
        pass

    line_color = None
    fill_color = None
    try:
        line_color = color_to_rgba(properties.profileLineSymbol().color())
    except AttributeError:
        pass
    try:
        fill_color = color_to_rgba(properties.profileFillSymbol().color())
    except AttributeError:
        pass

    return {
        'symbology': symbology,
        'line_color': line_color,
        'fill_color': fill_color,
    }


# =====================================================
# ELEVATION LAYERS
# =====================================================

def is_elevation_surface(layer) -> bool:
    """ The layer is a raster declared as an elevation surface.

    QGIS 3.38 introduced elevation "modes" for rasters: only the "Represents
    Elevation Surface" mode matches a DEM (the other ones describe elevation
    ranges per band, e.g. a voxel). Before 3.38, there is only a checkbox
    (isEnabled).
    """
    if not isinstance(layer, QgsRasterLayer) or not layer.isValid():
        return False

    properties = layer.elevationProperties()
    if properties is None or not properties.isEnabled():
        return False

    if hasattr(properties, 'mode') and hasattr(Qgis, 'RasterElevationMode'):
        return properties.mode() == Qgis.RasterElevationMode.RepresentsElevationSurface

    return True


def layer_tree_order(project: QgsProject) -> List[Dict]:
    """ Layers of the project in the order of the layer tree, with the path
    of their groups and their name displayed in the tree.
    """
    result = []

    def walk(node, groups):
        for child in node.children():
            if QgsLayerTree.isGroup(child):
                walk(child, groups + [child.name()])
            elif QgsLayerTree.isLayer(child) and child.layer() is not None:
                result.append({
                    'layer': child.layer(),
                    'tree_name': child.name(),
                    'group': groups,
                })

    walk(project.layerTreeRoot(), [])

    # Layers of the project missing from the tree (rare): added at the end,
    # without group.
    listed = {item['layer'].id() for item in result}
    for layer in project.mapLayers().values():
        if layer.id() not in listed:
            result.append({'layer': layer, 'tree_name': layer.name(), 'group': []})

    return result


def elevation_layer_info(item: Dict) -> Dict:
    """ Description of an elevation layer for GetElevationLayers. """
    layer = item['layer']
    properties = layer.elevationProperties()

    info = {
        'id': layer.id(),
        'name': layer.name(),
        'title': layer.title() or item['tree_name'] or layer.name(),
        'group': item['group'],
        'type': 'raster',
        'source': 'project',
        'default_visible': bool(properties.showByDefaultInElevationProfilePlots()),
        # Former fields, kept for compatibility with older clients.
        'nom': layer.name(),
        'has_elevation': True,
    }
    info.update(profile_symbology(properties))
    return info


# =====================================================
# SAMPLING
# =====================================================

def raster_step(layer: QgsRasterLayer, point: QgsPointXY,
                project_crs: QgsCoordinateReferenceSystem,
                project: QgsProject) -> Optional[float]:
    """ Size of a pixel of the raster, in project units, near the given
    point.

    The resolution of a raster is in the units of ITS coordinate system: a
    raster in degrees in a project in metres would otherwise give a step of
    a few hundred-thousandths of a metre (millions of points). It is
    therefore converted into project units, locally.
    """
    if layer.width() <= 0 or layer.height() <= 0:
        return None

    resolution = min(
        layer.extent().width() / layer.width(),
        layer.extent().height() / layer.height(),
    )
    if not resolution > 0:
        return None

    try:
        to_layer = QgsCoordinateTransform(project_crs, layer.crs(), project)
        from_layer = QgsCoordinateTransform(layer.crs(), project_crs, project)
        p1 = to_layer.transform(point)
        p2 = QgsPointXY(p1.x() + resolution, p1.y())
        q1 = from_layer.transform(p1)
        q2 = from_layer.transform(p2)
        step = math.hypot(q2.x() - q1.x(), q2.y() - q1.y())
    except Exception:
        return None

    return step if step > 0 else None


def sample_raster(layer: QgsRasterLayer, points: List[QgsPointXY],
                  project_crs: QgsCoordinateReferenceSystem,
                  project: QgsProject) -> List[Optional[float]]:
    """ Elevation of the layer at each point (points in the project CRS),
    with the band, Z scale and Z offset of its elevation properties. None
    where the raster has no value.
    """
    properties = layer.elevationProperties()
    band = properties.bandNumber() if hasattr(properties, 'bandNumber') else 1
    z_scale = properties.zScale()
    z_offset = properties.zOffset()

    transform = QgsCoordinateTransform(project_crs, layer.crs(), project)
    provider = layer.dataProvider()

    values = []
    for point in points:
        try:
            value, ok = provider.sample(transform.transform(point), band)
        except Exception:
            value, ok = None, False
        if not ok or value is None or math.isnan(value):
            values.append(None)
        else:
            values.append(float(value) * z_scale + z_offset)
    return values


# =====================================================
# DISTANCES ALONG THE LINE
# =====================================================

class Chainage:
    """ Cumulative distance along the line, in metres.

    In a "metric" projected CRS (Lambert-93, UTM, CC...), the planar distance
    is kept, like the QGIS Desktop elevation profile tool. In geographic
    coordinates (degrees) or in Pseudo-Mercator (EPSG:3857, whose distances
    are strongly stretched away from the equator), it is measured on the
    ellipsoid.
    """

    def __init__(self, crs: QgsCoordinateReferenceSystem, project: QgsProject):
        self.ellipsoidal = crs.isGeographic() or crs.authid() == 'EPSG:3857'
        self.factor = 1.0
        self.distance_area = None

        if self.ellipsoidal:
            self.distance_area = QgsDistanceArea()
            self.distance_area.setSourceCrs(crs, project.transformContext())
            ellipsoid = project.ellipsoid()
            if not ellipsoid or ellipsoid == 'NONE':
                ellipsoid = 'EPSG:7030'  # WGS 84
            self.distance_area.setEllipsoid(ellipsoid)
        else:
            self.factor = QgsUnitTypes.fromUnitToUnitFactor(
                crs.mapUnits(), Qgis.DistanceUnit.Meters
            )

    def segment(self, a: QgsPointXY, b: QgsPointXY) -> float:
        if self.distance_area is not None:
            length = self.distance_area.measureLine(a, b)
            return self.distance_area.convertLengthMeasurement(length, Qgis.DistanceUnit.Meters)
        return math.hypot(b.x() - a.x(), b.y() - a.y()) * self.factor

    def cumulative(self, points: List[QgsPointXY]) -> List[float]:
        distances = [0.0]
        for i in range(1, len(points)):
            distances.append(distances[-1] + self.segment(points[i - 1], points[i]))
        return distances

    def along(self, vertices: List[QgsPointXY], vertex_distances: List[float],
              points: List[QgsPointXY], planar_positions: List[float]) -> List[float]:
        """ Distance of each sampled point, measured along the real line
        (through its vertices), and not from sampled point to sampled point,
        which would "cut" the corners of the line.

        planar_positions: planar position of each point along the line (in
        project units), as used to place it.
        """
        planar_vertices = [0.0]
        for i in range(1, len(vertices)):
            planar_vertices.append(
                planar_vertices[-1] + math.hypot(vertices[i].x() - vertices[i - 1].x(),
                                                 vertices[i].y() - vertices[i - 1].y())
            )

        distances = []
        segment = 0
        for point, position in zip(points, planar_positions):
            while segment < len(vertices) - 2 and position > planar_vertices[segment + 1]:
                segment += 1
            distances.append(vertex_distances[segment] + self.segment(vertices[segment], point))
        return distances


def sample_points(line: QgsGeometry, step: float, max_samples: int, count: Optional[int] = None):
    """ Points evenly spaced along the line (ends included), at the given
    step, with at most max_samples points.

    count: imposed number of points (instead of the step). For the same
    line, the same number of points gives exactly the same points: a client
    can thus request layers in several times and superpose their profiles.

    Returns the list of the points and their planar position along the
    line.
    """
    length = line.length()
    if length <= 0:
        point = line.vertexAt(0)
        return [QgsPointXY(point.x(), point.y())], [0.0]

    if count is None:
        count = int(math.ceil(length / step)) + 1 if step and step > 0 else max_samples
    count = max(2, min(count, max_samples))

    points = []
    positions = []
    for i in range(count):
        position = length * i / (count - 1)
        point = line.interpolate(position).asPoint()
        points.append(QgsPointXY(point.x(), point.y()))
        positions.append(position)
    return points, positions
