#!/usr/bin/env python3
"""
begg_1879_dates.py — dates from Begg & Nursey, Ten Years in Winnipeg (1879) applied to pfviewer buildings
(tools/sources/begg_1879: facts.json, CHECK.md). Mike, 2026-11-09: "whenever 10 years predates a building compared to pfviewer
trust 10 years in winnipeg."  Writes `set` entries in data/building_history.json (merged with what's there; notes appended
once). Re-runnable.

    ~/.venvs/pfgis/bin/python tools/begg_1879_dates.py

The NE wall / angled fence (1871) is tools/ufg_walls.py; the No. 4 Warehouse move is tools/hbc_warehouse4.py; Holy Trinity's
dates and names are tools/portage_garry_1880.py.
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG = 'Begg & Nursey, Ten Years in Winnipeg (1879)'
# uid prefix → (born, basis / note); only where Begg is earlier than pfviewer
BORN = {
    'd9129c28': ('1867-06-01', 'p7: Red River Hall in McDermott’s row held the services before Holy Trinity (1868) was built; Begg leased it after arriving in 1867 — no later than 1867–68'),
    '17caf3be': ('1869-06-01', 'p204: the Gable Hotel is the old Red Saloon, on Begg’s 1869 map (#4) — no later than 1869'),
    '7f405776': ('1878-02-01', 'p218: Fairfield turned “the old Chinese laundry on Portage Avenue” into the Golden Hotel (1879); Chinese laundries began ~Feb 1878 (p180) — no later than'),
    '0ba8898b': ('1878-02-01', 'p218, as 7f405776'), '282d8048': ('1878-02-01', 'p218, as 7f405776'),
    'b8b2ba4f': ('1878-02-01', 'p218, as 7f405776'), 'fd16d63b': ('1878-02-01', 'p218, as 7f405776'),
    '2ca63d28': ('1876-10-01', 'p137: the HBC’s mill (leased by J. W. McLane) finished Oct 1876 — 57 x 37 ft, 60 ft to the peak; engine house 38 x 44'),
    '5d7b3041': ('1876-10-01', 'p137, as 2ca63d28'), 'b682c283': ('1876-10-01', 'p137, as 2ca63d28'),
    'c1559d9a': ('1876-10-01', 'p137, as 2ca63d28'), '1a416f87': ('1876-10-01', 'p137, as 2ca63d28'),
    'bd2f1560': ('1876-08-01', 'p149: the new Post Office on Main St was first occupied in Aug 1876'),
    '76d56643': ('1874-06-01', 'p105: the Dominion Government built the Custom House and Lands Office in 1874'),
    'e22a4b83': ('1876-04-01', 'p105/p144: the Custom House, built 1874 at the south end; customs moved in April 1876 (identification of this piece with the Custom House is a guess)'),
    'a391313e': ('1874-06-01', 'p100: the Grand Central was built about 1874'), '4934848b': ('1874-06-01', 'p100, as a391313e'),
    'e551d25c': ('1874-06-01', 'p100, as a391313e'), '4dc5370f': ('1874-06-01', 'p100, as a391313e'),
    **{u: ('1879-06-01', 'pp193, 225: corner stone of the present Presbyterian (Knox) Church laid 8 Aug 1878; opened 1879')
       for u in ('74ae5df7', '27700e0b', '11edf8a3', '14d1223e', '94e1f723', '6c6faea8', '1a4db0c7', '4cbd790e')},
    # the angled fence's two old pieces: up when the NE wall fell (tools/ufg_walls.py has the wall and the link)
    '7ec45547': ('1871-05-28', 'p32: 28 May 1871 a large part of the wall in front of the HBC store fell and was not rebuilt; the fence took its place (was 1853-08-01)'),
    '267d371b': ('1871-05-28', 'p32, as 7ec45547'),
    # Mike, 2026-11-12, from an 1878 photo (the painted STOBART, EDEN & CO. on its north wall): the Rialto's 3-storey front piece
    '426da092': ('1877-11-01', 'p171: Stobart, Eden & Co.\'s brick block on Main completed November 1877, $20,000 — main portion 70 x 33 ft, three storeys (this piece, 210 m²), rear 30 x 33 one storey; native white brick, galvanized iron cornices, plate glass front'),
    '37ac314c': ('1877-11-01', 'p171, as 426da092: the rear portion, 30 x 33 ft, one storey with a basement (this piece, 95 m²)'),
}
NAMES = {   # names over time where Begg says what a building was
    '7f405776': [[None, 1879.0, 'Chinese laundry (later the Golden Hotel)'], [1879.0, None, 'Golden Hotel']],
    '17caf3be': [[None, 1879.0, 'Red Saloon'], [1879.0, None, 'Gable Hotel (the old Red Saloon)']],   # renamed by 1879 ("now the Gable Hotel"); when exactly isn't said
}
for u in ('0ba8898b', '282d8048', 'b8b2ba4f', 'fd16d63b'): NAMES[u] = NAMES['7f405776']
# when Stobart, Eden & Co. left the block isn't known (the Rialto by Goad 1906): 1890 a placeholder
NAMES['426da092'] = [[None, 1890.0, 'Stobart, Eden & Co.'], [1890.0, None, 'The Rialto: Stables AND Tailoring AND Offices']]
NAMES['37ac314c'] = NAMES['426da092']
SET = {'426da092': {'material': 'brick', 'floors': 3, 'wall_color': 'cream'}, '37ac314c': {'material': 'brick', 'floors': 1, 'wall_color': 'cream'}}   # p171: native white brick (the photo: cream front, red-brick north wall)
path = os.path.join(DATA, 'building_history.json'); H = json.load(open(path)); B = H['buildings']
ids = {}
for fn in ('pastforward_2026_assessment.geojson', 'pastforward_2026_osm.geojson'):
    for f in json.load(open(os.path.join(DATA, fn)))['features']:
        u = f['properties'].get('uid') or f['properties'].get('pf_uid') or ''
        if u[:8] in BORN: ids[u[:8]] = (u, f['properties'].get('name'))
n = 0
for pre, (born, why) in BORN.items():
    if pre not in ids: print('not found', pre); continue
    u, name = ids[pre]; e = B.setdefault(u, {'name': name or 'Goad piece'})
    dp = {**e.get('set', {}).get('date_precision', {}), 'born': 'year'}
    e['set'] = {**e.get('set', {}), 'born': born, 'born_basis': 'Begg 1879 (' + why.split(':')[0] + ')', 'date_precision': dp}
    if pre in NAMES: e['set']['names'] = NAMES[pre]
    e['set'].update(SET.get(pre, {}))
    note = f'{TAG}, {why}.'
    if note not in (e.get('notes') or ''): e['notes'] = ((e.get('notes') or '') + ' ' + note).strip()
    e['sources'] = sorted(set(e.get('sources', []) + [TAG + ' (tools/begg_1879_dates.py)']))
    n += 1
json.dump(H, open(path, 'w'), indent=1, ensure_ascii=False)
print(n, 'buildings dated from Begg')
