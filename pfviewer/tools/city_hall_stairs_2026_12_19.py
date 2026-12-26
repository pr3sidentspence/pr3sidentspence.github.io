#!/usr/bin/env python3
"""City Hall front steps, Mike 2026-12-19: the small 1-floor box e5129cb0 in front of the centre piece becomes the double stair (entrance landing, parallel flights, side landings, street flights), each part a phase. Re-runnable: python3 tools/city_hall_stairs_2026_12_19.py"""
import json, math, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
U = 'e5129cb0-5482-41c9-9bb5-33071a64a461'; CTR = (-80.8, 424.4)     # centre of the front-centre piece A7 (local m)
N, TOP, FH = 8, 2.6, 4.2
f = [x for x in json.load(open(os.path.join(D, 'pastforward_2026_assessment.geojson')))['features'] if x['properties'].get('uid') == U][0]
loc = lambda lo, la: ((lo + 97.13848) * 71500, (la - 49.89553) * 111000)
inv = lambda x, y: [x / 71500 - 97.13848, y / 111000 + 49.89553]
P = [loc(*c) for c in f['geometry']['coordinates'][0][:4]]
e = [(P[(i + 1) % 4][0] - P[i][0], P[(i + 1) % 4][1] - P[i][1]) for i in range(4)]
l0, l1 = math.hypot(*e[0]), math.hypot(*e[1])
a, b = (0, 1) if l0 < l1 else (1, 0)             # a = a short edge direction = the depth axis (stairs run out from the building along it)
dv = (e[a][0] / math.hypot(*e[a]), e[a][1] / math.hypot(*e[a])); depth = math.hypot(*e[a])
sv = (e[b][0] / math.hypot(*e[b]), e[b][1] / math.hypot(*e[b])); width = math.hypot(*e[b])
cx = sum(p[0] for p in P) / 4; cy = sum(p[1] for p in P) / 4
if (CTR[0] - cx) * dv[0] + (CTR[1] - cy) * dv[1] < 0: dv = (-dv[0], -dv[1])      # dv points toward the building
# Double stair from Mike's isolated front view (2026-12-19), proportions from the 1885 elevation (~52 ft = 15.8 m overall, landing ~8.2 ft, side landings ~4 ft).
# p(s,t): s across the front (0 = centre), t outward from the building face. Entrance landing (green), parallel flights (blue) down to side landings (purple),
# perpendicular flights (red) down to the street. Heights in metres above ground; each part is a disjoint box (phase).
F = (cx + dv[0] * depth / 2, cy + dv[1] * depth / 2); o = (-dv[0], -dv[1])
H_TOP, H_MID, T0, T1 = 4.5, 1.25, 1.8, 4.6        # central landing height (Mike: was 2.5, "almost double"), side-landing height, depth of the entrance block, end of the street flights
SL, SI, SO = 2.4, 5.3, 7.1                        # central landing half-width; inner / outer edge of the side landings + street flights (side landings are only as wide as the street flights)
WT, WH = 0.25, 0.9                                # balustrade-wall thickness and height above the tread (walls receive the balustrade part of the photo)
phases = []
def box(name, s0, s1, t0, t1, h):
    ring = [(F[0] + sv[0] * s + o[0] * t, F[1] + sv[1] * s + o[1] * t) for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))]; ring.append(ring[0])
    phases.append({'phase': 'City Hall front steps: ' + name, 'floors': round(h / FH, 4), 'geometry': {'type': 'Polygon', 'coordinates': [[inv(*p) for p in ring]]},
                   'roof_type': 'flat', 'wall_color': 'tyndall', 'wall_stripes': None, 'chimney': False})
# balustrade walls only where open (east/front side of the landing and parallel flights; the centre-facing side of the street flights), none against the building or on the outer sides
box('entrance landing', -SL, SL, 0, T0 - WT, H_TOP); box('entrance landing balustrade wall', -SL, SL, T0 - WT, T0, H_TOP + WH)
NB, NR = 11, 7
for sg, side in ((-1, 'S'), (1, 'N')):            # s sign is arbitrary: both sides are mirror images
    for k in range(NB):                           # parallel flight: k=0 at the side landing (lowest) … top meets the entrance landing
        a, b = SI - (SI - SL) * k / NB, SI - (SI - SL) * (k + 1) / NB
        h = H_MID + (H_TOP - H_MID) * (k + 1) / NB
        box(f'{side} parallel flight tread {k + 1}', sg * b, sg * a, 0, T0 - WT, h); box(f'{side} parallel flight tread {k + 1} balustrade wall', sg * b, sg * a, T0 - WT, T0, h + WH)
    box(f'{side} side landing', sg * SO, sg * SI, 0, T0, H_MID)
    for k in range(NR):                           # street flight: k=0 next to the landing (highest) … outermost lowest
        a, b = T0 + (T1 - T0) * k / NR, T0 + (T1 - T0) * (k + 1) / NR
        h = H_MID * (NR - 1 - k) / NR + 0.18
        box(f'{side} street flight tread {NR - k}', sg * SO, sg * (SI + WT), a, b, h); box(f'{side} street flight tread {NR - k} balustrade wall', sg * (SI + WT), sg * SI, a, b, h + WH)
hp = os.path.join(D, 'building_history.json'); HJ = json.load(open(hp)); B = HJ['buildings']
A = B['de6e0ff3-7cb8-4be4-9c90-40a86a33b032']      # the stair is part of City Hall proper, so facade photos project onto it too (run AFTER city_hall_pieces_2026_12_19.py)
A['phases'] = [q for q in A['phases'] if not q['phase'].startswith('City Hall front steps')] + phases
B[U]['remove'] = True; B[U].pop('phases', None)
note = 'Mike 2026-12-19: front double stair = phases of this building (was e5129cb0; tools/city_hall_stairs_2026_12_19.py, run after city_hall_pieces).'
if note not in A.get('notes', ''): A['notes'] = (A.get('notes', '') + ' ' + note).strip()
json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False); print(len(phases), 'stair parts merged into City Hall; e5129cb0 removed')
