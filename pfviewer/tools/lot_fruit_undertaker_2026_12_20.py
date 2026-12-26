#!/usr/bin/env python3
"""Fruit Store + Undertaker lot on Main (Mike 2026-12-20, from his 1892 strip photo, the McPhillips 1880 sheet and the Goad 1895-1905 / 1906 sheets).
  * Two 2-storey wood buildings (McPhillips "2 W.X") stood on the two halves of the Goad 1906 lot a6f361ca until the 3-storey brick pair was built: north / green = cc106eae
    (Flour and Feed, 7 m front), south / red = 96736122 (the A.C. Macpherson & Co. fruit store in the 1892 photo, 9 m front). They were dying in 1885 only by a procedural rule.
    Now: phase 1 = the McPhillips footprint to 1885-07-28 (unchanged), phase 2 = the lot half, flush to the Main St lot line and back to the lot's rear, 1885-07-28 -> 1905-01-01.
  * a6f361ca (the 3-storey "Wholesale Fruit / Undertakers' Rooms / Offices" pair, one polygon) is born 1905-01-01: the 1895-1905 Goad's topmost patch (c.1903, the Iroquois Hotel patch) still
    shows the two small buildings; the 1906 sheet shows the pair.  (Placeholder date between those; real date unknown.)
  * The Macpherson signs (placed on a placeholder in batch 16, removed 2026-12-20) go on the south building; the 1881 land-agents sign on it ends 1892-01-01 (guess).
Run:  ~/.venvs/pfgis/bin/python tools/lot_fruit_undertaker_2026_12_20.py   (after the batch tools)"""
import json, math, os
from shapely.geometry import shape, box, mapping, Polygon
from shapely import transform
import numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
LOT, N, S = 'a6f361ca-0480-4c9e-a012-6d07be73bd25', 'cc106eae-e34e-4699-96f9-b66e577d385c', '96736122-dc3c-4cb4-9dab-21f54a89415b'
ux, uy = math.sin(math.radians(29)), math.cos(math.radians(29)); vx, vy = uy, -ux       # s along Main (north), t across (+ = street side)
loc = lambda a: np.column_stack(((a[:, 0] + 97.13848) * 71500, (a[:, 1] - 49.89553) * 111000))
inv = lambda a: np.column_stack((a[:, 0] / 71500 - 97.13848, a[:, 1] / 111000 + 49.89553))
st = lambda a: np.column_stack((a[:, 0] * ux + a[:, 1] * uy, a[:, 0] * vx + a[:, 1] * vy))
xy = lambda a: np.column_stack((a[:, 0] * ux + a[:, 1] * vx, a[:, 0] * uy + a[:, 1] * vy))
lot = [f for f in json.load(open(os.path.join(D, 'pastforward_2026_assessment.geojson')))['features'] if f['properties'].get('uid') == LOT][0]
lot_st = transform(shape(lot['geometry']), lambda a: st(loc(a)))
s0, s1, SPLIT = lot_st.bounds[0], lot_st.bounds[2], 324.85
def half(a, b): return mapping(transform(lot_st.intersection(box(a, -1e4, b, 1e4)), lambda p: inv(xy(p))))
GEOM = {N: half(SPLIT, s1 + 1), S: half(s0 - 1, SPLIT)}
DIED1 = '1885-07-28'; BORN3 = '1905-01-01'
hp = os.path.join(D, 'building_history.json'); HJ = json.load(open(hp)); H = HJ['buildings']
for u, tag in ((N, 'north (green) half'), (S, 'south (red, Macpherson fruit store) half')):
    e = H.setdefault(u, {})
    e['phases'] = [{'phase': '1880 footprint (McPhillips 2 W.X)', 'died': DIED1},
                   {'phase': f'to the Main St lot line, {tag} of the later Goad lot', 'born': DIED1, 'died': BORN3, 'geometry': GEOM[u], 'floors': 2, 'material': 'wood', 'roof_type': 'flat',
                    'footprint_source': 'Goad 1906 lot a6f361ca split at the McPhillips party line (s=324.85 m along Main); front flush with the lot line (Mike 2026-12-20)',
                    'died_basis': 'the 3-storey brick pair a6f361ca replaced it (placeholder date; between the c.1903 Goad patch and the 1906 sheet)'}]
    n = f'Mike 2026-12-20: the 1892 strip photo shows two buildings on this lot ({tag}); McPhillips 1880: 2 W.X; kept to 1905 (tools/lot_fruit_undertaker_2026_12_20.py).'
    if n not in (e.get('notes') or ''): e['notes'] = ((e.get('notes') or '') + ' ' + n).strip()
sg = lambda t, **k: {'kind': 'wall_ad', 't': t, 'face': 'street', 'bg': '#1A1917', 'ink': '#F2F0EA', 'src': 'b16', 'from': '1892-01-01', 'to': '1894-01-01', **k}
es = H[S].setdefault('set', {}); old = [x for x in es.get('signs', []) if x.get('src') != 'b16']
for x in old:
    if 'FONSECA' in x.get('t', '') and not x.get('to'): x['to'] = '1892-01-01'
es['signs'] = old + [sg('WHOLE FRUITS\nSALE NUTS', topM=[0.1, -1.9]), sg('A.C. MACPHERSON & CO.', y=[0.46, 0.56])]
e3 = H[LOT].setdefault('set', {}); e3.update({'born': BORN3, 'born_basis': 'between the 1895-1905 Goad topmost patch (c.1903: the Iroquois patch still shows the two small buildings) and the 1906 sheet (Mike 2026-12-20); month a placeholder',
                                            'date_precision': {**e3.get('date_precision', {}), 'born': 'year'}})
H[LOT]['notes'] = (H[LOT].get('notes') or '') + ' Mike 2026-12-20: born 1905 (not 1892): the photo shows two 2-storey buildings here, which stood until about then.'
json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
for u in (N, S):
    g = transform(shape(GEOM[u]), lambda a: loc(a)); print(u[:8], round(g.area), 'm2')
