#!/usr/bin/env python3
"""City Hall (the 1886 "Gingerbread" hall), Mike 2026-12-19: de6e0ff3 (4 floors, 8 polygons) and 01466c2f (3 floors, 5 polygons) were MultiPolygons, and the facade
code only reads a feature's first polygon, so a photo could only land on one piece. Now ONE building (uid de6e0ff3, so facade images are named for it) made of phases,
one per polygon, each with its own footprint and floor count (A pieces ~3.8 floors = 53 ft, B pieces 3.6; tower tops added as extra phases flagged no_facade from the 1885 elevation); 01466c2f is removed. The viewer lets a labelled photo cover every part's wall
facing that way (one panel across the whole frontage, lower parts show the lower part of the picture). The B pieces take the A pieces' red wall colour + stripes.
Re-runnable (run after tools/city_halls.py):  python3 tools/city_hall_pieces_2026_12_19.py"""
import json, os
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
A_UID, B_UID = 'de6e0ff3-7cb8-4be4-9c90-40a86a33b032', '01466c2f-b7e2-44a2-9338-37dcd0e39199'
geo = {}
for f in json.load(open(os.path.join(DATA, 'pastforward_2026_assessment.geojson')))['features']:
    u = f['properties'].get('uid')
    if u in (A_UID, B_UID): geo[u] = (f['geometry'], f['properties'].get('floors'))
hp = os.path.join(DATA, 'building_history.json'); HJ = json.load(open(hp)); H = HJ['buildings']
# Heights from Mike's 1885 "Civic Offices, Winnipeg Man" FRONT ELEVATION (scale marks in ft; ~12.5 px/ft): main eaves ~53 ft; corner towers: hip roof to 61 ft,
# open lantern to 67.5, dome drum to 71, dome to 78, finial lantern + cross to 84 ft; central tower: hip roof to ~71 ft, shaft + drum to 98, dome to 110,
# gallery + lantern to 116, spire to ~128 ft (129 at the cross). FT = metres per ft; floors are metres / FLOOR_H (4.2).
FT, FH = 0.3048, 4.2
CORNERS, CENTRE = {1, 3, 6, 8}, 7        # A-piece numbers: the four corner towers (SW A1, NW A3, SE A6, NE A8) and the front-centre piece under the clock tower
def shrink(ring, k):
    n = len(ring) - 1; cx = sum(x for x, y in ring[:-1]) / n; cy = sum(y for x, y in ring[:-1]) / n
    return [[cx + (x - cx) * k, cy + (y - cy) * k] for x, y in ring]
def top(name, ring, k, wall_ft, roof, roof_ft):
    return {'phase': name, 'floors': round(wall_ft * FT / FH, 3), 'geometry': {'type': 'Polygon', 'coordinates': [shrink(ring, k)]}, 'roof_type': roof, 'roof_height': round(roof_ft * FT, 2),
            'roof_color': 'slate', 'no_facade': True}
phases = []
for u, tag in ((A_UID, 'A'), (B_UID, 'B')):
    g, fl = geo[u]; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    for i, p in enumerate(polys):
        n = i + 1; ring = p[0]
        ph = {'phase': f'City Hall piece {tag}{n}', 'floors': round(53 * FT / FH, 3) if tag == 'A' else 3.6, 'geometry': {'type': 'Polygon', 'coordinates': p}}
        if tag == 'A' and n in CORNERS: ph.update(roof_type='hipped', roof_height=round(8 * FT, 2), roof_color='slate')
        if tag == 'A' and n == CENTRE: ph.update(roof_type='hipped', roof_height=round(18 * FT, 2), roof_color='slate')
        phases.append(ph)
        if tag == 'A' and n in CORNERS:
            phases.append(top(f'City Hall corner tower A{n}: dome', ring, 0.65, 71, 'dome', 7))
            phases.append(top(f'City Hall corner tower A{n}: finial', ring, 0.2, 78, 'pyramid', 6))
        if tag == 'A' and n == CENTRE:
            phases.append(top('City Hall clock tower: drum and dome', ring, 0.75, 98, 'dome', 12))
            phases.append(top('City Hall clock tower: lantern and spire', ring, 0.3, 116, 'pyramid', 12))
e = H[A_UID]; e['phases'] = phases
note = 'Mike 2026-12-19: merged with 01466c2f (its 5 pieces are phases here) so one facade photo can span the whole frontage; ' + str(len(phases)) + ' pieces (tools/city_hall_pieces_2026_12_19.py).'
if note not in (e.get('notes') or ''): e['notes'] = ((e.get('notes') or '') + ' ' + note).strip()
H[B_UID]['remove'] = True
json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False); print(len(phases), 'phases on', A_UID[:8], '; 01466c2f removed')
