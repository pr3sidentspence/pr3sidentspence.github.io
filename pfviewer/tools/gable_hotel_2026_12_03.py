#!/usr/bin/env python3
"""Gable Hotel, NE corner of Portage and Main (Mike 2026-12-03, from the ~1881 photo and a clean crop). One building seen from three sides:
the "GABLE HOTEL" board faces Portage east ("Thistle side": four or five front gables), the vertical "HOTEL" sign is the bevelled corner entrance,
and the boot-and-shoe section faces Main (the boot is probably the Gable's; maybe a separate shop under one fascia — Mike can't tell).
Replaces the 4 old "Gable Hotel" bits (a 128 m² strip, two slivers, and a 7 m² stub) with: a bevelled corner piece, a flat-fronted Main block,
and four 5 m gable wings along Portage. Frontage lines read off the 1880 pieces and the road centrelines (local metres east/north of the Portage & Main
centreline crossing, 49.89553 N, 97.13848 W). All sizes, heights, colours and the dates are GUESSES: born 1872 (placeholder; the Red Saloon of 1868
is at the SW corner, Begg says the old Red Saloon was the Gable by 1879, no outside source found), died 1905-01-01 (placeholder). The 1880 review's Nov 1880 death for the 128 m² piece is not trusted (Mike: the review was about same-building-or-not, not dates;
the ~1881 photo shows the Gable standing). The Goad 1906 pieces under it (Offices, Restaurants, Stable, Electrical Supplies…) are born 1905-01-01 instead of the
procedural 1880 (Mike: not confirmed present until 1905).
Writes data/building_history.json ('remove' on the old pieces) and data/pastforward_2026_additions.geojson (source_file = this tool). Re-runnable."""
import os, json, math, uuid
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'); TAG = 'tools/gable_hotel_2026_12_03.py'
NS = uuid.UUID('4d6a0c9e-1203-4b7f-a5d2-2026120303bb'); LON0, LAT0 = -97.13848, 49.89553
ll = lambda p: [round(LON0 + p[0] / 71500, 7), round(LAT0 + p[1] / 111000, 7)]
add = lambda a, b, k=1: (a[0] + k * b[0], a[1] + k * b[1])
def unit(v): n = math.hypot(*v); return (v[0] / n, v[1] / n)
tm = unit((-0.15, 1.0)); nm = (tm[1], -tm[0])            # along Main (north) / into the lot (east)
tp = unit((1.0, 0.036)); npn = (-tp[1], tp[0])            # along Portage east / into the lot (north)
# corner: Main frontage through (17.2, 15.8), Portage frontage through (20.8, 11.6)
a1, b1, a2, b2 = (17.2, 15.8), tm, (20.8, 11.6), tp
t = ((a2[0] - a1[0]) * b2[1] - (a2[1] - a1[1]) * b2[0]) / (b1[0] * b2[1] - b1[1] * b2[0]); C = add(a1, b1, t)
BV = 3.0; Ca = add(C, tm, BV); Cb = add(C, tp, BV)
bearing = lambda v: round((math.degrees(math.atan2(v[0], v[1])) + 360) % 360)
FACE_MAIN = bearing((-nm[0], -nm[1])); FACE_PORT = bearing((-npn[0], -npn[1])); FACE_BEV = bearing(unit((Ca[0] - Cb[0], Ca[1] - Cb[1]))[::-1] and (-(Ca[1] - Cb[1]), Ca[0] - Cb[0]))
BORN, DIED = '1872-06-01', '1900-01-01'; WALL, TRIM, SHINGLE = '#D2C6AB', '#4A382C', '#6B5A4A'
base = {'names': [[None, 1884.0, 'Gable Hotel'], [1884.0, 1885.0, "Miner's Exchange Hotel"], [1885.0, 1888.0, 'Scott James, real estate'], [1888.0, None, 'Auction house']], 'material': 'wood', 'born': BORN, 'died': DIED, 'wall_color': WALL, 'floor_height': 3.2, 'cohort': 'manual', 'source_file': TAG,
        'born_basis': 'placeholder: Red Saloon (1868, SW corner); Begg says the old Red Saloon was the Gable Hotel by 1879; ~1881 photo',
        'died_basis': 'Henderson\'s directories (Mike 2026-12-03): listed there in 1899, gone in 1900; still standing as the Miner\'s Exchange hotel in 1884 and an auction house in 1888 (Mike 2026-12-03); the ~1881 photo shows it as the Gable; Mike (2026-12-03): the 1-storey brick Goad pieces on the corner are not confirmed present until 1905',
        'footprint_source': f'hand-placed from frontage lines ({TAG})', 'sources': ['Mike 2026-12-03 photos (Gable Hotel, ~1881)', 'City of Winnipeg Archives photo (before 1883)']}
feats = []
def piece(key, pts, props, note):
    u = str(uuid.uuid5(NS, key)); ring = [ll(p) for p in pts]; ring.append(ring[0])
    feats.append({'type': 'Feature', 'geometry': {'type': 'Polygon', 'coordinates': [ring]}, 'properties': {**base, **props, 'uid': u, 'pf_uid': u, 'notes': note}})
