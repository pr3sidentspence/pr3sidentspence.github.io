#!/usr/bin/env python3
"""Mike's issue batch 7 (R tool, 2026-11-16; tools/issue_batches/2026-11-16_batch7.json).

Writes (re-runnable: history entries merged, this tool's additions replaced):
  - data/building_history.json; data/pastforward_2026_additions.geojson (source_file = this tool).

Done here:
  - 28ff3f00: the north bays' gables peak as high as the south teeth (roof_parts rise). Run after issue_batch5 (which writes the parts).
  - Small square 1-storey pyramid-roofed building by Main St north of the fort (Mike: there in 1881) — size, wood and dates guesses.
  - HBC Offices (d5aca68e): east front of 5 window columns; the centre bay stands a little proud, a storey taller, with a doorway.
  - Upper Fort Garry: the east wall (bastion → HBC Store) replaced by a wooden fence by 1880; the S/W walls keep 1881.
  - Dominion Lands Office (76d56643): mansard. Customs warehouse (e22a4b83): mansard, dormers, 4 square chimneys.
  - Post Office (bd2f1560, 1876): 2 double-height storeys, mansard, a big front dormer to Main St, 2 large chimneys by the S wall.
  - Winnipeg Opera House (0e406fcb): Victoria Hall, 1883 (MHS) — names by year.
  - Barber House (7021b4ff, 99 Euclid): born 1862 (MHS).
Not done: the 1882–83 Court House (Kennedy St) — no footprint; asked Mike."""
import os, json, math, uuid
from shapely.geometry import shape, Polygon, Point, LineString, mapping
from shapely.ops import split, unary_union
from shapely import transform as T
from pyproj import Transformer
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG = 'tools/issue_batch7_2026_11_16.py'
SRC = 'Mike issue report 2026-11-16 (R tool), batch 7'
NS = uuid.UUID('b7a7c2e1-1116-4f0b-9b55-2026111607aa')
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

# additions pieces (HBC Offices is one) take history entries too
for f in json.load(open(os.path.join(DATA, 'pastforward_2026_additions.geojson')))['features']:
    p = f['properties']
    if p.get('uid') and p.get('source_file') != TAG: A.setdefault(p['uid'], f)
ll = lambda x, y: [round(v, 7) for v in BW.transform(x, y)]

# ── 28ff3f00: north bays' gables as high as the south teeth (Mike: "peaks as high as the current south side ones") ──
e = H[U('28ff3f00')]; parts = e['set']['roof_parts']
c = geom_m('28ff3f00').centroid
def _w(P):   # width across the ridge (m) and which side of the building the part sits on
    g = to_m(Polygon(P['ring'])); b = math.radians(P['ridge_bearing'] + 90)
    s = [x * math.sin(b) + y * math.cos(b) for x, y in g.exterior.coords]; v = math.radians(25); return max(s) - min(s), (g.centroid.x - c.x) * math.sin(v) + (g.centroid.y - c.y) * math.cos(v)   # across, and v (block grid, 25°)
cross = [(P, *_w(P)) for P in parts if P['ridge_bearing'] == 25]
south = [w * (P.get('pitch') or e['set'].get('roof_pitch', 0.75)) / 2 for P, w, dy in cross if dy < 0]
rise = round(sum(south) / len(south), 2)
for P, w, dy in cross:
    if dy > 0: P['rise'] = rise
    else: P.pop('rise', None)
put('28ff3f00', {'roof_parts': parts}, f'North bays\' gables raised to the south teeth\'s mean peak, {rise} m (Mike, batch 7).')
print('28ff3f00: south teeth rises', [round(r, 2) for r in south], '→ north bays', rise, 'm;', sum(dy > 0 for _, _, dy in cross), 'bays')

# ── small square pyramid-roofed building by Main St north of the fort (Mike: there in 1881) ──
x, y = FW.transform(-97.134102, 49.888362); F = Frame(x, y, 73)   # sides square to Main St here (~163°)
piece('main st 1881 hut', F.rect(-2.5, 2.5, -2.5, 2.5),
      {'name': None, 'material': 'wood', 'floors': 1, 'roof_type': 'pyramid', 'born': '1880-06-01', 'died': '1910-06-01',
       'born_basis': 'placeholder: Mike, standing in 1881', 'died_basis': 'placeholder: the year before Union Station (OSM 1911) beside it',
       'date_precision': {'born': 'year', 'died': 'decade'}},
      'Small square one-storey building with a pyramid roof (Mike, batch 7: there in 1881). 5 × 5 m, wood and both dates are guesses.')

