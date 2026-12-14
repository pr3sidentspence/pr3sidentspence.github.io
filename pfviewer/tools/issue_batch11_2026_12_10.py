#!/usr/bin/env python3
"""Batch 11 (Mike, 2026-12-10): ~150 issue-tool records marked against his 1881 sketch of the east and west frontages of Main Street (river → Rupert),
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
TAG = 'tools/issue_batch11_2026_12_10.py'; SRC = 'Mike issue report 2026-12-10 (1881 sketch of Main St)'
NS = uuid.UUID('b11a5e2c-1210-4c77-9d31-2026121011bb')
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
    d = {'kind': 'wall_ad', 't': t, 'face': face, 'bg': bg, 'ink': ink, 'src': 'b11'}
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
        s['signs'] = [x for x in s.get('signs', []) if x.get('src') != 'b11'] + signs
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
    if signs: p['signs'] = [dict(s, src='b11') for s in signs]
    new.append({'type': 'Feature', 'geometry': {'type': 'Polygon', 'coordinates': [ring]}, 'properties': p})
SKIPPED = []
def skip(what): SKIPPED.append(what)

# ================= batch 11: south end of the east side (Bishop & Shelton .. Lyster) =====================================================
put('7677b133', {'floors': 3, 'material': 'brick'}, ff=True, note='1881 sketch: 3-storey brick Bishop & Shelton Furniture Store.')
put('cdeb95a0', {'floors': 1.5}, ff=True, signs=[ad('MEAT MARKET', TOP), ad('JOHNSON ROCAN & CO.\nBUTCHERS', MID)],
    note='1881 sketch: sign MEAT MARKET, labelled JOHNSON ROCAN & CO. BUTCHERS, at most 1.5 floors, false facade, centre entrance, 3 arched windows either side. Mike: footprint has a spike (not fixed).')
put('0222cbec', ff=True, signs=[ad('MRS. WM. BELL\nLADIES AND GENTS FURNISHINGS', TOP)], note='1881 sketch: false facade, centre 2nd-floor window, centre entrance, shop windows either side.')
put('7ad27d9b', roofing='gabled_par', note='1881 sketch: gable roof parallel to Main, butting into the building to the south.')
put('ec3e729c', {'material': 'brick'}, note='1881 sketch: brick (at least the facade), centre entrance on the Main side; small fenced gap with a gate between it and Bishop & Shelton to the south (fence not modelled).')
put('6adc2f8a', ff=True, signs=[ad('W. WELBAND', MID, end='S', x=[0.0, 0.5]), ad('BOOKS\nH.L. DONALDSON & BRO', MID, end='N', x=[0.0, 0.5]), ad('W. WELBAND', TOP, x=[0.3, 0.7])],
    note='1881 sketch: two Main-facing storefronts; cross-in-circle arch detail over each half of the facade top (not modelled; Welband.jpg).')
put('b702b6de', ff=True, note='1881 sketch: false facade with a centre arch detail (not modelled).')
put('4aa6fd09', signs=[ad('AMERICAN EXPRESS', GRD, end='N', x=[0.0, 0.33]), ad('253', MID, x=[0.4, 0.6])], note='1881 sketch: three Main St storefronts (the two southern ones show clothing in the windows).')
put('db55a3e0', roofing='gabled', note='1881 sketch: ridge along the long axis, two ridge-line chimneys.')
newb('m10', -97.138584, 49.895162, 2, 3.5, 10, 'Narrow shop north of the American Express office', note='1881 sketch: narrow 2-storey flat-roof wood building on the N face of the American Express office building; wrought-iron fence with an arched gateway (illegible arch sign) runs from it to the Tailor Shop (fence not modelled).')
newb('m11', -97.138507, 49.894976, 2, 6, 12, "Jas. Lyster Clothing", props={'material': 'brick', 'roof_type': 'pyramid'}, signs=[ad('JAS. LYSTER\nCLOTHING', TOP)], ff=False,
     note='1881 sketch: 2-storey brick, pyramidal roof, sign JAS. LYSTER CLOTHING at the top of the front, centre Main St entrance, shop windows either side.')
skip('Missing building(s) at -97.137622, 49.893423: sketch shows 3 buildings where one B&S piece stands; needs Henderson 1882 to confirm B&S moved - not changed')
skip('Spikes in cdeb95a0 and a6b136dc footprints: geometry not edited')
skip('Fence + gate between ec3e729c and B&S; wrought-iron fence/arched gateway at the Tailor Shop: not modelled')
# overlap report for Ontario Bank
ob = shape(feats[U('f1695cac')]['geometry'])
for u, f in feats.items():
    if u != U('f1695cac'):
        try: g = shape(f['geometry'])
        except Exception: continue
        if g.intersects(ob) and g.intersection(ob).area / min(g.area, ob.area) > .3: print('Ontario Bank overlap:', u[:8], f['properties'].get('name'), f['properties'].get('born'), f['properties'].get('died'), f['properties'].get('source_file'))
# ---- write ----------------------------------------------------------------------------------------------------------------------
ap = os.path.join(DATA, 'pastforward_2026_additions.geojson'); AD = json.load(open(ap))
AD['features'] = [f for f in AD['features'] if f['properties'].get('source_file') != TAG] + new
json.dump(AD, open(ap, 'w'), ensure_ascii=False); json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
print(len(new), 'new pieces;', sum(1 for e in H.values() if TAG in e.get('sources', [])), 'history entries touched;', len(SKIPPED), 'skipped')
for s in SKIPPED: print('  skipped:', s)
