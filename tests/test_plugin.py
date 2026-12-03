"""End-to-end test of the elevationProfileServer plugin in a real QGIS Server (offscreen).

usage: python3 tests/test_plugin.py <parent dir of an elevationProfileServer folder> <work dir>
(Python of QGIS; the plugin folder is e.g. the content of dist/elevationProfile_<version>.zip)
"""
import json
import os
import sys

os.environ['QT_QPA_PLATFORM'] = 'offscreen'
os.environ['ELEVATIONPROFILE_COPERNICUS'] = '0'  # no Internet here

PLUGIN_PARENT, WORK = sys.argv[1], sys.argv[2]
sys.path.insert(0, PLUGIN_PARENT)

import numpy
from osgeo import gdal, osr
from qgis.core import Qgis, QgsApplication, QgsProject, QgsRasterLayer
from qgis.server import QgsBufferServerRequest, QgsBufferServerResponse, QgsServer

# --- synthetic DEM in Lambert-93: 100 x 100 px of 10 m, elevation in cm = 10000 + 10*col
os.makedirs(WORK, exist_ok=True)
dem = os.path.join(WORK, 'dem.tif')
ds = gdal.GetDriverByName('GTiff').Create(dem, 100, 100, 1, gdal.GDT_Float32)
ds.SetGeoTransform((650000, 10, 0, 6870000, 0, -10))
srs = osr.SpatialReference(); srs.ImportFromEPSG(2154); ds.SetProjection(srs.ExportToWkt())
cols = numpy.tile(numpy.arange(100, dtype='float32'), (100, 1))
ds.GetRasterBand(1).WriteArray(10000 + 10 * cols)
ds = None

app = QgsApplication([], False)
app.initQgis()

project = QgsProject()
project.setCrs(QgsRasterLayer(dem, 'x').crs())
public = QgsRasterLayer(dem, 'mnt')
hidden = QgsRasterLayer(dem, 'mnt_secret')
plain = QgsRasterLayer(dem, 'ortho')  # not an elevation layer
for lyr in (public, hidden):
    props = lyr.elevationProperties()
    props.setEnabled(True)
    props.setZScale(0.01)  # cm -> m
    props.setZOffset(5)
    if hasattr(props, 'setMode'):
        props.setMode(Qgis.RasterElevationMode.RepresentsElevationSurface)
in_group = QgsRasterLayer(dem, 'mnt_in_group')
in_group.elevationProperties().setEnabled(True)
if hasattr(in_group.elevationProperties(), 'setMode'):
    in_group.elevationProperties().setMode(Qgis.RasterElevationMode.RepresentsElevationSurface)
project.addMapLayers([public, hidden, plain])
project.addMapLayer(in_group, False)
project.layerTreeRoot().addGroup('Private').addLayer(in_group)
project.writeEntry('WMSRestrictedLayers', '/', ['mnt_secret', 'Private'])
qgs = os.path.join(WORK, 'site.qgs')
assert project.write(qgs)

server = QgsServer()
import elevationProfileServer
plugin = elevationProfileServer.serverClassFactory(server.serverInterface())


def call(query, method=QgsBufferServerRequest.Method.GetMethod, body=None):
    url = f'http://localhost/?MAP={qgs}&{query}' if method == QgsBufferServerRequest.Method.GetMethod \
        else f'http://localhost/?MAP={qgs}'
    request = QgsBufferServerRequest(url, method, {}, body)
    if body is not None:
        request.setHeader('Content-Type', 'application/x-www-form-urlencoded')
    response = QgsBufferServerResponse()
    server.handleRequest(request, response)
    return response.statusCode(), json.loads(bytes(response.body()).decode())


failures = []


def check(name, condition, detail=''):
    print(('OK   ' if condition else 'FAIL ') + name + (f'  [{detail}]' if not condition else ''))
    if not condition:
        failures.append(name)


print('QGIS', Qgis.version())

code, data = call('SERVICE=PROFILE&REQUEST=GetElevationLayers')
names = [layer['name'] for layer in data.get('layers', [])]
check('GetElevationLayers 200', code == 200, (code, data))
check('only the elevation layer is listed', names == ['mnt'], names)
check('restricted layer is hidden', 'mnt_secret' not in names, names)
check('layer of a restricted group is hidden', 'mnt_in_group' not in names, names)

code, data = call('SERVICE=WMS&VERSION=1.3.0&REQUEST=GetElevationLayers')
check('SERVICE=WMS is renamed into PROFILE', code == 200 and [l['name'] for l in data['layers']] == ['mnt'], (code, data))

geom = '650005,6869500;650995,6869500'
code, data = call(f'SERVICE=PROFILE&REQUEST=GetElevationProfile&LAYERS={public.id()}&GEOMETRY={geom}')
check('GetElevationProfile 200', code == 200, (code, data))
if code == 200:
    y = data['profiles'][0]['y']
    check('distance is 990 m', abs(data['x'][-1] - 990) < 0.5, data['x'][-1])
    check('first elevation = 100 + 5 m', abs(y[0] - 105) < 0.01, y[0])
    check('last elevation = 109.9 + 5 m', abs(y[-1] - 114.9) < 0.01, y[-1])
    check('distance is planar in Lambert-93', data.get('distance') == 'planar', data.get('distance'))

body = f'SERVICE=PROFILE&REQUEST=GetElevationProfile&LAYERS={public.id()}&SAMPLES=50&GEOMETRY={geom}'.encode()
code, data = call('', QgsBufferServerRequest.Method.PostMethod, body)
check('POST GetElevationProfile with SAMPLES=50', code == 200 and len(data['x']) == 50, (code, len(data.get('x', []))))

code, data = call(f'SERVICE=PROFILE&REQUEST=GetElevationProfile&LAYERS={hidden.id()}&GEOMETRY={geom}')
check('restricted layer is refused (403)', code == 403, (code, data))

code, data = call('SERVICE=PROFILE&REQUEST=GetElevationProfile&LAYER=mnt&GEOMETRY=' + geom)
check('original format LAYER=name', code == 200 and 'y' in data, (code, list(data)))

code, data = call(f'SERVICE=PROFILE&REQUEST=GetElevationProfile&LAYERS={plain.id()}&GEOMETRY={geom}')
check('non elevation layer is refused (400)', code == 400, (code, data))

code, data = call('SERVICE=PROFILE&REQUEST=GetElevationProfile&LAYERS=nope&GEOMETRY=' + geom)
check('unknown layer (404)', code == 404, (code, data))

code, data = call('SERVICE=PROFILE&REQUEST=Foo')
check('unknown request (400)', code == 400 and data.get('status') == 'fail', (code, data))

print('\n%d failure(s)' % len(failures))
app.exitQgis()
sys.exit(1 if failures else 0)
