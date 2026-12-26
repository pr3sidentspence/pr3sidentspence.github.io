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
put('c5d6310b', {'floors': 2, 'roof_type': 'gabled', 'ridge_bearing': 29}, note='Mike 2026-12-17: log walls in the 4 photos are 2 storeys (~5.6 m at 2.8 m/floor), the third "floor" is the attic window in the gable; gable ends face NNE/SSW (ridge ~29 deg), eaves faces ESE/WNW. Ridge bearing is a guess from the footprint.')
put('21c2aaad', {'born': '1899-01-01', 'born_basis': 'Mike 2026-12-18: built in 1899 (year only; month is a placeholder)', 'date_precision': {'born': 'year'}}, note='Mike 2026-12-18: apparently built in 1899.')
put('85df6951', {'chimney': False}, note='Mike 2026-12-14: no chimney should be here.')
put('222f94b1', {'window_arch': [2]}, signs=[sg('WHOLESALE        RETAIL', roof=True, x=[0.07, 0.93])], note='1892 photo: the Union Bank, with L. McMeans and Campbell & Crawford, barristers, above; rooftop front sign WHOLESALE ... RETAIL with a tower-like arch detail at the roof front middle between the words (arch not modelled; colours unknown).')
# Union Bank (222f94b1): the mapped front is only ~4 m deep because its rear body (ba1aa957, 357 m2, procedural born 1903) was dated later, and a small wood shed (c7fc3d41, to 1903) sits on that lot.
# Union Bank lot: the mapped front (222f94b1) is a 4 m strip, its rear body (ba1aa957, procedural 1903) has a little westward jog at the front, and a wood shed (c7fc3d41) sits on the lot.
# Mike 2026-12-14: no jog; widen the bank facade south to the next lot instead, using the mapped lot lines. The next lot (b2ecc5e9, mapped as the Bank of Nova Scotia, 3 floors brick, born 1901 procedural) is the 1892 furniture store.
put('c7fc3d41', {'died': '1881-03-01', 'died_basis': 'placeholder: shed gone before the bank (front 1881-03-28, rear body) was built on the lot'}, note='Small wood shed overlapped the Union Bank rear body; removed before it.')
_bu = U('ba1aa957'); H.setdefault(_bu, {})['remove'] = True   # its footprint is now part of the 222f94b1 parcel (Mike 2026-12-15)
put('b2ecc5e9', {'born': '1891-06-01', 'born_basis': 'Mike 2026-12-14: this lot is the 1892 FURNITURE store (brick, 3 floors); the mapped Bank of Nova Scotia is the same lot, procedural 1901', 'wall_color': '#B99C74', 'window_arch': [1],
     'names': [[None, 1900, 'Furniture store'], [1900, None, 'Bank of Nova Scotia']]}, signs=[sg('FURNITURE', roof=True, x=[0.07, 0.93])], note='1892 photo: furniture store on this lot, roof sign FURNITURE; replaces the guessed footprint I had placed.')
put('73a7475c', {'floor_height': 5.0, 'wall_color': '#D8C7A0', 'window_arch': [1]}, signs=[sg('LADIES & GENTS RESTAURANT', roof=True), sg("C.L. ...'S", [0, 0], x=[0.35, 0.65], topM=[-1.9, -3.4])],
    note="1892 photo: roof-front sign LADIES & GENTS RESTAURANT with an arched centre sign above it reading C.L. [illegible]'S (arch not modelled).")
