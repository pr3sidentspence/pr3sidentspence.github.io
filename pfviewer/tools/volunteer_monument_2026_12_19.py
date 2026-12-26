#!/usr/bin/env python3
"""Volunteer Monument (Mike 2026-12-19): the 1886 North-West Rebellion memorial in front of the 1886 City Hall, as stacked square prisms that follow the OUTER EDGES of the
monument (stepped plinth, base, arcaded die, corbels, fluted shaft, capital, statue); a dropped photo (uid below, e.g. <uid>-ESE-facia-undated.png) supplies all the detail, and the
viewer's multi-part facade projection (one panel, lower parts show the lower part of the picture) lines the silhouette up with the prisms. Profile measured from Mike's line drawing
(484 px = ~15 m, so ~32 px/m); total height is a guess within sources (a blog says 50 ft; the statue 9 ft).
Position: on the City Hall's centre axis, near Main St's sidewalk (24 m from the centreline; Mike: almost at the sidewalk). Dates: unveiled 28 Sep 1886; stood until the hall's demolition
1962 (moved 1963 to the Manitoba Centennial Centre, not modelled there).
Run AFTER city_hall_pieces/city_hall_stairs:  python3 tools/volunteer_monument_2026_12_19.py"""
import json, math, os, uuid
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'); TAG = 'tools/volunteer_monument_2026_12_19.py'
UID = str(uuid.uuid5(uuid.NAMESPACE_URL, 'pastforward:volunteer-monument-winnipeg'))
loc = lambda lo, la: ((lo + 97.13848) * 71500, (la - 49.89553) * 111000); inv = lambda x, y: [x / 71500 - 97.13848, y / 111000 + 49.89553]
box0 = [x for x in json.load(open(os.path.join(D, 'pastforward_2026_assessment.geojson')))['features'] if x['properties'].get('uid') == 'e5129cb0-5482-41c9-9bb5-33071a64a461'][0]
P = [loc(*c) for c in box0['geometry']['coordinates'][0][:4]]
e = [(P[(i + 1) % 4][0] - P[i][0], P[(i + 1) % 4][1] - P[i][1]) for i in range(4)]
a, b = (0, 1) if math.hypot(*e[0]) < math.hypot(*e[1]) else (1, 0)
dv = (e[a][0] / math.hypot(*e[a]), e[a][1] / math.hypot(*e[a])); sv = (e[b][0] / math.hypot(*e[b]), e[b][1] / math.hypot(*e[b])); depth = math.hypot(*e[a])
cx = sum(p[0] for p in P) / 4; cy = sum(p[1] for p in P) / 4
if (-80.8 - cx) * dv[0] + (424.4 - cy) * dv[1] < 0: dv = (-dv[0], -dv[1])
o = (-dv[0], -dv[1]); F = (cx + dv[0] * depth / 2, cy + dv[1] * depth / 2)
# Mike: "more centered to the centre of city hall ... almost at the Main street sidewalk": the axis runs through the centroid of the central block (e2cb5051) along the hall's front
# normal (o); the monument stands where that axis is SIDEWALK m from Main St's centreline (the modern centreline segment (-35.2,370.5)-(-3.9,427.6); the old street was ~40 m wide).
SIDEWALK = 24.0
hc = [x for x in json.load(open(os.path.join(D, 'pastforward_2026_assessment.geojson')))['features'] if x['properties'].get('uid') == 'e2cb5051-8c91-4646-a6bf-6ded92a38bc3'][0]
hr = [loc(*c) for c in hc['geometry']['coordinates'][0][:-1]]; HC = (sum(p[0] for p in hr) / len(hr), sum(p[1] for p in hr) / len(hr))
M0, M1 = (-35.2, 370.5), (-3.9, 427.6); ml = math.hypot(M1[0] - M0[0], M1[1] - M0[1]); mn = ((M1[1] - M0[1]) / ml, -(M1[0] - M0[0]) / ml)   # unit normal of Main
dist = lambda t: abs((HC[0] + o[0] * t - M0[0]) * mn[0] + (HC[1] + o[1] * t - M0[1]) * mn[1])
t = 0.0
while dist(t) > SIDEWALK and t < 120: t += 0.05
C = (HC[0] + o[0] * t, HC[1] + o[1] * t)
PX = 484 / 15.0                                        # drawing px per metre
# (name, width m, top height m) from the drawing (y px from the top: 492 = ground)
SEC = [('plinth step 1', 4.6, 0.37), ('plinth step 2', 3.8, 0.93), ('base', 3.1, 1.76), ('die with arcade', 2.35, 4.55), ('corbel stage 1', 1.5, 5.6), ('corbel stage 2', 0.93, 6.4),
       ('fluted shaft', 0.85, 11.6), ('capital', 1.2, 12.2), ('statue plinth', 0.6, 12.5), ('statue', 0.8, 15.0)]
