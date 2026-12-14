#!/usr/bin/env python3
"""Batch 13 (Mike, 2026-12-10): ~150 issue-tool records marked against his 1881 sketch of the east and west frontages of Main Street (river → Rupert),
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
TAG = 'tools/issue_batch13_2026_12_10.py'; SRC = 'Mike issue report 2026-12-10 (1902 photos)'
NS = uuid.UUID('b13a5e2c-1210-4c77-9d31-2026121013bb')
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
    d = {'kind': 'wall_ad', 't': t, 'face': face, 'bg': bg, 'ink': ink, 'src': 'b13'}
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
        s['signs'] = [x for x in s.get('signs', []) if x.get('src') != 'b13'] + signs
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
    if signs: p['signs'] = [dict(s, src='b13') for s in signs]
    new.append({'type': 'Feature', 'geometry': {'type': 'Polygon', 'coordinates': [ring]}, 'properties': p})
SKIPPED = []
def skip(what): SKIPPED.append(what)

# ================= batch 13: 1902 photos (Mike, 2026-12-10) ====================================================================
from shapely.ops import transform
BIG = (-97.139495, 49.898879)
newb('big_boston', *BIG, 1, 14, 12, 'Big Boston (clothing)', props={'false_front': {'bearing': 0}, 'born': '1902-05-01', 'died': '1903-06-01',
     'born_basis': 'placeholder: after Rossin House (died 1902-04) and seen in Mike\'s 1902-10-01 photo', 'died_basis': 'placeholder: before the Union Bank Tower (1903-06); unknown'},
     signs=[ad('BIG BOSTON', roof=True, face=0, end='E', x=[0.0, 0.45]),
            ad('CLOTHING', top=[0.85, 0.1], face=0, end='E', x=[0.0, 0.2]), ad('HATS & CAPS', top=[0.85, 0.1], face=0, end='E', x=[0.2, 0.4]),
            ad('MENS & BOYS', top=[0.85, 0.1], face=0, end='E', x=[0.4, 0.6]), ad('FURNISHINGS', top=[0.85, 0.1], face=0, end='E', x=[0.6, 0.8]),
            {'kind': 'awning', 'x': [0.1, 0.9], 'z': 2.9, 'depth': 1.5, 'drop': 0.6, 'face': 45, 'src': 'b13'}],
     note='1902-10-01 photo: 1-storey commercial building with a bevelled NE-corner entrance + awning (a banner sign over the awning is not modelled), roof sign BIG BOSTON on the N side beside the bevel (a placard of a standing man to its west is not modelled), then CLOTHING / HATS & CAPS / MENS & BOYS / FURNISHINGS over the shop windows, extra entrances under the "FURN" of FURNISHINGS and right of it (not modelled). Footprint 14x12 m is a guess.')
bb = new[-1]; ring = [loc(*c) for c in bb['geometry']['coordinates'][0][:-1]]; ne = max(range(4), key=lambda i: ring[i][0] + ring[i][1]); v = ring[ne]
ux = [ring[(ne + 1) % 4], ring[(ne - 1) % 4]]; legs = []
for q in ux:
    L = math.hypot(q[0] - v[0], q[1] - v[1]); legs.append((v[0] + (q[0] - v[0]) / L * 2.5, v[1] + (q[1] - v[1]) / L * 2.5))
cut = Polygon(ring).difference(Polygon([v, legs[0], legs[1]])); bb['geometry']['coordinates'] = [[ll(p) for p in list(cut.exterior.coords)]]
cb = Polygon(ring); 
for u, f in feats.items():
    try: g = shape(f['geometry'])
    except Exception: continue
    gl = transform(lambda x, y, z=None: ((x - LON0) * KX, (y - LAT0) * KY), g)
    if gl.intersects(cb) and gl.intersection(cb).area > 3: print('Big Boston overlap:', u[:8], round(gl.intersection(cb).area), f['properties'].get('name'), f['properties'].get('born'), f['properties'].get('died'))
put('c709c411', {'floors': 4}, note='1902-10-01: appears taller in a photo (after Rossin House, before Union Tower): 4 floors set for all years (placeholder).')
put('681b4adc', {'floors': 5}, note='1902-10-01: appears one floor taller than the Bijou: 5 floors set for all years (placeholder).')
put('ed5b2cd6', {'died': '1902-10-01', 'died_basis': 'upper bound: Mike thinks it should not be there in the 1902-10-01 photo'}, note="Mike 2026-12-10: 'think shouldn't be here' (1902-10-01).")
put('be518ed8', signs=[ad('SIGN PAINTER', roof=True, x=[0.1, 0.9])], note='1902-10-01: rooftop sign facing Main, SIGN PAINTER, the R is twice as tall as the other letters (not modelled).')
put('5fd0d21a', {'floors': 4}, note='1902-10-01: 4 floors at this time (placeholder for all years).')
skip('Bird Block f20fdb59: "6 story building around here c.1902" - no specific building, not changed')
skip('Volunteers Memorial (ce5d531e, McPhillips 1880 brick piece, dies 1905-07-12): square base shrinking, arches to round ~2 floors up, fluted column 2 floors, volunteer statue on top - monument build needed')
# ---- write ----------------------------------------------------------------------------------------------------------------------
ap = os.path.join(DATA, 'pastforward_2026_additions.geojson'); AD = json.load(open(ap))
AD['features'] = [f for f in AD['features'] if f['properties'].get('source_file') != TAG] + new
json.dump(AD, open(ap, 'w'), ensure_ascii=False); json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
print(len(new), 'new pieces;', sum(1 for e in H.values() if TAG in e.get('sources', [])), 'history entries touched;', len(SKIPPED), 'skipped')
for s in SKIPPED: print('  skipped:', s)
