#!/usr/bin/env python3
"""
city_halls.py — Winnipeg's first two City Halls, which the 1880↔1906 match (m0454, 'ambiguous') had folded into one: the
1886 "Gingerbread" hall's Goad outline drawn from 1876 with the first hall's date, so the first hall was never seen.

    ~/.venvs/pfgis/bin/python tools/city_halls.py

Mike, 2026-11-12: "I think we have the gingerbread city hall tooooo early. IIRC it was mapped on mcphillips 1880, but sources
say it was built from 1883-1886."  Artibise, Manitoba Pageant 22:3 (1977), https://mhs.mb.ca/docs/pageant/22/winnipegcityhalls.shtml:
first hall corner stone 17 Aug 1875, opened March 1876 (Begg p142 too), built over Brown's Creek near William — "structurally
unsound", the 1882–83 addition failed too, pulled down April 1883; plans for the second advertised 16 June 1883, corner stone
July 1884, completed 1886, "it could not be built on the same spot as its predecessor because of foundation problems".

Added (data/pastforward_2026_additions.geojson, McPhillips 1880 outlines, same pf_uids):
  - 0c164903 First City Hall, brick, 2 storeys: March 1876 → April 1883 (sheet: 1876-03-14 → 1883);
  - 78c5f0f3 the City Hall market, wood: Begg p158 — "the addition to the city hall erected for a market was completed and
    opened to the public" 1 May 1877, 70 x 51 ft (the sheet's 321 m² fits); assumed pulled down with the hall, April 1883.
Re-dated (building_history.json): the six Goad 1906 City Hall pieces + 549c9316 (a 1-storey stone piece of it, procedurally
1880): finished 1886 (month a placeholder), built from July 1884.
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG = 'tools/city_halls.py'
PAGEANT = 'https://mhs.mb.ca/docs/pageant/22/winnipegcityhalls.shtml'
ADD = {
    '0c164903': {'name': 'City Hall (the first, 1876)', 'born': '1876-03-14', 'construction_months': 7, 'died': '1883-04-15',
                 'born_basis': 'Pageant 1977: corner stone 17 Aug 1875, opened March 1876 (the sheet\'s 14 Mar)',
                 'died_basis': 'Pageant 1977: pulled down April 1883 (structurally unsound, built over Brown\'s Creek)',
                 'date_precision': {'born': 'month', 'died': 'month'}},
    '78c5f0f3': {'name': 'City Hall market (addition, 1877)', 'born': '1877-05-01', 'died': '1883-04-15',
                 'born_basis': 'Begg 1879 (p158): the addition to the city hall for a market, 70 x 51 ft, opened 1 May 1877 (the sheet\'s 1879-08-01 is a placeholder)',
                 'died_basis': 'assumed pulled down with the hall it was added to, April 1883',
                 'date_precision': {'born': 'day', 'died': 'year'}},
}
NEW_HALL = ('de6e0ff3', 'e2cb5051', '01466c2f', 'e5129cb0', 'f7d3c24e', '06e2ef08', '549c9316')
feats = []
for f in json.load(open(os.path.join(DATA, 'mcphillips_1880.died_corrected.geojson')))['features']:
    p = f['properties']; u = p['pf_uid']
    if u[:8] not in ADD: continue
    q = {k: p[k] for k in ('material', 'floors', 'roof_type', 'notes') if p.get(k) not in (None, '')}
    q.update(ADD[u[:8]]); q.update({'uid': u, 'pf_uid': u, 'cohort': 'manual', 'source_file': TAG,
                                     'footprint_source': 'McPhillips 1880 (%s)' % p.get('source_file', 'mcphillips_1880.geojson')})
    feats.append({'type': 'Feature', 'geometry': f['geometry'], 'properties': q})
path = os.path.join(DATA, 'pastforward_2026_additions.geojson'); A = json.load(open(path))
A['features'] = [f for f in A['features'] if f['properties'].get('source_file') != TAG and (f['properties'].get('uid') or '')[:8] not in ADD] + feats
json.dump(A, open(path, 'w'), ensure_ascii=False)
hp = os.path.join(DATA, 'building_history.json'); HJ = json.load(open(hp)); H = HJ['buildings']
ids = {f['properties']['uid'][:8]: f['properties']['uid'] for f in json.load(open(os.path.join(DATA, 'pastforward_2026_assessment.geojson')))['features'] if f['properties'].get('uid')}
note = f'The second ("Gingerbread") City Hall: corner stone July 1884, completed 1886 ({PAGEANT}); was 1876 from the 1880 match with the first hall, which stood beside it ({TAG}).'
for pre in NEW_HALL:
    u = ids[pre]; e = H.setdefault(u, {'name': 'City Hall'})
    e['set'] = {**e.get('set', {}), 'born': '1886-06-01', 'construction_months': 23, 'born_basis': 'documented',
                'date_precision': {**e.get('set', {}).get('date_precision', {}), 'born': 'year'}}
    if note not in (e.get('notes') or ''): e['notes'] = ((e.get('notes') or '') + ' ' + note).strip()
    e['sources'] = sorted(set(e.get('sources', []) + [PAGEANT]))
json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
print(len(feats), 'added;', len(NEW_HALL), 'second-hall pieces re-dated to 1886')
