#!/usr/bin/env python3
"""Mike's issue batch 6 (R tool, 2026-11-16; tools/issue_batches/2026-11-16_batch6.json — the 20 reports not in batch 5).

Writes (re-runnable: history entries merged, this tool's additions replaced):
  - data/building_history.json: dates, names, roofs, colours, and remove: true on the pieces redrawn below;
  - data/pastforward_2026_additions.geojson: the redrawn / new pieces (source_file = this tool).

Done here:
  - Benson Block / Holt Block (a821131b, 146 Princess): names by year — Globe Hotel 1894–1904, then the Market Hotel, the Drake from
    1944 (MHS, mhs.mb.ca/docs/sites/drakehotel.shtml). Mike: "in 1900 this was the Globe Hotel as per photo".
  - Henderson block (d4bc0181): standing by 1900 (Mike's ground report sits inside it) — born 1899-06-01 PLACEHOLDER.
  - City market (f7852d29): gabled, with three short round towers (conical caps) evenly along the ridge.
  - 171e91a0: three storeys and a flat-topped mansard half storey.
  - Extremes Block (d6ce2cd5): two buildings, cut halfway N–S: the north one 3 storeys, the south one 4.
  - Wesley Church (22e8cd2a): Mike's colour #976051.
  - Collegiate Institute (466e0fc0): mansard.
  - Central School No. 1 (ad330ccf): cross gables (roof_parts) — an E–W ridge over the wings, gables N and S over the end pavilions,
    and a lower N–S gable over the deeper east wing.
  - Three identical houses in a N–S row on what became the Normal School site (Mike, 1900 photo): ridges N–S, two dormers a side,
    2.5 storeys; dates PLACEHOLDER (born 1890, gone 1903 — the year before the Normal School).
  - Livery stable a26d1fe7 (Kate St, mid-block to Elgin): Mike's "large building, 1.5 storeys, ~12 dormers a side" in 1900 —
    born 1899-06-01 PLACEHOLDER, 1.5 storeys, ridge along it, 12 dormers a side.
  - 401 Elgin Ave (4be498da): a larger house — the footprint carried 6 m west (a guess), 2.5 storeys, mansard with dormers.
Not done here: see the session report (Drugs AND Hardware + twin, the DWG → 2-storey flat-top, the carriage works and the
veterinary → 3-storey flat-tops all disagree with Goad 1906; the towered building at William & Princess? needs Mike's screenshot).
The street north of the market is in config.js (roadHistory.extra)."""
import os, json, math, uuid
from shapely.geometry import shape, Polygon, Point, LineString, mapping
from shapely.ops import split, unary_union
from shapely import transform as T
from pyproj import Transformer
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG = 'tools/issue_batch6_2026_11_16.py'
SRC = 'Mike issue report 2026-11-16 (R tool), batch 6'
NS = uuid.UUID('b6a6c2e1-1116-4f0b-9b55-2026111606aa')
FW = Transformer.from_crs(4326, 32614, always_xy=True); BW = Transformer.from_crs(32614, 4326, always_xy=True)
to_m = lambda g: T(g, lambda a: np.column_stack(FW.transform(a[:, 0], a[:, 1])))
to_ll = lambda g: T(g, lambda a: np.round(np.column_stack(BW.transform(a[:, 0], a[:, 1])), 7))

A = {f['properties']['uid']: f for f in json.load(open(os.path.join(DATA, 'pastforward_2026_assessment.geojson')))['features']
     if f['properties'].get('uid')}
def U(prefix):
    m = [u for u in A if u.startswith(prefix)]; assert len(m) == 1, prefix; return m[0]
def geom_m(prefix):
    g = to_m(shape(A[U(prefix)]['geometry']))
    return max(g.geoms, key=lambda p: p.area) if g.geom_type == 'MultiPolygon' else g

hp = os.path.join(DATA, 'building_history.json'); HJ = json.load(open(hp)); H = HJ['buildings']
def put(prefix, sets, note, extra_src=None):
    u = U(prefix); e = H.setdefault(u, {})
    dp = {**e.get('set', {}).get('date_precision', {}), **sets.pop('date_precision', {})}
    e['set'] = {**e.get('set', {}), **sets}
    if dp: e['set']['date_precision'] = dp
    if note and note not in (e.get('notes') or ''): e['notes'] = ((e.get('notes') or '') + ' ' + note).strip()
    e['sources'] = sorted(set(e.get('sources', []) + [SRC, TAG] + ([extra_src] if extra_src else [])))
    return e

