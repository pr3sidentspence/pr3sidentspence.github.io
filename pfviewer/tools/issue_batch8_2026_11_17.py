#!/usr/bin/env python3
"""Mike's issue batch 8 (R tool, 2026-11-17; tools/issue_batches/2026-11-17_batch8.json — the 59 reports not in batches 5–7;
2026-11-17_batch8_raw.json is the whole paste). Mike corrected himself inside the batch: the L-shaped building is at 158 Fort
(not York & Fort), the CNoR station keeps its 6 dormers a side (his last word), the Plumber's no-south-windows was cancelled, the
exhibition building's place is unsure (asked).

Writes (re-runnable): data/building_history.json, data/pastforward_2026_additions.geojson (source_file = this tool),
data/rail_history.json extras 1050/1051 (Union Station line north over Water Ave — re-run after tools/date_rails.py and
tools/union_station_tracks.py, which rewrite the extras). PLACEHOLDER dates are marked in each basis."""
import os, json, math, uuid
from shapely.geometry import shape, Polygon, Point, LineString, mapping
from shapely.ops import split, unary_union
from shapely import transform as T
from pyproj import Transformer
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG = 'tools/issue_batch8_2026_11_17.py'
SRC = 'Mike issue report 2026-11-17 (R tool), batch 8'
NS = uuid.UUID('b8a8c2e1-1117-4f0b-9b55-2026111708aa')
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
for f in [f for fn in ('pastforward_2026_additions.geojson', 'pastforward_2026_osm.geojson', 'pastforward_2026_mcphillips1910.geojson')
          for f in json.load(open(os.path.join(DATA, fn)))['features']]:
    p = f['properties']
    k = p.get('uid') or p.get('pf_uid')
    if k and p.get('source_file') != TAG: A.setdefault(k, f)
ll = lambda x, y: [round(v, 7) for v in BW.transform(x, y)]

FH = {'wood': 3.2, 'wood_residential': 3.2, 'log': 2.8, 'wood_industrial': 3.8}   # CONFIG.building.floorHeightByMaterial (else 4.2)
def wall_h(p): return (p.get('floors') or 1) * (p.get('floor_height') or FH.get(p.get('material'), 4.2))
def live(uid):   # an assessment / additions piece's props with its history set merged
    p = dict(A[uid]['properties']); p.update(H.get(uid, {}).get('set', {})); return p
def alive(p, yr):
    b = p.get('born'); d = p.get('died')
    return (not b or int(str(b)[:4]) <= yr) and (not d or int(str(d)[:4]) > yr) and not H.get(p.get('uid'), {}).get('remove')
_GM = {}
def gm(uid):
    if uid not in _GM:
        try: g = to_m(shape(A[uid]['geometry'])); _GM[uid] = max(g.geoms, key=lambda p: p.area) if g.geom_type == 'MultiPolygon' else g
        except Exception: _GM[uid] = Polygon()
    return _GM[uid]
def edge_bearing(a, b): return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 360
def kill_under(g, yr, why, min_share=0.3):   # standing pieces mostly under a new building die the year before it
    out = []
    for u in A:
        p = live(u)
        if p.get('type') == 'fence' or not alive(p, yr): continue
        try: h = gm(u)
        except Exception: continue
        if h.area < 1 or not h.intersects(g): continue
        if h.intersection(g).area >= min_share * h.area:
            put(u[:8] if sum(1 for v in A if v.startswith(u[:8])) == 1 else u, {'died': f'{yr - 1}-06-01', 'died_basis': why}, why); out.append(u[:8])
    return out
SIGN = dict(bg='#1C1A18', ink='#F2EFE6', font='Helvetica, Arial, sans-serif')

