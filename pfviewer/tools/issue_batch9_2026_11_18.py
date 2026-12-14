#!/usr/bin/env python3
"""Mike's notes 2026-11-18 (with crops of the 1920 skyline photo ~/sandbox/refs/WH-000035):
- Scott Block (eac81f97): footprint has a light-court notch in the N and S walls a little west of the middle (the bay with two
  closely spaced window columns); no windows at the W and E ends of the S wall; CAMPBELL STUDIO sign wider. Redrawn as three
  pieces (west block, neck, east block) so each south wall gets its own window columns; eac81f97 removed (its history carried over).
- Royal Furniture (38213ac3): the Coca-Cola ad twice as tall, at the WEST end of the south wall.
- Cotter block (210194dc): "COTTER BRG. - PLUMBING - HEATING."; only two window columns on the south wall.
- Federal Building, 269 Main (OSM way/33164477, now the Victory Building): ready June 1936 after the Exposition Building came
  down in Mar–Apr 1935. Mike: ground storey ~2× height, 6 regular storeys, a half storey of stone above; square tower at the NW
  corner, ~5 storeys higher, an edge jutting out a little, flagpole with a Canadian flag at the centre of its top. FHBRO: seven-storey
  stone building with an eleven-storey angled tower. The tower sits on the footprint's angled NW corner, facing the corner.
Writes (re-runnable): data/building_history.json, data/pastforward_2026_additions.geojson (source_file = this tool)."""
import os, json, math, uuid
from shapely.geometry import shape, Polygon, mapping
from shapely import transform as T
from pyproj import Transformer
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG = 'tools/issue_batch9_2026_11_18.py'
SRC = 'Mike notes 2026-11-18 + 1920 skyline photo WH-000035'
FHBRO = 'https://pc.gc.ca/apps/dfhd/page_fhbro_eng.aspx?id=3812'
WAF = 'https://winnipegarchitecture.ca/places/269-main-street/'
NS = uuid.UUID('9b9a1c2e-1118-4f0b-9b55-2026111809bb')
FW = Transformer.from_crs(4326, 32614, always_xy=True); BW = Transformer.from_crs(32614, 4326, always_xy=True)
to_m = lambda g: T(g, lambda a: np.column_stack(FW.transform(a[:, 0], a[:, 1])))
to_ll = lambda g: T(g, lambda a: np.round(np.column_stack(BW.transform(a[:, 0], a[:, 1])), 7))

A = {f['properties']['uid']: f for f in json.load(open(os.path.join(DATA, 'pastforward_2026_assessment.geojson')))['features']
     if f['properties'].get('uid')}
def U(prefix):
    m = [u for u in A if u.startswith(prefix)]; assert len(m) == 1, prefix; return m[0]
hp = os.path.join(DATA, 'building_history.json'); HJ = json.load(open(hp)); H = HJ['buildings']
def put(prefix, sets, note):
    u = U(prefix); e = H.setdefault(u, {}); e['set'] = {**e.get('set', {}), **sets}
    if note and note not in (e.get('notes') or ''): e['notes'] = ((e.get('notes') or '') + ' ' + note).strip()
    e['sources'] = sorted(set(e.get('sources', []) + [SRC, TAG])); return e

class Frame:   # u along bearing bu, v along bu − 90
    def __init__(self, o, bu):
        self.o = o; self.U = math.radians(bu); self.V = math.radians(bu - 90)
    def pt(self, u, v):
        return (self.o[0] + u * math.sin(self.U) + v * math.sin(self.V), self.o[1] + u * math.cos(self.U) + v * math.cos(self.V))
    def rect(self, u0, u1, v0, v1):   # ring starts with the v0 wall running u0 → u1
        return Polygon([self.pt(u0, v0), self.pt(u1, v0), self.pt(u1, v1), self.pt(u0, v1)])

feats = []
def piece(key, g, props, note):
    u = str(uuid.uuid5(NS, key))
    feats.append({'type': 'Feature', 'geometry': mapping(to_ll(g)),
                  'properties': {**props, 'uid': u, 'pf_uid': u, 'source_file': TAG, 'cohort': 'manual', 'notes': note}})
    return u

# ── Scott Block ─────────────────────────────────────────────────────────────────────────────────────────────────────────
su = U('eac81f97'); sp = A[su]['properties']; sset = {k: v for k, v in H.get(su, {}).get('set', {}).items() if k != 'remove'}
g = to_m(shape(A[su]['geometry'])); g = max(g.geoms, key=lambda q: q.area) if g.geom_type == 'MultiPolygon' else g
cs = list(g.exterior.coords)[:-1]
pu = lambda p, b: p[0] * math.sin(math.radians(b)) + p[1] * math.cos(math.radians(b))
vmin = min(pu(p, 339.2) for p in cs)
sw = min((p for p in cs if pu(p, 339.2) < vmin + 0.5), key=lambda p: pu(p, 69.2))   # SW corner: the south wall's west end
F = Frame(sw, 69.2)   # u east along the south wall, v north (339.2°)
L = max(pu(p, 69.2) for p in cs) - pu(sw, 69.2)
D = max(pu(p, 339.2) for p in cs) - pu(sw, 339.2)
N0, N1, ND = 11.8, 17.1, 2.0   # the notch: from the photo (wall 310 px ≈ 34.6 m), depth a guess
base = {k: sp[k] for k in ('name', 'address', 'material', 'floors', 'born', 'died') if sp.get(k) is not None}
base.update({k: v for k, v in sset.items() if k not in ('signs', 'window_sides')})
base['footprint_source'] = f"{sp.get('source_file')} piece {su}, notched ({TAG})"
nn = 'Scott Block, redrawn with the light-court notch in the N and S walls (Mike, 2026-11-18, 1920 photo).'
piece('scott W', F.rect(0, N0, 0, D), {**base, 'window_sides': {'south': {'columns': [0.66]}, 'north': {'gap': 3.0}}},
      nn + ' West block: one window column on the south wall (u ≈ 7.8 m), blank west end.')
