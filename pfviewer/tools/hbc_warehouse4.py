#!/usr/bin/env python3
"""
hbc_warehouse4.py — HBC No. 4 Warehouse at the Assiniboine steamboat landing (efd3cd88), redrawn from Mike's 1874 photo
(the Dakota at the landing, Upper Fort Garry behind; 2026-11-09):
  "two windowed floors (windows have 3 small panes horizontally and 4 vertically) then a gabled roof that is just as tall as
   the floors (but does not have dormers) and a small square tower (bell tower?) in the centre of the peak. There should be
   large doorways inline with the dock ramp." On maps as far back as 1872.
Mike, 2026-11-09 (later): on an 1871 map too — but that map was likely aspirational, so Begg's 1872 (p67) it is. Moved in 1878: "it was raised upwards
13½ feet, and carried back 120 feet" (over one day); a detailed 1871 map has it ~25 m from the shore. The Goad outline is taken
as the 1878 site — the LiDAR ground 120 ft (36.6 m) riverward along the ramp's line is ~4.2 m lower, matching the 13½ ft.

    ~/.venvs/pfgis/bin/python tools/hbc_warehouse4.py

building_history.json phases — the first two at the first site (the outline moved MOVE_FT toward the river along the ramp's line,
born 1872, died MOVE: the move), the last two on the Goad outline from MOVE (a one-day 'construction'):
  #0 the warehouse: 2 storeys, gabled, roof_height = the walls' height (2 × floorHeight), window_grid (3 × 4 panes), doors on
     the south (river) and north walls where the Steamboat Landing ramp's centreline (bb71979b) meets them;
  #1 the cupola: CUPOLA_M square on the ridge's centre, from the eaves to CUPOLA_ABOVE_M over the ridge, pyramid cap, no windows.
Log built, both sites (Mike, 2026-11-09). Door size, cupola size/height and the north door (a drive-through) are guesses from the photo; born 1872 = Begg p67.
"""
import json, math, os
from shapely.geometry import shape, Polygon, LineString, mapping
from shapely import affinity
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
UID, RAMP = 'efd3cd88-41f4-44cd-877e-e7380529bb0e', 'bb71979b'
FLOOR_H = 4.2                                        # CONFIG.building.floorHeight
DOOR_W, DOOR_H, CUPOLA_M, CUPOLA_ABOVE_M = 3.6, 3.6, 2.6, 2.0
LANDING = '1872-05-01'   # Begg p64: from the first boat (10 May 1872) all boats landed at Fort Garry
BORN, MOVE, MOVE_FT = '1872-06-01', '1878-03-15', 120     # BORN: Begg p67 (1872; the month a placeholder). MOVE: MOVE: March 1878 — Begg, Ten Years in Winnipeg p182 (among the March events; before the spring floods); the day is a placeholder
FIRST_FLOOR_M = 3.0      # first site: floor this far above normal river level (built up / on a crib) — over the usual spring high
                         # (seasonal +2.5 m ± 35%, so wet in roughly the top fifth of years); a guess
RAMP_1871_M = 12         # the 1871 map: a short gangway from the warehouse's river wall to the boat (~12 m at its scale)
LON0, LAT0 = -97.13218, 49.88636; K, KY = 111320 * math.cos(math.radians(LAT0)), 111320
to_m = lambda g: affinity.affine_transform(g, [K, 0, 0, KY, -LON0 * K, -LAT0 * KY])
to_ll = lambda g: affinity.affine_transform(g, [1 / K, 0, 0, 1 / KY, LON0, LAT0])
ll = lambda x, y: [round(LON0 + x / K, 7), round(LAT0 + y / KY, 7)]
F = {f['properties'].get('uid', '')[:8]: f for f in json.load(open(os.path.join(DATA, 'pastforward_2026_assessment.geojson')))['features']
     if f['properties'].get('uid', '')[:8] in (UID[:8], RAMP)}
