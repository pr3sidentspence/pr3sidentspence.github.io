#!/usr/bin/env python3
"""Batch 12 (Mike, 2026-12-10): ~150 issue-tool records marked against his 1881 sketch of the east and west frontages of Main Street (river → Rupert),
recovered after he left the page. Re-runnable; writes data/building_history.json (set = merged props) and data/pastforward_2026_additions.geojson
(source_file = this tool). Every sign/shape/floor count here is read off Mike's notes; positions of signs on a wall (which band) are GUESSES.
What it does, by Mike's wording:
  FR FACADE / flat roof facade / shared facade  -> props.false_front {bearing = the way the street face looks} (boomtown front over the gable)
  sign texts                                     -> props.signs wall_ad (face 'street', under/over-2nd-floor bands, rooftop boards via topM)
  roof ridge / gable / mansard / shed notes      -> roof_type (+ ridge_bearing, shed_down_bearing); street directions are computed from the Main St centreline
  floors / material changes the sketch shows     -> set
  "not present in 1881 sketch" (Goad 1906 pieces) -> born 1905-01-01 (Mike: Goad pieces aren't confirmed present before 1905)
  missing_building records on empty ground       -> small hand pieces (size = guess; born 1880-08-01 sheet rule, died 1905-01-01 placeholder)
NOT done (needs Mike / bigger hero builds): see SKIPPED at the bottom (printed). Also: the 1929 colour record on the removed Empire uid 8eecdd8b
is ignored (that uid is replaced by the landmark piece)."""
import os, json, math, uuid
from shapely.geometry import shape, Polygon, Point
from shapely.ops import unary_union, nearest_points
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG = 'tools/issue_batch12_2026_12_10.py'; SRC = 'Mike issue report 2026-12-10 (1913 photos)'
NS = uuid.UUID('b12a5e2c-1210-4c77-9d31-2026121012bb')
LON0, LAT0 = -97.13848, 49.89553; KX, KY = 71500.0, 111000.0
loc = lambda lon, lat: ((lon - LON0) * KX, (lat - LAT0) * KY)
ll = lambda p: [round(LON0 + p[0] / KX, 7), round(LAT0 + p[1] / KY, 7)]
bearing = lambda dx, dy: (math.degrees(math.atan2(dx, dy)) + 360) % 360

feats = {}; byu = {}
for fn in ('pastforward_2026.geojson', 'pastforward_2026_additions.geojson'):
    for f in json.load(open(os.path.join(DATA, fn)))['features']:
        u = f['properties'].get('uid') or f['properties'].get('pf_uid')
        if u and not (fn.endswith('additions.geojson') and f['properties'].get('source_file') == TAG): feats[u] = f
def U(prefix):
    m = [u for u in feats if u.startswith(prefix)]; assert len(m) == 1, (prefix, m); return m[0]
def cen(u):
    g = shape(feats[u]['geometry']); c = g.centroid; return c.x, c.y
roads = json.load(open(os.path.join(DATA, 'wpg_roads.geojson')))['features']
MAIN = unary_union([shape(f['geometry']) for f in roads if f['properties'].get('st_name') == 'Main'])
from shapely import affinity
MAINM = affinity.translate(affinity.scale(MAIN, KX, KY, origin=(0, 0)), -LON0 * KX, -LAT0 * KY)   # same origin as loc()
def main_frame(lon, lat):
    """(bearing from the Main St centreline out to the point = 'away', local Main St bearing mod 180)."""
    p = Point(*loc(lon, lat)); a, b = nearest_points(MAINM, p); away = bearing(b.x - a.x, b.y - a.y)
    t = [min(max(0, MAINM.project(a) + d), MAINM.length) for d in (-6, 6)]
    q0, q1 = MAINM.interpolate(t[0]), MAINM.interpolate(t[1]); return away, bearing(q1.x - q0.x, q1.y - q0.y) % 180
hp = os.path.join(DATA, 'building_history.json'); HJ = json.load(open(hp)); H = HJ['buildings']
# ---- helpers -------------------------------------------------------------------------------------------------------------------
MID, TOP, GRD = [0.40, 0.52], [0.80, 0.94], [0.18, 0.30]
def ad(t, y=None, top=None, x=None, end=None, face='street', bg='#EFE8D6', ink='#1F1A16', roof=False, **kw):
    d = {'kind': 'wall_ad', 't': t, 'face': face, 'bg': bg, 'ink': ink, 'src': 'b12'}
    if roof: d['topM'] = [0.1, -1.9]
    elif top: d['topM'] = top
    else: d['y'] = y or MID
    if x: d['x'] = x
    if end: d['end'] = end
    d.update(kw); return d
