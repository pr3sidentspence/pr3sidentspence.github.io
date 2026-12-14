"""issue_batch5_2026_11_16.py — Mike's issue batch 5 (tools/issue_batches/2026-11-16_batch5.json, 43 reports).

    ~/.venvs/pfgis/bin/python tools/issue_batch5_2026_11_16.py
    then: ~/.venvs/pfgis/bin/python tools/build_building_tiles.py ~/sandbox/data_winnipeg_ca/Assessment_Parcels_20260924.csv \
          ~/gisdata/osm/wpg40_buildings.ndjson      (the two apartment years + the redrawn tile buildings)

Writes (re-runnable: history entries are merged, this tool's additions are replaced, building_years entries overwritten):
  - data/building_history.json `set`s: died / born / floors / floor_height / roof_type / ridge_bearing / dormers / church;
  - data/pastforward_2026_additions.geojson: Colonial House and the Shawano Wapunong Building redrawn as pfviewer pieces
    (keeping the OSM id, so the tiles skip their outlines) to give part of each a different height;
  - tools/building_years.json: PLACEHOLDER years for Eden Towers and Eastry House (undated OSM outlines, hidden over the
    1900s houses Mike says should be gone; no year found online, 2026-11-16).

Wesley Church 46274389 removed as a duplicate (Mike). Not done here (asked / reported back): Manitoba Medical College (750 Bannatyne is 1905, opened Jan 1906 — MHS / City heritage report;
whatever stood there in 1900 was something else), the Normal School's height (reported floors = the current 2.5),
Stobart, Eden & Co. (already done by tools/main_1878_photo.py)."""
import os, json, math, uuid
from shapely.geometry import shape, LineString, mapping
from shapely.ops import split
from shapely import affinity
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG = 'tools/issue_batch5_2026_11_16.py'
SRC = 'Mike issue report 2026-11-16 (R tool), batch 5'
NS = uuid.UUID('b5a6c2e1-1116-4f0b-9b55-2026111605aa')
BATCH = json.load(open(os.path.join(HERE, 'issue_batches', '2026-11-16_batch5.json')))
IDS = {r['building']['id'] for r in BATCH if r['building'].get('layer') == 'pfviewer'}
def U(prefix):   # full uid from the batch
    if len(prefix) == 36: return prefix   # a piece not in the batch, named in full
    m = [i for i in IDS if i.startswith(prefix)]; assert len(m) == 1, prefix; return m[0]

hp = os.path.join(DATA, 'building_history.json'); HJ = json.load(open(hp)); H = HJ['buildings']
def put(prefix, sets, note, extra_src=None):
    u = U(prefix); e = H.setdefault(u, {})
    dp = {**e.get('set', {}).get('date_precision', {}), **sets.pop('date_precision', {})}
    e['set'] = {**e.get('set', {}), **sets}
    if dp: e['set']['date_precision'] = dp
    if note not in (e.get('notes') or ''): e['notes'] = ((e.get('notes') or '') + ' ' + note).strip()
    e['sources'] = sorted(set(e.get('sources', []) + [SRC, TAG] + ([extra_src] if extra_src else [])))

# ── should be gone by 2026 (south of Broadway, Assiniboine Ave to Carlton St) ──
for p, where in [('98c7a0e0', '416 Assiniboine Ave is a park now'), ('3e9d9f0e', '416 Assiniboine Ave is a park now'),
                 ('df3c6d31', '416 Assiniboine Ave is a park now'), ('0d9a7720', '416 Assiniboine Ave is a park now'),
                 ('38546c2a', '440 Assiniboine Ave is a vacant lot now'), ('364a9e53', "on Dalnavert's lot (61 Carlton St) now"),
                 ('94f07b12', '85 Carlton St is surface parking now'), ('8d8321d3', '85 Carlton St is surface parking now')]:
    put(p, {'died': '1960-06-01', 'died_basis': 'placeholder', 'date_precision': {'died': 'year'}},
        f'{where} — PLACEHOLDER year, nothing replaced it.')
APT_YEAR = 1960   # PLACEHOLDER for both: no year found (searched 2026-11-16)
APTS = {'way/73318849': ('Eden Towers, 421 Assiniboine Ave', ['64ef5b7a']),
        'way/73318852': ('Eastry House, 61 Edmonton St', ['e1bf4b7b', 'f10560b6', 'bf5e1e25'])}
for osm, (name, pieces) in APTS.items():
    for p in pieces:
        put(p, {'died': f'{APT_YEAR - 1}-06-01', 'died_basis': 'replaced_by_later_building', 'replaced_by': name + ' (year a PLACEHOLDER)',
                'date_precision': {'died': 'decade'}}, f'Replaced by {name} ({osm}); its year {APT_YEAR} is a PLACEHOLDER.')
