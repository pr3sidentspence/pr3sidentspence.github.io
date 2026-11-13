"""heaps_building.py — the Bank of Nova Scotia / A. A. Heaps Building, 254 Portage Ave (SW corner of Portage and Garry),
as pfviewer pieces with its corner dome (Mike, 2026-11-02: "a bit of a hero building with a landmark dome"; it was
missing because five Goad-era pieces on the lot never died, so the OSM outline way/307188163 stayed hidden).

    ~/.venvs/pfgis/bin/python tools/heaps_building.py

History: built 1908–1910 for the Bank of Nova Scotia (Darling & Pearson, Toronto; Thomas Kelly & Sons), English terra
cotta on a steel frame, "high dome and corner portal" — https://mhs.mb.ca/docs/sites/bankofnovascotia.shtml. 1930–31:
Jordan & Over extended it along Portage, doubling that frontage, in matching terra cotta —
https://manitoba.ca/chc/hrb/plaques/plaq0058.html, https://winnipegarchitecture.ca/places/254-258-portage-avenue/.

Pieces: the OSM outline (4 levels, 16 m) split by a line parallel to Garry halfway along the Portage front — the 1910
bank on the Garry side, the 1931 addition to the west; a drum and dome over the rounded corner (sizes from Mike's
aerial view, by eye). The Goad pieces under each half die just before that half's construction starts
(data/building_history.json). Colours from Mike's Street View photo: pale terra cotta, dark grey dome. Written into
data/pastforward_2026_additions.geojson (its own features replaced on a re-run); every piece keeps the OSM id so the
city-tile builder leaves the outline out. Footprint © OpenStreetMap contributors (ODbL)."""
import os, json, math, uuid
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import split
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG, OSM_ID = 'tools/heaps_building.py', 'way/307188163'
OSM_RING = [(-97.1414026, 49.894223), (-97.1412672, 49.8939745), (-97.1412167, 49.8938819), (-97.1408823, 49.8939992),
            (-97.1410382, 49.8942845), (-97.1410523, 49.8942997), (-97.1410731, 49.8943111), (-97.1410985, 49.8943179),
            (-97.1411258, 49.8943191), (-97.1411526, 49.8943148), (-97.1414026, 49.894223)]
GARRY = ((-97.1408823, 49.8939992), (-97.1410382, 49.8942845))      # the outline's Garry St wall, south → north
PORTAGE_W = (-97.1414026, 49.894223)                                # its NW corner, the west end of the Portage front
WALL, DOME = '#D3C8B4', '#4A5058'
DOME_R, DOME_INSET, DRUM_TOP_FLOORS, DOME_H = 3.8, 1.2, 4.7, 4.6    # m, m (from both fronts), storeys, m
LON0, LAT0 = OSM_RING[0]
K = 111320 * math.cos(math.radians(LAT0))
xy = lambda p: ((p[0] - LON0) * K, (p[1] - LAT0) * 111320)
ll = lambda p: [round(LON0 + p[0] / K, 7), round(LAT0 + p[1] / 111320, 7)]

outline = Polygon([xy(p) for p in OSM_RING])
g0, g1 = xy(GARRY[0]), xy(GARRY[1]); gl = math.dist(g0, g1); u = ((g1[0] - g0[0]) / gl, (g1[1] - g0[1]) / gl)
n = (-u[1], u[0])                                                   # into the lot from Garry (west)
pw = xy(PORTAGE_W); front = (pw[0] - g0[0]) * n[0] + (pw[1] - g0[1]) * n[1]
cut_at = front / 2
c0 = (g0[0] + n[0] * cut_at - u[0] * 100, g0[1] + n[1] * cut_at - u[1] * 100)
c1 = (g0[0] + n[0] * cut_at + u[0] * 100, g0[1] + n[1] * cut_at + u[1] * 100)
halves = list(split(outline, LineString([c0, c1])).geoms)
east = min(halves, key=lambda h: (h.centroid.x - g0[0]) * n[0] + (h.centroid.y - g0[1]) * n[1]); west = next(h for h in halves if h is not east)
# the corner: where the Garry wall line meets the Portage wall line, the drum inset from both
pe = xy(OSM_RING[-2]); pv = (pw[0] - pe[0], pw[1] - pe[1]); pl = math.hypot(*pv); pv = (pv[0] / pl, pv[1] / pl)
den = u[0] * pv[1] - u[1] * pv[0]; t = ((pe[0] - g0[0]) * pv[1] - (pe[1] - g0[1]) * pv[0]) / den
corner = (g0[0] + u[0] * t, g0[1] + u[1] * t)
d = DOME_R + DOME_INSET; ctr = (corner[0] + (n[0] - u[0]) * d, corner[1] + (n[1] - u[1]) * d)   # in from Garry (n) and from Portage (-u)
drum = Point(ctr).buffer(DOME_R, quad_segs=6)
print(f'Portage front {front:.1f} m, Garry wall {gl:.1f} m; 1910 bank {east.area:.0f} m², 1931 addition {west.area:.0f} m², drum r {DOME_R} m')