wh = to_m(shape(F[UID[:8]]['geometry']))
# the ramp's centreline: the middle of its narrow neck (the two long sides between the dock and the warehouse)
r = list(to_m(shape(F[RAMP]['geometry'])).exterior.coords)
top = ((r[2][0] + r[3][0]) / 2, (r[2][1] + r[3][1]) / 2); bot = ((r[1][0] + r[4][0]) / 2, (r[1][1] + r[4][1]) / 2)
dx, dy = top[0] - bot[0], top[1] - bot[1]; L = math.hypot(dx, dy)
axis = LineString([bot, (top[0] + dx / L * 60, top[1] + dy / L * 60)])
hits = wh.exterior.intersection(axis)
pts = sorted([(p.x, p.y) for p in getattr(hits, 'geoms', [hits])], key=lambda p: p[1])   # south wall first
doors = [{'at': ll(*p), 'w': DOOR_W, 'h': DOOR_H} for p in pts]
# cupola: square on the centroid, turned to the outline's long side
c = list(wh.minimum_rotated_rectangle.exterior.coords)
e = max(((c[i], c[i + 1]) for i in range(4)), key=lambda s: math.dist(*s)); ang = math.degrees(math.atan2(e[1][1] - e[0][1], e[1][0] - e[0][0]))
ct = wh.centroid; h = CUPOLA_M / 2
cup = affinity.rotate(Polygon([(ct.x - h, ct.y - h), (ct.x + h, ct.y - h), (ct.x + h, ct.y + h), (ct.x - h, ct.y + h)]), ang, origin=ct)
walls = 2 * FLOOR_H
P = json.load(open(os.path.join(DATA, 'building_history.json'))); E = P['buildings'][UID]
E['name'] = 'HBC No. 4 Warehouse'
E['set'].update({'material': 'log', 'born': BORN, 'born_basis': 'Begg, Ten Years in Winnipeg p67: among the 1872 building, "the large steamboat warehouse, near Fort Garry, by the Hudson\'s Bay Co." (Mike: the 1871 map showing it was likely aspirational)', 'born_low': None, 'born_high': None})
mv = MOVE_FT * 0.3048; sx, sy = -dx / L * mv, -dy / L * mv          # toward the river, down the ramp's line
sh = lambda g: affinity.translate(g, sx, sy)
shd = lambda ds: [{**d, 'at': ll((d['at'][0] - LON0) * K + sx, (d['at'][1] - LAT0) * KY + sy)} for d in ds]
house = lambda g, ds, extra: {'floors': 2, 'roof_type': 'gabled', 'roof_height': walls, 'window_grid': True, 'doors': ds, 'geometry': mapping(to_ll(g)), **extra}
tower = lambda g, extra: {'base_floors': 2, 'floors': round((2 * walls + CUPOLA_ABOVE_M) / FLOOR_H, 3), 'roof_type': 'pyramid', 'roof_height': 1.4,
                          'no_windows': True, 'chimney': False, 'geometry': mapping(to_ll(g)), **extra}
first = {'born': BORN, 'died': MOVE, 'floor_above_water_m': FIRST_FLOOR_M, 'died_by': 'moved', 'died_basis': f'moved {MOVE_FT} ft back from the river and raised 13½ ft, 1878 (over one day)'}
moved = {'born': MOVE, 'born_basis': 'moved here 1878 (over one day)', 'construction_months': 0.04}
E['phases'] = [{'phase': 'warehouse, first site', **house(sh(wh), shd(doors), first)}, {'phase': 'cupola, first site', **tower(sh(cup), first)},
               {'phase': 'warehouse, 1878 site', **house(wh, doors, moved)}, {'phase': 'cupola, 1878 site', **tower(cup, moved)}]
E['notes'] = E['notes'].split(' Redrawn from')[0] + (' Redrawn from Mike\'s 1874 photo (tools/hbc_warehouse4.py): 2 storeys of 3×4-pane windows, '
             'a gabled roof as tall as the walls, no dormers, a square cupola on the ridge, big doorways in line with the landing ramp. '
             'Built 1872 (Begg p67; the month a placeholder) 120 ft nearer the river; moved back and up 1878 (day a placeholder).')
# the Steamboat Landing (dock + ramp): from LANDING (May 1872); until the move the dock sits RAMP_1871_M below the first site's river wall,
# its ramp's top on that wall; from the move, the Goad outline (the ramp up to the 1878 site)
rr = to_m(shape(F[RAMP]['geometry'])); ring = list(rr.exterior.coords)[:-1]
ux, uy = -dx / L, -dy / L                                        # down the ramp, toward the river
ramp_len = math.dist(top, bot)
dock_sh = mv - (ramp_len - RAMP_1871_M)                          # the dock moves less than the warehouse: a shorter ramp
early = [(x + ux * (mv if k in (2, 3) else dock_sh), y + uy * (mv if k in (2, 3) else dock_sh)) for k, (x, y) in enumerate(ring)]   # 2, 3 = the neck's top
R = P['buildings'][next(k for k in P['buildings'] if k.startswith(RAMP))]
R['set'] = {**R.get('set', {}), 'born': LANDING, 'born_basis': 'Begg p64: from 10 May 1872 all boats landed at Fort Garry; warehouse 1872 (p67); photo 1874', 'born_high': None}
R['phases'] = [{'phase': 'short ramp to the first warehouse site', 'died': MOVE, 'died_by': 'moved', 'geometry': mapping(to_ll(Polygon(early)))},
               {'phase': 'ramp up to the 1878 site', 'born': MOVE, 'construction_months': 0.04}]
R['notes'] = R.get('notes', '').split(' Landing from 187')[0] + f' Landing from 1872 (tools/hbc_warehouse4.py): a {RAMP_1871_M} m ramp to the first warehouse site until 1878, then the long ramp to the moved warehouse.'
print('ramp', round(ramp_len, 1), 'm → early', RAMP_1871_M, 'm; dock moved', round(dock_sh, 1), 'm riverward')
json.dump(P, open(os.path.join(DATA, 'building_history.json'), 'w'), indent=1, ensure_ascii=False)
print('first site offset', round(sx, 1), round(sy, 1), 'm;', 'doors', doors, 'ridge axis', round(ang, 1), 'cupola floors', E['phases'][1]['floors'])