byp = os.path.join(HERE, 'building_years.json'); BY = json.load(open(byp))
for osm, (name, _) in APTS.items():
    BY['years'][osm] = {'year': APT_YEAR, 'source': f'PLACEHOLDER — {name}: no year found online (Mike, 2026-11-16, batch 5: the 1900s houses under it should be gone)'}
json.dump(BY, open(byp, 'w'), indent=1, ensure_ascii=False)

# ── Grace Methodist Church (1871 view) ──
put('4aa13f65', {'born': '1877-06-01', 'born_basis': 'Mike (batch 5): the wings N and S were added in 1877', 'date_precision': {'born': 'year'}},
    'The enlarged church: the 1871 centre (12d8554e) with wings north and south added 1877 (Mike, batch 5).')
put('12d8554e', {'died': '1877-06-01', 'died_basis': 'Mike (batch 5): enlarged into 4aa13f65 in 1877', 'ridge_bearing': 82,
                 'date_precision': {'died': 'year'}},
    'The 1871 footprint (Mike: "this is the correct 1871 footprint"); ridge east–west; until the 1877 wings (4aa13f65).')
put('fd286b2d', {'roof_type': 'gabled', 'ridge_bearing': 82}, 'Ridge east–west, across the piece (Mike: "should be ridge running 90deg to this").')

# ── born earlier / later ──
put('4bdcb348', {'born': '1875-06-20', 'born_basis': 'Begg 1879 p117: the Baptist Chapel dedicated 20 June 1875 (taken to be this church)',
                 'date_precision': {'born': 'day'}}, 'Should appear earlier (Mike, batch 5); dated to the Baptist Chapel\'s dedication — identification assumed.',
    'Begg & Nursey, Ten Years in Winnipeg (1879), p117')
put('2704c4d2', {'born': '1875-06-20', 'born_basis': 'with the Baptist Chapel (Begg 1879 p117)', 'date_precision': {'born': 'year'}},
    'Should appear earlier (Mike, batch 5); with the chapel — the vestibule may be later.', 'Begg & Nursey, Ten Years in Winnipeg (1879), p117')
COLL = 'MHS Historic Sites: Winnipeg Collegiate Institute (https://www.mhs.mb.ca/docs/sites/winnipegcollegiateinstitute.shtml)'
put('466e0fc0', {'born': '1892-01-01', 'born_basis': 'MHS: site at William Ave and Kate St chosen 1891, built 1891–92', 'date_precision': {'born': 'year'}},
    'Winnipeg Collegiate Institute, William Ave at Kate St (MHS: 1891–92; moved out 1915, then Maple Leaf School).', COLL)
put('e3f26734', {'born': '1892-01-01', 'born_basis': 'with the Collegiate Institute (MHS 1891–92)', 'name': 'Collegiate Institute tower',
                 'roof_type': 'pyramid', 'date_precision': {'born': 'year'}},
    'The Collegiate Institute\'s tower (Mike, batch 5); dated with the school; pyramid roof a guess.', COLL)
for p, what in [('b076cff7', 'Chinese Restaurant and stable'), ('409cf898', 'Central School No. 2')]:
    put(p, {'born': '1899-06-01', 'born_basis': 'photo 1900 (Mike): standing by then', 'date_precision': {'born': 'year'}},
        f'{what}: in Mike\'s 1900 photo (batch 5) — a "present by" date.')
put('1b001f17', {'born': '1906-11-01', 'born_basis': 'Goad 1906: under construction in August 1906', 'construction_months': 4,
                 'date_precision': {'born': 'year'}}, 'Under construction on the Goad survey (August 1906) — finished date a guess.')

# ── heights ──
put('84db4e3e', {'floors': 2.5}, 'Two and a half storeys (Mike, batch 5).')
for p in ('ad330ccf', 'f7336f32'):
    put(p, {'floor_height': 5.0}, 'Much taller storeys than a house (Mike, batch 5): 5 m each, a guess.')

# ── roofs ──
put('f7336f32', {'roof_type': 'mansard'}, 'Mansard roof (Mike, batch 5).')
put('a7488d08', {'roof_type': 'mansard'}, 'Mansard roof (Mike, batch 5).')
put('a54979bf', {'roof_type': 'hip'}, 'Hipped roof (Mike, batch 5).')
put('0a80b65d', {'roof_type': 'hip'}, 'Hipped roof (Mike, batch 5).')
put('28ff3f00', {'roof_type': 'gabled', 'ridge_bearing': 116, 'floors': 2.5, 'dormers': 3},
    'Gabled, ridge east–west (along the block, 116°), six dormers — three a side (Mike, batch 5); the half storey they light added.')