# ── Ryan Block (681b4adc, 492 Main): built 1883 for Thomas Ryan, four storeys of stone; the Main St front lost its top two after a
#    1933 fire (MHS). Boots & Shoes (8f45ac00 + its two back pieces) gone before it (Mike: dead by his 1889 drawing). ──
e = H.setdefault(U('681b4adc'), {})
e['set'] = {**e.get('set', {}), 'name': 'Ryan Block', 'material': 'stone', 'born': '1883-06-01', 'born_basis': 'MHS: built 1883 for Thomas Ryan',
            'names': [[1883, 1896, 'Ryan Block'], [1896, None, 'Ryan Block (Banfield Block)']], 'date_precision': {'born': 'year'}}
e['phases'] = [{'phase': 'storeys 1–2 (still standing)', 'floors': 2},
               {'phase': 'storeys 3–4, removed after the 1933 fire', 'base_floors': 2, 'floors': 4, 'died': '1933-06-01',
                'died_basis': 'MHS: upper two floors of the front removed after a 1933 fire', 'date_precision': {'died': 'year'}}]
e['notes'] = 'Ryan Block, 492 Main: four-storey stone, 1883 (Thomas Ryan, shoes); front cut to two storeys after a 1933 fire, rear (Albert St) 1939 (MHS). Mike (batch 8): four storeys in the 1889 drawing.'
e['sources'] = sorted(set(e.get('sources', []) + [SRC, TAG, 'MHS: Ryan Block / Banfield Block (492 Main), mhs.mb.ca/docs/sites/banfieldblock.shtml']))
for u in ('8f45ac00', '4fe8094a', 'd3b051e5'):
    put(u, {'died': '1882-06-01', 'died_basis': 'placeholder: gone by Mike\'s 1889 drawing; the year before the Ryan Block next door (1883)',
            'date_precision': {'died': 'year'}}, 'Gone by 1889 (Mike, batch 8: the Ryan Block in the 1889 drawing).')

# ── roofs, colours, simple changes ──
put('f43ba506', {'roof_type': 'mansard'}, 'Mansard (Mike, batch 8).')
put('8eb422bc', {'roof_type': 'mansard'}, 'Mansard with a smaller pyramid-roofed tower in its centre (Mike, batch 8).')
g = gm(U('8eb422bc')); c = g.centroid; F = Frame(c.x, c.y, 115); pc = live(U('8eb422bc'))
piece('police court tower', F.rect(-1.4, 1.4, -1.4, 1.4),
      {'name': 'Police Court (tower)', 'material': pc.get('material'), 'floors': pc['floors'] + 1, 'base_floors': pc['floors'], 'roof_type': 'pyramid',
       'roof_height': 3.0, 'roof_color': 'slate', 'born': pc.get('born'), 'died': pc.get('died'), 'born_basis': 'with the Police Court', 'chimney': False},
      'Small tower in the middle of the Police Court\'s mansard (Mike, batch 8); 2.8 m square, a storey up, 3 m pyramid — guesses.')
put('c20df653', {'chimney': False}, 'No smokestacks (Mike, batch 8).')
put('e66fb844', {'roof_type': 'pyramid', 'dormers': 2}, 'Roughly pyramidal roof with dormers (Mike, batch 8: "complex").')
put('a75cdbc8', {'wall_color': '#8d584b'}, 'Colour from Mike (batch 8).')
put('710333da', {'wall_color': '#8a5649'}, 'Colour from Mike (batch 8).')
put('300c9326', {'wall_color': '#897f4c'}, 'Colour from Mike (batch 8).')
put('8f215a85', {'died': '1919-06-01', 'died_basis': 'placeholder: gone by Mike\'s 1920 view', 'date_precision': {'died': 'decade'}},
    'Gone by 1920 (Mike, batch 8).')
put('d189a80c', {'floors': 1.5, 'roof_type': 'gabled', 'ridge_bearing': 114.5, 'roof_height': 8.0, 'dormers': 6},
    'Tall gabled roof, a little over twice the ground storey (Mike, batch 8: about 3 storeys in all), 6 dormers a side; '
    'the strip of windows near the peak is not drawn.')
