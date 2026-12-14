#!/usr/bin/env python3
"""Batch 16 (Mike, 2026-12-14): 1892 Main St strip photos (sign texts, missing buildings, 'should be dead'), plus Ryan Block windows on the Main side (window_sides force).
Re-runnable; writes data/building_history.json and data/pastforward_2026_additions.geojson (source_file = this tool). Sign band heights, footprint sizes and
placeholder dates are GUESSES. See SKIPPED printed at the end."""
import os, json, math, uuid
from shapely.geometry import shape, Polygon, Point
from shapely.ops import unary_union, nearest_points
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG = 'tools/issue_batch16_2026_12_10.py'; SRC = 'Mike issue report 2026-12-14 (1892 Main St strip photo)'
NS = uuid.UUID('b16a5e2c-1214-4c77-9d31-2026121416bb')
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
    d = {'kind': 'wall_ad', 't': t, 'face': face, 'bg': bg, 'ink': ink, 'src': 'b16'}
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
        s['signs'] = [x for x in s.get('signs', []) if x.get('src') != 'b16'] + signs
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
    if signs: p['signs'] = [dict(s, src='b16') for s in signs]
    new.append({'type': 'Feature', 'geometry': {'type': 'Polygon', 'coordinates': [ring]}, 'properties': p})
SKIPPED = []
def skip(what): SKIPPED.append(what)

from shapely.ops import transform
def dead(prefix, date, why='Mike: should be gone by this date (upper bound; real death date unknown)'):
    try: u = U(prefix)
    except AssertionError: skip(f'{prefix}: not in the pastforward files - death not set'); return
    b = H.get(u, {}).get('set', {}).get('born') or feats[u]['properties'].get('born') or ''
    if str(b) >= date: skip(f'{prefix}: born {b} not before {date}; died not set'); return
    put(prefix, {'died': date, 'died_basis': 'upper bound: ' + why}, note=why)
def local(g): return transform(lambda x, y, z=None: ((x - LON0) * KX, (y - LAT0) * KY), g)
PH, FROM, TO = '1892-08-12', '1892-01-01', '1894-01-01'      # photo date; sign years are a guess (photo year to +1)
DK, LT = '#1A1917', '#F2F0EA'
def nfl(prefix):
    u = U(prefix); return (H.get(u, {}).get('set', {}).get('floors') or feats[u]['properties'].get('floors') or 2)
def band(prefix, k, h=0.10):   # a band just above floor k (k=1: above the ground floor)
    f = nfl(prefix); y0 = min(0.9, k / f - 0.03); return [round(y0, 3), round(y0 + h, 3)]
def sg(t, y=None, roof=False, x=None, end=None, dark=True, **kw):
    d = ad(t, y=y, roof=roof, x=x, end=end, bg=DK if dark else '#EFE8D6', ink=LT if dark else '#1F1A16', **kw); d['from'] = FROM; d['to'] = TO; return d
def side_of(prefix):
    lon, lat = cen(U(prefix)); away, _ = main_frame(lon, lat); f = (away + 180) % 360
    return 'north' if f < 45 or f >= 315 else 'east' if f < 135 else 'south' if f < 225 else 'west'
# ---- Ryan Block: windows on the Main side (it abuts its neighbours, which read as a party wall) ----
sd = side_of('681b4adc'); put('681b4adc', {'window_sides': {sd: {'force': True}}}, note=f'2026-12-14 (1912 view): no windows on the Main side - forced on the {sd} wall (the neighbours abut it).')
# ---- sign texts, 1892 photos (all light on dark) ----
put('6389c02e', signs=[sg("WALSH'S BIG CLOTHING STORE", roof=True), sg('FURNISHINGS', band('6389c02e', 1), x=[0.03, 0.47], end='N'), sg('CLOTHING.', band('6389c02e', 2), x=[0.03, 0.47], end='N'),
    sg('LAND OFFICE', band('6389c02e', 2), x=[0.52, 0.97], end='N'), sg('P. BRAULT & RADIGER', band('6389c02e', 1), x=[0.52, 0.97], end='N')],
    note='1892 photo: rooftop WALSH\'S BIG CLOTHING STORE; FURNISHINGS above the 1st floor N half, CLOTHING. above the 2nd floor N half, LAND OFFICE to its right (S), P. BRAULT & RADIGER above the 1st floor S half; all light on dark. Years 1892-93 and bands are guesses.')