put('4cf5cd45', {'roof_type': 'gabled', 'ridge_bearing': 26, 'dormers': 4}, 'Gabled with dormers (Mike, batch 5: the photo shows dormers); one ridge along the long side (26°) — direction and 4 a side guesses.')
put('46274389', {}, 'Duplicate of the 1898 Wesley Church piece (8befc826) it sits inside (Mike, batch 5).'); H[U('46274389')]['remove'] = True
# The church at Ellen St & Elgin Ave (1895): Mike's photo from City Hall shows the Ellen front as a big gable, the tower with a
# broach spire at its left (south) end — the Goad piece 21b34fc9 (7 storeys, 18 m², the Elgin/Ellen corner), unflagged until now
# so it had office windows. Heights by the photo's proportions against the nave's 4 Goad storeys (16.8 m eave): roof rise about
# half the eave, the tower's body about twice it, spire about 0.4 × the body — all estimates.
H.get(U('fd7b0f6b'), {}).pop('notes', None)
put('fd7b0f6b', {'church': True, 'ridge_bearing': 115, 'roof_height': 8.5},
    'A church with a tower (Mike, batch 5). Gable to Ellen St (ridge 115°) and roof rise ~8.5 m from Mike\'s photo from City Hall (estimates); the tower is 21b34fc9.')
put('21b34fc9-b917-4333-a43b-8b9dacb0e93f', {'church': True, 'church_tower': True, 'floor_height': 5.0, 'roof_type': 'pyramid',
    'roof_height': 15, 'roof_color': 'slate'},
    "Tower of the church at Ellen & Elgin (fd7b0f6b), at the corner, with a spire (Mike's photo from City Hall, 2026-11-16). ~35 m body + 15 m spire — estimates from the photo's proportions.")
# 28ff3f00 (brick, 2.5 storeys, 1890): Mike's sketch of the roof over the footprint (2026-11-16) — a main ridge along the block
# (115°) over the body between the tooth recesses, a gable along every big tooth on the south side (3) and on five of the six
# small bays on the north side, each running in to the main ridge. Drawn as roof_parts in the footprint's own frame (u along 115°,
# v along 25°, metres from the centroid; edges read off the outline's vertices). The second bay from the west has no ridge in the
# sketch: covered by a little roof of its own along the wall. The dormers set earlier were these gables — dropped.
from pyproj import Transformer
_fw = Transformer.from_crs(4326, 32614, always_xy=True); _bw = Transformer.from_crs(32614, 4326, always_xy=True)
_f = next(f for f in json.load(open(os.path.join(DATA, 'pastforward_2026_assessment.geojson')))['features']
          if (f['properties'].get('uid') or '').startswith('28ff3f00'))
_g = shape(_f['geometry']); _cx, _cy = _fw.transform(_g.centroid.x, _g.centroid.y)
_U, _V = math.radians(115), math.radians(25)
def _rect(u0, u1, v0, v1, brg):
    pts = []
    for u, v in [(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)]:
        lon, lat = _bw.transform(_cx + u * math.sin(_U) + v * math.sin(_V), _cy + u * math.cos(_U) + v * math.cos(_V))
        pts.append([round(lon, 7), round(lat, 7)])
    return {'ring': pts, 'ridge_bearing': brg}
RIDGE_V = 0.91   # the main ridge, centred on the body (v −3.75 … 5.57), as sketched
parts = [_rect(-14.93, 14.63, -3.75, 5.57, 115)]
parts += [_rect(u0, u1, -7.11, RIDGE_V, 25) for u0, u1 in [(-13.28, -6.35), (-2.81, 3.6), (6.57, 14.01)]]
parts += [_rect(u0, u1, RIDGE_V, 6.96, 25) for u0, u1 in [(-13.86, -11.38), (-4.09, -1.08), (1.39, 3.82), (5.9, 8.0), (11.38, 14.04)]]
parts += [_rect(-8.21, -6.31, 5.57, 6.96, 115)]
_e = H['28ff3f00-221d-4b73-ba03-8e258c140932']; _e['set'].pop('dormers', None)
_e['notes'] = 'Cross-gabled (Mike, batch 5 + his roof sketch 2026-11-16): main ridge along the block (115°), a gable along each of the 3 big south teeth and 5 of the 6 small north bays; pitch 0.75 a guess.'
put('28ff3f00', {'roof_type': 'gabled', 'roof_parts': parts, 'roof_pitch': 0.75}, '')
json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)

