#!/usr/bin/env python3
"""
ufg_gate.py — the gate in the middle of Upper Fort Garry's SE (river-side) wall (Mike, 2026-11-09: "Add a gate to the centre
of the SE wall of ufg. Heavy doors that open at dawn and close at dusk.")

    ~/.venvs/pfgis/bin/python tools/ufg_gate.py

The SEW Wall (ec0da9be, part 0 = the SW + SE walls as one V) gets building_history.json phases:
  #0 the walls with an opening WIDTH_M wide cut at the SE wall's midpoint, full height;
  #1 the stone over the opening (base_floors 1 → from one storey, 4.2 m, to the wall top), so the doorway is one storey high.
The doors themselves are CONFIG.gates (index.html initGates) — this prints the entry's lon/lat/bearing.
Width and height are guesses (a cart gate); no plan of the gate was consulted.
"""
import json, math, os
from shapely.geometry import shape, mapping, Polygon
from shapely import affinity
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
WALL = 'ec0da9be-a369-42ff-aa59-989d3c27e96c'
WIDTH_M = 3.6
M_LON, M_LAT = 71600.0, 111320.0
to_m = lambda g: affinity.affine_transform(g, [M_LON, 0, 0, M_LAT, 97.134 * M_LON, -49.887 * M_LAT])
to_ll = lambda g: affinity.affine_transform(g, [1 / M_LON, 0, 0, 1 / M_LAT, -97.134, 49.887])

src = next(f for f in json.load(open(os.path.join(DATA, 'pastforward_2026_assessment.geojson')))['features'] if f['properties'].get('uid') == WALL)
g = to_m(shape(src['geometry']))
v = list(g.geoms[0].exterior.coords)
S, E = v[1], v[2]                                    # outer corners: south, east (the SE wall's outer face runs S → E)
ux, uy = (E[0] - S[0]) / math.dist(S, E), (E[1] - S[1]) / math.dist(S, E)
nx, ny = -uy, ux                                     # inward (toward the fort's middle, NW)
thick = abs((v[6][0] - S[0]) * nx + (v[6][1] - S[1]) * ny)
mid = ((S[0] + E[0]) / 2 + nx * thick / 2, (S[1] + E[1]) / 2 + ny * thick / 2)   # centreline midpoint
hw = WIDTH_M / 2
cut = Polygon([(mid[0] + ux * a + nx * b, mid[1] + uy * a + ny * b) for a, b in ((-hw, -3), (hw, -3), (hw, 3), (-hw, 3))])
walls = g.difference(cut)
over = g.intersection(cut.buffer(0.01, join_style=2))
H = json.load(open(os.path.join(DATA, 'building_history.json')))
e = H['buildings'][WALL]
e['phases'] = [
    {'phase': 'walls (gate opening cut)', 'geometry': mapping(to_ll(walls))},
    {'phase': 'stone over the SE gate', 'base_floors': 1, 'gate': 'Upper Fort Garry SE gate', 'chimney': False, 'geometry': mapping(to_ll(over))}]   # gate: the arch + surround drawn with this wall (CONFIG.gates)
note = f'SE gate (tools/ufg_gate.py): a {WIDTH_M} m opening one storey high in the middle of the SE wall, doors in CONFIG.gates; size a guess.'
e['notes'] = e.get('notes', '').split(' SE gate (')[0] + ' ' + note
json.dump(H, open(os.path.join(DATA, 'building_history.json'), 'w'), indent=1, ensure_ascii=False)
lon, lat = -97.134 + mid[0] / M_LON, 49.887 + mid[1] / M_LAT
bearing = math.degrees(math.atan2(ux, uy)) % 360      # compass bearing of the wall, S → E corner
inward = math.degrees(math.atan2(nx, ny)) % 360
print(f"{{ name: 'Upper Fort Garry SE gate', lon: {lon:.7f}, lat: {lat:.7f}, wallBearing: {bearing:.1f}, inwardBearing: {inward:.1f}, "
      f"widthM: {WIDTH_M}, wallThickM: {thick:.2f} }}   pieces: {len(walls.geoms)} walls, over {over.area:.1f} m²")