def put(prefix, sets=None, ff=False, signs=None, note='', roofing=None, remove_keys=()):
    u = U(prefix); e = H.setdefault(u, {}); s = {**e.get('set', {}), **(sets or {})}
    for k in remove_keys: s.pop(k, None)
    lon, lat = cen(u); away, along = main_frame(lon, lat); face = (away + 180) % 360
    if ff: s['false_front'] = {'bearing': round(face)}
    if roofing == 'gabled_perp': s['roof_type'] = 'gabled'; s['ridge_bearing'] = round(away % 180)       # ridge runs away from the street
    elif roofing == 'gabled_par': s['roof_type'] = 'gabled'; s['ridge_bearing'] = round(along)             # ridge parallel to the street
    elif roofing == 'shed_away': s['roof_type'] = 'shed'; s['shed_down_bearing'] = round(away)
    elif roofing: s['roof_type'] = roofing
    if signs is not None:
        s['signs'] = [x for x in s.get('signs', []) if x.get('src') != 'b12'] + signs
    e['set'] = s
    if note and note not in (e.get('notes') or ''): e['notes'] = ((e.get('notes') or '') + ' ' + note).strip()
    e['sources'] = sorted(set(e.get('sources', []) + [SRC, TAG])); return e
def born1905(prefix, why):
    put(prefix, {'born': '1905-01-01', 'born_basis': 'placeholder: ' + why + '; Goad 1906 pieces are not confirmed present before 1905 (Mike 2026-12-03)'}, note=why)
