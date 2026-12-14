#!/usr/bin/env python3
"""Batch 17 (Mike, 2026-12-14): more 1892 Main St strip photo records (sign texts, missing buildings, 'should be dead', heights).
Re-runnable; writes data/building_history.json and data/pastforward_2026_additions.geojson (source_file = this tool). Sign band heights, footprint sizes and
placeholder dates are GUESSES. See SKIPPED printed at the end."""
import os, json, math, uuid
from shapely.geometry import shape, Polygon, Point
from shapely.ops import unary_union, nearest_points
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG = 'tools/issue_batch17_2026_12_10.py'; SRC = 'Mike issue report 2026-12-14 (1892 Main St strip photo, south of Portage Ave)'
NS = uuid.UUID('b17a5e2c-1214-4c77-9d31-2026121417bb')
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
    d = {'kind': 'wall_ad', 't': t, 'face': face, 'bg': bg, 'ink': ink, 'src': 'b17'}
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
        s['signs'] = [x for x in s.get('signs', []) if x.get('src') != 'b17'] + signs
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
    if signs: p['signs'] = [dict(s, src='b17') for s in signs]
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
def road_bearing(st, lon, lat):
    best = None; p = Point(*loc(lon, lat))
    for f in roads:
        if f['properties'].get('st_name') != st: continue
        g = affinity.translate(affinity.scale(shape(f['geometry']), KX, KY, origin=(0, 0)), -LON0 * KX, -LAT0 * KY)
        d = g.distance(p)
        if best is None or d < best[0]: best = (d, g)
    g = best[1]; a, _ = nearest_points(g, p); t = g.project(a); q0, q1 = g.interpolate(max(0, t - 6)), g.interpolate(min(g.length, t + 6)); return bearing(q1.x - q0.x, q1.y - q0.y) % 180
import copy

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

D = '1892-10-16'
# ---- sign texts (1892 photos) ----
put('945a1a22', signs=[sg('W.R. TALBOT & CO.', band('945a1a22', 1), x=[0.15, 0.85], dark=False)], note='1892 photo: sign over the 1st floor, W.R. TALBOT & CO. (colours unknown).')
put('a112e025', signs=[sg('AUCTION MART\nESTABLISHED 1876', [0.50, 0.85], face='S', dark=False)],
    note='1892 photos: centre entrance with floor-to-ceiling windows either side, painted "VICTORIA / RESTAURANT" on the windows (arched on the restaurant side) - not placed; a dark-on-light AUCTION MART / ESTABLISHED 1876 painted sign (first line illegible) on the S side wall above the building to the S.')
put('49a67ea8', ff=True, note='1892 photo: false-front facade.')
put('0da20497', {'floors': 3}, note='1892 photo: 3 floors, 6 businesses sharing it, including a bank (Bank of Ottawa).')
put('4c501f74', signs=[sg('BANK OF BRITISH NORTH AMERICA', band('4c501f74', 1), x=[0.1, 0.9])], note='1892 photo: labelled BANK OF BRITISH NORTH AMERICA; appears wider than drawn, and the buildings to the S and N slightly narrower (footprints not changed).')
put('85df6951', {'chimney': False}, note='Mike 2026-12-14: no chimney should be here.')
put('222f94b1', signs=[sg('WHOLESALE        RETAIL', roof=True)], note='1892 photo: the Union Bank, with L. McMeans and Campbell & Crawford, barristers, above; rooftop front sign WHOLESALE ... RETAIL with a tower-like arch detail at the roof front middle between the words (arch not modelled; colours unknown).')
put('73a7475c', signs=[sg('LADIES & GENTS RESTAURANT', roof=True), sg("C.L. ...'S", [0, 0], x=[0.35, 0.65], topM=[-1.9, -3.4])],
    note="1892 photo: roof-front sign LADIES & GENTS RESTAURANT with an arched centre sign above it reading C.L. [illegible]'S (arch not modelled).")
put('698d6715', {'floors': 3.5, 'material': 'brick', 'roof_type': 'mansard'}, signs=[sg('R.D. RICHARDSON, STATIONER', band('698d6715', 1), x=[0.1, 0.9], dark=False)],
    note='1892 photo: 3.5-storey ornate brick building with a mansard roof and a tower (tower not modelled); labelled R.D. RICHARDSON, STATIONER.')
put('bd2f1560', {'floors': 4, 'wall_color': '#A8483A', 'wall_stripes': {'color': '#D9C9A3', 'every': 0.8, 'height': 0.4}},
    note='1892 photo: 4 floors, peaks on the Main and Lombard fronts (not modelled), layer-cake colours: about 5 red and 5 light brick stripes per floor (6 on the 1st, 4 on the 2nd and 3rd, 3 on the 4th); stripes set at 0.8 m, colours guessed.')