piece('scott neck', F.rect(N0, N1, ND, D - ND), {**base, 'window_sides': {'south': {'columns': [0.3, 0.7], 'force': True}, 'north': {'columns': [0.3, 0.7], 'force': True}}},
      nn + ' Neck: two closely spaced window columns.')
sign = dict(sset['signs'][0]); sign['x'] = [0.02, 0.6]
piece('scott E', F.rect(N1, L, 0, D), {**base, 'signs': [sign], 'window_sides': {'south': {'columns': [0.3, 0.54]}, 'north': {'gap': 3.0}}},
      nn + ' East block: two window columns, blank east end under CAMPBELL STUDIO (sign widened to ~10 m).')
e = put('eac81f97', {}, f'Replaced by three notched pieces ({TAG}).'); e['remove'] = True
print(f'Scott: wall {L:.1f} × {D:.1f} m, notch {N0}–{N1} m, {ND} m deep')

# ── Royal Furniture: Coca-Cola at the west end, double height ──
e = put('38213ac3', {}, 'Coca-Cola ad twice as tall, at the west end of the south wall (Mike, 2026-11-18).')
s = e['set']['signs'][0]; s.update({'end': 'W', 'x': [0.01, 0.32], 'y': [0.3, 0.6]})

# ── Cotter block ──
e = put('210194dc', {}, 'Sign wording "COTTER BRG. - PLUMBING - HEATING."; two window columns on the south wall (Mike, 2026-11-18).')
e['set']['signs'][0]['t'] = 'COTTER BRG. - PLUMBING - HEATING.'
e['set']['window_sides'] = {**e['set'].get('window_sides', {}), 'south': {'columns': [0.39, 0.65]}}

# ── Federal Building ──
for l in open(os.path.expanduser('~/gisdata/osm/wpg40_buildings.ndjson')):
    f = json.loads(l)
    if f['p'].get('id') == 'w33164477': fed = to_m(Polygon(f['g'][0][0])); break
cs = list(fed.exterior.coords)
# the angled NW face: the longest run of edges bearing ~228° / 48°, between the Main St wall (160°) and the north wall (295°)
best = None
for i in range(len(cs) - 1):
    a, b = cs[i], cs[i + 1]; br = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 180
    if 35 < br < 60 and (best is None or math.dist(a, b) > math.dist(*best)): best = (a, b)
# chamfer ends: the vertices furthest apart among those within 12 m of that edge's midpoint along 228°
mid = ((best[0][0] + best[1][0]) / 2, (best[0][1] + best[1][1]) / 2)
cf = math.radians(227.8); ax = (math.sin(cf), math.cos(cf)); out = (-math.cos(cf), math.sin(cf))   # out: the tower's front normal
if out[0] * (mid[0] - fed.centroid.x) + out[1] * (mid[1] - fed.centroid.y) < 0: out = (-out[0], -out[1])
nearby = [p for p in cs if math.dist(p, mid) < 14]
proj = [(p[0] - mid[0]) * ax[0] + (p[1] - mid[1]) * ax[1] for p in nearby]
c_mid = (mid[0] + ax[0] * (max(proj) + min(proj)) / 2, mid[1] + ax[1] * (max(proj) + min(proj)) / 2)
S_T, JUT = 12.0, 0.8
front = (c_mid[0] + out[0] * JUT, c_mid[1] + out[1] * JUT)
tower = Polygon([(front[0] + ax[0] * s * S_T / 2 - out[0] * d, front[1] + ax[1] * s * S_T / 2 - out[1] * d) for s, d in ((-1, 0), (1, 0), (1, S_T), (-1, S_T))])
fb = {'name': 'Federal Building', 'address': '269 Main Street', 'material': 'stone', 'wall_color': 'tyndall', 'osm_id': 'way/33164477',
      'born': '1936-06-01', 'construction_months': 14, 'died': None,
      'born_basis': f'ready for occupancy June 1936; exterior largely done Dec 1935, after the Exposition Building came down Mar–Apr 1935 ({WAF}, {FHBRO})',
      'names': [[1936.42, 2005.85, 'Federal Building'], [2005.85, None, 'Victory Building']], 'roof_type': 'flat', 'chimney': False,
      'sources': [SRC, FHBRO, WAF]}
piece('fed main', fed, {**fb, 'floors': 8.5, 'floor_height': 4.0},
      'Seven storeys over a double-height ground floor, then a half storey of stone (Mike, 2026-11-18): 8.5 × 4 m. Footprint OSM way/33164477.')
piece('fed tower', tower, {**fb, 'floors': 13.5, 'floor_height': 4.0, 'flagpoles': 'centre', 'flagpole_m': 8, 'flag_color': '#C8102E'},
      f'Angled NW tower, ~5 storeys over the main block (Mike; FHBRO: eleven-storey tower), {S_T:.0f} m square, jutting {JUT} m (guess). '
      'Flag: red (the Red Ensign to 1965, the Maple Leaf after).')
print('Fed: tower front at', [round(v, 1) for v in front], 'main', round(fed.area), 'm²')

json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
ap = os.path.join(DATA, 'pastforward_2026_additions.geojson'); AD = json.load(open(ap))
AD['features'] = [f for f in AD['features'] if f['properties'].get('source_file') != TAG] + feats
json.dump(AD, open(ap, 'w'), ensure_ascii=False)
print(len(feats), 'pieces')