put('8c0833fd', {'roof_type': 'mansard'}, 'Mansard (Mike, batch 8).')
put('55a21e42', {'roof_type': 'hip'}, 'Hipped (Mike, batch 8).')
put('7b0d9c76', {'floors': 2}, 'Two storeys in 1920 at least (Mike, batch 8).')
put('a8dddbc2', {'roof_type': 'gabled'}, 'Gabled, at least in part, in 1920 (Mike, batch 8).')
put('64f641e3', {'wall_color': '#D6CCB4', 'wall_stripes': {'color': '#4A3B31', 'base': 4.2, 'height': 0}},
    'Dark ground storey, light upper storeys (Mike, batch 8); colours guesses.')
put('99e66fe1', {'window_sides': {'south': {'force': True}}, 'flagpoles': True}, 'Windows on the south side; flagpoles at each corner (Mike, batch 8).')
put('1014aa00', {'window_sides': {'south': {'force': True}}}, 'South-side windows where the building to the south doesn\'t cover them (Mike, batch 8).')
put('e2ae8520', {'window_sides': {'south': {'floors': [], 'columns': [round((k + 0.5) / 8, 4) for k in range(8)], 'span': 2}}},
    'South side: double-height windows, 8 across, all the way up (Mike, batch 8).')

# ── Childs (McArthur) Building (c0ab7c1f): 12 storeys, built 1909–10, ready 1 May 1910, demolished Apr–Jul 1988 (MHS) ──
put('c0ab7c1f', {'floors': 12, 'born': '1910-05-01', 'construction_months': 14, 'died': '1988-04-13', 'name': 'Childs Building',
                 'names': [[1910.33, 1947.92, 'McArthur Building'], [1947.92, None, 'Childs Building']],
                 'born_basis': 'MHS: ready for occupancy 1 May 1910', 'died_basis': 'MHS: demolished 13 Apr – 4 Jul 1988',
                 'date_precision': {'born': 'day', 'died': 'day'}},
    'McArthur Building, 12 storeys, 1909–10; Childs Building from Dec 1947; demolished 1988 for 201 Portage (MHS).',
    'MHS: McArthur Building / Childs Building (205-211 Portage), mhs.mb.ca/docs/sites/mcarthurbuilding.shtml')

# ── shed roofs ──
# 8d341ca7: one shed plane, high at the east (Fort St) wall, falling west over it and the three buildings on its west side
# (a75cdbc8, 710333da, 1c42…): each piece gets a shed down to the west whose high side meets the plane at its own east wall.
g8 = gm(U('8d341ca7')); c8 = g8.centroid; Fu = Frame(c8.x, c8.y, 69.3)   # u: along 69° (east), v: 339° (north)
uof = lambda g: [(x - c8.x) * math.sin(math.radians(69.3)) + (y - c8.y) * math.cos(math.radians(69.3)) for x, y in g.exterior.coords]
p8 = live(U('8d341ca7')); U8 = max(uof(g8)); W8 = min(uof(g8)); SLOPE = 0.35
top = wall_h(p8) + SLOPE * (U8 - W8)
west = [u for u in A if alive(live(u), 1920) and live(u).get('type') != 'fence' and u != U('8d341ca7')
        and gm(u).distance(g8) < 0.6 and max(uof(gm(u))) < W8 + 1.5 and gm(u).area > 20]
sheds = [(U('8d341ca7'), p8, U8)] + [(u, live(u), max(uof(gm(u)))) for u in west]
for u, p, ue in sheds:
    rise = round(max(0.6, top - SLOPE * (U8 - ue) - wall_h(p)), 2)
    put(u, {'roof_type': 'shed', 'shed_down_bearing': 249.3, 'roof_height': rise},
        f'One shed roof high at the Fort St wall of 8d341ca7 and falling west over the buildings behind it (Mike, batch 8); rise here {rise} m, slope {SLOPE} a guess.')