put('698d6715', {'floors': 3, 'roof_height': 4.5, 'material': 'brick', 'roof_type': 'mansard', 'wall_color': '#B79A78'}, signs=[sg('R.D. RICHARDSON, STATIONER', band('698d6715', 1), x=[0.1, 0.9], dark=False)],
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
for p in ('aa18780c', 'ac57da59', '01561c94', '4a866ae5', '31e75a0e', '1a0817c2', '584922c2', '25476cf2', 'bfae345e', 'a55f411e'):
    dead(p, D, f'Mike 2026-12-14: should be gone by {D} (1892 photo; upper bound)')
for p in ('aa18780c', 'ac57da59', '01561c94', '4a866ae5'):
    put(p, {'died': '1892-07-01', 'died_basis': 'upper bound: Mike 2026-12-15: still standing at the 1892-08-01 photo date on the lot of the brick store with offices over (f0b6c5e7); should be gone by then'}, note='Mike 2026-12-15: gone before 1892-08-01.')
dead('76bb931a', '1892-08-01', 'Mike 2026-12-16: should be gone by 1892-08-18 (upper bound; Steinhoff Harness was mapped to 1899)')
put('c690dba3', {'died': '1891-07-01', 'died_basis': 'placeholder: gone before its brick replacement (same footprint, born 1892-06-01, built over the months before) went up; Mike 2026-12-14: should be gone by 1892-10-16'}, note='Mike 2026-12-14: replaced by a 3.5-storey brick mansard on the same footprint; this one given a death date before the replacement\'s construction starts so they do not overlap.')
# ---- Geerrie and Co.: replaced by a 3.5-storey brick mansard with many dormers (same footprint) ----
put('8e98c13b', {'born': '1891-06-01', 'born_basis': 'Mike 2026-12-14: Druggist supplies and Offices matches the 1892 photo\'s corner building better than a new piece did; was a procedural 1894', 'floors': 3, 'floor_height': 5.25, 'roof_height': 2.38, 'roof_type': 'mansard', 'window_arch': [1, 2]}, note='1892 photo: 3-storey brick building with mansard roof and many dormers (dormers not placed individually); replaced the wooden Geerrie and Co. store on the same lot.')
# ---- missing buildings ----
miss('m17_a', -97.138227, 49.895805, 1, 8, 12, 'C.H. Enderton, real estate', D, '1880-08-01', props={'material': 'wood'}, signs=[sg('C.H. ENDERTON\nREAL ESTATE', [0.55, 0.9], x=[0.1, 0.9], dark=False)], note='1 storey, false-front facade, large sign over the front windows C.H. ENDERTON / REAL ESTATE', ff=True)
miss('m17_b', -97.138241, 49.895876, 2, 8, 12, 'Shop with flat over', D, '1880-08-01', props={'material': 'wood'}, note='first-floor shop with a flat 2nd floor over, no visible sign', ff=True)
miss('m17_d', -97.138394, 49.8967915, 3, 9, 16, 'Brick store with offices over', D, '1891-06-01', note='brick, 3 storeys, store with offices over (?); light stone-toned facade with a balustraded cornice in the photo', props={'wall_color': '#CDBD9A'}, ff=False, fdate='1892-12-31')
miss('m17_e', -97.137654, 49.895511, 2.5, 8, 12, 'Building with false front (1892)', D, '1880-08-01', props={'material': 'wood'}, note='2.5 storeys, false-front facade', ff=True)
miss('m17_f', -97.137353, 49.894076, 1, 5, 8, 'Small office (real estate exchange)', D, '1880-08-01', props={'material': 'wood'}, signs=[sg('REAL ESTATE\nEXCHANGE', [0.55, 0.9], x=[0.05, 0.95], dark=False), sg('E.L. BARBER, REAL ESTATE,\nMARRIAGE LICENSES', [0.2, 0.5], x=[0.05, 0.95], dark=False)],
     note='small 1-storey infill office; sign REAL ESTATE EXCHANGE, labelled E.L. BARBER, REAL ESTATE, MARRIAGE LICENSES', ff=True)
miss('m17_g', -97.136992, 49.893537, 6.5, 24, 30, 'Manitoba Hotel (1892)', D, '1892-01-01', props={'roof_type': 'mansard'}, note='castle-style landmark, 6.5 storeys (shape not modelled - a mansard box stands in for it)', ff=False, fdate='1892-12-31')
miss('m17_h', -97.136827, 49.893236, 3, 10, 16, 'Smith & McMaster, wall paper', D, '1891-06-01', signs=[sg('SMITH & McMASTER\nWALL PAPER', [0.30, 0.42], x=[0.1, 0.9], dark=False)], note='3 storeys, SMITH & McMASTER WALL PAPER (material guessed brick)', ff=False)
for t in ('Missing building at -97.13838, 49.896574 (1892-10-16): no floors or note given', 'Interocean Hotel 4c501f74 and its neighbours: widths in the 1892 photo (footprints not changed)',
          'Windows painted VICTORIA / RESTAURANT on a112e025 (no painted-window support)', 'Towers: Parsons & Richardson 698d6715, Royal Hotel d9116231; arched/round corners: Dr. Cowan 8d2df018; Post Office peaks',
          'Eastern Townships Bank / Bank of British North America / Union Bank: building names by year not set (end years unknown)', 'O\'Connor\'s Hotel 3ea5235a: only 2 storeys in 1892 (floor changes by year not set)'): skip(t)
# ---- 222f94b1 Union Bank: Mike's separately modelled 1-storey entrance bump-out (85df6951) removed and built into the building as a phase (same uid, so the photo facade also projects on it) ----
_ub = U('222f94b1'); _pb = U('85df6951')
H.setdefault(_pb, {})['remove'] = True
_main = feats[_ub]['geometry']; _bump = [ll(q) for q in ((-0.7, 129.6), (-0.3, 126.4), (2.1, 126.75), (1.8, 129.95))]; _bump.append(_bump[0])
_parcel = [ll(q) for q in ((-1.09, 134.39), (1.9, 116.9), (23.8, 122.0), (23.7, 138.1), (14.73, 136.76))]; _parcel.append(_parcel[0])   # Mike 2026-12-15: fills the whole parcel; N and S walls against the neighbours', front even with theirs, back as far as theirs
H[_ub]['phases'] = [{'phase': 'main building (3 floors), whole parcel (the little entrance porch was dropped: Mike 2026-12-15, the photo facade shows the entrance)', 'floors': 3, 'geometry': {'type': 'Polygon', 'coordinates': [_parcel]}}]
H[_ub]['notes'] = ((H[_ub].get('notes') or '') + ' Mike 2026-12-15: separate bump-out 85df6951 removed; no porch modelled (the photo facade carries the entrance).').strip()
for _u, _e in H.items():   # Mike 2026-12-15: 698d6715 has a mansard, no false (flat) front
    if _u.startswith('698d6715'): _e.get('set', {}).pop('false_front', None); _e['notes'] = ((_e.get('notes') or '') + ' Mike 2026-12-15: false front removed (mansard building).').strip()
for _p in ('222f94b1', '73a7475c', '698d6715', 'b2ecc5e9'):   # Mike 2026-12-15: the dated photo facades already carry their signs
    for _u, _e in H.items():
        if _u.startswith(_p) and 'signs' in _e.get('set', {}): _e['set'].pop('signs')
H[_ub].pop('remove', None)   # brought back 2026-12-15 (it was removed for a short while)
# ---- a2ccc906 Merchants Bank and DWG (Mike 2026-12-15, corrected): in 1892 the bank is ONLY the corner lot north of the mapped footprint, back as far as its neighbours to the south (x~35).
# The mapped footprint itself is a separate building (not the bank): it gets its own uid below. Bank outline: Main St front line up to the lot-line fence corner, along the fence
# to the back, then back down via the 1902 bank's own corners ((35,70), (30,69.7)) to the mapped building's NE corner.
_mb_ring = [ll(q) for q in ((8.6, 72.4), (21.0, 74.2), (30.0, 69.7), (35.0, 70.0), (35.0, 78.1), (10.0, 82.4), (7.25, 81.4))]; _mb_ring.append(_mb_ring[0])
_MB_UID = [u for u in feats if u.startswith('a2ccc906')][0]
_e = H.setdefault(_MB_UID, {}); _e['notes'] = ((_e.get('notes') or '') + ' Mike 2026-12-15: the bank is only the corner lot north of the old mapped footprint, back to x~35; the old footprint became a separate building (geometry set by tools/issue_batch17_2026_12_14.py).').strip()
_old = feats[_MB_UID]; _sid = str(uuid.uuid5(NS, 'a2ccc906_separate_building')); _sp = copy.deepcopy(_old['properties']); _sp.update(H.get(_MB_UID, {}).get('set', {}))
for _k in ('id', 'snapped', 'group', 'matched_from', 'signs', 'names', 'area_m2'): _sp.pop(_k, None)
_sp.update({'uid': _sid, 'pf_uid': _sid, 'cohort': 'manual', 'source_file': TAG, 'name': 'Building north of the Interocean Hotel (not the Merchants Bank)', 'sources': [SRC],
            'footprint_source': 'the mapped footprint of a2ccc906, split off: Mike 2026-12-15 says it is a separate building, not the Merchants Bank',
            'notes': 'Separate building that the mapped "Merchants Bank and DWG" footprint covered; use unknown (name is a placeholder).'})
_ORIG_MB = {"type": "Polygon", "coordinates": [[[-97.13835931340185, 49.89618193233694], [-97.13834107638166, 49.89610462536994], [-97.13816838775998, 49.89612152734399], [-97.13818662478016, 49.89619883431099], [-97.13835931340185, 49.89618193233694]]]}   # the mapped footprint before 2026-12-15 (from git 0a0c880)
new.append({'type': 'Feature', 'geometry': _ORIG_MB, 'properties': _sp})
# ---- Mike 2026-12-15: internal boundaries of the 1892 Main St strip moved to match the photo (widths from his composite; targets measured down Main from Parsons' north edge:
# Parsons 7.7, restaurant 8.9, brick store 9.0, Union Bank 16.0, furniture 8.0, Druggist front 6.4). Each shared edge slides along the street (south = +).
_T = (0.148, -0.989)
def _sh(pt, d): return (round(pt[0] + _T[0] * d, 2), round(pt[1] + _T[1] * d, 2))
_B = {'P': 1.2, 'R': 0.9, 'B': 1.0, 'U': -0.6, 'F': -3.6, 'D': -2.2}   # south edge of Parsons / restaurant / brick store / Union Bank / furniture; end of the Druggist front
_GEO = {
 '698d6715': [(-4.5, 158.9), _sh((-3.5, 152.5), _B['P']), _sh((14.5, 155.1), _B['P']), (13.5, 161.7)],
 '73a7475c': [_sh((-3.5, 152.5), _B['P']), _sh((-2.1, 143.3), _B['R']), _sh((15.9, 146.0), _B['R']), _sh((14.5, 155.1), _B['P'])],
 'f0b6c5e7': [_sh((-2.1, 143.3), _B['R']), _sh((-1.1, 134.4), _B['B']), _sh((14.7, 136.8), _B['B']), _sh((13.4, 145.62), _B['R'])],
 '222f94b1': [_sh((-1.1, 134.4), _B['B']), _sh((1.9, 116.9), _B['U']), _sh((23.8, 122.0), _B['U']), (23.7, 138.1), _sh((14.7, 136.8), _B['B'])],
 'b2ecc5e9': [_sh((1.9, 116.9), _B['U']), _sh((3.4, 106.3), _B['F']), _sh((25.2, 114.07), _B['F']), _sh((23.8, 122.0), _B['U'])],
 '8e98c13b': [_sh((37.2, 114.7), 0), _sh((30.6, 116.0), _B['F']), _sh((3.4, 106.3), _B['F']), _sh((4.1, 101.3), _B['D']), (7.8, 98.6), (34.0, 98.2)],
}
def _gring(u): r = [ll(q) for q in _GEO[u]]; r.append(r[0]); return r
for _u in ('222f94b1', 'b2ecc5e9', '8e98c13b'):
    _uu = U(_u); _e = H.setdefault(_uu, {})
    _e['phases'] = [{'phase': 'whole building (outline adjusted to the 1892 photo, Mike 2026-12-15)', 'geometry': {'type': 'Polygon', 'coordinates': [_gring(_u)]}}]
# ---- 1651e165 Furniture store (M. Hughes & Co.), Mike 2026-12-16: by the 1892-08-01 photo it had been expanded/replaced to reach Main St (NW) and the Pioneer/Notre Dame property line (NE),
# with a radiused corner where they meet. That lot is the old Finney's store (4c7f83f9, died 1891-05-08): its NW edge runs along Main, its NE edge along Pioneer. New outline = the original
# footprint + Finney's footprint, west wall continued along Main's frontage to the old building's SW corner. Phase dates are placeholders (after Finney's death, before the photo).
def _fillet(B, A, C, r):
    u1 = (A[0] - B[0], A[1] - B[1]); u2 = (C[0] - B[0], C[1] - B[1]); l1 = math.hypot(*u1); l2 = math.hypot(*u2); u1 = (u1[0] / l1, u1[1] / l1); u2 = (u2[0] / l2, u2[1] / l2)
    th = math.acos(max(-1, min(1, u1[0] * u2[0] + u1[1] * u2[1]))); t = r / math.tan(th / 2); bis = (u1[0] + u2[0], u1[1] + u2[1]); bl = math.hypot(*bis); bis = (bis[0] / bl, bis[1] / bl)
    cen = (B[0] + bis[0] * r / math.sin(th / 2), B[1] + bis[1] * r / math.sin(th / 2)); P1 = (B[0] + u1[0] * t, B[1] + u1[1] * t); P2 = (B[0] + u2[0] * t, B[1] + u2[1] * t)
    a1 = math.atan2(P1[1] - cen[1], P1[0] - cen[0]); a2 = math.atan2(P2[1] - cen[1], P2[0] - cen[0]); da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
    return [(round(cen[0] + r * math.cos(a1 + da * k / 6), 2), round(cen[1] + r * math.sin(a1 + da * k / 6), 2)) for k in range(7)]
_hu = U('1651e165'); _he = H.setdefault(_hu, {})
_old_ring = [(72.4, -132.6), (69.5, -138.5), (81.5, -144.4), (84.4, -138.6)]
_new_ring = [(66.7, -129.8)] + _fillet((69.2, -124.8), (66.7, -129.8), (86.9, -133.7), 2.5) + [(86.9, -133.7), (84.4, -138.6), (81.5, -144.4), (69.5, -138.5)]
_rg = lambda pts: {'type': 'Polygon', 'coordinates': [[ll(q) for q in pts] + [ll(pts[0])]]}
_he['phases'] = [{'phase': 'original furniture store (2 floors)', 'floors': 2, 'died': '1891-06-01', 'geometry': _rg(_old_ring), 'date_precision': {'died': 'month'}},
                 {'phase': 'expanded/rebuilt block (3 floors) reaching Main St and the Pioneer/Notre Dame line, radiused corner (placeholder dates, Mike 2026-12-16: by the 1892-08-01 photo)', 'floors': 3, 'born': '1891-09-01', 'construction_months': 4, 'geometry': _rg(_new_ring), 'date_precision': {'born': 'month'}}]
_he['notes'] = ((_he.get('notes') or '') + ' Mike 2026-12-16: by 1892-08-01 expanded or replaced to reach Main St (NW) and the NE property line, radiused corner; modelled as the old footprint + the Finney\'s lot (4c7f83f9), dates are placeholders.').strip()
# ---- 525 Smith (wide lot) and 523 Sloan: Mike 2026-12-17: both blocks stuck out into Main; they should sit on their property parcels, as deep as the Goad 1906 digitization shows.
# The 1906 buildings on the same lots (d1761c72 Automatic Theatre, 515c327f Dominion Hotel; same lot widths as 525 / 523 in his strip composite) give the outline, front edges on the Main St line.
_g06 = {(f['properties'].get('pf_uid') or '')[:8]: f['geometry'] for f in json.load(open(os.path.join(DATA, 'goad_1906.geojson')))['features']}
_LOT = {'a76098f4': 'd1761c72', '54178932': '515c327f', '55396b5b': '565ba7cd'}
_gs = {k: shape(v) for k, v in _g06.items() if k in ('d1761c72', '515c327f', '565ba7cd')}
_gs['515c327f'] = _gs['515c327f'].difference(_gs['d1761c72']).difference(_gs['565ba7cd'])   # share the party-wall lines exactly (the 1906 outlines overlap by slivers)
_gs['565ba7cd'] = _gs['565ba7cd'].difference(_gs['d1761c72'])
def _big(g):
    if g.geom_type == 'MultiPolygon': g = max(g.geoms, key=lambda q: q.area)
    from shapely.geometry import Polygon as _P
    loc_ = _P([((x - LON0) * KX, (y - LAT0) * KY) for x, y in g.exterior.coords]).simplify(0.3)   # drop the sliver vertices the clipping leaves (they broke the roof triangulation)
    return {'type': 'Polygon', 'coordinates': [[[round(LON0 + x / KX, 7), round(LAT0 + y / KY, 7)] for x, y in loc_.exterior.coords]]}
_g06 = {k: _big(v) for k, v in _gs.items()}
# snap the 523 lot's party-wall corners onto the 525 lot's NE... shared edge exactly (simplifying left a 0.7 m2 sliver overlap)
from shapely.geometry import LineString as _LS
_A = _g06['d1761c72']['coordinates'][0]; _N = _g06['515c327f']['coordinates'][0]
_pw = _LS([_A[0], _A[1]])   # 525 lot: Main-front corner -> back corner on the 523 side
_N2 = []
for _q in _N[:-1]:
    _d0 = math.hypot((_q[0] - _A[0][0]) * KX, (_q[1] - _A[0][1]) * KY)
    if _d0 < 0.3: _N2.append(_A[0])
    elif _pw.distance(shape({'type': 'Point', 'coordinates': _q})) * 80000 < 1.0: _pt = _pw.interpolate(_pw.project(shape({'type': 'Point', 'coordinates': _q}))); _N2.append([round(_pt.x, 7), round(_pt.y, 7)])
    else: _N2.append(_q)
_g06['515c327f'] = {'type': 'Polygon', 'coordinates': [_N2 + [_N2[0]]]}
put('a76098f4', {'died': '1904-07-01', 'died_basis': 'placeholder: gone before the Goad 1906 building on the same lot (d1761c72, born 1904-08) so they do not overlap'},
    note='Mike 2026-12-17: sits on the 525 Smith lot (the 15 m parcel), front on the Main St property line, back as in the Goad 1906 outline of d1761c72. Which of the two is "ornate" vs "gabled centre" follows where Mike placed them (a guess).')
put('54178932', {'died': '1901-07-01', 'died_basis': 'placeholder: gone before the Goad 1906 building on the same lot (515c327f, born 1901-08) so they do not overlap'},
    note='Mike 2026-12-17: sits on the 523 Sloan lot (the ~7.6 m parcel), front on the Main St property line, back as in the Goad 1906 outline of 515c327f.')
put('55396b5b', {'died': '1901-05-01', 'died_basis': 'placeholder: gone before the Goad 1906 building on the same lot (565ba7cd, born 1901-06) so they do not overlap'},
    note='Mike 2026-12-17: sits on the 519 Hutchings lot (the ~7 m parcel at the Market/James end of the strip), front on the Main St property line, back as in the Goad 1906 outline of 565ba7cd.')
# the old 1880 buildings the new blocks stand on are gone a few months before each block is born (they used to overlap the guessed footprints)
for _p, _d in (('996e7981', '1892-02-01'), ('5055e816', '1892-02-01'), ('66e2c603', '1892-02-01'), ('42467186', '1891-02-01'), ('7302e389', '1892-02-01'), ('c4ac8749', '1892-02-01'), ('e3f4712e', '1891-02-01'), ('e648c973', '1891-02-01'), ('e8498e83', '1891-02-01'), ('2f85c3ab', '1891-02-01'), ('e7f05fe4', '1891-02-01')):
    put(_p, {'died': _d, 'died_basis': 'placeholder: replaced by the 1892 block on this lot (Mike 2026-12-17 reshaped the blocks to their parcels); upper bound'})
# ---- write ----
ap = os.path.join(DATA, 'pastforward_2026_additions.geojson'); AD = json.load(open(ap))
AD['features'] = [f for f in AD['features'] if f['properties'].get('source_file') != TAG] + new
for _f in AD['features']:
    for _u in ('698d6715', '73a7475c', 'f0b6c5e7'):
        if _f['properties'].get('uid', '').startswith(_u): _f['geometry'] = {'type': 'Polygon', 'coordinates': [_gring(_u)]}; _f['properties'].pop('area_m2', None)
    for _u, _g in _LOT.items():
        if _f['properties'].get('uid', '').startswith(_u): _f['geometry'] = _g06[_g]; _f['properties'].pop('area_m2', None); _f['properties']['footprint_source'] = 'Goad 1906 outline of the same lot (' + _g + '), Mike 2026-12-17'
    if _f['properties'].get('uid', '').startswith('a2ccc906'): _f['geometry'] = {'type': 'Polygon', 'coordinates': [_mb_ring]}; _f['properties'].pop('area_m2', None)
json.dump(AD, open(ap, 'w'), ensure_ascii=False); json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
print(len(new), 'new pieces;', sum(1 for e in H.values() if TAG in e.get('sources', [])), 'history entries touched;', len(SKIPPED), 'skipped')
for s in SKIPPED: print('  skipped:', s)