# Mike 2026-12-19: his cut-out photo is the truth (google: 15.2 m tall). Sections break where he marked them on the photo (y px of his 1795x2000 markup: ground 1933, top 186 = 15.2 m),
# each section is a prism standing ON the ones below (props.raise_m = its bottom, floor_height = its height; viewer support for raise_m), with the width of the photo's silhouette in that
# height range (max over the range), so overhangs (capital, cornices) are real. The shaft is a 16-sided prism (a cylinder), the rest square.
HEIGHT = 15.2
BREAKS = [1933, 1858, 1818, 1780, 1727, 1688, 1487, 1399, 1324, 1272, 1229, 580, 503, 311, 230, 186]      # y px, bottom to top
SHAFT = 11          # index of the section (between BREAKS[10] and BREAKS[11]) that is the fluted shaft
PXM = (1933 - 186) / HEIGHT
IMG = os.path.join(D, '..', 'images', '80f6e55e-8b16-5c5f-bd84-eb7cdd404de8-ESE-facia-1892-08-01.png')
from PIL import Image; import numpy as np
m = np.array(Image.open(IMG).convert('RGBA'))[..., 3] > 40; ys, xs = np.where(m); m = m[ys.min():ys.max() + 1]; ppm = m.shape[0] / HEIGHT
rowW = np.array([(np.where(r)[0].max() - np.where(r)[0].min() + 1) if r.any() else 0 for r in m])[::-1] / ppm      # index 0 = ground
SEC = []
for k in range(len(BREAKS) - 1):
    b, t = (1933 - BREAKS[k]) / PXM, (1933 - BREAKS[k + 1]) / PXM
    w = float(rowW[int(b * ppm):max(int(b * ppm) + 1, int(t * ppm))].max())
    SEC.append((f'section {k + 1}' + (' (shaft)' if k == SHAFT - 1 else ''), round(max(w, 0.25), 2), round(b, 3), round(t, 3), k == SHAFT - 1))
def ring(w, cyl=False):
    if cyl: sq = [(w / 2 * math.cos(2 * math.pi * k / 16), w / 2 * math.sin(2 * math.pi * k / 16)) for k in range(16)]
    else: sq = [(-w / 2, -w / 2), (w / 2, -w / 2), (w / 2, w / 2), (-w / 2, w / 2)]
    pts = [(C[0] + sv[0] * s + o[0] * t, C[1] + sv[1] * s + o[1] * t) for s, t in sq]; pts.append(pts[0])
    return {'type': 'Polygon', 'coordinates': [[inv(*p) for p in pts]]}
phases = [{'phase': 'Volunteer Monument: ' + n, 'floors': 1, 'floor_height': round(t - bt, 3), 'raise_m': round(max(bt, 0.001), 3), 'no_windows': True, 'geometry': ring(w, cy), 'roof_type': 'flat'} for n, w, bt, t, cy in SEC]

SRC = ['https://mhs.mb.ca/docs/sites/volunteermonument.shtml']
props = {'uid': UID, 'pf_uid': UID, 'name': 'Volunteer Monument', 'material': 'stone', 'wall_color': 'tyndall', 'floors': 1, 'floor_height': SEC[0][3], 'roof_type': 'flat', 'chimney': False, 'no_windows': True, 'raise_m': 0.001,
         'born': '1886-09-28', 'born_basis': 'unveiled 28 Sep 1886', 'died': '1962-07-01', 'died_basis': 'stood in front of City Hall until its 1962 demolition (moved 1963 to the Manitoba Centennial Centre)',
         'date_precision': {'born': 'day', 'died': 'year'}, 'cohort': 'manual', 'source_file': TAG,
         'footprint_source': "Mike 2026-12-19: outer-edge prisms from his line drawing; on City Hall's centre axis near the Main St sidewalk; height ~15 m (guess)"}
path = os.path.join(D, 'pastforward_2026_additions.geojson'); A = json.load(open(path))
A['features'] = [f for f in A['features'] if f['properties'].get('source_file') != TAG] + [{'type': 'Feature', 'geometry': ring(SEC[0][1]), 'properties': props}]
json.dump(A, open(path, 'w'), ensure_ascii=False)
hp = os.path.join(D, 'building_history.json'); HJ = json.load(open(hp))
HJ['buildings'][UID] = {'name': 'Volunteer Monument', 'phases': phases, 'sources': SRC, 'notes': 'Outer-edge model for a projected photo (tools/volunteer_monument_2026_12_19.py). Name photos ' + UID + '-<FACE>-facia-undated.png'}
HJ['buildings']['ce5d531e-ad90-4b24-8001-f2582790f327'] = {'name': 'Volunteer Monument stand-in (1880 shed)', 'remove': True, 'notes': 'Mike 2026-12-19: replaced by the Volunteer Monument (tools/volunteer_monument_2026_12_19.py)'}
json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
print(UID, len(phases), 'parts; centre local m', [round(v, 1) for v in C])
