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

 Online elevation source: Copernicus DEM GLO-30.

 Worldwide Digital SURFACE Model (buildings and vegetation included) at
 30 m, heights referred to the EGM2008 geoid. Freely distributed as 1 x 1
 degree cloud-optimised GeoTIFF tiles (COG), read remotely by GDAL
 (/vsicurl/): only the needed bytes are downloaded, as
 qwc-elevation-service does for QWC2.

 The tiles are made of internal blocks of 1024 x 1024 pixels: reading a
 single elevation means downloading and decompressing the whole block that
 holds it (1 to 3 MB). Every block read is therefore kept in a disk cache
 shared by all the QGIS Server processes (py-qgis-server runs several) and
 kept across restarts: a profile in an area already seen downloads
 nothing, not even the tile header.

 Configuration (environment variables of QGIS Server):
 - ELEVATIONPROFILE_COPERNICUS: '0' disables the source (default '1');
 - ELEVATIONPROFILE_COPERNICUS_URL: URL template of the tiles, {name} being
   replaced by the tile name (default: the public mirror on AWS);
 - ELEVATIONPROFILE_COPERNICUS_CACHE_DIR: directory of the disk cache
   (default: ~/.cache/elevationprofile-copernicus of the user running QGIS
   Server, else the temporary directory);
 - ELEVATIONPROFILE_COPERNICUS_CACHE_MB: maximum size of the cache in MB
   (default 2048, about 500 blocks, a block covering about 1000 km2;
   0 disables the disk cache).
 The server must be able to reach the Internet (see GDAL_HTTP_PROXY if QGIS
 Server is behind a proxy).
