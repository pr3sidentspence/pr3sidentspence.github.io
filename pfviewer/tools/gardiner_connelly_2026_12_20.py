#!/usr/bin/env python3
"""Gardiner & Connelly Undertakers building, 3eaf6a74 (Mike 2026-12-20): the Goad 1906 digitization missed its 1-storey back room (human error). Measured from Mike's two crops
(1895-1905 topmost patch / 1906 sheet; coloured green = 2 floors, red = 1 floor; scale from the building's own 22.1 m length, front at the top of the crops):
  * 2-floor body (whole life): a full-width front block 10.3 m deep, then a north strip (3.0 m wide) back to t -167.8 (the digitized outline's rear end);
  * 1-floor room on the south side, behind the front block: to about 1905 only 4.6 m long; from about 1905 14.4 m long, past the body's rear to t -164.6 (the old digitization's small rear jog).
Frame: s along Main (north +), t across (east +, so the Main St front is the most negative t); building s 331.9 (against the north bay of a6f361ca) .. 337.8; front t -189.9.
The 1905 date is the same placeholder as the lot next door (between the c.1903 patch and the 1906 sheet); hover name 'Restaurant' from 1905 (1906 sheet 'Rest.') is a guess too.
Run:  ~/.venvs/pfgis/bin/python tools/gardiner_connelly_2026_12_20.py"""
import json, math, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
U = '3eaf6a74-f587-4ca0-b700-2c5325ddfad2'
ux, uy = math.sin(math.radians(29)), math.cos(math.radians(29)); vx, vy = uy, -ux
def ring(pts):
    out = []
    for s, t in pts + [pts[0]]:
        x, y = s * ux + t * vx, s * uy + t * vy; out.append([x / 71500 - 97.13848, y / 111000 + 49.89553])
    return {'type': 'Polygon', 'coordinates': [out]}
S0, SM, S1, TF, TB, TR = 331.9, 334.8, 337.8, -189.9, -167.8, -164.6
TS = TF + 10.3                       # where the south room begins (behind the full-width front block)
body = [(S0, TF), (S1, TF), (S1, TB), (SM, TB), (SM, TS), (S0, TS)]     # L: front block + north strip
SW = '1905-01-01'
hp = os.path.join(D, 'building_history.json'); HJ = json.load(open(hp)); e = HJ['buildings'][U]
e['phases'] = [
    {'phase': '2-floor body (front block + north strip)', 'floors': 2, 'geometry': ring(body)},
    {'phase': '1-floor back room, short (to about 1905)', 'floors': 1, 'material': 'wood', 'died': SW, 'geometry': ring([(S0, TS), (SM, TS), (SM, TS + 4.6), (S0, TS + 4.6)])},
    {'phase': '1-floor back room, extended past the body (from about 1905)', 'floors': 1, 'material': 'wood', 'born': SW, 'construction_months': 1, 'geometry': ring([(S0, TS), (SM, TS), (SM, TR), (S0, TR)])}]
e.setdefault('set', {})['names'] = [[None, 1899, 'Gardiner & Connelly, Undertakers'], [1899, 1905, None], [1905, None, 'Restaurant']]
n = ('Mike 2026-12-20: footprint rebuilt from the Goad 1895-1905 patch and 1906 sheets (the 1906 digitization missed the 1-storey back room): 2-floor body + a 1-floor south back room, '
     'short until about 1905, then extended past the body; brick facade on the 2-floor sections from 1906; Restaurant from about 1905 (guess) (tools/gardiner_connelly_2026_12_20.py).')
if n not in (e.get('notes') or ''): e['notes'] = ((e.get('notes') or '') + ' ' + n).strip()
json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False); print('3 phases on', U[:8])