print('shed over', [u[:8] for u, _, _ in sheds])
put('b68e2f33', {'roof_type': 'shed', 'shed_down_bearing': 69.2, 'roof_height': 1.2}, 'Shed roof meeting the roof of the house to its west (Mike, batch 8).')

# ── 74c88f5d: N–S main ridge over the body; each east extension its own gable running in to it ──
g = gm(U('74c88f5d')); c = g.centroid; F = Frame(c.x, c.y, 69.2)
uv = lambda x, y: ((x - c.x) * math.sin(math.radians(69.2)) + (y - c.y) * math.cos(math.radians(69.2)),
                   (x - c.x) * math.sin(math.radians(339.2)) + (y - c.y) * math.cos(math.radians(339.2)))
P = [uv(x, y) for x, y in g.exterior.coords]; u0 = min(p[0] for p in P); v0, v1 = min(p[1] for p in P), max(p[1] for p in P)
body = F.rect(u0, u0 + 9.7, v0, v1)
parts = [{'ring': ring_ll(body), 'ridge_bearing': 159.2}]
ext = g.difference(body.buffer(0.05))
for q in (ext.geoms if ext.geom_type == 'MultiPolygon' else [ext]):
    if q.area < 8: continue
    us = [uv(x, y) for x, y in q.exterior.coords]
    parts.append({'ring': ring_ll(F.rect(u0 + 9.7 - 2.0, max(p[0] for p in us), min(p[1] for p in us), max(p[1] for p in us))), 'ridge_bearing': 69.2})
put('74c88f5d', {'roof_type': 'gabled', 'roof_parts': parts, 'roof_pitch': 0.75},
    f'Main N–S ridge, and the {len(parts) - 1} east extensions under their own gables meeting it (Mike, batch 8); pitch 0.75 a guess.')

# ── Carpenter (6e16e8bf) and the buildings joined to its west: ridge E–W (69° on this grid) ──
chain = [U('6e16e8bf')]
while len(chain) < 6:
    gl = gm(chain[-1]); cx = gl.centroid
    nb = [u for u in A if u not in chain and alive(live(u), 1920) and live(u).get('type') != 'fence' and gm(u).area > 15
          and gm(u).distance(gl) < 1.2 and (gm(u).centroid.x - cx.x) * math.sin(math.radians(69)) + (gm(u).centroid.y - cx.y) * math.cos(math.radians(69)) < -3]
    if not nb: break
    chain.append(min(nb, key=lambda u: gm(u).distance(gl)))
for u in chain:
    put(u, {'roof_type': 'gabled', 'ridge_bearing': 69.2}, 'Ridge E–W, like the Carpenter\'s and the buildings joined to its west (Mike, batch 8).')
print('ridge E–W:', [(u[:8], live(u).get('name')) for u in chain])

# ── Smith St, from 1c11a365 north to St Mary: gabled or hipped, not flat (Mike, batch 8) ──
RD = [f for f in json.load(open(os.path.join(DATA, 'wpg_roads.geojson')))['features'] if f['geometry']]
from shapely.ops import linemerge
def street(n):
    m = linemerge(unary_union([to_m(shape(f['geometry'])) for f in RD if f['properties'].get('st_name') == n]))
    return m if m.geom_type == 'LineString' else max(m.geoms, key=lambda l: l.length)
smith, stmary = street('Smith'), street('St Mary')
g0 = gm(U('1c11a365')); x0 = smith.project(g0.centroid); xs = smith.project(smith.intersection(stmary).centroid)
lo, hi = sorted((x0, xs))
from shapely.ops import substring
corr = substring(smith, lo - 6, hi).buffer(45, cap_style=2)
roofed = []
for u in A:
    p = live(u)
    if not alive(p, 1920) or p.get('type') == 'fence' or p.get('roof_type') not in (None, 'flat') or (p.get('floors') or 0) < 1.5: continue
    if p.get('material') not in ('brick', 'wood', 'stone', 'brick_veneer'): continue
    g = gm(u)
    if g.area < 25 or g.area > 400 or not corr.contains(g.centroid): continue
    r = g.minimum_rotated_rectangle; cs = list(r.exterior.coords); a, b = math.dist(cs[0], cs[1]), math.dist(cs[1], cs[2])
    long_b = edge_bearing(cs[0], cs[1]) if a >= b else edge_bearing(cs[1], cs[2])
    rt = 'gabled' if max(a, b) > 1.35 * min(a, b) else 'hip'
    put(u, {'roof_type': rt, **({'ridge_bearing': round(long_b % 180, 1)} if rt == 'gabled' else {})},
        'Gabled or hipped, not flat (Mike, batch 8: the houses on Smith from here north to St Mary); which one by shape — a guess.')
    roofed.append(u[:8])