common = {'address': '254 Portage Avenue', 'material': 'stone', 'wall_color': WALL, 'osm_id': OSM_ID, 'cohort': 'manual',
          'source_file': TAG, 'died_basis': 'still_standing', 'born_basis': 'documented',
          'footprint_source': 'OSM way/307188163 (ODbL), split by eye at half the Portage front; drum sized from an aerial view',
          'sources': ['https://mhs.mb.ca/docs/sites/bankofnovascotia.shtml', 'https://manitoba.ca/chc/hrb/plaques/plaq0058.html',
                      'https://winnipegarchitecture.ca/places/254-258-portage-avenue/']}
PIECES = [   # key, name, polygon, extra props
    ('bank', 'Bank of Nova Scotia', east, {'floors': 4, 'roof_type': 'flat', 'born': '1910-06-01', 'construction_months': 24,
                                           'date_precision': {'born': 'year'}}),
    ('addition', 'Bank of Nova Scotia (1931 addition)', west, {'floors': 4, 'roof_type': 'flat', 'born': '1931-06-01', 'construction_months': 12,
                                                              'date_precision': {'born': 'year'}}),
    ('dome', 'Bank of Nova Scotia (corner dome)', drum, {'base_floors': 4, 'floors': DRUM_TOP_FLOORS, 'roof_type': 'dome', 'roof_height': DOME_H,
                                                        'roof_color': DOME, 'parapet': False, 'born': '1910-06-01', 'construction_months': 24,
                                                        'date_precision': {'born': 'year'}}),
]
NS = uuid.UUID('3b1f6c0e-8a2d-4f57-9e64-1c0a7d2b9e55')
path = os.path.join(DATA, 'pastforward_2026_additions.geojson'); add = json.load(open(path))
add['features'] = [f for f in add['features'] if f['properties'].get('source_file') != TAG]
for key, name, poly, extra in PIECES:
    uid = str(uuid.uuid5(NS, key))
    ring = [ll(p) for p in poly.exterior.coords]
    props = {'uid': uid, 'pf_uid': uid, 'name': name, **common, 'area_m2': round(poly.area, 1), **extra}
    add['features'].append({'type': 'Feature', 'properties': props, 'geometry': {'type': 'Polygon', 'coordinates': [ring]}})
json.dump(add, open(path, 'w'), ensure_ascii=False)

# the Goad pieces under each half die the month before that half's construction starts
from shapely.geometry import shape
hp = os.path.join(DATA, 'building_history.json'); H = json.load(open(hp))
geo = Polygon([xy(p) for p in OSM_RING]); n_set = 0
for line in open(os.path.join(DATA, 'pastforward_2026_assessment.geojson')):
    line = line.strip().rstrip(',')
    if not line.startswith('{"type":"Feature"'): continue
    f = json.loads(line); g = f.get('geometry'); p = f['properties']
    if not g or g['type'] not in ('Polygon', 'MultiPolygon') or p.get('died'): continue
    s = shape(g); s = Polygon([xy(c) for c in (s.exterior.coords if s.geom_type == 'Polygon' else max(s.geoms, key=lambda q: q.area).exterior.coords)])
    if not s.intersects(geo) or s.intersection(geo).area < 0.2 * s.area: continue
    in_east = s.intersection(east).area >= s.intersection(west).area
    died, by = ('1908-05-01', 'the Bank of Nova Scotia (1908–1910)') if in_east else ('1930-05-01', 'its 1930–31 addition along Portage')
    uid = p['pf_uid']; e = H['buildings'].setdefault(uid, {})
    e.setdefault('name', p.get('name') or 'Goad piece'); e['notes'] = f'cleared for {by} at 254 Portage ({TAG}, Mike 2026-11-02)'
    e['set'] = {**e.get('set', {}), 'died': died, 'died_basis': 'replaced_by_later_building', 'date_precision': {'died': 'year'}}
    n_set += 1; print(f'  {uid} {p.get("name")!s:24} born {p.get("born")} → died {died}')
json.dump(H, open(hp, 'w'), ensure_ascii=False, indent=1)
print(n_set, 'pieces given died dates;', len(PIECES), 'pieces written to', path)
