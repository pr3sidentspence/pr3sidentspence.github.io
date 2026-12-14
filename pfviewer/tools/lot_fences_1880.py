#!/usr/bin/env python3
"""
lot_fences_1880.py — low picket fences on the property lines of the early town wherever no building stands on the line, into
data/pastforward_2026_additions.geojson (source_file tag: replaced on every run).

    ~/.venvs/pfgis/bin/python tools/lot_fences_1880.py [~/sandbox/Assessment_Parcels_20260923.geojson]

Mike, 2026-11-13: "Looking at old photos it looks as if anywhere there wasn't a building on a property line there was a low
fence. As far back as at least 1880 along Main Street at least. Let's implement that for all properties within 2 blocks of
Portage or Main from the UFG to Fonseca. And from P&M to Colony." Fonseca: Point Douglas at the north, so Main & Higgins for now.

  - Area: within REACH_M (two blocks, a GUESS) of Main St from Assiniboine Ave to Higgins Ave, and of Portage Ave from Main to Colony.
  - Property lines: the City's 2026 assessment parcels (Mike's choice). Street fronts are accurate; lots merged since have
    lost their side lines. Every parcel edge in the area, shared edges once; none within RIVER_M of the rivers.
  - Each line is cut into PIECE_M pieces. A piece is fenced from the year the neighbourhood was settled (the first drawn
    building within SETTLED_M, not before FROM) until UNTIL (both GUESSES: "1872 to ~1920"), except while a drawn building
    (any layer, history applied) stands on it (within ON_LINE_M). Runs shorter than MIN_RUN_M or YEARS are dropped.
  - Street fronts (the outer edge of a block of parcels): a building front within FRONT_M closes the line, not ON_LINE_M —
    the drawn shop fronts on Main sit ~0.6–0.7 m back of the 2026 parcel line (map fit, widened sidewalks), and a fence between
    a shop and its sidewalk is wrong (Mike, 2026-11-16, on the three 1878 shops by Stobart, Eden & Co.). Front-yard fences in
    front of houses set back further stay.
  - Type fence, material wood, fence_style 'card' → a white picket fence drawn as one textured card (CONFIG.fences.card), 1 m:
    40–60 km of modelled pickets would be millions of triangles.
Parcels: City of Winnipeg Assessment Parcels (Open Government Licence – Winnipeg).
"""
import os, sys, re, json, math, uuid
import numpy as np
from shapely.geometry import shape, LineString, mapping
from shapely.ops import unary_union, linemerge, substring
from shapely import STRtree, transform as sh_transform
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
PARCELS = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/sandbox/Assessment_Parcels_20260923.geojson')
TAG = 'tools/lot_fences_1880.py'
C_LON, C_LAT = -97.135515, 49.895396
MLON = 111320 * math.cos(math.radians(C_LAT)); MLAT = 111320
to_m = lambda g: sh_transform(g, lambda c: np.column_stack([(c[:, 0] - C_LON) * MLON, (c[:, 1] - C_LAT) * MLAT]))
to_ll = lambda g: sh_transform(g, lambda c: np.column_stack([c[:, 0] / MLON + C_LON, c[:, 1] / MLAT + C_LAT]))
REACH_M, RIVER_M, PIECE_M, ON_LINE_M, SETTLED_M, MIN_RUN_M = 260, 4.0, 2.0, 0.6, 50, 3.0
FRONT_M = 2.5   # street-front lines: a building front this close (m) stands on it
FROM, UNTIL, YEARS = 1872.0, 1920.0, 1.0
FILES = ['pastforward_2026_assessment.geojson', 'pastforward_2026_osm.geojson', 'pastforward_2026_mcphillips1910.geojson',
         'pastforward_2026_stb1880.geojson', 'pastforward_2026_additions.geojson']
def yf(v):   # tolerant: some sheet dates are malformed ('1895-0-01')
    if not v: return None
    try: return int(v[:4]) + (max(1, int(v[5:7])) - 1) / 12 + (max(1, int(v[8:10])) - 1) / 365
    except (ValueError, TypeError):
        try: return int(str(v)[:4])
        except ValueError: return None