print('Smith St roofs:', len(roofed))

# ── signs and windows ──
def long_sides(uid):
    g = gm(uid); cs = list(g.minimum_rotated_rectangle.exterior.coords)
    b = edge_bearing(cs[0], cs[1]) if math.dist(cs[0], cs[1]) >= math.dist(cs[1], cs[2]) else edge_bearing(cs[1], cs[2])
    n = (b + 90) % 360   # the long sides face n and n+180
    side = lambda d: 'north' if d < 45 or d >= 315 else 'east' if d < 135 else 'south' if d < 225 else 'west'
    return {side(n), side((n + 180) % 360)}
put('210194dc', {'signs': [
        {'kind': 'wall_ad', 't': 'COTTER BRG PLUMBING HEATING', 'face': 'S', 'x': [0.03, 0.97], 'y': [0.86, 0.97], **SIGN, 'from': '1912-01-01', 'to': '1935-01-01'},
        {'kind': 'wall_ad', 't': 'Automatic Sprinkler\nSYSTEMS', 'face': 'S', 'end': 'E', 'x': [0.03, 0.34], 'y': [0.72, 0.84], **SIGN, 'from': '1912-01-01', 'to': '1935-01-01'}],
     'window_sides': {s: {'gap': 3.0} for s in long_sides(U('210194dc'))}},
    'Painted signs on the south wall, white on black (Mike, batch 8, 1920 view; years either side guesses); fewer windows.')
put('38213ac3', {'signs': [{'kind': 'wall_ad', 't': 'Coca-Cola', 'face': 'S', 'end': 'E', 'x': [0.02, 0.33], 'y': [0.40, 0.55], 'bg': '#B3141E',
                            'ink': '#FFFFFF', 'font': '"Brush Script MT", cursive', 'from': '1915-01-01', 'to': '1935-01-01'}]},
    'Coca-Cola ad on the south wall, east third (Mike, batch 8, 1920 view); another ad above it, unreadable, not drawn; height and years guesses.')
put('eac81f97', {'signs': [{'kind': 'wall_ad', 't': 'CAMPBELL\nSTUDIO', 'face': 'S', 'end': 'E', 'x': [0.02, 0.25], 'y': [0.42, 0.58], **SIGN,
                            'from': '1912-01-01', 'to': '1935-01-01'}],
                 'window_sides': {s: {'gap': 3.0} for s in long_sides(U('eac81f97'))}},
    'CAMPBELL STUDIO painted on the south wall, east quarter, halfway up (Mike, batch 8); fewer windows on the long sides.')
put('39ec9ded', {'window_sides': {'south': {'floors': [], 'columns': []}},
                 'signs': [{'kind': 'wall_ad', 't': 'LINDSAY\n- LIFE -\nINSURANCE', 'face': 'S', 'end': 'E', 'x': [0.04, 0.32], 'y': [0.62, 0.86], **SIGN,
                            'from': '1912-01-01', 'to': '1935-01-01'}]},
    'No windows on the south wall; LINDSAY LIFE INSURANCE painted on its east side (Mike, batch 8). Fire escapes down the middle not drawn.')

