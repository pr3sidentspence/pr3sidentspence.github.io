"""hargrave_2026_11_06.py — two pieces on Hargrave Street from Mike's issue batch 4 (tools/issue_batches/2026-11-06_batch4.json).

    ~/.venvs/pfgis/bin/python tools/hargrave_2026_11_06.py

  - 73 Hargrave St (OSM way/73318851, a city-tile house): "flat topped mansard" — redrawn as a pfviewer piece (keeps the
    osm_id, so the tiles skip the outline) with roof_type mansard, which the viewer draws with a flat deck. Born the
    tile's year (1970, 'after_predecessor' — not a real date), 2 storeys (OSM building:levels).
  - Glines House (Tremblay Apartments), 7d58275f: "has flat roof addition at the rear (not sure born) extending to the east
    property line" — the strip from the house's east (rear) wall to the east line of its parcel(s) (assessment roll
    2026-09-24), across the house's width. Storeys and born are PLACEHOLDERS (ADD_FLOORS, ADD_BORN).
Written into data/pastforward_2026_additions.geojson (this tool's features replaced on a re-run)."""
import os, csv, json, math, uuid
from shapely import wkt, affinity
from shapely.geometry import shape, box, mapping
from shapely.ops import unary_union
csv.field_size_limit(1 << 30)
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG = 'tools/hargrave_2026_11_06.py'
NOTE = "Mike, 2026-11-06 (issue batch 4)"
GLINES, HARGRAVE73 = '7d58275f-ff0e-4b6c-be8e-4fbbaaf48623', 'way/73318851'
ADD_FLOORS, ADD_BORN = 2, '1950-06-01'
LON0, LAT0 = -97.1404, 49.886; K = 111320 * math.cos(math.radians(LAT0)); KY = 111320
to_m = lambda g: affinity.affine_transform(g, [K, 0, 0, KY, -LON0 * K, -LAT0 * KY])
to_ll = lambda g: affinity.affine_transform(g, [1 / K, 0, 0, 1 / KY, LON0, LAT0])
NS = uuid.UUID('5d0c7a91-3e4f-4b2a-9c61-8f2e7d4b1a03')
feats = []
# 73 Hargrave: the OSM outline
for line in open(os.path.expanduser('~/gisdata/osm/wpg40_buildings.ndjson')):
    b = json.loads(line)
    if b['p']['id'] == 'w' + HARGRAVE73.split('/')[1]: osm = b; break
uid = str(uuid.uuid5(NS, HARGRAVE73))
feats.append({'type': 'Feature', 'geometry': {'type': 'Polygon', 'coordinates': osm['g']},
              'properties': {'uid': uid, 'pf_uid': uid, 'name': '73 Hargrave Street', 'osm_id': HARGRAVE73, 'material': 'brick',
                             'floors': 2, 'roof_type': 'mansard', 'born': '1970-06-01', 'born_basis': 'city-tile year (after_predecessor): a guess',
                             'date_precision': {'born': 'decade'}, 'cohort': 'manual', 'source_file': TAG,
                             'footprint_source': 'OSM way/73318851 (ODbL)', 'notes': NOTE + ': "flat topped mansard".'}})
# Glines House rear addition
house = None
for f in json.load(open(os.path.join(DATA, 'pastforward_2026_assessment.geojson')))['features']:
    if f['properties'].get('uid') == GLINES: house = to_m(shape(f['geometry'])); break
parcels = []
for r in csv.DictReader(open(os.path.expanduser('~/sandbox/data_winnipeg_ca/Assessment_Parcels_20260924.csv'))):
    if not r['Geometry']: continue
    g = to_m(wkt.loads(r['Geometry'])).buffer(0)
    if g.intersects(house) and g.intersection(house).area > 0.2 * house.area: parcels.append((r['Full Address'], g))
lot = unary_union([g for _, g in parcels])
# the lot's depth axis: its longest side
c = list(lot.minimum_rotated_rectangle.exterior.coords)
e = max(((c[i], c[i + 1]) for i in range(4)), key=lambda s: math.dist(*s))
ang = math.degrees(math.atan2(e[1][1] - e[0][1], e[1][0] - e[0][0]))
if abs(ang) > 90: ang -= 180 * (1 if ang > 0 else -1)   # depth axis pointing east
R = lambda g, s=1: affinity.rotate(g, -s * ang, origin=(0, 0))
h, L = R(house), R(lot)
add = R(L.intersection(box(h.bounds[2] - 0.3, h.bounds[1], L.bounds[2] + 1, h.bounds[3])).difference(h), -1)
add = max(getattr(add, 'geoms', [add]), key=lambda g: g.area)
print(f"Glines addition {add.area:.0f} m² on {', '.join(a for a, _ in parcels)}; depth axis {ang:.1f}°")
uid = str(uuid.uuid5(NS, 'glines rear addition'))
feats.append({'type': 'Feature', 'geometry': mapping(to_ll(add.simplify(0.2))),
              'properties': {'uid': uid, 'pf_uid': uid, 'name': 'Glines House (Tremblay Apartments), rear addition', 'material': 'brick',
                             'floors': ADD_FLOORS, 'roof_type': 'flat', 'born': ADD_BORN, 'born_basis': 'PLACEHOLDER',
                             'date_precision': {'born': 'decade'}, 'cohort': 'manual', 'source_file': TAG,
                             'footprint_source': 'house rear wall to the east line of its parcel (assessment roll 2026-09-24); storeys a guess',
                             'notes': NOTE + ': "has flat roof addition at the rear (not sure born) extending to the east property line".'}})
path = os.path.join(DATA, 'pastforward_2026_additions.geojson'); A = json.load(open(path))
A['features'] = [f for f in A['features'] if f['properties'].get('source_file') != TAG] + feats
json.dump(A, open(path, 'w'), ensure_ascii=False)
print(len(feats), 'pieces')