# Mike 2026-12-16: the corner is a DOUBLE chamfer, not a single bevel: facets facing WSW and SSW (photo facades W, WSW, SSW, S). Apex P from the two facet bearings.
def _dir(b): r = math.radians(b); return (-math.cos(r), math.sin(r))   # walking Ca -> Cb with the facet's outward normal (sin b, cos b) on the left-hand side
_d1, _d2 = _dir(FACE_MAIN - (FACE_MAIN - FACE_PORT) * 0.25), _dir(FACE_PORT + (FACE_MAIN - FACE_PORT) * 0.25)
_den = _d1[0] * _d2[1] - _d1[1] * _d2[0]; _w = (Cb[0] - Ca[0], Cb[1] - Ca[1]); _a = (_w[0] * _d2[1] - _w[1] * _d2[0]) / _den
P2 = add(Ca, _d1, _a)
mid_bev = ll(P2)
FACE_BEV = bearing((P2[1] - Ca[1], -(P2[0] - Ca[0])))   # the HOTEL sign goes on the WSW facet
D = 5.8   # depth of the lot's strip: the 1880 McPhillips sheet's Gable is a 24.3 x 6.6 m strip along Portage; Steinhoff Harness (4.7 m wide) is a separate strip just north of it
Pe = add(C, tp, D); Pn = add(Pe, npn, D); Wt = add(C, tm, D)   # the corner piece is a D m square at the corner minus the bevel; wings start on its east edge
piece('corner', [Cb, Pe, Pn, Wt, Ca, P2],
      {'name': 'Gable Hotel', 'floors': 2.5, 'parapet': True, 'roof_type': 'flat', 'trim': [{'y': -1.0, 'h': 1.0, 'out': 0.5, 'color': TRIM}],
       'window_arch': [1],   # no modelled door: it straddled the chamfer apex and glitched; the corner photo facades carry the entrance (Mike 2026-12-16)
       'signs': [{'kind': 'cutout', 'shape': 'boot', 'to': '1884-01-01', 'mount': 'out', 'face': FACE_MAIN, 'x': 0.5, 'z': 2.4, 'h': 1.6, 'color': '#2A2118'}]},   # the HOTEL wall sign was dropped: it is baked into the 1880 WSW facade photo (Mike 2026-12-16)
      'Bevelled corner entrance (the vertical HOTEL sign); taller than the rest.')
for i in range(4):
    p0 = add(Pe, tp, 4.4 * i); p1 = add(Pe, tp, 4.4 * (i + 1))
    props = {'name': 'Gable Hotel', 'floors': 2, 'floor_height': 3.0, 'roof_type': 'gabled', 'roof_color': SHINGLE, 'window_arch': [0], 'chimney': i == 2}
    if i == 1: props['signs'] = [{'kind': 'wall_ad', 't': 'GABLE HOTEL.', 'to': '1884-01-01', 'face': FACE_PORT, 'x': [0.02, 0.98], 'y': [0.46, 0.62], 'bg': '#F1ECDD', 'ink': '#2B2420'}, {'kind': 'wall_ad', 't': "MINER'S EXCHANGE", 'from': '1884-01-01', 'to': '1885-01-01', 'face': FACE_PORT, 'x': [0.02, 0.98], 'y': [0.46, 0.62], 'bg': '#F1ECDD', 'ink': '#2B2420'}]
    piece(f'wing{i}', [p0, p1, add(p1, npn, D), add(p0, npn, D)], props, 'One of four 4.4 m wings along Portage east, each with its gable end to the street (the "Thistle side" in the ~1881 photo).')
ap = os.path.join(DATA, 'pastforward_2026_additions.geojson'); AD = json.load(open(ap))
AD['features'] = [f for f in AD['features'] if f['properties'].get('source_file') != TAG] + feats
json.dump(AD, open(ap, 'w'), ensure_ascii=False)
# + McPhillips 1880 pieces mostly (>=45%) inside this footprint (2a4f3886 boarding house, 6c67afa6 Poulin Liquors, 76bb931a Steinhoff Harness): the same buildings as the hand-built ones
OLD = ('17caf3be', 'b64be490', '9c398ea5', '6031a16a')
KEEP = ('2a4f3886', '6c67afa6', '76bb931a')   # separate buildings on the 1880 sheet (boarding house, Poulin, Steinhoff Harness): restore if an earlier run removed them
hp = os.path.join(DATA, 'building_history.json'); HJ = json.load(open(hp)); n = 0
for f in json.load(open(os.path.join(DATA, 'pastforward_2026.geojson')))['features'] + AD['features']:
    u = f['properties'].get('uid', '')
    if u[:8] in OLD:
        e = HJ['buildings'].setdefault(u, {}); e['remove'] = True; n += 1
        e['notes'] = (e.get('notes') or '') + f' Replaced by the hand-built Gable Hotel ({TAG}).' if TAG not in (e.get('notes') or '') else e['notes']
for u, e in HJ['buildings'].items():
    if u[:8] in KEEP and e.pop('remove', None): e['notes'] = (e.get('notes') or '').replace(f' Replaced by the hand-built Gable Hotel ({TAG}).', ''); print('restored', u[:8])
GOAD = ('27422609', '053b8440', '97ae8916', 'cfd5c991', '4a7eb5b5', '5482843e')   # Goad 1906 pieces under the Gable; procedural "present_by_1880"
for f in json.load(open(os.path.join(DATA, 'pastforward_2026.geojson')))['features'] + AD['features']:
    u = f['properties'].get('uid', '')
    if u[:8] in GOAD:
        e = HJ['buildings'].setdefault(u, {}); e['set'] = {**e.get('set', {}), 'born': '1905-01-01', 'born_basis': 'placeholder: Goad 1906 survey; not confirmed present before 1905 (Mike 2026-12-03). The Gable Hotel stood on this ground before.'}
json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
print(len(feats), 'pieces,', n, 'old removed; corner', [round(v, 1) for v in C], 'faces main/port/bevel', FACE_MAIN, FACE_PORT, FACE_BEV)