class Frame:   # metres from an origin, u along bearing bu, v along bu − 90 (the block grid here: 115° / 25°)
    def __init__(self, x, y, bu=115):
        self.x, self.y = x, y; self.U = math.radians(bu); self.V = math.radians(bu - 90)
    def pt(self, u, v):
        return (self.x + u * math.sin(self.U) + v * math.sin(self.V), self.y + u * math.cos(self.U) + v * math.cos(self.V))
    def rect(self, u0, u1, v0, v1):
        return Polygon([self.pt(u0, v0), self.pt(u1, v0), self.pt(u1, v1), self.pt(u0, v1)])
    def circle(self, u, v, r, n=16):
        return Polygon([self.pt(u + r * math.cos(2 * math.pi * k / n), v + r * math.sin(2 * math.pi * k / n)) for k in range(n)])
def ring_ll(poly):
    return [list(p) for p in to_ll(poly).exterior.coords]

feats = []
KEEP = ('name', 'address', 'material', 'floors', 'born', 'died', 'born_basis', 'died_basis', 'born_low', 'born_high', 'date_precision',
        'cohort', 'source_file')
def piece(key, g, props, note):
    u = str(uuid.uuid5(NS, key))
    q = {**props, 'uid': u, 'pf_uid': u, 'source_file': TAG, 'cohort': 'manual', 'notes': note}
    feats.append({'type': 'Feature', 'geometry': mapping(to_ll(g)), 'properties': q})
def orig(prefix, **over):   # an assessment piece's own props (merged with its history set), to carry over to a redrawn piece
    p = A[U(prefix)]['properties']; s = H.get(U(prefix), {}).get('set', {})
    q = {k: p[k] for k in KEEP if p.get(k) is not None}; q.update({k: v for k, v in s.items() if k != 'remove'})
    q['footprint_source'] = f"{p.get('source_file')} piece {U(prefix)}, redrawn ({TAG})"; q.update(over); return q
def remove(prefix, why):
    e = put(prefix, {}, why); e['remove'] = True

# ── names, dates, colours, roofs ──
put('a821131b', {'names': [[1882, 1894, 'Benson Block (Holt Block)'], [1894, 1904, 'Globe Hotel'], [1904, 1944, 'Market Hotel'],
                           [1944, None, 'Drake Hotel']]},
    'Globe Hotel 1894–1904, later the Market Hotel (then the Bank Hotel, years not found), the Drake from 1944 (MHS); Mike: the Globe in his 1900 photo.',
    'MHS: Benson Block / Drake Hotel (146 Princess), mhs.mb.ca/docs/sites/drakehotel.shtml')
put('d4bc0181', {'born': '1899-06-01', 'born_basis': 'placeholder: standing in Mike\'s 1900 photo', 'date_precision': {'born': 'year'}},
    'Standing by 1900 (Mike, batch 6, "something should be here") — PLACEHOLDER year.')
put('22e8cd2a', {'wall_color': '#976051'}, 'Colour from Mike (batch 6).')
put('466e0fc0', {'roof_type': 'mansard'}, 'Mansard (Mike, batch 6).')
put('171e91a0', {'floors': 3, 'roof_type': 'mansard', 'roof_height': 2.6},
    'Three storeys and a half storey in a flat-topped mansard (Mike, batch 6: 3.5 floors, "half floor has a flat top mansard roof").')
put('a26d1fe7', {'born': '1899-06-01', 'born_basis': "placeholder: in Mike's 1900 photo", 'floors': 1.5, 'roof_type': 'gabled',
                 'ridge_bearing': 25, 'dormers': 12, 'date_precision': {'born': 'year'}},
    "Mike's 1900 photo: a large 1.5-storey building from mid-block to Elgin, ~12 dormers a side — taken to be this livery stable (PLACEHOLDER year).")

# ── market (f7852d29): gabled, three short round towers evenly along the ridge ──
put('f7852d29', {'roof_type': 'gabled'}, 'Gabled with three short round towers along the ridge (Mike, batch 6).')
g = geom_m('f7852d29'); c = g.centroid; F = Frame(c.x, c.y, 115)
mk = orig('f7852d29')
for i, u in enumerate((-11.3, 0, 11.3)):
    piece(f'market tower {i}', F.circle(u, 0, 1.6),
          {'name': 'market tower', 'material': mk['material'], 'floors': mk['floors'] + 1, 'base_floors': mk['floors'], 'roof_type': 'conical',
           'roof_height': 2.4, 'roof_color': 'slate', 'born': mk['born'], 'died': mk.get('died'), 'born_basis': 'with the market',
           'died_basis': 'with the market', 'chimney': False},
          "Short round tower on the market's ridge (Mike, batch 6: three, evenly spaced); size and height guesses.")

