# Elevation Profile Server – QGIS Server Plugin

**Elevation Profile Server** is a QGIS Server plugin that computes elevation profiles along a
line, from the elevation layers of a QGIS project and from an online global elevation
model (Copernicus GLO-30).
It exposes a dedicated `PROFILE` service with two operations:

- **GetElevationLayers** — List the elevation layers of the project.
- **GetElevationProfile** — Profile of one or several elevation layers along a polyline.

**Documentation (French / English): https://seboon.github.io/elevationProfileServer/**

It is a standard QGIS Server plugin, usable by any WebGIS built on QGIS Server. It was
primarily developed for **Lizmap Web Client**, where it feeds the elevation profile of the
measure tools.

> **Lizmap users: what to install**
>
> | Your Lizmap | Install on QGIS Server | Install in Lizmap |
> |---|---|---|
> | Fork [Seboon/lizmap-web-client](https://github.com/Seboon/lizmap-web-client) | this plugin | nothing: the profile tool is built into the fork (*Measure* menu); the module is **not** needed |
> | Official Lizmap Web Client 3.9 / 3.10 | this plugin | the module [lizmap-elevationprofile-module](https://github.com/Seboon/lizmap-elevationprofile-module) (profile tool in the bottom dock) |
>
> With the official Lizmap, the plugin alone shows nothing: Lizmap neither relays its requests nor
> has a profile tool. See [Use with Lizmap](#use-with-lizmap).

---

## Elevation layers

A layer is an elevation layer when it is declared as such in QGIS Desktop:
**Layer Properties > Elevation**, *Represents elevation surface* (QGIS 3.38+: mode
"Represents Elevation Surface"). The plugin then uses the same settings as the QGIS
Desktop elevation profile tool:

- the **band** holding the elevation, the **Z scale** and the **Z offset**
  (e.g. a DEM stored in centimetres: scale 0.01);
- the **profile symbology** (line, fill below, fill above) and its **colours**;
- *Show by default in elevation profile plots*, used by the client to pre-check the layer.

Only raster layers are supported for now. Layers hidden in the WebGIS layer tree are
listed too, as long as the user is allowed to read them. Layers excluded from the WMS
publication of the project (**Project Properties > QGIS Server > WMS > Exclude layers**,
directly or through a parent group) are never listed nor sampled.

Elevations are returned in the unit of the layer values, after the Z scale and the Z
offset (usually metres).

---

## Online source: Copernicus DEM GLO-30

In addition to the project layers, the plugin offers **Copernicus DEM GLO-30**, a free
worldwide elevation model at 30 m, read on demand from its public cloud-optimised GeoTIFF
tiles (1° × 1°) through GDAL (`/vsicurl/`): only the needed bytes are downloaded, and the
tiles are cached. It is always listed, checked by default only when the project has no
elevation layer of its own.

Things to know about this source:

- it is a **Digital Surface Model** (buildings and vegetation included), not a terrain
  model;
- its heights refer to the **EGM2008 geoid**, not to a national vertical datum (e.g.
  NGF-IGN69 in France): expect differences of several decimetres with local DEMs;
- ocean areas have no tiles (no value);
- the licence requires this attribution, returned in the `attribution` field of
  `GetElevationLayers`, which the client must display:
  *© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under
  COPERNICUS by the European Union and ESA; all rights reserved*;
- QGIS Server must be able to reach the Internet (set `GDAL_HTTP_PROXY` if it sits behind
  a proxy).

### Disk cache

The tiles are made of internal blocks of 1024 × 1024 pixels: reading a single elevation
means downloading and decompressing the whole block that holds it (1 to 3 MB). Every block
read is therefore kept in a **disk cache shared by all the QGIS Server processes**
(py-qgis-server runs several) and kept across restarts. A profile in an area already seen
downloads nothing, not even the tile header: on a 3.6 km line, 0.02 s instead of 0.8 s on a
fast connection (measured with a simulated 4 MB/s link).

- Location: `ELEVATIONPROFILE_COPERNICUS_CACHE_DIR`, by default
  `~/.cache/elevationprofile-copernicus` of the user running QGIS Server, or the temporary
  directory if it is not writable. On Debian 13, `/tmp` is in memory and emptied at each
  reboot: prefer a dedicated directory, e.g. `/var/cache/elevationprofile` owned by the user
  of QGIS Server.
- Size: `ELEVATIONPROFILE_COPERNICUS_CACHE_MB` (default 2048). A block covers about
  1000 km² (4 MB): 2 GB are enough for about the area of metropolitan France. The least
  recently used blocks are deleted first. `0` disables the cache.

---

## Configuration

Environment variables of QGIS Server (or py-qgis-server):

| Variable | Default | Meaning |
|---|---|---|
| `ELEVATIONPROFILE_COPERNICUS` | `1` | `0` disables the Copernicus source |
| `ELEVATIONPROFILE_COPERNICUS_URL` | `https://copernicus-dem-30m.s3.amazonaws.com/{name}/{name}.tif` | Tile URL template (`{name}`: tile name), e.g. for a local mirror |
| `ELEVATIONPROFILE_COPERNICUS_CACHE_DIR` | `~/.cache/elevationprofile-copernicus` | Disk cache of the Copernicus blocks (see above) |
| `ELEVATIONPROFILE_COPERNICUS_CACHE_MB` | `2048` | Maximum size of the disk cache, in MB (`0`: no cache) |
| `ELEVATIONPROFILE_MAX_SAMPLES` | `2000` | Maximum number of points of a profile |

---

## Installation

Copy the plugin directory into:

```text
<qgis_server_plugins_path>/elevationProfileServer/
```

It contains `__init__.py`, `server.py`, `service.py`, `filter.py`, `elevation.py`,
`copernicus.py`, `logger.py`, `metadata.txt` and `icon.png`. Requires QGIS Server 3.34 or later, QGIS 4 included.

Restart QGIS Server and check the logs for:

```text
Init server version "X.Y.Z"
```

The plugin is also available in the official QGIS plugin repository, so it can be
installed with [qgis-plugin-manager](https://github.com/3liz/qgis-plugin-manager):

```bash
qgis-plugin-manager install "Elevation Profile Server"
```

---

## Quick start (any WebGIS)

QGIS Server needs the project with `MAP=` (unless it is set by `QGIS_PROJECT_FILE`):

```bash
# Elevation layers of the project
curl "https://example.org/qgis/?MAP=/srv/projects/site.qgs&SERVICE=PROFILE&REQUEST=GetElevationLayers"

# Profile along a 2-segment line in Lambert-93, on two layers
curl "https://example.org/qgis/?MAP=/srv/projects/site.qgs&SERVICE=PROFILE&REQUEST=GetElevationProfile\
&LAYERS=mnt_d609de4c,copernicus_glo30&CRS=EPSG:2154\
&GEOMETRY=652000,6862000;653500,6862000;654000,6863000"
```

`GEOMETRY` can be long: the requests are also accepted as `POST`, with the parameters in a
form-encoded body (`application/x-www-form-urlencoded`), e.g. in JavaScript:

```js
const response = await fetch('https://example.org/qgis/', {
  method: 'POST',
  body: new URLSearchParams({
    MAP: '/srv/projects/site.qgs',
    SERVICE: 'PROFILE',
    REQUEST: 'GetElevationProfile',
    LAYERS: 'mnt_d609de4c',
    CRS: 'EPSG:3857',
    // OpenLayers LineString coordinates [[x, y], ...] -> "x1,y1;x2,y2;..."
    GEOMETRY: line.getCoordinates().map((c) => c.join(',')).join(';'),
  }),
});
const data = await response.json();
if (!response.ok) throw new Error(data.message);
// data.x: distances in metres, data.profiles[0].y: elevations (null = no value)
// -> draw them with any chart library (Chart.js, Plotly, D3, ...)
```

Things to know when calling QGIS Server from a browser:

- **CORS**: if the page is not served from the same domain as QGIS Server, the web server
  in front of QGIS Server (nginx, Apache) must send the `Access-Control-Allow-Origin`
  header. The plugin does not add it.
- **Layer rights**: they are applied only if an access control filter is registered in
  QGIS Server. Without one, every elevation layer of the project is readable by anyone
  who can reach QGIS Server.
- **Copernicus**: every profile in a new area makes QGIS Server download data. On a public
  server, keep `ELEVATIONPROFILE_MAX_SAMPLES` reasonable, or disable the source.

---

## Use with Lizmap

The browser cannot send these requests to QGIS Server directly: in Lizmap, QGIS Server
must stay private, and only Lizmap's OGC proxy adds the user identity needed by the layer
rights (see below). The client therefore sends `SERVICE=WMS&REQUEST=GetElevationLayers` /
`GetElevationProfile` to Lizmap's OGC URL (`lizUrls.wms`), and Lizmap relays them to QGIS
Server like `GetStyles`.

- **Fork [Seboon/lizmap-web-client](https://github.com/Seboon/lizmap-web-client)**:
  works out of the box. It relays both requests (`service.classic.php`,
  `WMSRequest.php`) and provides the profile panel of the *Measure* menu
  (`assets/src/modules/measures/ElevationProfile.js`): several superposed curves,
  symbology and colours from QGIS, Copernicus.
- **Official Lizmap Web Client 3.9 / 3.10**: its proxy answers *request not supported* to
  these two requests, and it has no profile panel. Install the module
  [lizmap-elevationprofile-module](https://github.com/Seboon/lizmap-elevationprofile-module):
  it relays the requests (with the same checks as the map) and adds the profile tool of the
  fork in the bottom dock.

### Security: go through Lizmap, keep QGIS Server private

Lizmap requires the QGIS Server URL to stay **private**, reachable only from Lizmap's PHP
(see the Lizmap documentation, *Pre-requirements*). This matters for this plugin:

- the layer rights are checked by QGIS Server's access control filters, i.e. by the
  `lizmap_server` plugin;
- `lizmap_server` identifies the user through the `X-Lizmap-User` / `X-Lizmap-User-Groups`
  headers, which are added by **Lizmap's OGC proxy only**;
- a request sent directly to QGIS Server (e.g. `/ows/`) carries no such header:
  `lizmap_server` then applies the default rights, **every layer is readable**.

Lizmap's proxy only relays `SERVICE=WMS`, `WFS` and `WMTS`: that is why the requests are
sent as `SERVICE=WMS`. On the QGIS Server side, the plugin's filter (`filter.py`) renames
`SERVICE=WMS` into `SERVICE=PROFILE` for these two requests only.

## Access control

Both operations first leave out the layers excluded from the WMS publication of the
project, then check `server_iface.accessControls().layerReadPermission(layer)` for
every layer — QGIS Server's native access control aggregator, which combines every
registered `QgsAccessControlFilter` (e.g. `lizmap_server`'s).

- `GetElevationLayers` omits the layers the user cannot read;
- `GetElevationProfile` answers `403` for such a layer;
- if no access control filter is registered (plugin used without Lizmap), nothing is
  restricted;
- if the check itself fails, the layer is refused (and the error is logged).

---

## `GetElevationLayers`

```text
SERVICE=PROFILE (or SERVICE=WMS, see above)
REQUEST=GetElevationLayers
```

Response (`200`, `application/json`), layers in the order of the project layer tree:

```json
{
  "result": true,
  "layers": [
    {
      "id": "mnt_d609de4c_...",
      "name": "mnt",
      "title": "MNT 1 m",
      "group": ["Relief", "Détail"],
      "type": "raster",
      "source": "project",
      "default_visible": true,
      "symbology": "fill_below",
      "line_color": "rgba(0,0,255,1)",
      "fill_color": "rgba(140,221,204,1)",
      "nom": "mnt",
      "has_elevation": true
    },
    {
      "id": "copernicus_glo30",
      "name": "copernicus_glo30",
      "title": "Copernicus GLO-30 (DSM, online)",
      "group": [],
      "type": "raster",
      "source": "online",
      "default_visible": false,
      "symbology": "fill_below",
      "line_color": "rgba(214,39,40,1)",
      "fill_color": "rgba(214,39,40,1)",
      "attribution": "© DLR e.V. 2010-2014 and ..."
    }
  ]
}
```

`nom` and `has_elevation` are kept for compatibility with older clients.

## `GetElevationProfile`

```text
SERVICE=PROFILE (or SERVICE=WMS, see above)
REQUEST=GetElevationProfile
GEOMETRY=x1,y1;x2,y2;...;xn,yn
LAYERS=<id>,<id>,...        (ids from GetElevationLayers)
CRS=EPSG:2154               (optional: CRS of GEOMETRY, default: the project CRS)
                            GEOMETRY is always x,y: easting,northing, or lon,lat in EPSG:4326
SAMPLES=537                 (optional: number of points, instead of the step)
```

`SAMPLES` imposes the number of points: for the same line, the same number gives exactly
the same points. A client can thus request the layers in several times and superpose their
profiles, e.g. the project layers first (fast), then Copernicus (slower) with
`SAMPLES` = number of points of the first answer.

All the requested layers are sampled at the **same points**, so that their curves can be
drawn together and read at the same place. The step is the pixel size of the finest
layer, converted into the units of `CRS` (a raster in degrees in a project in metres is
handled correctly), capped to `ELEVATIONPROFILE_MAX_SAMPLES` points.

Response (`200`, `application/json`):

```json
{
  "x": [0, 7.86, 15.72, "..."],
  "coords": [[x1, y1], [x2, y2], "..."],
  "vertices": [0, 1500, 2609.1],
  "distance": "planar",
  "profiles": [
    {"id": "mnt_d609...", "name": "mnt", "title": "mnt", "y": [245.0, 245.4, null, "..."]}
  ]
}
```

- `x`: distance of each point from the start of the line, in **metres**, measured along
  the line. `distance` says how: `planar` in projected CRS (like QGIS Desktop), 
  `ellipsoidal` in geographic CRS and in Pseudo-Mercator (EPSG:3857), whose planar
  distances are strongly stretched away from the equator;
- `coords`: the points, in `CRS`;
- `vertices`: distance of each vertex of `GEOMETRY`;
- `profiles[].y`: elevation of each point (`null` where the layer has no value), band,
  Z scale and Z offset applied.

**Original format**: with `LAYER=<layer name>` instead of `LAYERS`, the response is
`{"x": [...], "y": [...], "coords": [...]}` for that layer.

## Errors

Any failure returns a non-`200` status (`400` missing/invalid parameter or layer that is
not an elevation layer, `403` access denied, `404` layer not found, `500` internal error)
with a JSON body:

```json
{"status": "fail", "request_id": "...", "message": "human-readable reason"}
```

---

## Documentation

The documentation is in `help/` (Sphinx, French and English), published on GitHub Pages by
`.github/workflows/docs.yml`. To build it locally:

```bash
pip install -r help/requirements.txt
python -m sphinx -b html help/source/fr help/build/html/fr
python -m sphinx -b html help/source/en help/build/html/en
```

---

## Logging

The plugin uses a dedicated logger to record initialization, request handling, errors,
and JSON serialization issues. Logs include the `X-Request-ID` header when provided.

Each Copernicus read is logged with its duration and where its blocks came from, e.g.
`Copernicus: 537 points, 2 blocks (1 from the disk cache, 1 downloaded) in 1.35 s`.

---

## License

This plugin is released under the GNU GPL v2 or later.

## Author

Sébastien Poudroux – Kheper 3D
Email: sebastien.poudroux@kheper3d.com
