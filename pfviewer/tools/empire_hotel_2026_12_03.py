#!/usr/bin/env python3
"""Cauchon Block / Assiniboine Block / Empire Hotel, 171-181 Main St (SE corner of Main and York) — Mike 2026-12-03 sent photos
and said "this building is a landmark one"; then: all windows arched, darker band between floors 3 and 4, top-edge detail, corner
entrance bevel; the only change from the colour photo is the first-floor pillars (brown).
Goad 1906 footprint 8eecdd8b (L-shaped, 4 storeys) is replaced by a copy with the Main/York corner (its first vertex) cut off 4.5 m each
way — the bevel, with a door — so the original is removed in building_history and the copy lives in additions (source_file = this tool).
Sources: https://www.mhs.mb.ca/docs/sites/empirehotel.shtml, https://www.mhs.mb.ca/docs/pageant/21/cauchonblock.shtml
Built 1882–83 (L. A. Désy; brick, galvanized-iron / pressed-metal front), opened Feb 1883; Cauchon Block to 1895, rebuilt 1896 as the
Assiniboine Block, Empire Hotel from 2 Feb 1905; demolished 1982 (facade rebuilt in the Franco-Manitoban Cultural Centre).
GUESSES: wall colour, storey height, bevel size, trim heights/colours, awning faces/dates, pier counts, died month.
Re-runnable; writes data/building_history.json and data/pastforward_2026_additions.geojson."""
import os, json, math, uuid
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'); TAG = 'tools/empire_hotel_2026_12_03.py'
OLD = '8eecdd8b-e892-4581-acfe-2d8aa79335af'; NEW = str(uuid.uuid5(uuid.UUID('7a2e51d4-1203-4b6e-9c33-2026120301ee'), 'empire hotel'))
SRCS = ['https://www.mhs.mb.ca/docs/sites/empirehotel.shtml', 'https://www.mhs.mb.ca/docs/pageant/21/cauchonblock.shtml', TAG]
orig = [f for f in json.load(open(os.path.join(DATA, 'pastforward_2026.geojson')))['features'] if f['properties'].get('uid') == OLD][0]
ring = orig['geometry']['coordinates'][0][:-1]
MLON, MLAT = 71500, 111000
c, a, b = ring[0], ring[-1], ring[1]   # corner, then the York neighbour (previous vertex) and the Main neighbour (next)
def toward(p, d):
    dx, dy = (p[0] - c[0]) * MLON, (p[1] - c[1]) * MLAT; L = math.hypot(dx, dy)
    return [round(c[0] + dx / L * d / MLON, 7), round(c[1] + dy / L * d / MLAT, 7)]
BV = 4.5; pa, pb = toward(a, BV), toward(b, BV)
newring = [pb] + ring[1:] + [pa]; newring = newring[:]   # …→ York end of bevel (pa) → Main end (pb) closes the ring
newring.append(newring[0])
mid = [round((pa[0] + pb[0]) / 2, 7), round((pa[1] + pb[1]) / 2, 7)]
pier = lambda br, n: {'bearing': br, 'columns': n, 'diameter': 0.8, 'base': 0.3, 'height': 4.0, 'out': 0.5, 'span': [0.03, 0.97], 'color': '#6B4A35'}
aw = lambda face: {'kind': 'awning', 'face': face, 'x': [0.05, 0.95], 'z': 3.6, 'depth': 1.8, 'drop': 0.7, 'color': '#EFEBDF', 'from': '1896-01-01'}
FH = 4.4
props = {k: v for k, v in orig['properties'].items() if k in ('address', 'material')}
props.update({'uid': NEW, 'pf_uid': NEW, 'name': 'Empire Hotel', 'address': '171-181 Main Street', 'born': '1883-02-01', 'died': '1982-06-01',
    'floors': 4, 'floor_height': FH, 'material': 'brick', 'wall_color': '#E4DCC6', 'parapet': True, 'window_arch': [0, 1, 2, 3],
    'names': [[None, 1896.0, 'Cauchon Block'], [1896.0, 1905.0, 'Assiniboine Block'], [1905.0, None, 'Empire Hotel']],
    'born_basis': 'opened Feb 1883 (MHS Manitoba Pageant, Cauchon Block)', 'died_basis': 'demolished 1982 (MHS site page); month a placeholder',
    'signs': [aw(250), aw(340)],
    'portico': [pier(250, 16), pier(340, 12)],   # first-floor piers, dark brown in the colour photo
    'trim': [{'y': 3 * FH - 0.5, 'h': 1.0, 'out': 0.7, 'color': '#8A7B68'},          # dark band between floors 3 and 4
             {'y': -1.3, 'h': 0.9, 'out': 0.8, 'color': '#CFC6AE'},                   # top cornice
             {'y': -0.4, 'h': 0.4, 'out': 0.35, 'color': '#D8D0B8'}],                 # parapet cap / balustrade rail
    'doors': [{'at': mid, 'w': 2.6, 'h': 3.6}],
    'source_file': TAG, 'cohort': 'manual', 'footprint_source': f'Goad 1906 piece {OLD} with the Main/York corner bevelled {BV} m ({TAG})',
    'sources': SRCS, 'notes': 'Landmark (Mike 2026-12-03). L-shaped, 4 storeys over a basement, 156 ft on Main, 120 ft on York; corner entrance on the bevel.'})
feat = {'type': 'Feature', 'geometry': {'type': 'Polygon', 'coordinates': [newring]}, 'properties': props}
ap = os.path.join(DATA, 'pastforward_2026_additions.geojson'); AD = json.load(open(ap))
AD['features'] = [f for f in AD['features'] if f['properties'].get('source_file') != TAG] + [feat]
json.dump(AD, open(ap, 'w'), ensure_ascii=False)
hp = os.path.join(DATA, 'building_history.json'); HJ = json.load(open(hp)); e = HJ['buildings'].setdefault(OLD, {})
e['remove'] = True; e['set'] = {k: v for k, v in e.get('set', {}).items() if k in ()} ; e.pop('set')
e['notes'] = f'Replaced by the bevelled-corner copy in additions ({TAG}).'; e['sources'] = sorted(set(e.get('sources', []) + SRCS))
json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False); print('ok', mid)
