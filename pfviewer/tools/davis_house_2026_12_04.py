#!/usr/bin/env python3
"""Davis House look, from Mike's 2026-12-04 photo: two-storey cream clapboard, tall narrow plain windows, a big pitched roof with two chimneys, a projecting
eave cornice, a pale ground-floor porch on posts at the right, and a white 'DAVIS HOUSE.' board standing above the eave (shown from Sept 1870, when
Davis renamed it). The pipe (tobacconist) cut-out in the photo belongs to the NEIGHBOUR's awning, not the Davis House: none is placed here.
GUESSES: wall/roof colours, storey height, porch size, sign extent, which face (bearing 81 = the short east side toward Main, from the footprint).
Writes data/building_history.json (re-runnable; adds to tools/emmerling_hotel_2026_12_03.py's set)."""
import os, json
hp = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'building_history.json'); HJ = json.load(open(hp))
MAIN, WALL = '1a752556-b8fa-4e4a-9b11-b0badcffe966', '#DDD0AE'
for u in (MAIN, '68ef8a84-352d-4689-b518-029c48ad7217', 'f037cc10-636a-4477-9499-7a4089ed59e9'):
    e = HJ['buildings'].setdefault(u, {}); e['set'] = {**e.get('set', {}), 'wall_color': WALL}
e = HJ['buildings'][MAIN]
e['set'].update({'floors': 2, 'floor_height': 3.4, 'roof_type': 'gabled', 'roof_color': '#807260', 'chimney': True,
    'trim': [{'y': -0.45, 'h': 0.4, 'out': 0.45, 'color': '#CFC3A3'}],
    'portico': {'bearing': 81, 'columns': 3, 'diameter': 0.25, 'base': 0.2, 'span': [0.55, 0.98], 'out': 1.6, 'height': 3.2, 'color': '#E9E2CE'}})
e.pop('signs', None)   # signs only render from set (an earlier run put them at the top level, where nothing reads them)
e['set']['signs'] = [s for s in e['set'].get('signs', []) if s.get('t') != 'DAVIS HOUSE.'] + [
    {'kind': 'wall_ad', 't': 'DAVIS HOUSE.', 'from': '1870-09-01', 'face': 'street', 'x': [0.03, 0.97], 'topM': [0.1, -1.8], 'bg': '#EFE8D6', 'ink': '#2B2420'}]
e['notes'] = (e.get('notes') or '') + ' Look from Mike\'s 2026-12-04 photo (tools/davis_house_2026_12_04.py).' if 'davis_house_2026' not in (e.get('notes') or '') else e['notes']
json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False); print('ok')