put('f6b99181', signs=[sg('NORTHERN HOTEL', band('f6b99181', 2), x=[0.15, 0.85])], note='1892 photo: NORTHERN HOTEL above the 2nd floor, light on dark.')
put('3eaf6a74', signs=[sg('GARDINER & CONNELLY\nUNDERTAKERS', roof=True)], note='1892 photo: roof-front sign GARDINER & CONNELLY / UNDERTAKERS, light on dark (top line smaller in the photo; same size here).')
put('be518ed8', signs=[sg('S I G N   S H O P', [0.36, 0.46], dark=False)], note='1892 photo: S I G N S H O P under the 2nd-floor windows (colours unknown).')
put('0f0cd125', signs=[sg('H.L. CHABOT', band('0f0cd125', 1), dark=False)], note='1892 photo: H.L. CHABOT above the 1st floor - a liquor store.')
put('92786052', ff=True, signs=[sg('INSURANCE &\nREAL ESTATE', roof=True)], note='1892 photo: false-front facade, roof-front sign INSURANCE & REAL ESTATE; illegible signs over the 1st floor (not placed).')
put('731d96dd', {'floor_height': 4.6}, signs=[sg('O.W. MACLEAN & CO.', band('731d96dd', 1), dark=False)],
    note='1892 photo: 2 storeys but taller than usual (facade as tall as the Brunswick Hotel to the S; floor_height 4.6 guessed); O.W. MACLEAN & CO. grocers sign above the 1st floor; W.H. PAULSON & CO. hardware shares it; arched corner door with GROCERIES sign above (not placed).')
put('3bb81eec', signs=[sg('R. ROSE', [0.78, 0.94], dark=False)], note='1892 photo: sign "R. ROSE ..." (rest illegible) - taxidermist.')
put('44ea7f4c', ff=True, note='1892 photo: front extended to match the other buildings on the block, false-front facade, door on the S side of the Main face (footprint not changed).')
put('cddcbcf6', ff=True, note='1892 photo: 1-storey false-front facade; shares a wall with the building to the S, about half its width (footprint not changed).')
put('3a975f98', {'name': 'St. Nicholas Hotel', 'roof_type': 'flat'}, note='Mike 2026-12-14: name is St. Nicholas (not St/); flat roof.')
put('ce8a9a43', {'roof_type': 'flat'}, note='Mike 2026-12-14: flat roof.')
put('90822206', {'floors': 2}, roofing='gabled_par', note='1892 photo: a full 2 storeys with the gable ridge parallel to Main.')
put('028ec1e5', {'floors': 3}, note='1892 photo: at least 3 floors (arched windows on floors 2 and 3, larger on 2), top arch detail shared with the building to the N (Traders Bank).')
put('23e526da', note='1892 photo: top arch detail and height unified with the Imperial Bank to the S.')
names('cd44e428', [[1880, 1893, 'Burrows Hotel'], [1893, None, 'Imperial Hotel AND Stables']], 'Mike 2026-12-14: called Burrows Hotel in 1892 (end year 1893 is a guess).')
put('254a779e', note='1892 photo: a saloon (Mike).'); put('e5b08d27', note='Mike 2026-12-14 note "Brunswick Hotel" (name already set; no sign text given).'); put('c5d6310b', note='1892 photo: picket-fenced front yard (fence not added).')
put('5fd0d21a', note='1892 photo: CPR ticket and telegraph offices, square 1-storey tower in the middle of the front (not modelled).')
put('725daed7', note='1892 photo: the ground slopes slightly away from Main (not modelled).'); put('d5378d29', note='1892 photo: now extends to share a wall with the building to the N (footprint not changed).')
# ---- should be dead (upper bounds) / built later ----
for p, d in (('7302e389', '1892-09-05'), ('42467186', '1892-09-17'), ('e3f4712e', '1892-09-23'), ('996e7981', '1892-09-28'), ('2de2ef59', PH)): dead(p, d, f'Mike 2026-12-14: should be gone by {d} (1892 photo; upper bound)')
put('2de2ef59', note='1892 photo: just a 1-storey solid fence here (not modelled as a fence).')
for p, why in (('a6f361ca', '3-storey block not there in 1892 (photo shows two 2-storey buildings)'), ('c49ba960', 'a series of small 1-storey gabled buildings stood here in 1892')):
    put(p, {'born': PH, 'born_basis': 'lower bound: ' + why + ' (Mike 2026-12-14); actual completion unknown'}, note=f'Mike 2026-12-14: {why}; born moved to the photo date as a lower bound.')
