#!/usr/bin/env python3
"""Emmerling Hotel → Davis House, Main St south of Higgins' store (Mike 2026-12-03: "on the map there is a hotel complex south of Higgins' store
but it's not in pfviewer"). The 1880-sheet pieces named Davis House (3 pieces, review_2026_11_10) were born 1880 by the sheet rule, so nothing showed in 1869–80.
Begg 1879 (facts 24, 32, 122): Emmerling built a hotel on the Main road in 1869 (the part that housed Wright's auction mart in 1879) and then an
addition; sold Sept 1870 to R. A. Davis, who renamed it the Davis House; enlarged considerably and refitted 1872. Map key 22.
Sets born 1869-06-01 (month a placeholder) and name periods on the three pieces. Writes data/building_history.json (re-runnable)."""
import os, json
hp = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'building_history.json'); HJ = json.load(open(hp))
for u in ('1a752556-b8fa-4e4a-9b11-b0badcffe966', '68ef8a84-352d-4689-b518-029c48ad7217', 'f037cc10-636a-4477-9499-7a4089ed59e9'):
    e = HJ['buildings'].setdefault(u, {})
    e['set'] = {**e.get('set', {}), 'born': '1869-06-01', 'born_basis': 'Begg 1879 (fact 24): Emmerling built the hotel in 1869; month a placeholder',
                'names': [[None, 1870.67, 'Emmerling Hotel'], [1870.67, None, 'Davis House']]}
    e['notes'] = 'Emmerling Hotel 1869–Sept 1870, then the Davis House (Begg 1879). tools/emmerling_hotel_2026_12_03.py'
json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False); print('ok')
