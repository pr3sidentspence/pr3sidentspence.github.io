"""ufg_block_paving.py — the Fort / Main block (the old Upper Fort Garry) paved before the provincial park.

    ~/.venvs/pfgis/bin/python tools/ufg_block_paving.py

Mike, 2026-11-05 (from a 1950 flood aerial): "all of the block of the former ufg should be concrete except for around
the mb club and the gate park, from about 15m south of the gate (guess) to Assiniboine ave." Drawn as the park outline
(OSM way/97051564, the whole block) less the Manitoba Club and the gate, cut CUT_M south of the gate's south end across
the block (square to Main Street). Years: from the curling rink and the Imperial Oil Building (1948, tools/fort_main_1948.py,
whose site plan left room for the parking lot) until the park's own paving (2014) — both guesses. Written as its own
entry in data/park_features.json (replaced on a re-run); the buildings stand on it."""
import os, json, math
from shapely.geometry import Polygon
from shapely import affinity
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
NAME = 'Fort / Main block paving (former Upper Fort Garry)'
PARK, CLUB, GATE = 'way/97051564', 'way/33068156', 'way/97051561'
CUT_M, BORN, DIED, COLOR = 15.0, '1948-10-01', '2014-10-18', '#B9B4A8'
MAIN_BEARING = -19.3   # Fort and Main run 19.3° west of north here (street centrelines, bearing 160.7°)
O = {o['id']: o for o in json.load(open(os.path.expanduser('~/gisdata/ufg/ufg_osm.json')))}
LON0, LAT0 = O[GATE]['pts'][0]; K = math.cos(math.radians(LAT0)) * 111320; KY = 110574
to_m = lambda x, y: ((x - LON0) * K, (y - LAT0) * KY)
to_ll = lambda a, b: [round(LON0 + a / K, 7), round(LAT0 + b / KY, 7)]
mpoly = lambda pts: Polygon([to_m(*q) for q in pts]).buffer(0)
park, club, gate = mpoly(O[PARK]['pts']), mpoly(O[CLUB]['pts']), mpoly(O[GATE]['pts'])
# work in a frame turned so Main runs straight up (v = metres along Main, north positive)
rot = lambda g, s=1: affinity.rotate(g, s * MAIN_BEARING, origin=(0, 0))
P, G = rot(park), rot(gate)
cut = G.bounds[1] - CUT_M
x0, y0, x1, y1 = P.bounds
south = Polygon([(x0 - 5, y0 - 5), (x1 + 5, y0 - 5), (x1 + 5, cut), (x0 - 5, cut)])
pav = rot(P.intersection(south), -1).difference(club.buffer(0.3)).difference(gate.buffer(0.2))
gs = [pav] if pav.geom_type == 'Polygon' else [g for g in pav.geoms if g.geom_type == 'Polygon']
polys = [[[to_ll(*q) for q in g.exterior.coords]] + [[to_ll(*q) for q in h.coords] for h in g.interiors] for g in gs if g.area > 1]
print(f'paved {pav.area:.0f} m² of the {park.area:.0f} m² block, cut {CUT_M} m south of the gate')
path = os.path.join(DATA, 'park_features.json'); J = json.load(open(path))
J['parks'] = [p for p in J['parks'] if p['name'] != NAME]
J['parks'].append({'name': NAME, 'born': BORN, 'died': DIED,
                   'source': "Mike, 2026-11-05 (1950 flood aerial); OSM way/97051564 less the club and gate (ODbL); years guessed (tools/ufg_block_paving.py)",
                   'paving': {'born': BORN, 'died': DIED, 'color': COLOR, 'polys': polys,
                              'note': 'parking and yards round the curling rink and the Imperial Oil Building'}})
json.dump(J, open(path, 'w'), indent=1, ensure_ascii=False)
