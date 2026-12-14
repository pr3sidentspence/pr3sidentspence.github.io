#!/usr/bin/env python3
"""Batch 10 (Mike, 2026-12-10): ~150 issue-tool records marked against his 1881 sketch of the east and west frontages of Main Street (river → Rupert),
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
TAG = 'tools/issue_batch10_2026_12_10.py'; SRC = 'Mike issue report 2026-12-10 (1881 sketch of Main St)'
NS = uuid.UUID('b10a5e2c-1210-4c77-9d31-2026121010bb')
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
    d = {'kind': 'wall_ad', 't': t, 'face': face, 'bg': bg, 'ink': ink, 'src': 'b10'}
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
        s['signs'] = [x for x in s.get('signs', []) if x.get('src') != 'b10'] + signs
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
    if signs: p['signs'] = [dict(s, src='b10') for s in signs]
    new.append({'type': 'Feature', 'geometry': {'type': 'Polygon', 'coordinates': [ring]}, 'properties': p})
SKIPPED = []
def skip(what): SKIPPED.append(what)

# ================= east side of Main (and cross streets), south → north =================================================================
put('6b9e0ad5', roofing='shed_away', note='1881 sketch: low-pitch roof behind a flat facade.')
newb('m1', -97.135338, 49.890765, 1, 6, 10, 'Building on the 1881 sketch', note='Missing building on Mike\'s 1881 sketch (no details given).')
newb('m2', -97.135267, 49.890732, 1.5, 7, 12, 'Sale and feed stable', note='1881 sketch: Sale & Feed Stable with a false flat-roofed facade.')
put('7f65b25d', roofing='shed_away', note='1881 sketch: a nearly flat-roofed shack of vertical planks (blacksmith).')
put('c77fe218', ff=True, note='1881 sketch: false flat-roof facade.')
put('c8f9cfe0', roofing='gabled_perp'); put('631ce18b', roofing='gabled_perp', note='gabled despite adjacency to the taller structure.')
skip('Biscuit Factory 21b8c329: sketch shows a larger structure (maybe aspirational) - not resized')
put('d378c358', {'portico': {'bearing': round((main_frame(*cen(U('d378c358')))[0] + 180) % 360), 'columns': 3, 'diameter': 0.15, 'base': 0.15, 'span': [0.15, 0.85], 'out': 1.6, 'height': 2.3, 'color': '#CFC3A3'}}, note='1881 sketch: covered front porch.')
put('a0592cf3', ff=True, signs=[ad("CITIZEN'S LAUNDRY", MID)], note="1881 sketch: shares a false flat-roof facade with the building to the south, signed CITIZEN'S LAUNDRY.")
put('1152f165', ff=True, note="1881 sketch: shares the false flat facade with a0592cf3 (CITIZEN'S LAUNDRY).")
put('972dfbd8', roofing='gabled_perp', note='1881 sketch: DOUBLE gable roof, east-west ridge (modelled as one gable; the second is not drawn).')
put('4cf3d946', ff=True, note='1881 sketch: false flat-roof facade.')
newb('m3', -97.136586, 49.89303, 2, 12, 20, 'Large commercial block (1881 sketch)', note='1881 sketch: large commercial block, to be confirmed (Mike, bigblock.jpg).')
put('105cd19f', ff=True, note='1881 sketch: false flat two-storey facade.'); put('075ee6db', ff=True, note='shares a false flat facade with the building to the north.')
put('9d0bad6b', ff=True, note='1881 sketch: false flat front with a small peak. Listed in 1881 as Albert Toilet Soap Company (unconfirmed).')
put('28b35eb0', ff=True)
put('a55f411e', ff=True, signs=[ad('GENUINE\nSINGER', TOP)], note='1881 sketch: flat-roof facade, signs GENUINE and SINGER.')
newb('m4', -97.136986, 49.893484, 2, 6, 10, 'Building on the 1881 sketch', signs=[ad('200', TOP)], note='1881 sketch: flat-roof facade, sign "200".')
born1905('6dc41ee2', 'not present on the 1881 sketch'); born1905('075c60d8', "O'Connor's Hotel not on the 1881 sketch")
names('e9beae45', [[None, 1881.0, 'St Lawrence Hotel'], [1881.0, 1883.0, 'Royal Exchange Hotel'], [1883.0, None, 'St Lawrence Hotel']], 'Labelled Royal Exchange Hotel on the 1881 sketch (change dates are placeholders).')
put('e9beae45', signs=[ad('ROYAL EXCHANGE', TOP, **{'from': '1881-01-01', 'to': '1883-01-01'})],
    roofing='gabled', note='1881 sketch: gabled roof, ridge perpendicular to Water/William Stephenson St; signs on the Main and Water sides (only the Main one is placed).')
newb('m5', -97.137127, 49.893926, 1, 5, 8, 'Small shop between the St Lawrence and Brouse hotels', note='1881 sketch: small false flat-facade building between the St Lawrence and Brouse hotels; to be confirmed.')
skip('Canadian General Electric/Canada Foundry 50873767: sketch shows a building with a central tower and dome there - hero build, not done')
skip('Furniture store 1651e165: sketch shows a 3.5-floor block with a clock tower between Pioneer/Notre Dame and the Globe Hotel (maybe aspirational) - not done')
put('aac99aec', ff=True, signs=[ad('R WYATT', MID), ad('WHOLESALE RETAIL STOVES', roof=True)], note='1881 sketch: sign R WYATT; A-shaped roof sign WHOLESALE RETAIL STOVES (drawn as a roof board).')
put('c22d9cfd', ff=True, signs=[ad('MRS DAWSON\nMILLINER', MID)], note='1881: flat-roof facade; MRS DAWSON MILLINER.')
put('18c62454', signs=[ad("HAGWOOD'S DEPOT\nBACON HAM LARD", MID)])
put('51130c12', roofing='mansard', signs=[ad('A.J. SHORT', roof=True)])
skip('Canada Permanent Western Canada Mortgage 945a1a22: sketch shows half a dozen smaller buildings (AUCTION MT., JAMES FLANNAGAN, ANDREW COLQUHOUN, F. OSENBRUGGE) - Goad piece left as is')
# ---- the Gable corner block ----
put('76bb931a', ff=True, signs=[ad('HARNESS', MID)], note='1881 sketch: flat-roof facade even with the Gable Hotel top; sign HARNESS.')
put('6c67afa6', ff=True, signs=[ad('RICHARD BROS.', MID)], note='1881 sketch: shares a flat-roof facade with the building to the north; sign RICHARD BROS.; a large wine-bottle silhouette on the roof (no bottle shape yet).')
put('49de8775', ff=True, signs=[ad('RADFORD', MID)], note='1881 sketch: shares the flat-roof facade with Poulin Liquors; sign RADFORD.')
put('e5397e9a', ff=True, signs=[ad('W.H. PAULIN', MID, end='N', x=[0.0, 0.5]), ad('CLEMENTS', roof=True, end='S', x=[0.0, 0.5])],
    note='1881 sketch: flat-roof facades, north half ~0.5 floor taller than the south; N sign W.H. PAULIN, S roof sign CLEMENTS.')
put('0da20497', signs=[ad('CUDDY & SMITH', MID, end='N', x=[0.0, 0.5]), ad('FURNITURE', MID, end='S', x=[0.0, 0.5]), ad('J.W. WINNETT', roof=True, end='S', x=[0.0, 0.5])])
put('4c501f74', {'floors': 3}, note='1881 sketch: this and the adjacent building to the north drawn as a brick 3-floor block labelled MERCHANT\'S BANK.')
# ---- Main St 1881 sketch, west side from the Blue Store area north ... (cross-street block) ----
put('c690dba3', ff=True, signs=[ad('H. BOSE', MID)], note='1881 sketch: flat-roof facade with a small peak.')
put('698d6715', ff=True, signs=[ad('PARSONS & RICHARDSON', MID), ad('BOOK BINDERY', roof=True)], note='1881 sketch: flat-roof facade with a round centre feature.')
put('73a7475c', signs=[ad('W.D. BLACHFORD & BRO', MID), ad('BOOTS  &  SHOES', roof=True)])
put('aa18780c', signs=[ad('OFFICE', MID)], note='Sketch shows the 3-floor McDonnell\'s Block in this area (plus small buildings like this one to its south).')
skip("McDonnell's Block (3 floors, brick) near aa18780c: no footprint of that size here - not added")
put('ac57da59', roofing='gabled_perp', signs=[ad('HECTOR MCLEAN', MID)])
skip('Canadian Bank of Commerce 222f94b1: 1881 sketch labels it A.G. BANNATYNE, GROCER - needs a rename/earlier piece')
put('31c61444', ff=True, signs=[ad('CITY PHARMACY', MID)], note='1881 sketch: flat-roof facade.')
put('cba43c2b', ff=True, signs=[ad('S&J ANDREW', MID, end='N', x=[0.0, 0.33]), ad('CARRUTHERS & BROCK', MID, end='S', x=[0.0, 0.64])])
put('93642f2e', ff=True, signs=[ad('KEITH', MID)])
put('054288b1', ff=True, signs=[ad('R. GUILMETTE', MID, end='N', x=[0.0, 0.33]), ad('REVERE HOUSE', MID, x=[0.34, 0.66]), ad('REAL ESTATE EXCHANGE', MID, end='S', x=[0.0, 0.33])],
    note='1881 sketch: flat-roof facades simulating three structures.')
put('8d2df018', {'floors': 3, 'material': 'brick'}, signs=[ad('BIRD ESTATE', MID)], note='1881 sketch shows a 3-floor brick commercial building labelled BIRD ESTATE here.')
skip('Imperial Bank 028ec1e5 (floors 0, "built but maybe aspirational") and Mackay Block 23e526da (looks like the bank to the south): no change')
put('2de2ef59', ff=True, signs=[ad('MERCHANT TAILOR', MID)], note='1881 sketch: flat-roof facade.')
put('92786052', {'material': 'wood', 'floors': 2}, roofing='hip', signs=[ad('STEPHENS & WELLS', MID)], note='1881 sketch shows a wood 2-storey hip roof here, signed STEPHENS & WELLS (Mike: needs confirmation).')
put('5fd0d21a', signs=[ad('R. GERRIE & CO.', MID, end='N', x=[0.0, 0.5]), ad('ITALIAN WAREHOUSE', MID, end='S', x=[0.0, 0.5])], note='1881 sketch labels it BIGGS BLOCK.')
names('5fd0d21a', [[None, None, 'Biggs Block']], 'Labelled BIGGS BLOCK on the 1881 sketch.')
put('0f0cd125', roofing='gabled_perp', note='1881 sketch: gable ridge perpendicular to Main, flagpole at the Main-side peak (flagpole not added).')
put('be518ed8', ff=True); put('72a6f579', ff=True); put('f833d3b2', ff=True)
put('254a779e', signs=[ad('HARDWARE\nS.F. JOHNSON & CO', MID)], note='1881 sketch: arch detail on the roof (not modelled).')
put('96736122', ff=True, signs=[ad('LAND AGENTS\nFONSECA & CROTTY', MID)]); put('cc106eae', signs=[ad('KNIGHT & MUNSIE\nFLOUR & FEED', MID)])
put('f6b99181', signs=[ad('NORTHWEST HOTEL', TOP)], note='1881 sketch: signed NORTHWEST HOTEL (Mike cancelled the implements note: that belongs to the south half of the building to the north).')
put('6389c02e', signs=[ad('AGRICULTURAL IMPLEMENTS\nOUR OWN MANUFACTURE\nBINDERS  REAPERS\nA. HARRIS, SON & CO.', MID, end='N', x=[0.0, 0.55]), ad('IMPLEMENTS\nMANUFACTURE\nREPAIRS\nCARSCADEN & PECK', MID, end='S', x=[0.0, 0.45])],
    note='1881 sketch signs (Mike\'s REPEARS read as REAPERS/REPAIRS).')
skip('Second Hand Store 996e7981: sketch shows a 3-floor brick JAMES BLOCK extending farther east than this footprint - footprint not changed')
put('e3f4712e', ff=True); put('42467186', ff=True)
put('7302e389', ff=True, sets={'window_arch': [1]}, signs=[ad('HORSE SHOEING, CARRIAGE WORK\nA.T. McNABB', MID), {'kind': 'awning', 'x': [0.05, 0.95], 'z': 3.0, 'depth': 1.8, 'drop': 0.7, 'face': 'street', 'src': 'b10'}], note='1881 sketch: flat facade with arch detail, supported awnings.')
put('f3f3c2cc', roofing='gabled_perp', signs=[ad('F. GILMOR', MID)], note='1881 sketch: ridge perpendicular to Main; labelled grocer.')
put('489d3225', ff=True, signs=[ad("McDONNEL & BRO.\nCHEAP PROVISION STORE", MID)], note='1881 sketch: split level (north side 1 floor, south side 1.5).')
newb('m6', -97.137611, 49.899772, 1.5, 6, 9, 'Building set back behind McDonnel\'s store', note='1881 sketch: false-facade building set back from Main, slightly behind McDonnel\'s store.')
newb('m7', -97.137713, 49.89989, 1.5, 6, 10, 'Ayr Agricultural Works implement depot', signs=[ad('IMPLEMENT DEPOT\nAYR AGRICULTURAL WORKS\nJOHN WATSON', MID)], note='1881 sketch: false facade, IMPLEMENT DEPOT, AYR AGRICULTURAL WORKS, JOHN WATSON.')
skip('(-97.137508, 49.899971): looks like James Street continued east of Main in the 1881 sketch - a road, not done')
put('c18209f3', {'material': 'wood', 'floors': 2}, ff=True, roofing='gabled_perp', signs=[ad('G.M. WILSON & CO.\nTORONTO\nREAPER & BINDER', MID)], note='1881 sketch: wood, gabled, ridge perpendicular to Main, false facade, signs on the Main and James sides (Main only here).')
born1905('693d79b6', 'the 1881 sketch shows this lot empty'); born1905('eaf6c43a', 'the 1881 sketch shows this lot empty')
put('fffba994', ff=True, signs=[ad('ROBINSON & WOOD\nPAINTERS\n402', MID), ad('PAINT SHOP', roof=True)])
put('90822206', roofing='gabled_perp', signs=[ad('WELLINGTON HOUSE', TOP)], note='1881 sketch: ridge perpendicular to Main; sign WELLINGTON HOUSE.')
put('cb8e643b', {'floors': 1.5}, roofing='gabled', signs=[ad('R.W.A. ROLPH', MID)], note='1881 sketch: 1.5 floors, gabled, signed R.W.A. ROLPH.')
newb('m8', -97.137265, 49.900415, 1, 5, 8, 'Building on the 1881 sketch')
put('c5d6310b', {'floors': 2.5}, note='Window for a third floor or attic. Sketch also shows 1-floor bump-outs on the N side of the W face and W side of the S face (not modelled).')
put('7b521c7a', {'material': 'wood'}, roofing='flat', signs=[ad("HINMAN'S\nSTABLE", MID, end='N', x=[0.0, 0.4])], note="1881 sketch: wood, flat roof, sign HINMAN'S STABLE on the James St side (Main-facing here).")
put('d382c635', {'floors': 2.5}, roofing='gabled_perp', signs=[ad('CITY HOTEL', TOP)], note='1881 sketch: at least the south half is a 2.5-floor gable, ridge perpendicular to Main, labelled CITY HOTEL.')
put('8e51b9bb', ff=True, roofing='shed_away', note='1881 sketch: two small 1-floor shed-roof (sloping away from Main) buildings with false facades here.')
put('5eb383b1', {'material': 'wood', 'floors': 1}, ff=True, signs=[ad('MUIR & WAUGH\nMILL MACHINERY', MID)], note='1881 sketch: 1-floor wood false facade (the Goad brick piece is later).')
skip('Block at (-97.137978, 49.900402): "doesn\'t match the 1881 sketch very well" (Main-West-Side-James-Rupert.jpg) - left for a proper redraw')
skip('Dry Goods and Offices e685861c: sketch shows a wood 1.5-floor false-facade building (CAMPBELL BROS. MAMMOTH TIN AND STOVE SHOP / BELL BROTHERS, GROCERS) where the Goad 4-floor brick piece is - needs a phase split')
put('5bcd7975', ff=True); put('d14a670d', {'window_arch': [0, 1]}, ff=True, note='1881 sketch: false facade with arch detail.')
put('99afac7d', {'floors': 2.5, 'dormers': 3}, roofing='gabled_perp', signs=[ad('WINDSOR HOUSE', TOP), ad('WINDSOR HOUSE', TOP, face='S')], note='1881 sketch: gabled, ridge perpendicular to Main, 3 full-roof dormers, wood; signs on the south and east faces.')
put('31f54c55', {'floors': 3}, ff=True, signs=[ad('381', MID)], note='1881 sketch: a 3-floor wood flat-roofed building where this and the piece to the north are.'); put('e163d42b', {'floors': 3}, ff=True)
put('67c942f5', ff=True); put('a825ac34', ff=True, note='1881 sketch: wood false facade.')
put('ca129670', {'floors': 1.5, 'ridge_bearing': 351, 'roof_type': 'gabled'}, note='1881 sketch: wood 1.5-floor gable, ridge perpendicular to Market (ridge bearing assumes Market runs east-west).')
put('68c15103', signs=[ad('NORFOLK HOUSE', TOP, face='W')], note='1881 sketch: awnings on the Market St side (not added); sign at the top of the west face.')
put('078475e2', {'material': 'brick', 'floors': 3}, signs=[ad('METROPOLITAN', TOP, face='S')], note='1881 sketch: a brick building as tall as Norfolk House with arch detail on the south roof edge; sign METROPOLITAN on the south side.')
names('078475e2', [[None, None, 'Metropolitan Hotel']], '1881 sketch sign METROPOLITAN.')
put('ee662b0f', ff=True, signs=[ad('WESTBROOK & FAIRCHILD\nFARM\nMACHINERY', MID)])
put('25cffcdf', {'floors': 1, 'material': 'wood'}, ff=True, note='1881 sketch shows a 1-floor stepped-roof facade here (like the other stable buildings); the Goad brick 3 floors is later.')
skip('Born/died of 25cffcdf, 0c164903 (City Hall 1876) clock tower, Court Offices 50459527 (complicated roof): not modelled')
put('0c164903', roofing='mansard', note='1881 sketch: central clock tower on the east face (tower not modelled).')
put('c359cf9d', roofing='mansard'); put('bdbf4a9c', {'roof_height': 9.0}, roofing='mansard', note='1881 sketch: very tall roof over the tower.')
put('ce71945b', {'material': 'wood', 'floors': 2}, ff=True, note='1881 sketch: wood stable style stepped roof with large garage-sized doors (William_stable.jpg).')
put('61887dae', {'material': 'wood'}, ff=True, signs=[ad('A. FEEK\nFEED & SALE\nSTABLES', MID, end='N', x=[0.0, 0.33])], note='1881 sketch: N face stepped roof facade, vertical-plank wood; roof is a gable roughly perpendicular to William St.')
# Rossin House: the horses are in set.signs already (main_1878_photo.py); nothing to do
put('8f45ac00', signs=[{'kind': 'cutout', 'shape': 'boot', 'mount': 'roof', 'face': 'N', 'h': 2.0, 'color': '#2A2118', 'src': 'b10'}], note='1881 sketch: boot silhouette on the roof of the N face; awning; 2-floor flat roof extends farther back; exterior stairs on the N face (not modelled) (Ryan.jpg).')
put('1e90c4fc', {'material': 'wood'}, ff=True, roofing='gabled_perp', signs=[ad('SEWING MACHINES\nPIANOS & ORGANS', MID)], note='1881 sketch: 2-storey wood gable, ridge perpendicular to Main, false facade; stairway on its S face up between it and Stobart\'s.')
put('3c30dfcb', {'material': 'wood'}, signs=[ad('J.R. CAMERON & CO.\nMERCHANT\nTAILOR', MID, end='N', x=[0.0, 0.5])], note='1881 sketch: wood with two distinct E-side facades: S half 1 floor with an awning, N half 2 floors.')
put('426da092', {'window_arch': [1, 2]}, signs=[ad('335    STOBART EDEN & CO.    337', [0.30, 0.40])], note='1881 sketch: double the width shown, ornate arched windows and roofline decoration (not modelled).')
names('426da092', [[None, None, 'Stobart, Eden & Co.']], 'Mike: the box read "The Rialto: Stables and Tailoring and Offices" though the building is Stobart, Eden & Co.')
put('02d3e8a5', {'window_arch': [1, 2]}, signs=[ad('331   HARDWARE   PAINTS   METALS   J.H. ASHDOWN   STOVES   333', [0.30, 0.40])], note='1881 sketch: five facade sections, triple-arch first-floor windows, arched upper windows, SE corner notch entry (notch/roof details not modelled).')
skip('Drugs and Sled ac593b60: peak roof decoration over the centres of the E and N faces - not modelled')
put('f7cb59c7', roofing='gabled_perp', note='1881 sketch: this and the next two buildings west all have gable roofs, ridge perpendicular to Bannatyne.')
put('d1edb555', signs=[ad('HARDWARE', TOP, end='S', x=[0.0, 0.5]), ad('MULHOLLAND BROTHERS', MID, end='S', x=[0.0, 0.5]), ad('N. GERMAIN & CO.', MID, end='N', x=[0.0, 0.5])])
skip('Woodbine Hotel Bar a8f49da7: 1881 sketch label is THE DUFFERIN HOTEL - rename dates unknown')
put('aa16d7a6', roofing='mansard', note='1881 sketch: mansard with small dormers ending at vertical walls on the N and W faces (Caldwell.jpg).')
put('9cf0859b', {'floors': 2, 'material': 'brick'}, signs=[ad('R.J. WHITLA', MID)], note='1881 sketch: 2-floor flat-roof facade, 4 second-storey windows.')
put('dde58878', ff=True, note='1881 sketch: this and the other wood buildings north to (not including) the Woodbine/Dufferin Hotel share one 2-floor false facade.')
put('3a12fd00', {'floors': 2}, ff=True, signs=[ad('WHOLESALE & RETAIL', TOP), {'kind': 'awning', 'x': [0.05, 0.95], 'z': 3.0, 'depth': 1.8, 'drop': 0.7, 'face': 'street', 'src': 'b10'}, ad("ANNETT'S\nBOSTON HOUSE", [0.18, 0.30])])
put('6336eb5f', ff=True, signs=[ad('J.F. LISHMAN & CO\nCLOTHING\nAND GENTS FURNISHINGS', TOP), ad('317', MID)])
put('832fee17', {'floors': 2}, ff=True, signs=[ad('H. POLLOCK & CO.\nJEWELLERS', MID), {'kind': 'cutout', 'shape': 'watch', 'mount': 'out', 'face': 'street', 'x': 0.5, 'z': 2.8, 'h': 1.1, 'color': '#C9A44C', 'src': 'b10'}], note='1881 sketch: clock/watch face sign over the centre front door.')
born1905('514fb9e0', 'Dominion Bank 1-storey piece "born too early" for the 1881 sketch')
put('37d8d7d0', {'floors': 2}, roofing='flat', ff=False, note='1881 sketch: true flat roof 2 storeys, shared facade with the building to the south; exterior stairs to the 2nd-floor entrances on the N side (not modelled) (Stalker.jpg).')
put('7b8e1647', {'floors': 2}, roofing='flat', note='1881 sketch: true flat roof, 2 storeys.')
put('6a5032c5', signs=[ad('PAINTERS', roof=True)])
put('0a976c39', roofing='gabled_par', note='1881 sketch: roof ridge parallel to McDermot (assumed east-west).')
put('9907a0a6', ff=True, note='1881 sketch: part of the shared facade of the buildings to the north.')
put('a86e66e4', {'floors': 3, 'window_arch': [1, 2]}, ff=True,
    signs=[ad('GEO. ANDREW\nWATCHMAKER', TOP, end='S', x=[0.0, 0.5]), ad('DODD & CO.\nBOOTS & SHOES', TOP, end='N', x=[0.0, 0.5]),
           {'kind': 'cutout', 'shape': 'watch', 'mount': 'roof', 'face': 'street', 'end': 'S', 'xm': 2.0, 'h': 1.6, 'color': '#C9A44C', 'src': 'b10'},
           {'kind': 'cutout', 'shape': 'boot', 'mount': 'roof', 'face': 'street', 'end': 'N', 'xm': 2.0, 'h': 1.6, 'color': '#2A2118', 'src': 'b10'}],
    note='1881 sketch: shared 3-floor false facade with arches; S half GEO. ANDREW WATCHMAKER (+ clock sign), N half DODD & CO. BOOTS & SHOES; watch sign on the S roof arch, boot on the N; flagpole at the centre (not modelled).')
put('906c239c', roofing='gabled_perp', ff=True, signs=[ad('ROBSON & CO.\nGROCERS', MID)], note='1881 sketch: ridge perpendicular to Main, false facade with a small peak.')
put('4b1470bd', signs=[ad("ARNETT'S GOLDEN LION", MID), ad("ARNETT'S\nGOLDEN LION\nDRY GOODS CLOTHING", roof=True)], note="1881 sketch: ARNETT'S GOLDEN LION.")
newb('m9', -97.139057, 49.896587, 2.5, 5.5, 14, 'Staffordshire House', signs=[ad('STAFFORDSHIRE HOUSE', TOP)],
     note='1881 sketch: a wood false-facade building signed STAFFORDSHIRE HOUSE between the Young & Jackson building and the Blue Store, with a covered stair-width gap to the Blue Store.')
# Blue Store: keep the photo's brick; the sketch says a wood front. Replace my earlier BLUE STORE boards with the sketch's wording; awnings full width.
put('a5c73c35', ff=False, signs=[ad('THE BLUE STORE', TOP), {'kind': 'awning', 'x': [0.03, 0.97], 'z': 3.0, 'depth': 1.8, 'drop': 0.7, 'face': 'street', 'src': 'b10'}],
    note='1881 sketch: wood front, THE BLUE STORE over the 3rd-floor windows, facade 0.5-1 floor above the side wall, canvas awnings full width, a star-on-rectangle sign on the E side north half (Blue.jpg). (Brick kept from the photo.)')
_b = H[U('a5c73c35')]['set']; _b['signs'] = [x for x in _b['signs'] if x.get('src')]   # drop the earlier two BLUE STORE boards (tools/blue_store_2026_12_04.py)
put('1a752556', roofing='gabled_par', note='1881 sketch: east section gable ridge parallel to Main; DAVIS HOUSE sign extends the facade over the 2nd floor; chimney east side centre; covered porch entry on the N 40% of the E face, another door at 30% (from S) of the E face; 5 second-floor windows; wall-to-wall first-floor windows.')
put('ef851b38', {'floors': 1, 'floor_height': 6.0}, roofing='gabled_par', note='1881 sketch: ridge parallel to Main; the first floor is almost twice normal height.')
put('eeb68edf', roofing='flat', note='Flat roof extends north onto the slope of the neighbour\'s gable.')
put('2d506744', {'floors': 2}, note='1881 sketch shows 2 floors.')
put('a78125e7', {'window_arch': [0, 1]}, signs=[ad("McFARLANE\nBOOTS AND SHOES", TOP)], note='1881 sketch: arched windows and doors, peak detail over the centre of the Main-side roof.')
put('8948c328', {'floors': 2}, roofing='gabled_par', note='1881 sketch: facade shared with the buildings to the S and N, drawn as a 2-storey gable parallel to Main (Mike: not sure it is true).')
put('e54790c8', ff=True, note='1881 sketch: 1-storey false facade with a rearing bull or bison logo (logo not modelled).')
put('e05c2af1', signs=[ad('HARDWARE', TOP), ad('GEORGE ASHDOWN', GRD)], note='1881 sketch: two chimneys on the roof ridge.')
put('e38f1226', roofing='gabled', signs=[ad("MERCHANT'S HOTEL", GRD), ad("MERCHANT'S HOTEL", roof=True)], note='1881 sketch: the Portage-fronted section has a gable parallel to Portage.')
put('5eea1f92', {'floors': 2}, ff=True, roofing='gabled', signs=[ad('W.G. SCOTT', TOP)], note='1881 sketch: ridge perpendicular to Portage, false facade, sign over the 2nd-floor windows.')
put('10736850', roofing='gabled', note='1881 sketch: gable parallel to Portage (the Goad "partly burnt" piece is a later survey); space between it and the Merchant\'s Hotel, none to the Queen\'s Hotel to the west.')
skip('Empire Hotel colour record (1929, #6f6c67): ignored; old uid 8eecdd8b is replaced by the landmark piece')
skip('McPhillips-key building 0e25b4ca (born_too_late at 1869-04-12, born 1868-08-01): no evidence for an earlier date')

# ---- write ----------------------------------------------------------------------------------------------------------------------
ap = os.path.join(DATA, 'pastforward_2026_additions.geojson'); AD = json.load(open(ap))
AD['features'] = [f for f in AD['features'] if f['properties'].get('source_file') != TAG] + new
json.dump(AD, open(ap, 'w'), ensure_ascii=False); json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
print(len(new), 'new pieces;', sum(1 for e in H.values() if TAG in e.get('sources', [])), 'history entries touched;', len(SKIPPED), 'skipped')
for s in SKIPPED: print('  skipped:', s)