# ── HBC Offices (d5aca68e): east front 5 window columns; the centre bay proud, a storey taller, with a doorway ──
g = geom_m('d5aca68e'); co = list(g.exterior.coords)[:-1]
k = max(range(4), key=lambda i: co[i][0] + co[(i + 1) % 4][0])   # the east side
a, b = co[k], co[(k + 1) % 4]; L = math.dist(a, b); brg = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 360
m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); F = Frame(*m, brg)        # u along the wall, v = bearing − 90 (into the building here)
inside = F.pt(0, 1); assert g.contains(Point(inside)), 'v should point inward'
side = 'east'
put('d5aca68e', {'window_sides': {side: {'floors': [], 'columns': [0.1, 0.27, 0.73, 0.9]}}},
    'East front: five window columns, the centre one on the proud centre bay (Mike, batch 7).')
hb = orig('d5aca68e'); fh = 2
piece('hbc offices centre bay', F.rect(-1.6, 1.6, -0.6, 1.2),
      {**{k2: hb[k2] for k2 in ('material', 'born', 'died', 'born_basis', 'died_basis', 'date_precision') if k2 in hb},
       'name': 'HBC Offices (centre bay)', 'floors': (hb.get('floors') or 2) + 1, 'chimney': False,
       'window_sides': {side: {'floors': [], 'columns': [0.5]}},
       'doors': [{'at': ll(*F.pt(0, -0.6)), 'w': 1.4, 'h': 2.8}]},
      "Centre bay of the HBC Offices' east front (Mike, batch 7): a little proud of the wall, one storey taller, a doorway with steps "
      "in place of the ground-floor window (arch and steps not drawn). 3.2 m wide, 0.6 m proud — guesses.")

# ── Upper Fort Garry: east wall replaced by a wooden fence by 1880 (Mike, batch 7) ──
g = to_m(shape(A[U('ec0da9be')]['geometry'])); ps = sorted(g.geoms, key=lambda p: p.area)
east, rest = ps[0], unary_union(ps[1:])
bast = geom_m('90a5b6ba'); store = geom_m('5616f7c6')
sc = list(store.exterior.coords)[:-1]; nc = max(sc, key=lambda p: p[1])       # the store's north corner
end = bast.exterior.interpolate(bast.exterior.project(Point(nc)))             # bastion edge facing it
remove('ec0da9be', 'Split: the east wall went by 1880, replaced by a fence (Mike, batch 7).')
piece('ufg sw walls', rest, orig('ec0da9be', name='Upper Fort Garry Original S and W Walls'), 'South and west walls of the original fort.')
piece('ufg east wall', east, orig('ec0da9be', name='Upper Fort Garry Original E Wall', died='1879-06-01',
      died_basis='placeholder: replaced by a fence by 1880 (Mike, batch 7)'),
      'East wall of the original fort, bastion to the HBC Store; gone by 1880 (Mike, batch 7) — year a placeholder.')
feats.append({'type': 'Feature', 'geometry': {'type': 'LineString', 'coordinates': [ll(*nc), ll(end.x, end.y)]},
              'properties': {'uid': str(uuid.uuid5(NS, 'ufg east fence')), 'pf_uid': str(uuid.uuid5(NS, 'ufg east fence')),
                             'type': 'fence', 'material': 'wood', 'name': 'Upper Fort Garry east fence', 'fence_height': 2.4,
                             'fence_gap': 0.05, 'fence_width': 0.2, 'fence_color': '#7B6A55',
                             'born': '1879-06-01', 'died': '1882-06-01', 'born_basis': 'placeholder: with the east wall\'s removal',
                             'died_basis': 'placeholder: with the fort buildings', 'source_file': TAG, 'cohort': 'manual',
                             'notes': 'Wooden fence in place of the east wall, HBC Store to the bastion (Mike, batch 7). Board fence, 2.4 m — a guess.'}})
print(f'UFG: east wall {east.area:.0f} m², rest {rest.area:.0f} m², fence {math.dist(nc, (end.x, end.y)):.1f} m')

# ── roofs, chimneys ──
put('76d56643', {'roof_type': 'mansard'}, 'Mansard (Mike, batch 7).')
g = geom_m('e22a4b83'); c = g.centroid; F = Frame(c.x, c.y, 69.3)
put('e22a4b83', {'roof_type': 'mansard', 'dormers': 3, 'chimneys_at': [ll(*F.pt(su * 4.5, sv * 4.5)) for su in (-1, 1) for sv in (-1, 1)],
                 'chimney_w': 1.2, 'chimney_d': 1.2},
    'Mansard with dormers and four big square chimneys (Mike, batch 7); 3 dormers a side and the stacks\' places are guesses.')