# ── small house facing Graham, 1.5 storeys, gable to the street (Mike, 1920) ──
x, y = FW.transform(-97.139707, 49.892983); F = Frame(x, y, 159.3)
piece('graham house 1920', F.rect(-4.5, 4.5, -3.0, 3.0),
      {'name': None, 'material': 'wood', 'floors': 1.5, 'roof_type': 'gabled', 'ridge_bearing': 159.3, 'born': '1907-06-01', 'died': '1957-06-01',
       'born_basis': 'placeholder: after the 1906 clearance here; in Mike\'s 1920 view', 'died_basis': 'placeholder: with the houses beside it (1957)',
       'date_precision': {'born': 'decade', 'died': 'decade'}},
      'Small 1.5-storey house facing Graham, ridge N–S (Mike, batch 8); 6 × 9 m and dates guesses.')

# ── 275 Garry site (Mike, 1920): a 4-storey block with PRINTING painted on it, and a squat 2-storey block east of it.
#    Footprints: today's OSM outline here (way/307214925, 275 Garry) cut at 5 m east of its middle — a guess. ──
og = None
for l in open(os.path.expanduser('~/gisdata/osm/wpg40_buildings.ndjson')):
    f = json.loads(l)
    if f['p'].get('id') == 'w307214925': og = to_m(Polygon(f['g'][0][0])); break
c = og.centroid; F = Frame(c.x, c.y, 69.4)
wpart, epart = og.intersection(F.rect(-60, 5, -60, 60)), og.intersection(F.rect(5, 60, -60, 60))
dates = {'born': '1907-06-01', 'died': '1960-06-01', 'born_basis': 'placeholder: after the 1906 clearance; in Mike\'s 1920 view',
         'died_basis': 'placeholder: no end known (today\'s 275 Garry is 2 storeys)', 'date_precision': {'born': 'decade', 'died': 'decade'}}
piece('garry printing block', wpart, {'name': None, 'material': 'brick', 'floors': 4, 'roof_type': 'flat', **dates,
      'signs': [{'kind': 'wall_ad', 't': 'PRINTING', 'face': 'S', 'end': 'W', 'x': [0.03, 0.36], 'y': [0.44, 0.56], **SIGN}]},
      'Four-storey block with PRINTING painted on its left third, halfway up, letters about half a storey tall (Mike, batch 8). '
      'Which wall it was on isn\'t known (south assumed); footprint and dates guesses.')
piece('garry squat block', epart, {'name': None, 'material': 'brick', 'floors': 2, 'roof_type': 'flat', **dates},
      'Squat two-storey block east of the PRINTING one (Mike, batch 8); footprint and dates guesses.')
print(f'275 Garry: west {wpart.area:.0f} m², east {epart.area:.0f} m²; under them:',
      kill_under(unary_union([wpart, epart]), 1907, 'placeholder: under the 1907 blocks at 275 Garry (Mike, batch 8)'))

# ── L-shaped building at 158 Fort, still standing (Mike: in his 1920 view; OSM way/73316698) ──
for l in open(os.path.expanduser('~/gisdata/osm/wpg40_buildings.ndjson')):
    f = json.loads(l)
    if f['p'].get('id') == 'w73316698': lg = to_m(Polygon(f['g'][0][0])); break
piece('158 fort l', lg, {'name': None, 'address': '158 Fort Street', 'material': 'brick', 'floors': 1, 'roof_type': 'flat', 'osm_id': 'way/73316698',
      'born': '1910-06-01', 'born_basis': 'placeholder: standing in Mike\'s 1920 view', 'date_precision': {'born': 'decade'}},
      'L-shaped one-storey building, still standing (Mike, batch 8; OSM way/73316698). Year a placeholder; brick a guess.')
print('158 Fort: under it', kill_under(lg, 1910, 'placeholder: under the L-shaped building at 158 Fort (1910) (Mike, batch 8)'))

