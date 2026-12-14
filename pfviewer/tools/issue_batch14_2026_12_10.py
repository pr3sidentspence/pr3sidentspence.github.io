#!/usr/bin/env python3
"""Batch 14 (Mike, 2026-12-10): ~150 issue-tool records marked against his 1881 sketch of the east and west frontages of Main Street (river → Rupert),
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
TAG = 'tools/issue_batch14_2026_12_10.py'; SRC = 'Mike issue report 2026-12-10 (1902 photos, second set)'
NS = uuid.UUID('b14a5e2c-1210-4c77-9d31-2026121014bb')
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
    d = {'kind': 'wall_ad', 't': t, 'face': face, 'bg': bg, 'ink': ink, 'src': 'b14'}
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
        s['signs'] = [x for x in s.get('signs', []) if x.get('src') != 'b14'] + signs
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
    if signs: p['signs'] = [dict(s, src='b14') for s in signs]
    new.append({'type': 'Feature', 'geometry': {'type': 'Polygon', 'coordinates': [ring]}, 'properties': p})
SKIPPED = []
def skip(what): SKIPPED.append(what)

# ================= batch 14: 1902 photos, second set (Mike, 2026-12-10) ===========================================================
import copy
put('681b4adc', signs=[ad("RYAN'S ONE PRICE\nBOOTS & SHOES", [0.5, 0.88], face=0, x=[0.1, 0.9], bg='#F4F0E8', ink='#B02A22'), ad("RYANS BOOTS & SHOES", roof=True, bg='#F4F0E8', ink='#1F1A16')],
    note='1902-10-01: painted sign on the N side, red on white, RYAN\'S ONE PRICE / BOOTS & SHOES; also a sign over (not on) the roof, RYANS BOOTS & SHOES.')
put('0f0cd125', {'flagpoles': 'centre', 'flagpole_m': 4}, note="1902-10-01: flagpole at the Main-side gable peak (set as a centre-roof pole: approximate); a balcony over the first floor on Main and an arched window under the gable peak are not modelled.")
skip("0f0cd125: balcony over the first floor on Main + arched window under the gable peak - not modelled")
skip('Volunteers Memorial ce5d531e: wrought-iron fence around the monument - not modelled (monument build needed)')
# ---- Clements Block (Bijou Theatre AND Stable): three Main St faces, 40 % S / 20 % middle / 40 % N, middle at the average angle ----
old = U('c709c411'); f0 = feats[old]; poly = shape(f0['geometry']); poly = poly.geoms[0] if poly.geom_type == 'MultiPolygon' else poly
ring = [loc(*c) for c in list(poly.exterior.coords)[:-1]]
i = next(k for k, p in enumerate(ring) if abs(p[0] + 71.3) < 0.3 and abs(p[1] - 331.2) < 0.3)   # S end of the Main frontage chain (-71.3, 331.2)
chain = [ring[(i + k) % len(ring)] for k in range(3)]; assert abs(chain[2][1] - 350.9) < 0.3, chain
A, M, B = chain
d1 = (M[0] - A[0], M[1] - A[1]); l1 = math.hypot(*d1); d1 = (d1[0] / l1, d1[1] / l1)
d2 = (B[0] - M[0], B[1] - M[1]); l2 = math.hypot(*d2); d2 = (d2[0] / l2, d2[1] / l2)
Ltot = l1 + l2   # outer faces keep the two existing directions, 40 % of the frontage each; the middle 20 % joins them
P1 = (A[0] + d1[0] * 0.4 * Ltot, A[1] + d1[1] * 0.4 * Ltot); P2 = (B[0] - d2[0] * 0.4 * Ltot, B[1] - d2[1] * 0.4 * Ltot)
print('Clements middle face angle', round(math.degrees(math.atan2(P2[1] - P1[1], P2[0] - P1[0])), 1), 'vs outer', round(math.degrees(math.atan2(d1[1], d1[0])), 1), round(math.degrees(math.atan2(d2[1], d2[0])), 1))
newchain = [A, P1, P2, B]
rest = [ring[(i + 3 + k) % len(ring)] for k in range(len(ring) - 3)]
nr = newchain + rest; poly2 = Polygon(nr); assert poly2.is_valid, 'Clements polygon invalid'
H.setdefault(old, {})['remove'] = True; H[old]['sources'] = sorted(set(H[old].get('sources', []) + [SRC, TAG]))
uid = str(uuid.uuid5(NS, 'clements_block')); pr = copy.deepcopy(f0['properties']); pr.update(H[old].get('set', {}))
pr.update({'uid': uid, 'pf_uid': uid, 'cohort': 'manual', 'source_file': TAG, 'area_m2': round(poly2.area, 1), 'name': "Clements Block (Bijou Theatre AND Stable)", 'sources': [SRC],
           'footprint_source': 'Goad 1906 footprint reshaped by Mike 2026-12-10: three Main St faces 40/20/40 %, middle at the average angle of the outer two (clements_block_west_494-498_main.webp)'})
for k in ('id', 'snapped', 'group', 'matched_from'): pr.pop(k, None)
pr['matched_from_note'] = 'replaces ' + old
new.append({'type': 'Feature', 'geometry': {'type': 'Polygon', 'coordinates': [[ll(p) for p in nr] + [ll(nr[0])]]}, 'properties': pr})
# ---- first-floor canvas awnings, west side of Main between Graham and City Hall (c.1902) ----
LAT_S, LAT_N = 49.8955, 49.8996
def alive(u, pr):
    s = {**pr, **(H.get(u, {}).get('set') or {})}
    if H.get(u, {}).get('remove'): return False
    b, d = str(s.get('born') or '0000'), str(s.get('died') or '9999'); return b <= '1902-10-01' < d
cnt = 0
for u, f in feats.items():
    pr = f['properties']
    if pr.get('type') or not alive(u, pr): continue
    try: g = shape(f['geometry'])
    except Exception: continue
    c = g.centroid
    if not (LAT_S <= c.y <= LAT_N) or c.x > -97.1375: continue
    gl = affinity.translate(affinity.scale(g, KX, KY, origin=(0, 0)), -LON0 * KX, -LAT0 * KY)
    away, along = main_frame(c.x, c.y)
    if not (200 < away < 340) or gl.distance(MAINM) > 22: continue
    if any(x.get('kind') == 'awning' for x in (pr.get('signs') or []) + (H.get(u, {}).get('set', {}).get('signs') or []) if x.get('src') != 'b14'): continue
    put(u[:8] if sum(1 for k in feats if k.startswith(u[:8])) == 1 else u[:12], signs=[{'kind': 'awning', 'x': [0.03, 0.97], 'z': 3.0, 'depth': 1.8, 'drop': 0.7, 'face': 'street', 'from': '1899-01-01', 'to': '1915-01-01', 'src': 'b14'}], note='1902-10-01: first-floor canvas awning (Mike: basically all W-side Main buildings between City Hall and Graham). Years 1899-1915 are a guess.')
    cnt += 1
print('awnings added to', cnt, 'buildings')
# ---- write ----------------------------------------------------------------------------------------------------------------------
ap = os.path.join(DATA, 'pastforward_2026_additions.geojson'); AD = json.load(open(ap))
AD['features'] = [f for f in AD['features'] if f['properties'].get('source_file') != TAG] + new
json.dump(AD, open(ap, 'w'), ensure_ascii=False); json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
print(len(new), 'new pieces;', sum(1 for e in H.values() if TAG in e.get('sources', [])), 'history entries touched;', len(SKIPPED), 'skipped')
for s in SKIPPED: print('  skipped:', s)