# Post Office (bd2f1560): two double-height storeys, mansard, a big dormer to Main St, two large chimneys by the S wall
g = geom_m('bd2f1560'); co = list(g.exterior.coords)[:-1]
s0 = min(range(len(co)), key=lambda i: co[i][1] + co[(i + 1) % len(co)][1])   # the south side
a, b = co[s0], co[(s0 + 1) % len(co)]; brg = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 360
Fs = Frame(*a, brg); Ls = math.dist(a, b)
inw = 1 if g.contains(Point(Fs.pt(Ls / 2, 1.5))) else -1
put('bd2f1560', {'floors': 2, 'floor_height': 6.0, 'roof_type': 'mansard', 'chimneys_at': [ll(*Fs.pt(Ls * f, 1.6 * inw)) for f in (0.25, 0.75)],
                 'chimney_w': 1.8, 'chimney_d': 0.9},
    'Two double-height storeys (6 m each — a guess, keeping roughly the old 4-storey height), mansard, two large rectangular chimneys by the S wall (Mike, batch 7).')
east = [i for i in range(len(co)) if co[i][0] - g.centroid.x > 10 and co[(i + 1) % len(co)][0] - g.centroid.x > 10]
i = max(east, key=lambda i: math.dist(co[i], co[(i + 1) % len(co)]))     # the main (longest) stretch of the Main St front
top, bot = max(co[i], co[(i + 1) % len(co)], key=lambda p: p[1]), min(co[i], co[(i + 1) % len(co)], key=lambda p: p[1])
mid = ((top[0] + bot[0]) / 2, (top[1] + bot[1]) / 2)
fb = math.degrees(math.atan2(top[0] - bot[0], top[1] - bot[1])) % 360       # front bearing (northward), v = into the building
Ff = Frame(*mid, fb); ok = g.contains(Point(Ff.pt(0, 3)))
po = orig('bd2f1560')
piece('post office front dormer', Ff.rect(-3.0, 3.0, 0.0 if ok else -4.0, 4.0 if ok else 0.0),
      {**{k2: po[k2] for k2 in ('material', 'born', 'died', 'born_basis', 'died_basis', 'date_precision') if k2 in po},
       'name': 'Post Office (front dormer)', 'floors': 2.7, 'base_floors': 2, 'floor_height': 6.0, 'roof_type': 'gabled',
       'ridge_bearing': round((fb + 90) % 180, 1), 'chimney': False},
      'The big dormer-like structure on the Main St front (Mike, batch 7): 6 m wide, 4 m deep, 4.2 m above the eave — guesses.')

# ── Winnipeg Opera House (0e406fcb): built 1883 as Victoria Hall (MHS) ──
put('0e406fcb', {'born': '1883-06-01', 'born_basis': 'MHS: Victoria Hall built 1883 (Thomas McCrossan, James Chisholm)',
                 'names': [[1883, 1897.67, 'Victoria Hall'], [1897.67, None, 'Winnipeg Opera House (later the Winnipeg Theatre)']],
                 'date_precision': {'born': 'year'}},
    'Victoria Hall, 1883, two storeys, 69 × 100 ft; rebuilt inside as the Winnipeg Opera House, opened 4 Sept 1897; burned 23 Dec 1926 (MHS). Mike: photographed here in 1890.',
    'MHS: Winnipeg Theatre (323-333 Notre Dame Ave), mhs.mb.ca/docs/sites/winnipegtheatre.shtml')

# ── Barber House, 99 Euclid Ave (7021b4ff — Goad 1906 piece under OSM way/115808310): built 1862 (MHS), still standing ──
put('7021b4ff', {'name': 'Barber House', 'address': '99 Euclid Ave', 'born': '1862-06-01',
                 'born_basis': 'MHS: built 1862 by Edmund Lorenzo Barber, Red River frame', 'date_precision': {'born': 'year'}},
    'Barber House (Mike, batch 7: born 1862, still standing). Was dated 1900 from the roll. Some sources say Barber added to an older log house on the site.',
    'MHS: Barber House (99 Euclid Ave), mhs.mb.ca/docs/sites/barberhouse.shtml')

json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
ap = os.path.join(DATA, 'pastforward_2026_additions.geojson'); AD = json.load(open(ap))
AD['features'] = [f for f in AD['features'] if f['properties'].get('source_file') != TAG] + feats
json.dump(AD, open(ap, 'w'), ensure_ascii=False)
print(len(feats), 'pieces')
