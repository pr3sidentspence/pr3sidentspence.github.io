#!/usr/bin/env python3
"""
ufg_north_gate.py — the passage through Upper Fort Garry's north gate (the Governor's Gate, 6c27ad24), with doors like the
SE gate's (Mike, 2026-11-09: "Add the passageway through the north gate of the fort, with the same door mechanics.")

    ~/.venvs/pfgis/bin/python tools/ufg_north_gate.py

  - the gate block (6c27ad24) gets one phase: its outline less a WIDTH_M passage through its middle, square to the 1853
    addition's north wall (fb3929de), with gate: <name> so the round-headed arch over the passage is drawn with it (CONFIG.gates,
    index.html gateStoneGeometry: spandrels up to the block's top, no raised surround);
  - the addition wall (fb3929de) gets one phase: its outline less the gate block, so it no longer runs through the gate;
    and it is stacked logs, WALL_M high (the gate is 15 ft; the replica wall beside it about half that).
The CONFIG.gates entry (doors that open at dawn and shut at dusk) is printed. Width and crown height are guesses.
"""
import json, math, os
from shapely.geometry import shape, mapping, Polygon
from shapely import affinity
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
GATE, WALL = '6c27ad24-51fc-4ec2-8f1a-d25c860f8eeb', 'fb3929de'
NAME = 'Upper Fort Garry north gate (Governor\'s Gate)'
WIDTH_M, CROWN_M = 2.6, 3.2                      # passage; the block is 3.8 m to its parapet (building_history)
M_LON, M_LAT = 71600.0, 111320.0
LON0, LAT0 = -97.1353, 49.8879
to_m = lambda g: affinity.affine_transform(g, [M_LON, 0, 0, M_LAT, -LON0 * M_LON, -LAT0 * M_LAT])
to_ll = lambda g: affinity.affine_transform(g, [1 / M_LON, 0, 0, 1 / M_LAT, LON0, LAT0])
F = {f['properties'].get('uid', ''): f for f in json.load(open(os.path.join(DATA, 'pastforward_2026_assessment.geojson')))['features']}
wall_uid = next(u for u in F if u.startswith(WALL))
gate, wall = [(lambda s: max(getattr(s, 'geoms', [s]), key=lambda q: q.area))(to_m(shape(F[u]['geometry']))) for u in (GATE, wall_uid)]   # one part each
# the north wall's run: the outline's long edge nearest the gate
cs = list(wall.exterior.coords)
e = min(((cs[i], cs[i + 1]) for i in range(len(cs) - 1) if math.dist(cs[i], cs[i + 1]) > 20),
        key=lambda s: Polygon([s[0], s[1], gate.centroid.coords[0]]).area / math.dist(*s))
ux, uy = (e[1][0] - e[0][0]) / math.dist(*e), (e[1][1] - e[0][1]) / math.dist(*e)
if ux < 0: ux, uy = -ux, -uy                     # along the wall, eastward
nx, ny = -uy, ux                                 # outward (north-west, away from the fort)
c = gate.centroid
along = [((x - c.x) * ux + (y - c.y) * uy) for x, y in gate.exterior.coords]
across = [((x - c.x) * nx + (y - c.y) * ny) for x, y in gate.exterior.coords]
mid_a = (max(along) + min(along)) / 2; mid_n = (max(across) + min(across)) / 2; depth = max(across) - min(across)
cx, cy = c.x + ux * mid_a + nx * mid_n, c.y + uy * mid_a + ny * mid_n
hw = WIDTH_M / 2
cut = Polygon([(cx + ux * a + nx * b, cy + uy * a + ny * b) for a, b in ((-hw, -depth), (hw, -depth), (hw, depth), (-hw, depth))])
P = json.load(open(os.path.join(DATA, 'building_history.json'))); B = P['buildings']
g = B[GATE]; g['phases'] = [{'phase': 'gate, passage cut', 'gate': NAME, 'chimney': False, 'geometry': mapping(to_ll(gate.difference(cut)))}]
g['notes'] = g['notes'].split(' Passage:')[0] + f' Passage: tools/ufg_north_gate.py ({WIDTH_M} m, crown {CROWN_M} m, doors in CONFIG.gates; guesses).'
# the 1853 addition's wall: stacked logs, well below the gate (Mike, 2026-11-09, a photo of the replica wall beside the gate:
# "the gate is 15'. The wall should be significantly shorter" — the replica's top is about level with the beam over the
# doorway, about half the gate: WALL_M, a guess from the photo)
WALL_M, FLOOR_H = 2.4, 4.2
w = B[wall_uid]; w['set'] = {**w.get('set', {}), 'material': 'log', 'floors': round(WALL_M / FLOOR_H, 4)}
w['phases'] = [{'phase': 'wall, round the north gate', 'geometry': mapping(to_ll(wall.difference(gate.buffer(0.05))))}]
w['notes'] = (w.get('notes') or '').split(' North gate:')[0] + ' North gate: the wall stops at the gate block (tools/ufg_north_gate.py).'
json.dump(P, open(os.path.join(DATA, 'building_history.json'), 'w'), indent=1, ensure_ascii=False)
lon, lat = LON0 + cx / M_LON, LAT0 + cy / M_LAT
print(f"{{ name: \"{NAME}\", lon: {lon:.7f}, lat: {lat:.7f}, wallBearing: {math.degrees(math.atan2(ux, uy)) % 360:.1f}, "
      f"inwardBearing: {math.degrees(math.atan2(-nx, -ny)) % 360:.1f}, widthM: {WIDTH_M}, heightM: {CROWN_M}, wallThickM: {depth:.2f} }}")