# ---- missing buildings ----
allg = []
for u, f in feats.items():
    try: g = shape(f['geometry'])
    except Exception: continue
    pr = f['properties']; allg.append((g.bounds, u, g, pr.get('born'), pr.get('died')))
def fits(lon, lat, w, d, date):
    away, along = main_frame(lon, lat); ua = (math.sin(math.radians(away)), math.cos(math.radians(away))); ut = (math.sin(math.radians(along)), math.cos(math.radians(along))); c = loc(lon, lat)
    poly = Polygon([(c[0] + ut[0] * a * w / 2 + ua[0] * b * d / 2, c[1] + ut[1] * a * w / 2 + ua[1] * b * d / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); occ = []
    for bb, u, g, born, died in allg:
        if bb[0] > lon + 0.0006 or bb[2] < lon - 0.0006 or bb[1] > lat + 0.0005 or bb[3] < lat - 0.0005: continue
        if H.get(u, {}).get('remove'): continue
        s = H.get(u, {}).get('set', {}); born = s.get('born', born); died = s.get('died', died)
        if str(born or '0') > date or (died and str(died) <= date): continue
        gl = local(g)
        if gl.intersects(poly): occ.append((u[:8], round(gl.intersection(poly).area)))
    return sum(a for _, a in occ) <= 0.25 * poly.area, occ
def miss(key, lon, lat, floors, w, d, name, date, born, signs=None, props=None, note='', ff=True, fdate=None):
    ok, occ = fits(lon, lat, w, d, fdate or date)   # fdate: when to test for overlaps (after the 'should be dead' neighbours go)
    if not ok: skip(f'{name} at {lon},{lat}: the guessed {w}x{d} m footprint overlaps existing buildings {occ[:3]} - not placed ({note})'); return
    newb(key, lon, lat, floors, w, d, name, props={'material': 'brick', 'born': born, 'died': '1905-01-01', 'born_basis': 'placeholder from Mike\'s 1892 photo note', 'died_basis': 'placeholder (unknown)', **(props or {})},
         signs=signs, ff=ff, note=f'Missing in the 1892 Main St strip photo (Mike 2026-12-14): {note}. Footprint size and dates are guesses.')
miss('m16_a', -97.138068, 49.899551, 3.5, 12, 18, 'Brick block with ornate facade (1892)', '1892-10-27', '1892-06-01', note='finished in the 1892 strip photo, brick, somewhat ornate facade', ff=False, fdate='1892-12-31')
miss('m16_b', -97.138152, 49.89948, 3.5, 12, 18, 'Brick block with gabled centre (1892)', '1892-04-17', '1891-06-01', note='brick, part gable roof with flat-roof sides', ff=False, fdate='1892-12-31')
miss('m16_c', -97.137986, 49.899353, 4, 12, 18, 'Brick block (1892)', '1892-09-15', '1892-06-01', note='finished in the 1892 photo, brick', ff=False, fdate='1892-12-31')
miss('m16_d', -97.138609, 49.898957, 2, 10, 14, 'Wholesale fruit and nuts (A.C. Macpherson & Co.)', PH, '1880-08-01',
     signs=[sg('WHOLE FRUITS\nSALE NUTS', roof=True), sg('A.C. MACPHERSON & CO.', [0.46, 0.56])], note='one of two 2-storey buildings here; roof sign WHOLE FRUITS / SALE NUTS as written; A.C. MACPHERSON & CO. above the 2nd-floor windows', ff=True, fdate='1892-08-01')
miss('m16_f', -97.134854, 49.903299, 2, 14, 16, 'Windsor Hotel', PH, '1880-08-01', props={'roof_type': 'flat'}, signs=[sg('WINDSOR HOTEL', roof=True)], note='flat roof, arched sign at the centre of the main roof (arch not drawn; material guessed brick)', ff=False)
miss('m16_g', -97.135654, 49.902316, 2, 12, 16, 'White Rose Hotel', PH, '1880-08-01', props={'roof_type': 'flat'}, note='2 storeys, flat roof, brick', ff=False)
miss('m16_h', -97.135764, 49.902217, 2, 12, 14, 'Commercial building (taxidermist)', PH, '1880-08-01', props={'roof_type': 'flat'}, signs=[sg('TAXIDERMIST', [0.46, 0.56], x=[0.03, 0.47], end='N')], note='2 storeys, brick, flat roof; TAXIDERMIST over the first floor, N half', ff=False)
put('605f41df', {'roof_type': 'flat'}, note='1892 photo (Mike 2026-12-14): flat roof, commercial, looks like 4 stores sharing one building - taken to be this one.')
skip('Six small 1-storey shops between the 2-storey buildings at -97.135888, 49.90205: the row overlaps Liquor AND Offices 605f41df, exact spot unclear - not placed')
miss('m16_k', -97.135784, 49.891223, 0.6, 14, 0.4, 'Solid fence (Myrtle Navy sign)', PH, '1880-08-01', props={'material': 'wood'},
     signs=[sg('MYRTLE NAVY', [0.12, 0.95], x=[0.25, 0.75], dark=False), sg('STANDARD\nOF\nEXCELLENCE', [0.12, 0.95], x=[0.02, 0.23], end='N', dark=False)], note='solid fence between a 2-storey building to the N and one to the S; MYRTLE NAVY full height on the middle half, STANDARD OF EXCELLENCE on the N quarter', ff=False)
for t in ('Rialto 426da092: "painted sign missing" - no text given', 'Alexander Street should run all the way to Main in 1892 (-97.136126, 49.901491) - road, not a building',
          'Offices 419b5114 (Goad 1906 sheet 8): reported too small / in error; a 2-storey flat-roof building stood about here in 1892 (maybe the Windsor Hotel just placed)',
          'Pawn Broker d5378d29 / Bakery 44ea7f4c footprint extensions to match the block front', 'Corner-entry GROCERIES sign on Stable 731d96dd', 'Brunswick Hotel e5b08d27 sign text not given'): skip(t)
# ---- write ----
ap = os.path.join(DATA, 'pastforward_2026_additions.geojson'); AD = json.load(open(ap))
AD['features'] = [f for f in AD['features'] if f['properties'].get('source_file') != TAG] + new
json.dump(AD, open(ap, 'w'), ensure_ascii=False); json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
print(len(new), 'new pieces;', sum(1 for e in H.values() if TAG in e.get('sources', [])), 'history entries touched;', len(SKIPPED), 'skipped')
for s in SKIPPED: print('  skipped:', s)