"""

import json
import math
import os
import tempfile
import time

from collections import OrderedDict
from typing import Dict, List, Optional, Tuple

import numpy

from qgis.core import (
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsPointXY,
    QgsProject,
)

from .logger import Logger

LAYER_ID = 'copernicus_glo30'

TITLE = 'Copernicus GLO-30 (DSM, online)'

ATTRIBUTION = (
    '© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 '
    'provided under COPERNICUS by the European Union and ESA; all rights reserved'
)

DEFAULT_URL = 'https://copernicus-dem-30m.s3.amazonaws.com/{name}/{name}.tif'

# Resolution of the tiles: 1 arc second in latitude.
RESOLUTION_DEGREES = 1.0 / 3600.0

# Number of tiles kept open (GDAL caches the headers of the COGs: the next
# profiles in the same area are much faster).
_CACHE_SIZE = 16

_datasets = OrderedDict()

_gdal_configured = False


def enabled() -> bool:
    return os.environ.get('ELEVATIONPROFILE_COPERNICUS', '1').strip().lower() not in ('0', 'false', 'no', 'off')


def url_template() -> str:
    return os.environ.get('ELEVATIONPROFILE_COPERNICUS_URL', DEFAULT_URL)


# =====================================================
# DISK CACHE
# =====================================================

def cache_max_bytes() -> int:
    try:
        return max(0, int(os.environ.get('ELEVATIONPROFILE_COPERNICUS_CACHE_MB', '2048'))) * 1024 * 1024
    except ValueError:
        return 2048 * 1024 * 1024


_cache_dir_logged = None


def _candidate_cache_dirs() -> List[str]:
    """ Possible directories of the disk cache, in order of preference: the
    configured one, then the cache directory of the user running QGIS Server
    (persistent), then the temporary directory (on Debian 13, /tmp is in
    memory and emptied at each reboot: last resort).
    """
    configured = os.environ.get('ELEVATIONPROFILE_COPERNICUS_CACHE_DIR')
    if configured:
        return [configured]

    candidates = []
    user_cache = os.environ.get('XDG_CACHE_HOME') or os.path.join(os.path.expanduser('~'), '.cache')
    if user_cache and not user_cache.startswith('~'):
        candidates.append(os.path.join(user_cache, 'elevationprofile-copernicus'))
    candidates.append(os.path.join(tempfile.gettempdir(), 'elevationprofile-copernicus'))
    return candidates


def cache_dir() -> Optional[str]:
    """ Directory of the disk cache, created if needed; None if the cache
    is disabled or if no directory can be used.
    """
    global _cache_dir_logged

    if cache_max_bytes() <= 0:
        return None

    for path in _candidate_cache_dirs():
        try:
            os.makedirs(path, exist_ok=True)
            if not os.access(path, os.W_OK):
                continue
        except OSError:
            continue
        if _cache_dir_logged != path:
            Logger().info(f'Copernicus disk cache: {path} (max {cache_max_bytes() // (1024 * 1024)} MB)')
            _cache_dir_logged = path
        return path

    Logger().warning('Copernicus disk cache unavailable: no writable directory')
    return None


def _write_atomic(path: str, write) -> None:
    """ Writes a file under a temporary name, then renames it: another
    process never reads a half-written file.
    """
    tmp = f'{path}.{os.getpid()}.tmp'
    try:
        with open(tmp, 'wb') as f:
            write(f)
        os.replace(tmp, path)
    except OSError as error:
        Logger().warning(f'Copernicus cache: unable to write {path}: {error}')
        try:
            os.remove(tmp)
        except OSError:
            pass


def _evict(directory: str) -> None:
    """ Deletes the least recently used blocks when the cache exceeds its
    maximum size (down to 90 % of that size).
    """
    max_bytes = cache_max_bytes()
    try:
        entries = [e for e in os.scandir(directory) if e.name.endswith('.npy') and e.is_file()]
        stats = [(e.stat().st_mtime, e.stat().st_size, e.path) for e in entries]
    except OSError:
        return

    total = sum(size for _, size, _ in stats)
    if total <= max_bytes:
        return

    for _, size, path in sorted(stats):
        try:
            os.remove(path)
            total -= size
        except OSError:
            pass
        if total <= max_bytes * 0.9:
            break


def layer_info(default_visible: bool) -> dict:
    """ Description of the source for GetElevationLayers. """
    return {
        'id': LAYER_ID,
        'name': LAYER_ID,
        'title': TITLE,
        'group': [],
        'type': 'raster',
        'source': 'online',
        'default_visible': default_visible,
        # Filled below the line, like a DEM in the QGIS profile tool; the
        # client makes the fill transparent.
        'symbology': 'fill_below',
        'line_color': 'rgba(214,39,40,1)',
        'fill_color': 'rgba(214,39,40,1)',
        'attribution': ATTRIBUTION,
    }


def tile_name(longitude: float, latitude: float) -> str:
    """ Name of the 1 degree tile holding the point, e.g.
    Copernicus_DSM_COG_10_N45_00_E005_00_DEM pour (5.7, 45.2).
    """
    lat = int(math.floor(latitude))
    lon = int(math.floor(longitude))
    ns = 'N' if lat >= 0 else 'S'
    ew = 'E' if lon >= 0 else 'W'
    return f'Copernicus_DSM_COG_10_{ns}{abs(lat):02d}_00_{ew}{abs(lon):03d}_00_DEM'


def _configure_gdal(gdal) -> None:
    global _gdal_configured
    if _gdal_configured:
        return
    # GDAL doesn't list the remote "directory" when opening a tile, and only
    # tries .tif files: far fewer HTTP requests.
    gdal.SetConfigOption('GDAL_DISABLE_READDIR_ON_OPEN', 'EMPTY_DIR')
    gdal.SetConfigOption('CPL_VSIL_CURL_ALLOWED_EXTENSIONS', '.tif')
    gdal.SetConfigOption('VSI_CACHE', 'TRUE')
    # Fewer network round trips when opening a tile: all the headers of the
    # COG read in a single request.
    defaults = {
        'GDAL_HTTP_TIMEOUT': '20',
        'GDAL_INGESTED_BYTES_AT_OPEN': '32768',
        'GDAL_HTTP_MERGE_CONSECUTIVE_RANGES': 'YES',
    }
    for key, value in defaults.items():
        # A value set by the administrator (environment) is kept.
        if not gdal.GetConfigOption(key):
            gdal.SetConfigOption(key, value)
    _gdal_configured = True


def _open_tile(gdal, name: str):
    """ Opens a tile (or None if it doesn't exist: ocean areas, or tile
    unreachable). The open tiles are kept in a cache.
    """
    if name in _datasets:
        _datasets.move_to_end(name)
        return _datasets[name]

    url = '/vsicurl/' + url_template().format(name=name)
    gdal.PushErrorHandler('CPLQuietErrorHandler')
    try:
        dataset = gdal.Open(url)
    except Exception:
        # GDAL in exceptions mode (gdal.UseExceptions(), enabled by another
        # plugin for instance): missing tile or server unreachable.
        dataset = None
    finally:
        gdal.PopErrorHandler()

    if dataset is None:
        Logger().info(f'Copernicus tile not available: {name}')

    _datasets[name] = dataset
    while len(_datasets) > _CACHE_SIZE:
        _datasets.popitem(last=False)
    return dataset


def step_in_project_units(point: QgsPointXY, project_crs: QgsCoordinateReferenceSystem,
                          project: QgsProject) -> Optional[float]:
    """ Size of a Copernicus pixel (1 arc second), in project units, near
    the point.
    """
    wgs84 = QgsCoordinateReferenceSystem('EPSG:4326')
    try:
        to_wgs84 = QgsCoordinateTransform(project_crs, wgs84, project)
        from_wgs84 = QgsCoordinateTransform(wgs84, project_crs, project)
        p1 = to_wgs84.transform(point)
        p2 = QgsPointXY(p1.x(), p1.y() + RESOLUTION_DEGREES)
        q1 = from_wgs84.transform(p1)
        q2 = from_wgs84.transform(p2)
        step = math.hypot(q2.x() - q1.x(), q2.y() - q1.y())
    except Exception:
        return None
    return step if step > 0 else None


def _tile_info(gdal, name: str, directory: Optional[str]) -> Optional[Dict]:
    """ Georeferencing, size, block size and nodata value of a tile. Read
    from the disk cache if they are there (no network access), else by
    opening the tile, then kept in the cache. None if the tile doesn't exist
    (ocean areas) or can't be reached.
    """
    path = os.path.join(directory, f'{name}.json') if directory else None
    if path:
        try:
            with open(path, encoding='utf-8') as f:
                return json.load(f)
        except (OSError, ValueError):
            pass

    dataset = _open_tile(gdal, name)
    if dataset is None:
        return None

    band = dataset.GetRasterBand(1)
    block_width, block_height = band.GetBlockSize()
    info = {
        'geotransform': list(dataset.GetGeoTransform()),
        'width': dataset.RasterXSize,
        'height': dataset.RasterYSize,
        'block_width': block_width,
        'block_height': block_height,
        'nodata': band.GetNoDataValue(),
    }
    if path:
        _write_atomic(path, lambda f: f.write(json.dumps(info).encode('utf-8')))
    return info


def _read_block(gdal, name: str, info: Dict, bx: int, by: int,
                directory: Optional[str], stats: Dict[str, int]) -> Optional[numpy.ndarray]:
    """ Values of an internal block of the tile: from the disk cache, or
    downloaded (a single network access for the whole block) then cached.
    """
    path = os.path.join(directory, f'{name}_{bx}_{by}.npy') if directory else None
    if path:
        try:
            block = numpy.load(path, allow_pickle=False)
            # Date of use: the oldest blocks are deleted first.
            try:
                os.utime(path)
            except OSError:
                pass
            stats['cache'] += 1
            return block
        except (OSError, ValueError):
            pass

    dataset = _open_tile(gdal, name)
    if dataset is None:
        return None

    xoff = bx * info['block_width']
    yoff = by * info['block_height']
    width = min(info['block_width'], info['width'] - xoff)
    height = min(info['block_height'], info['height'] - yoff)
    try:
        block = dataset.GetRasterBand(1).ReadAsArray(xoff, yoff, width, height)
    except Exception:
        block = None
    if block is None:
        Logger().warning(f'Copernicus tile could not be read: {name}')
        return None

    block = block.astype(numpy.float32, copy=False)
    stats['network'] += 1

    if path:
        _write_atomic(path, lambda f: numpy.save(f, block, allow_pickle=False))
        _evict(directory)
    return block


def sample(points: List[QgsPointXY], project_crs: QgsCoordinateReferenceSystem,
           project: QgsProject) -> List[Optional[float]]:
    """ Copernicus elevation at each point (points in the project CRS).
    None where there is no data (ocean, tile unreachable).

    The points are grouped by tile then by internal block: each block is
    read once, from the disk cache if it is there, else from the Internet
    (a single access for the whole block).
    """
    from osgeo import gdal  # available with QGIS

    _configure_gdal(gdal)

    started = time.perf_counter()
    stats = {'cache': 0, 'network': 0}
    directory = cache_dir()

    wgs84 = QgsCoordinateReferenceSystem('EPSG:4326')
    transform = QgsCoordinateTransform(project_crs, wgs84, project)

    values: List[Optional[float]] = [None] * len(points)

    by_tile: Dict[str, List[Tuple[int, QgsPointXY]]] = {}
    for index, point in enumerate(points):
        try:
            geo = transform.transform(point)
        except Exception as error:
            # point outside the validity area of the CRS: no value (None)
            Logger().debug(f'Copernicus: point {index} not transformed to WGS 84: {error}')
            continue
        by_tile.setdefault(tile_name(geo.x(), geo.y()), []).append((index, geo))

    for name, items in by_tile.items():
        info = _tile_info(gdal, name, directory)
        if info is None:
            continue

        x0, dx, _, y0, _, dy = info['geotransform']
        nodata = info['nodata']

        by_block: Dict[Tuple[int, int], List[Tuple[int, int, int]]] = {}
        for index, geo in items:
            col = int(math.floor((geo.x() - x0) / dx))
            row = int(math.floor((geo.y() - y0) / dy))
            if not (0 <= col < info['width'] and 0 <= row < info['height']):
                continue
            key = (col // info['block_width'], row // info['block_height'])
            by_block.setdefault(key, []).append((index, col, row))

        for (bx, by), cells in by_block.items():
            block = _read_block(gdal, name, info, bx, by, directory, stats)
            if block is None:
                continue
            for index, col, row in cells:
                value = float(block[row - by * info['block_height'], col - bx * info['block_width']])
                if (nodata is not None and value == nodata) or math.isnan(value):
                    continue
                values[index] = value

    Logger().info(
        f'Copernicus: {len(points)} points, {stats["cache"] + stats["network"]} blocks '
        f'({stats["cache"]} from the disk cache, {stats["network"]} downloaded) '
        f'in {time.perf_counter() - started:.2f} s'
    )
    return values
