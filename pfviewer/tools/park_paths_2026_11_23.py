#!/usr/bin/env python3
"""park_paths_2026_11_23.py — the oval asphalt path around the pitch in the park west of Gordon Bell High School (Broadway–Portage,
Borrowman Place), as ground in data/early_yards.json (kind 'riverwalk': light paved ground, same as the River Walk).

    ~/.venvs/pfgis/bin/python tools/park_paths_2026_11_23.py

Mike, 2026-11-23: "path I meant was the oval one in the trapezoidal park block west of the school". OSM: three asphalt footways
(way/250072529, 250072531, 827792701 — wpg_paths.json) that close into the oval. Buffered WIDTH_M wide. Born 1960: a GUESS (OSM has
no date; the school next door is 1956). The arcs leave 12–14 m gaps (OSM), joined with straight strips.
Re-running replaces its own entry."""
import os, json, math
from shapely.geometry import LineString
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
IDS = {'way/250072529', 'way/250072531', 'way/827792701'}; WIDTH_M, BORN = 2.5, '1960-06-01'
C_LAT = 49.887; K = math.cos(math.radians(C_LAT)) * 111320; KY = 110574
m = lambda q: ((q[0] + 97.16) * K, (q[1] - C_LAT) * KY); ll = lambda q: [round(q[0] / K - 97.16, 7), round(q[1] / KY + C_LAT, 7)]
W = [w for w in json.load(open(os.path.expanduser('~/gisdata/osm/feat/wpg_paths.json')))['paths'] if w['id'] in IDS]
assert len(W) == 3
L = [LineString([m(q) for q in w['p']]) for w in W]
# the three arcs stop 12–14 m short of each other (OSM gaps, and the oval is drawn closed on the map): join the near ends with straight strips
J = [LineString([a, b]) for i, A_ in enumerate(L) for B_ in L[i + 1:] for a in (A_.coords[0], A_.coords[-1]) for b in (B_.coords[0], B_.coords[-1])
     if math.dist(a, b) < 16]
g = unary_union([l.buffer(WIDTH_M / 2, cap_style=1) for l in L + J])
polys = [[[ll(q) for q in p.exterior.coords]] + [[ll(q) for q in r.coords] for r in p.interiors] for p in (getattr(g, 'geoms', None) or [g])]
SRC = 'tools/park_paths_2026_11_23.py'
ey = json.load(open(os.path.join(DATA, 'early_yards.json')))
ey['yards'] = [Y for Y in ey['yards'] if not Y.get('source', '').startswith(SRC)]
ey['yards'].append({'name': 'Park path (oval around the pitch, west of Gordon Bell High School)', 'kind': 'riverwalk', 'born': BORN, 'died': None,
                    'source': SRC + ': OSM asphalt footways ' + ', '.join(sorted(IDS)) + '; year a guess', 'polys': polys})
json.dump(ey, open(os.path.join(DATA, 'early_yards.json'), 'w'), indent=1, ensure_ascii=False)
print(round(g.area), 'm²,', len(polys), 'poly(s),', sum(len(p) - 1 for p in polys), 'hole(s)')
