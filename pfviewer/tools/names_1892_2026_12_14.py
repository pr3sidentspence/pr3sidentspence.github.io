#!/usr/bin/env python3
"""Dated names for the hover box (Mike, 2026-12-14: "when I note the labelling of a building is different in the future from when it was mapped originally,
update the name for the hover info box"). props.names = [[from_year|null, to_year|null, name], ...]; the info box shows the one for the viewed year.
Applied to the 1892 photo records of batches 16/17 whose labels differ from the (1906-based) mapped name. The year the label changed is only bounded by
the 1892 photo and the mapped name's date, so each end year is a GUESS (1899 unless the building's own death date comes first). Re-runnable."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
feats = {}
for fn in ('pastforward_2026.geojson', 'pastforward_2026_additions.geojson'):
    for f in json.load(open(os.path.join(DATA, fn)))['features']:
        u = f['properties'].get('uid') or f['properties'].get('pf_uid')
        if u: feats[u] = f
hp = os.path.join(DATA, 'building_history.json'); HJ = json.load(open(hp)); H = HJ['buildings']
TAG = 'tools/names_1892_2026_12_14.py'
def U(p):
    m = [u for u in feats if u.startswith(p)]; assert len(m) == 1, (p, m); return m[0]
def label(prefix, name1892, end=1899, why=''):
    u = U(prefix); e = H.setdefault(u, {}); s = e.setdefault('set', {})
    if s.get('names') and not any(p[2] == name1892 for p in s['names']):
        print('  has its own names, left alone:', prefix, s['names']); return
    orig = s.get('name') or feats[u]['properties'].get('name')
    s['names'] = [[None, end, name1892], [end, None, orig]]
    e['notes'] = ((e.get('notes') or '') + f' Name in 1892: {name1892} (Mike 2026-12-14{"; " + why if why else ""}); the year it changed ({end}) is a guess.').strip() if name1892 not in (e.get('notes') or '') else e.get('notes')
    e['sources'] = sorted(set(e.get('sources', []) + [TAG]))
label('4c501f74', 'Bank of British North America', why='labelled so in the 1892 photo')
label('222f94b1', 'Union Bank (L. McMeans and Campbell & Crawford, barristers above)', why='1892 photo')
label('698d6715', 'R.D. Richardson, Stationer', end=1896, why='labelled so in the 1892 photo')
label('73a7475c', 'Ladies & Gents Restaurant', end=1896, why='roof sign in the 1892 photo')
label('ffaef823', 'Winnipeg Electric Street Railway', why='labelled so in the 1892 photo')
label('8c55f7db', 'N.D. McDonald & Co., Plumbers', why='labelled so in the 1892 photo')
label('4ed69a8c', 'N.W. Electric Light Co. and Mathew & Sherman (grain, flour & feed)', why='labelled so in the 1892 photo')
label('1651e165', 'M. Hughes & Co. (carpets, furniture, undertakers)', why='sign in the 1892 photo')
label('0f0cd125', 'H.L. Chabot, liquor store', why='sign in the 1892 photo')
label('f6b99181', 'Northern Hotel', end=1897, why='sign in the 1892 photo')
label('3eaf6a74', 'Gardiner & Connelly, Undertakers', why='roof sign in the 1892 photo')
label('be518ed8', 'Sign Shop', why='sign in the 1892 photo')
label('731d96dd', "O.W. MacLean & Co., grocers (and W.H. Paulson & Co., hardware)", why='signs in the 1892 photo')
label('69abaca7', 'Produce store', why='sign in the 1892 photo')
label('254a779e', 'Saloon', why='noted as a saloon in 1892')
label('93642f2e', 'Wall paper (R. Keith Seed Store)', end=1894, why='roof sign WALL PAPER in the 1892 photo')
json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False); print('ok')
