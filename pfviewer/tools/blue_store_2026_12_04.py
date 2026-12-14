#!/usr/bin/env python3
"""Blue Store and its northern neighbour (Mike 2026-12-04, two photos). The Blue Store (two BLUE STORE signs) is immediately NORTH and ADJACENT to the
Davis House: that is the 1880-sheet piece 'Chevalier and Co. Dry Goods' a5c73c35 (frontage 8.4 m, depth 15 m, drawn 2.5-storey wood). The photo shows a
brick building with a bracketed cornice and tall narrow windows, so it is made 3-storey brick; name 'Blue Store (Chevalier and Co. Dry Goods)'.
The building next north of it is 'Young and Jackson Dry Goods' 4b1470bd (3-storey brick, 8.8 x 19 m): a tall flat-roofed block with a long side wall
topped by several chimneys and a heavy bracketed cornice block at its Main St corner, tall grouped windows, buff walls.
(An earlier run of this script put the Blue Store on Young and Jackson; this run takes that back.)
GUESSES: wall colours, storey height, sign y-bands and colours, cornice sizes; dates of the Blue Store name and signs unknown (whole life shown).
Writes data/building_history.json (re-runnable)."""
import os, json
hp = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'building_history.json'); HJ = json.load(open(hp))
AD = json.load(open(os.path.join(os.path.dirname(hp), 'pastforward_2026_additions.geojson')))['features']
def uid(pref): u = [f['properties']['uid'] for f in AD if f['properties'].get('uid', '').startswith(pref)]; assert len(u) == 1, (pref, u); return u[0]
NOTE = 'tools/blue_store_2026_12_04.py'
def note(e, t): e['notes'] = (e.get('notes') or '') + ' ' + t + ' (' + NOTE + ')' if NOTE not in (e.get('notes') or '') else e['notes']
YJ, BS = uid('4b1470bd'), uid('a5c73c35')
# take back the earlier run's Blue Store on Young and Jackson
y = HJ['buildings'].setdefault(YJ, {}); y['set'] = {k: v for k, v in y.get('set', {}).items() if k != 'name'}
y.pop('signs', None); y['set'].pop('signs', None); y['notes'] = (y.get('notes') or '').replace(" Blue Store signs per Mike's 2026-12-04 photo; which piece is a guess (tools/blue_store_2026_12_04.py).", '')
# the building north of the Blue Store
y['set'].update({'material': 'brick', 'floors': 3, 'floor_height': 4.0, 'wall_color': '#C8B390', 'parapet': True, 'roof_type': 'flat', 'chimney': True,
    'trim': [{'y': -1.2, 'h': 1.2, 'out': 0.8, 'color': '#8B5A44'}, {'y': -3.0, 'h': 0.25, 'out': 0.25, 'color': '#B49C78'}]})
note(y, 'Look from Mike\'s 2026-12-04 photo of the building north of the Blue Store.')
# the Blue Store
b = HJ['buildings'].setdefault(BS, {})
b['set'] = {**b.get('set', {}), 'name': 'Blue Store (Chevalier and Co. Dry Goods)', 'material': 'brick', 'floors': 3, 'floor_height': 3.8, 'wall_color': '#EDE8DC', 'front_color': '#0A4DFF', 'front_face': 'E',
    'parapet': True, 'roof_type': 'flat', 'trim': [{'y': -1.0, 'h': 1.0, 'out': 0.7, 'color': '#6E4234'}]}
b.pop('signs', None)   # signs render only from set
b['set']['signs'] = [
    {'kind': 'wall_ad', 't': 'BLUE STORE', 'face': 'street', 'x': [0.1, 0.9], 'y': [0.80, 0.93], 'bg': '#EFE8D6', 'ink': '#1F3A6B'},
    {'kind': 'wall_ad', 't': 'BLUE STORE', 'face': 'street', 'x': [0.2, 0.8], 'y': [0.40, 0.50], 'bg': '#EFE8D6', 'ink': '#1F3A6B'}]
note(b, 'Blue Store: two signs in Mike\'s 2026-12-04 photo; immediately north of the Davis House.')
json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False); print('ok', BS[:8], YJ[:8])