put('31c61444', signs=[sg('ORDNEIMER PIANOS', roof=True)], note='1892 photo: roof-front sign ORDNEIMER PIANOS (first word uncertain).')
put('cba43c2b', {'floors': 3}, signs=[sg('OFFICE SUPPLY CO.', band('cba43c2b', 1), x=[0.1, 0.9], dark=False), sg('CLINES & CO. REAL ESTATE', band('cba43c2b', 2), x=[0.1, 0.9], dark=False), sg('FEDERAL LIFE ASSURANCE CO.', [0.86, 0.97], x=[0.1, 0.9], dark=False)],
    note='1892 photo: a true 3 storeys, labelled OFFICE SUPPLY CO., CLINES & CO. REAL ESTATE, FEDERAL LIFE ASSURANCE CO. (which label sits on which floor is a guess).')
put('93642f2e', signs=[sg('WALL PAPER', roof=True)], note='1892 photo: roof-front sign WALL PAPER.')
put('8d2df018', signs=[sg('DIAMONDS, CLOCKS, JEWELRY', band('8d2df018', 2), x=[0.26, 0.49], end='S', dark=False), sg('THE GENUINE BELL ORGAN', roof=True, x=[0.01, 0.24], end='S'),
    sg('NEW WILLIAMS SEWING MACHINES', band('8d2df018', 3), x=[0.01, 0.24], end='S', dark=False), sg('GRUNDY & CO.', band('8d2df018', 1), x=[0.01, 0.24], end='S', dark=False)],
    note='1892 photo: 3-storey brick, rounded entrance corner (not modelled), 4 sections on the Main side; 3rd from N (2nd from S): DIAMONDS, CLOCKS, JEWELRY over the 2nd floor; S-most: roof sign THE GENUINE BELL ORGAN, NEW WILLIAMS SEWING MACHINES over the 3rd floor, GRUNDY & CO. over the 1st. It appears longer N-S than the space available and extends to the building to the S (footprint not changed).')
put('028ec1e5', note='1892 photo: the base of the roof sticks out past the footprint (starts with an overhang) - not modelled.')
put('3ea5235a', note='1892 photo: only 2 storeys then (not sure it is the same building); floors not changed.')
put('3b66e18b', {'floors': 2.5, 'roof_type': 'gabled'}, ff=True, note='1892 photo: 2.5 storeys with an extra-tall gable roof and a square brick chimney in the centre (chimney/height not tuned); false-front facade making it look part of the building to the N.')
put('c22d9cfd', {'roof_type': 'flat'}, note='1892 photo / Mike 2026-12-14: flat roof (the gable stuck out past the front facade).')
put('69abaca7', signs=[sg('PRODUCE', [0.55, 0.85], face=315, dark=False)], note='1892 photo: sign PRODUCE on the N/W side.')
put('1651e165', {'floors': 3}, signs=[sg('M. HUGHES & CO. CARPETS\nFURNITURE & SCHOOL\nUNDERTAKERS DESKS', [0.45, 0.85], face='S', dark=False)],
    note='1892 photo: 3 storeys (maybe new), shop-style first floor, arched 3rd-floor windows, extends to Notre Dame and the corner (footprint not changed); dark-on-light sign on the S wall over the building to the S (FURNITURE larger in the photo).')
put('02ebbec9', {'roof_type': 'flat', 'floor_height': 2.6}, note='1892 photo: low 2-storey flat roof, only as high as the 1st floor of the building to the N (floor height 2.6 m guessed).')
put('ffaef823', signs=[sg('WINNIPEG ELECTRIC STREET RAILWAY', [0.62, 0.92], x=[0.1, 0.9])], note='1892 photo: labelled WINNIPEG ELECTRIC STREET RAILWAY.')
bs = road_bearing('Water', -97.137179, 49.894036); put('e9beae45', {'roof_type': 'gabled', 'ridge_bearing': round((bs + 90) % 180)}, note='1892 photo: gable roof perpendicular to Water Street.')
put('d2e52dfb', {'floors': 2}, note='1892 photo: 2 storeys (new, replaced an unknown building).')
put('d9116231', note='1892 photo: tower on the Notre Dame front (not modelled).')
put('4ed69a8c', ff=True, signs=[sg('N.W. ELECTRIC LIGHT CO.', band('4ed69a8c', 1), x=[0.03, 0.47], end='N', dark=False), sg('MATHEW & SHERMAN\nGRAIN FLOUR & FEED', band('4ed69a8c', 1), x=[0.52, 0.97], end='N', dark=False)],
    note='1892 photo: false-front facade, expanded N and S (footprint not changed; maybe), labelled N.W. ELECTRIC LIGHT CO and MATHEW & SHERMAN, GRAIN FLOUR & FEED (which half is which is a guess).')
put('8c55f7db', signs=[sg('N.D. MCDONALD & CO PLUMBERS', band('8c55f7db', 1), x=[0.1, 0.9])], note='1892 photo: labelled N.D. MCDONALD & CO PLUMBERS.')
# ---- should be dead (upper bounds) ----
for p in ('aa18780c', 'ac57da59', '01561c94', '4a866ae5', '31e75a0e', '1a0817c2', '584922c2', '25476cf2', 'bfae345e', 'a55f411e', 'c690dba3'):
    dead(p, D, f'Mike 2026-12-14: should be gone by {D} (1892 photo; upper bound)')
