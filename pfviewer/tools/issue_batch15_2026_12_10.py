#!/usr/bin/env python3
"""Batch 15 (Mike, 2026-12-10): ~150 issue-tool records marked against his 1881 sketch of the east and west frontages of Main Street (river → Rupert),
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
TAG = 'tools/issue_batch15_2026_12_10.py'; SRC = 'Mike issue report 2026-12-10 (1902 photos, second set)'
NS = uuid.UUID('b15a5e2c-1210-4c77-9d31-2026121015bb')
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
    d = {'kind': 'wall_ad', 't': t, 'face': face, 'bg': bg, 'ink': ink, 'src': 'b15'}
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
        s['signs'] = [x for x in s.get('signs', []) if x.get('src') != 'b15'] + signs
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
    if signs: p['signs'] = [dict(s, src='b15') for s in signs]
    new.append({'type': 'Feature', 'geometry': {'type': 'Polygon', 'coordinates': [ring]}, 'properties': p})
SKIPPED = []
def skip(what): SKIPPED.append(what)

# ================= batch 15 (Mike, 2026-12-10): Gran Union bevel, wood stacks, 2026 block clearance, angled building ===========
import copy
# ---- Gran Union Hotel AND Stable: bevel the SW corner (3 m legs) ----
old = U('c18209f3'); f0 = feats[old]; poly = shape(f0['geometry']); poly = poly.geoms[0] if poly.geom_type == 'MultiPolygon' else poly
ring = [loc(*c) for c in list(poly.exterior.coords)[:-1]]
k = min(range(len(ring)), key=lambda j: ring[j][0] + ring[j][1])        # SW-most vertex
a, v, b = ring[k - 1], ring[k], ring[(k + 1) % len(ring)]
def toward(p, q, d): L = math.hypot(q[0] - p[0], q[1] - p[1]); return (p[0] + (q[0] - p[0]) * d / L, p[1] + (q[1] - p[1]) * d / L)
nr = ring[:k] + [toward(v, a, 3.0), toward(v, b, 3.0)] + ring[k + 1:]
poly2 = Polygon(nr); assert poly2.is_valid
H.setdefault(old, {})['remove'] = True; H[old]['sources'] = sorted(set(H[old].get('sources', []) + [SRC, TAG]))
uid = str(uuid.uuid5(NS, 'gran_union_bevel')); pr = copy.deepcopy(f0['properties']); pr.update(H[old].get('set', {}))
pr.update({'uid': uid, 'pf_uid': uid, 'cohort': 'manual', 'source_file': TAG, 'area_m2': round(poly2.area, 1), 'roof_type': 'flat', 'footprint_source': 'Goad 1906 footprint with the SW corner bevelled 3 m (Mike 2026-12-10, 1902 photo)'})
for kk in ('id', 'snapped', 'group', 'matched_from'): pr.pop(kk, None)
new.append({'type': 'Feature', 'geometry': {'type': 'Polygon', 'coordinates': [[ll(p) for p in nr] + [ll(nr[0])]]}, 'properties': pr})
# ---- wood stacks are lumber ----
for u in ('296cac0c', '09ba1b1b'): put(u, {'material': 'lumber'}, note='1905 view: Mike - should be lumber.')
# ---- Goad 1906 sheet 66 block: everything but the freighthouse gone by 2026 ----
frt = None
for f in json.load(open('data/pastforward_2026_osm.geojson'))['features']:
    if f['properties'].get('name') == 'Midland Railway Building': frt = shape(f['geometry'])
frt = frt.geoms[0] if frt.geom_type == 'MultiPolygon' else frt
area = affinity.translate(affinity.scale(frt, KX, KY, origin=(0, 0)), -LON0 * KX, -LAT0 * KY)
area = area.buffer(45)
n = 0
for u, f in feats.items():
    pr = f['properties']
    if not str(pr.get('source_file', '')).lower().startswith('goad_1906_sheet_66'): continue
    s = {**pr, **(H.get(u, {}).get('set') or {})}
    if s.get('died') and str(s['died']) < '2026-10-01': continue
    try: g = shape(f['geometry'])
    except Exception: continue
    gl = affinity.translate(affinity.scale(g, KX, KY, origin=(0, 0)), -LON0 * KX, -LAT0 * KY)
    if not area.contains(gl.centroid): continue
    H.setdefault(u, {}).setdefault('set', {}).update({'died': '2026-10-01', 'died_basis': 'Mike 2026-10-01 view: all buildings on this block except the freighthouse are gone (upper bound; actual year unknown)'}); n += 1
print('block buildings given died 2026-10-01:', n)
# ---- building at an angle matching the freighthouse ----
mr = frt.minimum_rotated_rectangle; cs = list(mr.exterior.coords)
e = max(((cs[i + 1][0] - cs[i][0]) * KX, (cs[i + 1][1] - cs[i][1]) * KY) for i in range(2)) if False else None
d0 = ((cs[1][0] - cs[0][0]) * KX, (cs[1][1] - cs[0][1]) * KY); d1 = ((cs[2][0] - cs[1][0]) * KX, (cs[2][1] - cs[1][1]) * KY)
long_ = d0 if math.hypot(*d0) >= math.hypot(*d1) else d1; L = math.hypot(*long_); ul = (long_[0] / L, long_[1] / L); us = (-ul[1], ul[0])
c = loc(-97.149392, 49.904543); w, d = 25, 12
pts = [(c[0] + ul[0] * sa * w / 2 + us[0] * sb * d / 2, c[1] + ul[1] * sa * w / 2 + us[1] * sb * d / 2) for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
uid = str(uuid.uuid5(NS, 'freighthouse_neighbour'))
new.append({'type': 'Feature', 'geometry': {'type': 'Polygon', 'coordinates': [[ll(p) for p in pts] + [ll(pts[0])]]},
            'properties': {'name': 'Building beside the freighthouse', 'floors': 1, 'material': 'brick', 'born': '2000-01-01', 'cohort': 'manual', 'source_file': TAG, 'uid': uid, 'pf_uid': uid,
                           'born_basis': 'placeholder: present in 2026 (Mike), year unknown', 'footprint_source': f'hand-placed at the freighthouse angle, {w}x{d} m guessed (Mike: see OSM footprints)', 'sources': [SRC]}})
# ---- write ----------------------------------------------------------------------------------------------------------------------
ap = os.path.join(DATA, 'pastforward_2026_additions.geojson'); AD = json.load(open(ap))
AD['features'] = [f for f in AD['features'] if f['properties'].get('source_file') != TAG] + new
json.dump(AD, open(ap, 'w'), ensure_ascii=False); json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
print(len(new), 'new pieces;', sum(1 for e in H.values() if TAG in e.get('sources', [])), 'history entries touched;', len(SKIPPED), 'skipped')
for s in SKIPPED: print('  skipped:', s)
