#!/usr/bin/env python3
"""Andrew McDermot's warehouse (Red River frame / log), his river lot just north of Fort Garry — Mike 2026-12-03, from Hime's 1858 photo
("three distinct Red River frame sections with separate rooflines, staggered eaves, varying window/door heights"), at 49.8956402, -97.1340608.
Built c. 1824–25 (McDermot left the HBC in 1824 and set up as an independent merchant), extended in phases through the 1830s–1850s, burned 1872.
Three pieces side by side along a long axis at bearing 340° (parallel to Main St / the river; the front faces the river, east), with a thatched roof
(dark straw), a few small windows, a door each, and Hime's dugout canoe lying in front of the middle section.
GUESSES: section lengths/depths, the 1830s/1840s dates of the second and third sections (Mike's text: "1830s–1850s"), the fire month, the axis
bearing and the canoe's spot, wall/roof colours. Re-runnable; writes data/pastforward_2026_additions.geojson (source_file = this tool)."""
import os, json, math, uuid
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'); TAG = 'tools/mcdermot_warehouse_2026_12_03.py'
NS = uuid.UUID('9b3c1e72-1203-4f0a-8d21-2026120302aa')
LAT0, LON0 = 49.895640216265484, -97.13406083740806; MLON, MLAT = 71500, 111000
AX = math.radians(340); U = (math.sin(AX), math.cos(AX)); E = (U[1], -U[0])   # U along the building (bearing 340°), E its east-facing normal (bearing 70°)
ll = lambda u, v: [round(LON0 + (u * U[0] + v * E[0]) / MLON, 7), round(LAT0 + (u * U[1] + v * E[1]) / MLAT, 7)]
SRC = 'Mike 2026-12-03 (Hime 1858 photo, McDermot warehouse)'
secs = [('A', -19, -6, 4.0, 3.0, '1825-06-01', 'c. 1824–25 (McDermot began trading independently in 1824); month a placeholder'),
        ('B', -6, 5, 4.4, 3.5, '1835-06-01', 'GUESS: phased expansion through the 1830s–1850s'),
        ('C', 5, 19, 4.0, 3.1, '1845-06-01', 'GUESS: phased expansion through the 1830s–1850s')]
feats = []
for k, u0, u1, hd, fh, born, bb in secs:
    ring = [ll(u0, -hd), ll(u1, -hd), ll(u1, hd), ll(u0, hd)]; ring.append(ring[0])   # depth 2×hd
    mid = (u0 + u1) / 2
    p = {'name': "McDermot's warehouse", 'material': 'log', 'floors': 1, 'floor_height': fh, 'roof_type': 'gable', 'roof_color': '#6E6244', 'wall_color': '#B5A88F',
         'chimney': False, 'born': born, 'died': '1872-06-01', 'born_basis': bb, 'died_basis': 'burned 1872 (month a placeholder)',
         'window_sides': {'east': {'floors': [0], 'columns': [0.2, 0.75]}, 'west': {'floors': [0], 'columns': [0.5]}, 'north': {'floors': []}, 'south': {'floors': []}},
         'doors': [{'at': ll(mid - 1.5, hd), 'w': 1.1, 'h': 2.0}],
         'sources': [SRC], 'source_file': TAG, 'cohort': 'manual', 'footprint_source': f'hand-placed ({TAG})',
         'notes': 'One of three Red River frame sections in a row (Hime 1858). Sizes, section dates and axis are guesses.'}
    if k == 'B': p['canoe'] = {'at': ll(-2.5, hd + 3.8), 'bearing': 340, 'length': 4.2, 'beam': 0.75, 'h': 0.42, 'color': '#6A5A48', 'inner': '#3C2F22'}
    u = str(uuid.uuid5(NS, k)); p.update({'uid': u, 'pf_uid': u})
    feats.append({'type': 'Feature', 'geometry': {'type': 'Polygon', 'coordinates': [ring]}, 'properties': p})
ap = os.path.join(DATA, 'pastforward_2026_additions.geojson'); AD = json.load(open(ap))
AD['features'] = [f for f in AD['features'] if f['properties'].get('source_file') != TAG] + feats
json.dump(AD, open(ap, 'w'), ensure_ascii=False); print(len(feats), 'pieces')