# ---- Geerrie and Co.: replaced by a 3.5-storey brick mansard with many dormers (same footprint) ----
old = U('c690dba3'); f0 = feats[old]; uid = str(uuid.uuid5(NS, 'geerrie_replacement')); pr = copy.deepcopy(f0['properties']); pr.update(H.get(old, {}).get('set', {}))
for kk in ('id', 'snapped', 'group', 'matched_from', 'died', 'died_basis', 'signs', 'names'): pr.pop(kk, None)
pr.update({'uid': uid, 'pf_uid': uid, 'cohort': 'manual', 'source_file': TAG, 'name': 'Dry goods store (replacement of Geerrie and Co.)', 'floors': 3.5, 'material': 'brick', 'roof_type': 'mansard', 'born': '1892-06-01', 'died': '1905-01-01',
           'born_basis': 'placeholder: in the 1892-10-16 photo; Mike: replaced the wooden Geerrie store', 'died_basis': 'placeholder (unknown)', 'sources': [SRC], 'notes': '1892 photo (Mike 2026-12-14): 3.5-storey brick building with a mansard roof and many dormers replaced Geerrie and Co. (dormers not placed individually).'})
new.append({'type': 'Feature', 'geometry': f0['geometry'], 'properties': pr})
# ---- missing buildings ----
miss('m17_a', -97.138227, 49.895805, 1, 8, 12, 'C.H. Enderton, real estate', D, '1880-08-01', props={'material': 'wood'}, signs=[sg('C.H. ENDERTON\nREAL ESTATE', [0.55, 0.9], x=[0.1, 0.9], dark=False)], note='1 storey, false-front facade, large sign over the front windows C.H. ENDERTON / REAL ESTATE', ff=True)
miss('m17_b', -97.138241, 49.895876, 2, 8, 12, 'Shop with flat over', D, '1880-08-01', props={'material': 'wood'}, note='first-floor shop with a flat 2nd floor over, no visible sign', ff=True)
miss('m17_c', -97.138413, 49.896579, 3, 9, 16, 'Furniture store (brick)', D, '1891-06-01', signs=[sg('FURNITURE', roof=True)], note='brick, 3 storeys, front roof sign FURNITURE', ff=False, fdate='1892-12-31')
miss('m17_d', -97.138394, 49.896805, 3, 9, 16, 'Brick store with offices over', D, '1891-06-01', note='brick, 3 storeys, store with offices over (?)', ff=False, fdate='1892-12-31')
miss('m17_e', -97.137654, 49.895511, 2.5, 8, 12, 'Building with false front (1892)', D, '1880-08-01', props={'material': 'wood'}, note='2.5 storeys, false-front facade', ff=True)
miss('m17_f', -97.137353, 49.894076, 1, 5, 8, 'Small office (real estate exchange)', D, '1880-08-01', props={'material': 'wood'}, signs=[sg('REAL ESTATE\nEXCHANGE', [0.55, 0.9], x=[0.05, 0.95], dark=False), sg('E.L. BARBER, REAL ESTATE,\nMARRIAGE LICENSES', [0.2, 0.5], x=[0.05, 0.95], dark=False)],
     note='small 1-storey infill office; sign REAL ESTATE EXCHANGE, labelled E.L. BARBER, REAL ESTATE, MARRIAGE LICENSES', ff=True)
miss('m17_g', -97.136992, 49.893537, 6.5, 24, 30, 'Manitoba Hotel (1892)', D, '1892-01-01', props={'roof_type': 'mansard'}, note='castle-style landmark, 6.5 storeys (shape not modelled - a mansard box stands in for it)', ff=False, fdate='1892-12-31')
miss('m17_h', -97.136827, 49.893236, 3, 10, 16, 'Smith & McMaster, wall paper', D, '1891-06-01', signs=[sg('SMITH & McMASTER\nWALL PAPER', [0.30, 0.42], x=[0.1, 0.9], dark=False)], note='3 storeys, SMITH & McMASTER WALL PAPER (material guessed brick)', ff=False)
for t in ('Missing building at -97.13838, 49.896574 (1892-10-16): no floors or note given', 'Interocean Hotel 4c501f74 and its neighbours: widths in the 1892 photo (footprints not changed)',
          'Windows painted VICTORIA / RESTAURANT on a112e025 (no painted-window support)', 'Towers: Parsons & Richardson 698d6715, Royal Hotel d9116231; arched/round corners: Dr. Cowan 8d2df018; Post Office peaks',
          'Eastern Townships Bank / Bank of British North America / Union Bank: building names by year not set (end years unknown)', 'O\'Connor\'s Hotel 3ea5235a: only 2 storeys in 1892 (floor changes by year not set)'): skip(t)
# ---- write ----
ap = os.path.join(DATA, 'pastforward_2026_additions.geojson'); AD = json.load(open(ap))
AD['features'] = [f for f in AD['features'] if f['properties'].get('source_file') != TAG] + new
json.dump(AD, open(ap, 'w'), ensure_ascii=False); json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
print(len(new), 'new pieces;', sum(1 for e in H.values() if TAG in e.get('sources', [])), 'history entries touched;', len(SKIPPED), 'skipped')
for s in SKIPPED: print('  skipped:', s)