# ── long solid fence east of Main, St Mary to Broadway, nearly two storeys (Mike, 1920) ──
main = street('Main'); P0 = Point(FW.transform(-97.136086, 49.891715))
a_, b_ = sorted((main.project(main.intersection(stmary).centroid), main.project(main.intersection(street('Broadway')).centroid)))
seg = substring(main, a_, b_); off = seg.distance(P0)
cand = [seg.parallel_offset(off, s) for s in ('left', 'right')]
fl = min(cand, key=lambda l: l.distance(P0))
fl = substring(fl, 4, fl.length - 4)
feats.append({'type': 'Feature', 'geometry': mapping(to_ll(fl)), 'properties': {
    'uid': str(uuid.uuid5(NS, 'main st yard fence')), 'pf_uid': str(uuid.uuid5(NS, 'main st yard fence')), 'type': 'fence', 'material': 'wood',
    'name': 'Board fence east of Main', 'fence_height': 5.5, 'fence_gap': 0.0, 'fence_width': 0.25, 'fence_color': '#6E5E4C',
    'born': '1911-08-07', 'died': '1960-06-01', 'born_basis': 'placeholder: with Union Station', 'died_basis': 'placeholder: no end known',
    'source_file': TAG, 'cohort': 'manual', 'notes': f'Long solid fence, nearly two storeys, St Mary to Broadway, {off:.0f} m east of Main\'s centreline (Mike, batch 8, 1920 view); dates guesses.'}})
print(f'fence: {fl.length:.0f} m, {off:.0f} m off Main')

# ── Union Station line north over Water Ave (Mike: "an elevated rail line should cross here") — OSM Redditt Subdivision, two tracks,
#    from where rail_history's north approach (1026/1027) ends, north to the CNoR Red River line (1003) ──
RJ = json.load(open('/tmp/claude-1000/-home-mike-sandbox-pr3sidentspence-github-io-pfviewer/b3b89411-da51-40fa-ae7c-33fb08d31fc6/scratchpad/osm_rail_alley.json'))
ways = {r['id']: r for r in RJ['rail'] if r['tags'].get('name') == 'Redditt Subdivision'}
rp = os.path.join(DATA, 'rail_history.json'); RH = json.load(open(rp))
L1003 = to_m(LineString(next(e for e in RH['extras'] if e['id'] == 1003)['coordinates']))
def chain_from(wid):
    path = list(ways[wid]['coords']); used = {wid}
    while True:
        nx = [w for w in ways.values() if w['id'] not in used and (w['coords'][0] == path[-1])]
        if not nx: break
        used.add(nx[0]['id']); path += nx[0]['coords'][1:]
        if to_m(Point(path[-1])).distance(L1003) < 20 or len(used) > 20: break
    return path, used
RH['extras'] = [e for e in RH['extras'] if e['id'] not in (1050, 1051)]
for eid, start in ((1050, 'w106481254'), (1051, 'w106481253')):
    path, used = chain_from(start)
    RH['extras'].append({'id': eid, 'name': 'Union Station line north over Water Ave (Redditt Subdivision)', 'rail_class': 'through', 'line': 'union_station',
        'born': '1911-08-07', 'died': None, 'basis': 'OSM Redditt Subdivision (' + ', '.join(sorted(used)) + "), on a bridge over Water Ave; Mike, 2026-11-17: an elevated line crossing here to the CNR bridge. Born with Union Station's tracks (MHS: first train 7 Aug 1911)",
        'confidence': 'medium', 'coordinates': [[round(x, 7), round(y, 7)] for x, y in path], 'length_m': round(to_m(LineString(path)).length)})
    print(eid, len(used), 'ways', round(to_m(LineString(path)).length), 'm')
json.dump(RH, open(rp, 'w'), indent=1, ensure_ascii=False)

json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
ap = os.path.join(DATA, 'pastforward_2026_additions.geojson'); AD = json.load(open(ap))
AD['features'] = [f for f in AD['features'] if f['properties'].get('source_file') != TAG] + feats
json.dump(AD, open(ap, 'w'), ensure_ascii=False)
print(len(feats), 'pieces')