# ── city-tile buildings redrawn with a low part ──
LON0, LAT0 = -97.1425, 49.885; K = 111320 * math.cos(math.radians(LAT0)); KY = 111320
to_m = lambda g: affinity.affine_transform(g, [K, 0, 0, KY, -LON0 * K, -LAT0 * KY])
to_ll = lambda g: affinity.affine_transform(g, [1 / K, 0, 0, 1 / KY, LON0, LAT0])
OSM = {}
for line in open(os.path.expanduser('~/gisdata/osm/wpg40_buildings.ndjson')):
    if '"w32554343"' in line or '"w33193707"' in line:
        b = json.loads(line); g = b['g']; OSM[b['p']['id']] = to_m(shape({'type': 'MultiPolygon' if isinstance(g[0][0][0], list) else 'Polygon', 'coordinates': g}).geoms[0] if isinstance(g[0][0][0], list) else shape({'type': 'Polygon', 'coordinates': g}))
    if len(OSM) == 2: break
def cut(poly, a, b):   # split by the infinite line through a, b
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy); dx, dy = dx / L * 500, dy / L * 500
    return list(split(poly, LineString([(a[0] - dx, a[1] - dy), (b[0] + dx, b[1] + dy)])).geoms)
feats = []
def piece(key, g, osm, name, born, basis, floors, fh, material, colour, note):
    u = str(uuid.uuid5(NS, key)); q = {'uid': u, 'pf_uid': u, 'name': name, 'osm_id': osm, 'material': material, 'floors': floors, 'floor_height': fh,
        'roof_type': 'flat', 'born': born, 'born_basis': basis, 'date_precision': {'born': 'decade'}, 'cohort': 'manual', 'source_file': TAG,
        'footprint_source': f'OSM {osm} (ODbL), split (tools/issue_batch5_2026_11_16.py)', 'notes': note}
    if colour: q['wall_color'] = colour
    feats.append({'type': 'Feature', 'geometry': mapping(to_ll(g)), 'properties': q})
# Colonial House (405 Assiniboine): a U of two 3-storey wings, joined at the north by a 1-storey link (Mike: "the connecting portion
# between the two wings should only be 1 floor"). Cuts: each wing's inner side, carried on across the top of the U.
P = OSM['w32554343']; c = list(P.exterior.coords)   # A B C D E F G H (A): wings A-B-C-D and E-F-G-H, inner corners D and E
A, B, C, D, E, F, G, Hh = c[:8]
w1, rest = sorted(cut(P, C, D), key=lambda g: g.centroid.x)   # the inner side of each wing, carried on across the top
link, w2 = sorted(cut(rest, F, E), key=lambda g: g.centroid.x)
print(f'Colonial House: wings {w1.area:.0f} + {w2.area:.0f} m², link {link.area:.0f} m²')
CH = ('Colonial House', 'way/32554343', '1946-06-01', 'city-tile year (neighbours): a guess')
for k, g, fl in (('w', w1, 3), ('e', w2, 3)):
    piece('colonial ' + k, g, CH[1], CH[0], CH[2], CH[3], fl, 3.2, 'brick', '#C17854', 'Wing, 3 storeys (OSM building:levels; 9.6 m as the tile had).')
piece('colonial link', link, CH[1], CH[0], CH[2], CH[3], 1, 3.2, 'brick', '#C17854', 'The link between the wings: one storey (Mike, batch 5).')
# Shawano Wapunong Building (360 Broadway): half of it one storey. Cut halfway across, parallel to the Broadway side; the tower is
# the Broadway half, the low part the half away from Broadway (Mike, aerial view, 2026-11-16).
P = OSM['w33193707']; c = list(P.exterior.coords)
s = max(range(4), key=lambda i: -((c[i][1] + c[i + 1][1]) / 2))   # the southern-most side
a, b = c[s], c[s + 1]; o = c[(s + 2) % 4]; o2 = c[(s + 3) % 4]
m1 = ((a[0] + o2[0]) / 2, (a[1] + o2[1]) / 2); m2 = ((b[0] + o[0]) / 2, (b[1] + o[1]) / 2)
high, low = sorted(cut(P, m1, m2), key=lambda g: g.centroid.y)
print(f'Shawano Wapunong: tower {high.area:.0f} m², low part {low.area:.0f} m²')
SW = ('Shawano Wapunong Building', 'way/33193707', '1962-06-01', 'city-tile year (hand-set, building_years.json)')
piece('shawano tower', high, SW[1], SW[0], SW[2], SW[3], 6, 4.1, 'concrete', None, 'Six storeys (OSM building:levels; 24.6 m as the tile had).')
piece('shawano low', low, SW[1], SW[0], SW[2], SW[3], 1, 4.1, 'concrete', None, 'The half away from Broadway: one storey (Mike, batch 5 + aerial view).')
ap = os.path.join(DATA, 'pastforward_2026_additions.geojson'); AD = json.load(open(ap))
AD['features'] = [f for f in AD['features'] if f['properties'].get('source_file') != TAG] + feats
json.dump(AD, open(ap, 'w'), ensure_ascii=False)
print(len(feats), 'pieces;', sum(1 for r in BATCH), 'reports in the batch')