# ── Extremes Block (d6ce2cd5): two buildings, north 3 storeys / south 4 ──
g = geom_m('d6ce2cd5'); co = list(g.exterior.coords)[:4]
L = [math.dist(co[i], co[(i + 1) % 4]) for i in range(4)]; i = max(range(4), key=lambda k: L[k])   # a long (N–S-ish) side
m1 = [(co[i][k] + co[(i + 1) % 4][k]) / 2 for k in (0, 1)]; j = (i + 2) % 4; m2 = [(co[j][k] + co[(j + 1) % 4][k]) / 2 for k in (0, 1)]
dx, dy = m2[0] - m1[0], m2[1] - m1[1]
south, north = sorted(split(g, LineString([(m1[0] - dx, m1[1] - dy), (m2[0] + dx, m2[1] + dy)])).geoms, key=lambda p: p.centroid.y)
remove('d6ce2cd5', 'Redrawn as two buildings, north 3 storeys / south 4 (Mike, batch 6).')
piece('extremes north', north, orig('d6ce2cd5', floors=3), 'North half of the Extremes Block: 3 storeys (Mike, batch 6: cut roughly equally N–S).')
piece('extremes south', south, orig('d6ce2cd5', floors=4), 'South half of the Extremes Block: 4 storeys (Mike, batch 6).')
print(f'Extremes Block: north {north.area:.0f} m², south {south.area:.0f} m²')

# ── Central School No. 1 (ad330ccf): cross gables. Frame u 115° / v 25° from the outline's centroid; edges read off its vertices ──
g = geom_m('ad330ccf'); c = g.centroid; F = Frame(c.x, c.y, 115)
part = lambda u0, u1, v0, v1, b: {'ring': ring_ll(F.rect(u0, u1, v0, v1)), 'ridge_bearing': b}
put('ad330ccf', {'roof_type': 'gabled', 'roof_pitch': 0.75, 'roof_parts': [
    part(-13.0, 12.3, -9.3, 8.6, 115),     # E–W over both wings: the main ridge
    part(-4.9, 4.85, -14.6, 14.9, 25),     # N–S band: gables on the north and south pavilions
    part(4.83, 12.3, -12.7, 12.8, 25)]},   # the deeper east wing's corners: a lower N–S gable
    'Cross gables (Mike, batch 6): main ridge E–W over the wings, gables N and S over the end pavilions; pitch 0.75 a guess.')

# ── three houses in a N–S row, Normal School site (Mike's 1900 photo) ──
x, y = FW.transform(-97.14783, 49.901336); F = Frame(x, y, 115)
for k, v in enumerate((-11.0, 0.0, 11.0)):
    piece(f'normal site house {k}', F.rect(-4.0, 4.0, v - 5.0, v + 5.0),
          {'name': None, 'material': 'brick', 'floors': 2.5, 'roof_type': 'gabled', 'ridge_bearing': 25, 'dormers': 2,
           'born': '1890-06-01', 'died': '1903-06-01', 'born_basis': "placeholder: in Mike's 1900 photo",
           'died_basis': 'placeholder: the year before the Normal School (1904)', 'date_precision': {'born': 'decade', 'died': 'year'}},
          "One of three identical houses in a N–S row (Mike, 1900 photo): ridge N–S, two dormers each side. Size (8 × 10 m), "
          "spacing, brick and dates are guesses; whether they were joined at the first floor isn't known.")

# ── 401 Elgin Ave (4be498da): a larger house, carried west over the empty ground beside it ──
g = geom_m('4be498da'); co = list(g.exterior.coords)[:-1]
w = min(range(len(co)), key=lambda i: (co[i][0] + co[(i + 1) % len(co)][0]) / 2)   # the westmost side
p, q = co[w], co[(w + 1) % len(co)]; W = 6.0; d = (W * math.sin(math.radians(295)), W * math.cos(math.radians(295)))
big = unary_union([g, Polygon([p, q, (q[0] + d[0], q[1] + d[1]), (p[0] + d[0], p[1] + d[1])])]).buffer(0.05).buffer(-0.05)
remove('4be498da', 'Redrawn larger (Mike, batch 6).')
piece('401 elgin', big, orig('4be498da', floors=2.5, roof_type='mansard', dormers=2),
      'Larger by 1900 than the footprint had it (Mike, batch 6: "covering this footprint and the space to the west", 2.5 storeys, '
      f'dormers, mansard). Carried {W:.0f} m west — a guess; taken as the same house from 1891.')
print(f'401 Elgin: {g.area:.0f} → {big.area:.0f} m²')

json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
ap = os.path.join(DATA, 'pastforward_2026_additions.geojson'); AD = json.load(open(ap))
AD['features'] = [f for f in AD['features'] if f['properties'].get('source_file') != TAG] + feats
json.dump(AD, open(ap, 'w'), ensure_ascii=False)
print(len(feats), 'pieces')
