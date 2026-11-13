"""giant_tiger.py — the Giant Tiger at Donald and Ellice (2018) as pfviewer pieces instead of a one-colour city-tile box
(Mike, 2026-11-05 issue report: two floors; "leave first floor grey, make new 2nd floor 00FFFF yellow. Remove all windows
except those on the 1st floor of the cut (SW facing) corner").

    ~/.venvs/pfgis/bin/python tools/giant_tiger.py

Pieces, from the OSM outline way/33166397: the ground floor (grey, blank walls) less a 0.8 m strip along the cut
corner, which is a separate one-storey piece so only it gets windows (the strip's back wall is hidden inside the store;
pfviewer leaves windows off walls that face a touching neighbour); the second floor over the whole outline, yellow,
blank. "00FFFF" is cyan, so taken as #FFFF00 yellow (a guess at a transposed hex). Grey: the commercial city palette's
#9C9A96. Year from tools/building_years.json (2018, inferred — see there). Written into
data/pastforward_2026_additions.geojson (its own features replaced on a re-run); every piece keeps the OSM id so the
city-tile builder leaves the outline out. Footprint © OpenStreetMap contributors (ODbL)."""
import os, json, math, uuid
from shapely.geometry import Polygon
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG, OSM_ID = 'tools/giant_tiger.py', 'way/33166397'
OSM_RING = [(-97.1443432, 49.8954694), (-97.1442305, 49.8952646), (-97.1440316, 49.8952036), (-97.1437008, 49.8952792),
            (-97.1438992, 49.8956396), (-97.144282, 49.8955521), (-97.1443432, 49.8954694)]
CUT = (1, 2)                                                        # OSM_RING indices of the SW-facing cut-corner wall
GREY, YELLOW, STRIP_M = '#9C9A96', '#FFFF00', 0.8
LON0, LAT0 = OSM_RING[0]
K = 111320 * math.cos(math.radians(LAT0))
xy = lambda p: ((p[0] - LON0) * K, (p[1] - LAT0) * 111320)
ll = lambda p: [round(LON0 + p[0] / K, 7), round(LAT0 + p[1] / 111320, 7)]

outline = Polygon([xy(p) for p in OSM_RING])
a, b = xy(OSM_RING[CUT[0]]), xy(OSM_RING[CUT[1]]); L = math.dist(a, b); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
n = (-u[1], u[0]) if outline.exterior.is_ccw else (u[1], -u[0])     # into the store from the cut wall
strip = Polygon([a, b, (b[0] + n[0] * STRIP_M, b[1] + n[1] * STRIP_M), (a[0] + n[0] * STRIP_M, a[1] + n[1] * STRIP_M)]).intersection(outline)
ground = outline.difference(strip)
if ground.geom_type == 'MultiPolygon': ground = max(ground.geoms, key=lambda g: g.area)
print(f'cut corner {L:.1f} m; store {outline.area:.0f} m², strip {strip.area:.1f} m²')

common = {'name': 'Giant Tiger', 'address': 'Donald St at Ellice Ave', 'material': 'concrete', 'roof_type': 'flat', 'osm_id': OSM_ID,
          'cohort': 'manual', 'source_file': TAG, 'born': '2018-06-01', 'construction_months': 12, 'born_basis': 'inferred',
          'date_precision': {'born': 'year'}, 'died_basis': 'still_standing',
          'footprint_source': 'OSM way/33166397 (ODbL)', 'sources': ['https://ehansch.com/projects/giant-tiger-winnipeg-and-steinbach-locations/']}
PIECES = [   # key, polygon, extra props
    ('ground', ground, {'floors': 1, 'wall_color': GREY, 'no_windows': True}),
    ('corner', strip, {'floors': 1, 'wall_color': GREY}),
    ('upper', outline, {'base_floors': 1, 'floors': 2, 'wall_color': YELLOW, 'no_windows': True, 'parapet': True}),   # parapet: the tar roof cap, not a yellow top
]
NS = uuid.UUID('5d0c2a71-3e4b-4c8f-a1d6-9b2e7f0c4a13')
path = os.path.join(DATA, 'pastforward_2026_additions.geojson'); add = json.load(open(path))
add['features'] = [f for f in add['features'] if f['properties'].get('source_file') != TAG]
for key, poly, extra in PIECES:
    uid = str(uuid.uuid5(NS, key))
    props = {'uid': uid, 'pf_uid': uid, **common, 'area_m2': round(poly.area, 1), **extra}
    add['features'].append({'type': 'Feature', 'properties': props,
                            'geometry': {'type': 'Polygon', 'coordinates': [[ll(p) for p in poly.exterior.coords]]}})
json.dump(add, open(path, 'w'), ensure_ascii=False)
print(len(PIECES), 'pieces written to', path)