def iso(y):
    yy = int(y); d = (y - yy) * 365.25; m = min(12, int(d // 30.44) + 1); return f"{yy}-{m:02d}-{min(28, int(d - (m - 1) * 30.44) + 1):02d}"

# ── the area ──
roads = json.load(open(os.path.join(DATA, 'wpg_roads_streetcar.geojson')))['features']
road = lambda n: to_m(unary_union([shape(f['geometry']) for f in roads if f['properties'].get('full_name') == n]))
main, portage = road('Main St'), road('Portage Ave')
def between(line, a, b):   # the part of a street between its crossings with two others (along its nearest stretch)
    line = linemerge(line) if line.geom_type == 'MultiLineString' else line
    parts = line.geoms if line.geom_type == 'MultiLineString' else [line]
    pa, pb = line.intersection(a), line.intersection(b)
    pa = pa if pa.geom_type == 'Point' else pa.centroid; pb = pb if pb.geom_type == 'Point' else pb.centroid
    return unary_union([substring(p, *sorted((p.project(pa), p.project(pb)))) for p in parts if p.distance(pa) < 1 and p.distance(pb) < 1] or
                       [LineString([pa, pb])])
AREA = unary_union([between(main, road('Assiniboine Ave'), road('Higgins Ave')), between(portage, main, road('Colony St'))]).buffer(REACH_M)
rivers = unary_union([to_m(shape(f['geometry'])) for f in json.load(open(os.path.join(DATA, 'wpg_rivers.geojson')))['features']]).buffer(RIVER_M)

# ── property lines ──
x0, y0, x1, y1 = to_ll(AREA).bounds
polys = []
for line in open(PARCELS):
    line = line.strip().rstrip(',')
    if not line.startswith('{"type":"Feature"'): continue
    m = re.search(r'\[(-97\.\d+),(49\.\d+)\]', line)
    if not m or not (x0 - 0.005 < float(m.group(1)) < x1 + 0.005 and y0 - 0.005 < float(m.group(2)) < y1 + 0.005): continue
    g = json.loads(line).get('geometry')
    if g:
        s = to_m(shape(g)).buffer(0)
        if s.intersects(AREA): polys.append(s)
edges = unary_union([p.boundary for p in polys]).intersection(AREA).difference(rivers)   # shared edges once
edges = linemerge(edges) if edges.geom_type == 'MultiLineString' else edges
blocks = unary_union([p.buffer(0.05) for p in polys]).buffer(-0.05).boundary   # street fronts: the parcels' outer edge
lines = [l for l in (edges.geoms if hasattr(edges, 'geoms') else [edges]) if l.geom_type == 'LineString' and l.length >= MIN_RUN_M]

# ── drawn buildings: when each stands ──
H = json.load(open(os.path.join(DATA, 'building_history.json')))['buildings']
B = []   # (shape, born, died)
for fn in FILES:
    for f in json.load(open(os.path.join(DATA, fn)))['features']:
        q = dict(f['properties']); u = q.get('pf_uid') or q.get('uid') or ''; h = H.get(u, {})
        if q.get('source_file') == TAG or h.get('remove') or q.get('type') in ('fence', 'walkway', 'bridge', 'dock'): continue
        if f['geometry']['type'] not in ('Polygon', 'MultiPolygon'): continue
        q.update(h.get('set') or {})
        if (q.get('floors') or 1) < 0.5: continue
        b, d = yf(q.get('born')), yf(q.get('died'))
        if h.get('phases'):
            b = min(yf(p.get('born')) or b or 9999 for p in h['phases']); ds = [yf(p.get('died')) for p in h['phases']]; d = None if None in ds else max(ds)
        try: s = to_m(shape(f['geometry'])).buffer(0)
        except Exception: continue
        if s.is_empty or not s.intersects(AREA.buffer(SETTLED_M)): continue
        B.append((s, b if b is not None else -1e9, d if d is not None else 1e9))
T = STRtree([b[0] for b in B])

def free(spans, a, z):   # [a, z) minus the union of spans
    out = [(a, z)]
    for s, e in sorted(spans):
        nxt = []
        for p, q in out:
            if e <= p or s >= q: nxt.append((p, q)); continue
            if s > p: nxt.append((p, s))
            if e < q: nxt.append((e, q))
        out = nxt
    return [(p, q) for p, q in out if q - p >= YEARS]

# ── pieces: each one's fenced years; consecutive pieces with the same years make one fence ──
feats, total = [], {1880: 0.0, 1900: 0.0}
for L in lines:
    n = max(1, round(L.length / PIECE_M)); runs = []
    for i in range(n):
        piece = substring(L, L.length * i / n, L.length * (i + 1) / n); mid = piece.interpolate(0.5, normalized=True)
        near = [B[j] for j in T.query(mid.buffer(SETTLED_M)) if B[j][0].distance(mid) < SETTLED_M]
        settled = max(FROM, min((b for _, b, _ in near), default=UNTIL))
        tol = FRONT_M if mid.distance(blocks) < 0.3 else ON_LINE_M
        on = [(B[j][1], B[j][2]) for j in T.query(piece.buffer(tol)) if B[j][0].distance(piece) < tol]
        spans = tuple((round(p, 2), round(q, 2)) for p, q in free(on, settled, UNTIL))
        if runs and runs[-1][1] == spans: runs[-1][0].append(piece)
        else: runs.append(([piece], spans))
    for ps, spans in runs:
        g = unary_union(ps); g = linemerge(g) if g.geom_type == 'MultiLineString' else g
        if g.geom_type != 'LineString' or g.length < MIN_RUN_M: continue
        for p, q in spans:
            for yr in total:
                if p <= yr < q: total[yr] += g.length
            k = len(feats)
            feats.append({'type': 'Feature', 'geometry': mapping(to_ll(g.simplify(0.05))),
                          'properties': {'type': 'fence', 'material': 'wood', 'fence_style': 'card', 'name': 'Lot-line fence', 'born': iso(p),
                                         'died': iso(q) if q < UNTIL + 0.5 else f'{int(UNTIL)}-06-01',
                                         'born_basis': 'lot fence: neighbourhood settled' if p > FROM else 'lot fence: from 1872 (guess)',
                                         'died_basis': 'lot fence: a building on the line' if q < UNTIL else 'lot fence: until ~1920 (guess)',
                                         'uid': str(uuid.uuid5(uuid.NAMESPACE_URL, f'{TAG}/{g.wkt[:80]}/{p}')),
                                         'source_file': TAG, 'cohort': 'manual', 'date_precision': {'born': 'decade', 'died': 'decade'}}})
# A line shared by two parcels can come through twice, once each way (203 doubled fences, found 2026-11-16): keep one.
_seen, _kept = set(), []
for f in feats:
    c = [tuple(round(v, 6) for v in pt) for pt in f['geometry']['coordinates']]
    k = (min(tuple(c), tuple(reversed(c))), f['properties']['born'], f['properties']['died'])
    if k not in _seen: _seen.add(k); _kept.append(f)
print(len(feats) - len(_kept), 'doubled fence runs dropped'); feats = _kept
for f in feats: f['properties']['pf_uid'] = f['properties']['uid']

ap = os.path.join(DATA, 'pastforward_2026_additions.geojson'); A = json.load(open(ap))
A['features'] = [f for f in A['features'] if f['properties'].get('source_file') != TAG] + feats
json.dump(A, open(ap, 'w'), ensure_ascii=False)
print(len(polys), 'parcels;', len(lines), 'property lines,', round(sum(l.length for l in lines) / 1000, 1), 'km;', len(feats), 'fence runs;',
      ', '.join(f'{round(v / 1000, 1)} km standing in {k}' for k, v in total.items()))
