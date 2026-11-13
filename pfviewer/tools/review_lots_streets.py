"""review_lots_streets.py — pfviewer buildings standing where they can't be: on a 2026 OSM parking lot (and still alive in 2026),
or inside a street while the street is there. A list for ?review=lots, where Mike steps through them and marks each died or
keep (index.html initLotReview; marks come back as JSON from pfLotReview() in the console).

    ~/.venvs/pfgis/bin/python tools/review_lots_streets.py

Mike, 2026-11-06: "Flag all buildings that are in an OSM parking lot in 2026 or are inside a street at any time. Have some
way to cycle through them and mark as died or not."
  - lot: a surface lot from ~/gisdata/osm/feat/wpg_parking_osm.json (osm_parking.py's skips) covering >= LOT_COVER of a
    building that has no died date;
  - street: the street as the viewer draws it (data/wpg_roads_streetcar.geojson centrelines, CONFIG.roadWidths × 2, × 4 for
    Portage and Main), less EDGE_M each side for footprint slop, covering >= STREET_COVER of a building alive at some time
    after the street's born year — CONFIG.roadHistory.segments where set, else road_born; road_born <= OLD_STREET (the
    outer_roads.py year from neighbours, not a real date for downtown) counts as there from the start.
Bridges, walkways, platforms and pieces already removed are left out. Writes data/review_lots_streets.json."""
import os, re, json, math
import numpy as np
from shapely import STRtree
from shapely.geometry import shape, mapping
from shapely import transform as sh_transform
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
C_LON, C_LAT = -97.135515, 49.895396
MLON = 111320*math.cos(math.radians(C_LAT)); MLAT = 111320
to_m = lambda g: sh_transform(g, lambda c: np.column_stack([(c[:, 0]-C_LON)*MLON, (c[:, 1]-C_LAT)*MLAT]))
FILES = ['pastforward_2026_assessment.geojson', 'pastforward_2026_osm.geojson', 'pastforward_2026_mcphillips1910.geojson',
         'pastforward_2026_stb1880.geojson', 'pastforward_2026_additions.geojson']
LOT_COVER, STREET_COVER, EDGE_M, OLD_STREET = 0.5, 0.4, 2.0, 1915
SKIP_PARKING = {'multi-storey', 'underground', 'street_side', 'lane', 'rooftop', 'carports', 'garage_boxes'}
SKIP_TYPES = {'bridge', 'walkway', 'platform', 'wall', 'fence', 'dock'}
cfg = open(os.path.join(HERE, '..', 'config.js')).read()
W = {k: float(v) for k, v in re.findall(r'(\w+): (\d+)', re.search(r'roadWidths: \{([^}]*)\}', cfg).group(1))}
SEG = {k: b for k, b in re.findall(r"(\d+): \['(\d{4})-\d\d-\d\d'", re.search(r'segments: \{(.*?)\n    \},', cfg, re.S).group(1))}
yr = lambda s: int(str(s)[:4]) if s else None

hist = json.load(open(os.path.join(DATA, 'building_history.json')))['buildings']
blds = []
for fn in FILES:
    for f in json.load(open(os.path.join(DATA, fn)))['features']:
        p = dict(f['properties']); g = f.get('geometry'); u = p.get('pf_uid') or p.get('uid')
        if not g or g['type'] not in ('Polygon', 'MultiPolygon') or not u: continue
        h = hist.get(u) or {}
        if h.get('remove') or h.get('phases'): continue
        p.update(h.get('set') or {})
        if p.get('type') in SKIP_TYPES or (p.get('floors') or 1) < 0.3: continue
        try: gm = to_m(shape(g)).buffer(0)
        except Exception: continue
        if gm.is_empty or gm.area < 6: continue
        blds.append({'uid': u, 'name': p.get('name'), 'born': p.get('born'), 'died': p.get('died'), 'file': fn,
                     'floors': p.get('floors'), 'material': p.get('material'), 'g': gm, 'geo': g})
print(len(blds), 'pfviewer buildings')
tree = STRtree([b['g'] for b in blds]); hits = {}
def flag(i, kind, by, year, cover, geo):
    b = blds[i]; prev = hits.get(b['uid'])
    if prev and prev['cover'] >= cover: return
    c = b['g'].centroid
    hits[b['uid']] = {'uid': b['uid'], 'kind': kind, 'name': b['name'], 'born': b['born'], 'died': b['died'],
                      'file': b['file'], 'floors': b['floors'], 'material': b['material'], 'by': by, 'by_year': year,
                      'cover': round(cover, 2), 'cx': round(c.x, 1), 'cz': round(-c.y, 1), 'geo': b['geo']['coordinates'], 'by_geo': geo}
# parking lots (2026): the building should be gone by now
seen = set(); nlots = 0
for f in json.load(open(os.path.expanduser('~/gisdata/osm/feat/wpg_parking_osm.json')))['features']:
    p = f['properties']
    if p.get('parking') in SKIP_PARKING or p['id'] in seen: continue
    seen.add(p['id'])
    try: lot = to_m(shape(f['geometry'])).buffer(0)
    except Exception: continue
    if lot.is_empty: continue
    nlots += 1
    for i in tree.query(lot):
        b = blds[i]
        if b['died']: continue
        cov = b['g'].intersection(lot).area / b['g'].area
        if cov >= LOT_COVER:
            flag(i, 'lot', f"OSM parking lot {p['id']}" + (f" ({p['name']})" if p.get('name') else ''), 2026, cov, mapping(lot.simplify(0.3))['coordinates'])
print(nlots, 'lots')
# streets
for f in json.load(open(os.path.join(DATA, 'wpg_roads_streetcar.geojson')))['features']:
    p = f['properties']; st = p.get('st_name') or ''
    if p.get('type') in ('BRIDGE',): continue
    major = st == 'Main' or (st == 'Portage' and int(p.get('from_right') or p.get('from_left') or 0) >= 200)
    half = W.get(p.get('st_type'), 9) * (4 if major else 2) / 2 - EDGE_M
    if half <= 1: continue
    born = yr(SEG.get(str(p['segment_id']))) or p.get('road_born')
    if not SEG.get(str(p['segment_id'])) and (born or 0) <= OLD_STREET: born = None
    corr = to_m(shape(f['geometry'])).buffer(half, cap_style=2)
    for i in tree.query(corr):
        b = blds[i]
        if born and b['died'] and yr(b['died']) <= born: continue   # gone before the street
        cov = b['g'].intersection(corr).area / b['g'].area
        if cov >= STREET_COVER:
            flag(i, 'street', f"{p.get('full_name') or st} (segment {p['segment_id']})", born, cov, mapping(corr.simplify(0.5))['coordinates'])
items = sorted(hits.values(), key=lambda r: (r['kind'], r['cz'], r['cx']))
from collections import Counter
print(Counter(r['kind'] for r in items))
json.dump({'note': 'tools/review_lots_streets.py — ?review=lots', 'items': items}, open(os.path.join(DATA, 'review_lots_streets.json'), 'w'), ensure_ascii=False)