def names(prefix, periods, why): put(prefix, {'names': periods}, note=why)
new = []
def newb(key, lon, lat, floors, w, d, name, props=None, signs=None, ff=True, note='', area_note=''):
    away, along = main_frame(lon, lat); ua = (math.sin(math.radians(away)), math.cos(math.radians(away)))   # away from Main (E-ish or W-ish)
    ut = (math.sin(math.radians(along)), math.cos(math.radians(along))); c = loc(lon, lat)
    pts = [(c[0] + ut[0] * sw * w / 2 + ua[0] * sd * d / 2, c[1] + ut[1] * sw * w / 2 + ua[1] * sd * d / 2) for sw, sd in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    ring = [ll(p) for p in pts]; ring.append(ring[0]); uid = str(uuid.uuid5(NS, key)); face = (away + 180) % 360
    p = {'name': name, 'floors': floors, 'material': 'wood', 'born': '1880-08-01', 'died': '1905-01-01', 'cohort': 'manual', 'source_file': TAG, 'uid': uid, 'pf_uid': uid,
         'born_basis': 'sheet rule: drawn on the 1881 sketch; year placeholder', 'died_basis': 'placeholder (unknown); not confirmed',
         'footprint_source': f'hand-placed from Mike\'s 1881 sketch note ({TAG}); size {w}x{d} m is a guess', 'sources': [SRC],
         'notes': note or 'Missing building on the 1881 sketch (Mike). Footprint size and dates are guesses.'}
    if ff: p['false_front'] = {'bearing': round(face)}
    p.update(props or {})
    if signs: p['signs'] = [dict(s, src='b12') for s in signs]
    new.append({'type': 'Feature', 'geometry': {'type': 'Polygon', 'coordinates': [ring]}, 'properties': p})
SKIPPED = []
def skip(what): SKIPPED.append(what)

# ================= batch 12: 1913 views (Mike, 2026-12-10) ====================================================================================
from shapely.ops import transform
def road_bearing(st, lon, lat):
    best = None; p = Point(*loc(lon, lat))
    for f in roads:
        if f['properties'].get('st_name') != st: continue
        g = affinity.translate(affinity.scale(shape(f['geometry']), KX, KY, origin=(0, 0)), -LON0 * KX, -LAT0 * KY)
        d = g.distance(p)
        if best is None or d < best[0]: best = (d, g)
    g = best[1]; a, _ = nearest_points(g, p); t = g.project(a); q0, q1 = g.interpolate(max(0, t - 6)), g.interpolate(min(g.length, t + 6)); return bearing(q1.x - q0.x, q1.y - q0.y) % 180
def dead(prefix, date, why='Mike: should be gone by this date (upper bound; real death date unknown)'):
    try: u = U(prefix)
    except AssertionError: skip(f'{prefix}: not in the pastforward files - death not set'); return
    b = feats[u]['properties'].get('born') or ''
    if str(HJ['buildings'].get(u, {}).get('set', {}).get('born', b)) >= date: skip(f'{prefix}: born {b} not before {date}; died not set'); return
    put(prefix, {'died': date, 'died_basis': 'upper bound: ' + why}, note=why)
_put = put
def put(prefix, *a, **k):
    try: return _put(prefix, *a, **k)
    except AssertionError: skip(f'{prefix}: not in the pastforward/additions files (landmark or city layer?) - not changed')
D1, D2 = '1913-07-03', '1913-10-01'
for p in ('089aff2a', '060db291', '60a5a348', 'b76994aa', '11eaff61', '54749b8d', '6fac9bcb', '8d359322', 'ac471f5b', '887b9a55', '90ebfcfc', '8e3b2f93', 'a63c07fd', '36412db3', '9a9cfb85',
          '6dc41ee2', 'ffaef823', 'a727a54e', 'c7c5d410', '092ce992', 'e51a28ab', '4601caef', '08f2cdd6', '231549f6', '4213315a', 'c58a4cf8', '6c2654c6', '11b5630d', '3f57a23a', '828951f9', 'f9ba3e86',
          '7612f319', '30b309d4', '99ae6004', '8c55f7db', '3fa2803e'): dead(p, D1)
dead('69abaca7', D1, 'Mike: gone (a 1-storey fence at the street) or at most down to 1 floor - looks more like gone')
for p in ('10c56a2d', '54125836', '4e974561', 'ec5e2978', '7d6206b0'): dead(p, D2)
skip('d5787da0 (Goad ... Northern Rway Yards) etc: all "should be dead" pieces carry the report date as an upper-bound death; real years unknown')
# ---- roofs ----
nd = road_bearing('Notre Dame', -97.135334, 49.893956); put('d5787da0', {'roof_type': 'gabled', 'ridge_bearing': round((nd + 90) % 180)}, note='1913: gabled, ridge perpendicular to Notre Dame Ave.')
put('7bd83703', {'roof_type': 'pyramid', 'dormers': 3}, note='1913: pyramid roof with dormers.')
put('28a514f5', {'roof_type': 'gabled', 'ridge_bearing': 45}, note='1913: eastern section has its ridge running NE-SW (whole piece set; the western section may differ).')
put('ef60a719', {'roof_type': 'hipped'}, note='1913: some of the building has a hipped roof (whole piece set).')
put('5790dc81', {'roof_type': 'mansard'}, note='1913: mansard-like dome on top.')
for p in ('2ea80bd8', 'e82db94d', '297a4f8b', 'fc0b6411', 'dd1bd51e'): put(p, roofing='shed_away', note='1913: roof shallowly sloped, falling away from Main (flat-looking).')
# ---- floors / colour ----
put('590913fd', {'floors': 5}, note='1913 photo: 5 floors (Goad 1906 piece had 3; the earlier height is lost).')
put('a26d5a85', {'floors': 4}, note='1913: 4 floors (Goad piece had 6).')
put('8ed9279d', {'floors': 6}, note='1913: either replaced or floors added; 6 floors shown for all years (placeholder).')
put('557ca277', {'floors': 4}, note='1913: 4 floors, addition or new (placeholder for all years).')
put('34771b86', {'wall_color': '#b4aea2'}, note='colour pick 2026-12-10.')
put('1694b17b', note='1913: expansion or replacement to 7 storeys with a larger footprint to the E (not done).')
# ---- Lindsay sign: SE face, right-hand side, white on black from the roof half way down ----
put('39ec9ded', signs=[ad('LINDSAY\n- LIFE -\nINSURANCE', [0.5, 0.97], x=[0.55, 0.95], face=135, bg='#1A1917', ink='#F2F0EA')], note='1913: white-on-black sign on the SE face, roof to half way down (two more lines unreadable).')
# ---- missing buildings: only where the guessed footprint fits on empty ground; else reported ----
allg = []
for u, f in feats.items():
    try: g = shape(f['geometry'])
    except Exception: continue
    pr = f['properties']; allg.append((g.bounds, u, g, pr.get('born'), pr.get('died'), pr.get('name')))
def local(g): return transform(lambda x, y, z=None: ((x - LON0) * KX, (y - LAT0) * KY), g)
MISS = [  # lon, lat, floors, note
 (-97.135615, 49.894963, 2, 'possibly garages'), (-97.135438, 49.895445, 6, 'two larger ~2-storey buildings replaced by 1 block 6 floors tall'), (-97.136502, 49.894386, 8, ''),
 (-97.136485, 49.896599, 6, ''), (-97.13635, 49.896856, 4, '4-storey block on the west half of the Customs Examining Warehouse, 2 floors on the east half'), (-97.136346, 49.897246, 9, ''),
 (-97.135933, 49.897164, 5, ''), (-97.135563, 49.897091, 4, ''), (-97.135068, 49.896996, 4, ''), (-97.134736, 49.896924, 3, ''), (-97.134717, 49.896898, 4, ''),
 (-97.13635, 49.892986, 2, 'polygonal'), (-97.136346, 49.892648, 4, 'a motor company'), (-97.138448, 49.894968, 6, ''), (-97.138404, 49.894888, 8, ''),
 (-97.137746, 49.893658, 4, ''), (-97.146594, 49.900276, 7, 'somewhere in this general area is a ~7-storey block'), (-97.141067, 49.895213, 10, '10 or 11 floors, no windows on the S side, balconies(?) on the east side')]
for i, (lon, lat, fl, nt) in enumerate(MISS):
    w, d = (10, 12) if fl <= 2 else (16, 20) if fl <= 6 else (20, 26)
    away, along = main_frame(lon, lat); ua = (math.sin(math.radians(away)), math.cos(math.radians(away))); ut = (math.sin(math.radians(along)), math.cos(math.radians(along))); c = loc(lon, lat)
    poly = Polygon([(c[0] + ut[0] * a * w / 2 + ua[0] * b * d / 2, c[1] + ut[1] * a * w / 2 + ua[1] * b * d / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    occ = []
    for bb, u, g, born, died, nm in allg:
        if bb[0] > lon + 0.0006 or bb[2] < lon - 0.0006 or bb[1] > lat + 0.0005 or bb[3] < lat - 0.0005: continue
        if str(born or '0') > '1913-07-03' or (died and str(died) <= '1913-07-03'): continue
        gl = local(g)
        if gl.intersects(poly): occ.append((u[:8], round(gl.intersection(poly).area), nm))
    over = sum(a for _, a, _ in occ)
    if over > 0.25 * poly.area: skip(f'missing {fl}-floor building at {lon},{lat} ({nt}): the guessed {w}x{d} m footprint overlaps existing buildings {occ[:3]} - replacement/extension, not placed'); continue
    newb(f'm12_{i}', lon, lat, fl, w, d, 'Building seen in 1913' + (f' ({nt})' if nt else ''), props={'material': 'brick', 'born': '1910-01-01', 'died': None, 'born_basis': 'placeholder: not on Goad 1906, seen in Mike\'s 1913 views (1906-1913)', 'died_basis': 'unknown'}, ff=False, note='1913 view: ' + (nt or 'building missing from pfviewer') + f' (floors {fl}; footprint {w}x{d} m is a guess).')
# ---- second half of the paste (photo dated 1912-1925 est. from the Pawn Broker record on: dates after that are loose) ----
for p in ('c0ab7c1f', 'f199b1b8', 'c49ba960'): put(p, {'flagpoles': 'centre', 'flagpole_m': 6}, note='Mike 2026-12-10: flagpole at the centre/front centre of the roof.')
put('a96daf77', {'roof_type': 'gabled'}, note='Mike 2026-12-10: gabled roof.')
dead('f91a02d7', '1925-01-01', 'Mike: should be gone in a photo dated 1912-1925 (upper bound)')
put('84db4e3e', note='Mike 2026-12-10: the horse cut-outs were later repurposed for a stable on the S side of William Ave (not modelled).')
for t in ('Pawn Broker d5378d29: whole block replaced by a 1-storey commercial building extending away from Main almost to the Ukrainian Cultural Centre (photo 1912-1925)',
          'Water tower, 6 floors, at -97.136572, 49.903006 (unsure whether on the ground or a roof)', '267c7be9 painted signs on the S side (overland.jpg): text not given',
          'Ukrainian Cultural Centre 48992e1d: roof-level sign BIBLE HOUSE on the west side (building not in the pastforward files)'): skip(t)
for t in ('Dominion Radiator (f8d3eec2): boxlike tower on the roof', 'Wholesale Groceries (12a79996): water tank on the roof', 'Stove Warehouse (ef98cccc): 3-storey blocky U, east the top of the U',
          'Offices (382379e7): L-shaped extension going east on the north side', 'Union Tower Building (98c44784): small rectangular roof-access box mid east wall', 'Electric Railway Chambers (f9b00e8a): SE-side vertical window channel',
          'Childs Building (c0ab7c1f): flagpole at the centre of the roof', 'Elevated rail bed with bridges (-97.134527, 49.894156)', 'Billboard Pioneer to William Stephenson (-97.136857, 49.894035)',
          'Furnace brick building with a round tapering chimney (-97.135489, 49.893207)', 'Kemp Tinware (1694b17b): 7-storey with larger footprint - note only'): skip(t)
# ---- write ----------------------------------------------------------------------------------------------------------------------
ap = os.path.join(DATA, 'pastforward_2026_additions.geojson'); AD = json.load(open(ap))
AD['features'] = [f for f in AD['features'] if f['properties'].get('source_file') != TAG] + new
json.dump(AD, open(ap, 'w'), ensure_ascii=False); json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
print(len(new), 'new pieces;', sum(1 for e in H.values() if TAG in e.get('sources', [])), 'history entries touched;', len(SKIPPED), 'skipped')
for s in SKIPPED: print('  skipped:', s)
