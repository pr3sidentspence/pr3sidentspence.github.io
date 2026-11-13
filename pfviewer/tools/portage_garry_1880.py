#!/usr/bin/env python3
"""
portage_garry_1880.py — the 1880 buildings on McPhillips' sheet 5 along Portage between Fort and Garry that never made it
into the drawn data, and the 1906 buildings that took their dates from them (the 1880 match gave each the date of the old
building it sat on).

    ~/.venvs/pfgis/bin/python tools/portage_garry_1880.py

Mike, 2026-11-09: "it was HTC [Holy Trinity Church]. first building 1868, an 1870 addition on the east side. Then the 1875
larger church to its East. Then Knox church at the east end of the block (1869). The old HTC was used as a warehouse [the
'V.R.' (government/customs) warehouse on the sheet], and later perhaps as an auction hall ... I believe it was condemned by
the city." Died 1904 (Mike), before the Manitoba Free Press Building (1905) and the Post Office (1904–08).

Added (data/pastforward_2026_additions.geojson, outlines and storeys as digitized in data/mcphillips_1880.geojson, same pf_uids):
  - 253 the first Holy Trinity Church, 1868 → V.R. Warehouse from 1875 (names); died 1904;
  - 252 its east addition, 1870 (the sheet's 1879 was a guess at the time); the same;
  - 251 the second Holy Trinity Church, 1875 (the sheet's born 1880 = 'present by'), died 1904 as digitized;
  - 250 + 1433 Knox Church and its tower, the second Knox (brick), built in 1879 after the first was moved (complete Nov 1879,
    a guess within the year), to 1882 (lot sold in the land boom);
  - 254 the first Knox Church (log and frame, 1869): MHS — "in 1879, the old church was dragged to the rear of the lot and
    turned into a stable, blacksmith shop, and garage". On the sheet, the 'Stable' right behind the second church; drawn at
    the front (where the second church stands, the same outline moved forward) 1869 → Jan 1879, then at the rear (as
    digitized) until the 1906 buildings on the site (PLACEHOLDER 1883, below).
    (MHS text quoted by Mike, 2026-11-09)
Re-dated (building_history.json):
  - Post Office (Sixth), 300c9326 + c3b60446: built 1904–08 (opened 1908), demolished fall 1962 (MHS; winnipegarchitecture.ca);
  - the four 1906 buildings on the Knox site (born 1879 from the Knox match): PLACEHOLDER 1883, after the Knox lot was sold.
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG = 'tools/portage_garry_1880.py'
SRC = 'McPhillips 1880 sheet 5 (McPhillips_1880_Garry_Portage_Fort_Graham.geojson, id %d)'
# Begg pp138, 153: abandoned for the new church (Nov 1875), a theatre for winter 1876–77, re-christened Dufferin Hall 4 Jan 1877;
# the V.R. (customs) warehouse on McPhillips 1880 (when it changed from hall to warehouse isn't known: 1879.5 a guess)
OLD_HTC = [[None, 1875.87, 'Holy Trinity Church (the first, 1868)'], [1875.87, 1876.75, 'The old Holy Trinity Church (empty)'],
           [1876.75, 1877.0, 'Theatre (the old Holy Trinity Church)'], [1877.0, 1879.5, 'Dufferin Hall (the old Holy Trinity Church)'],
           [1879.5, None, 'V.R. Warehouse (the old Holy Trinity Church)']]
ADD = {   # McPhillips id → props over the digitized ones
    253: {'name': 'Holy Trinity Church (the first, 1868)', 'names': OLD_HTC, 'born': '1868-06-01', 'died': '1904-06-01',
          'born_basis': 'Mike: the first Holy Trinity, 1868', 'died_basis': 'Mike: 1904, condemned (day a placeholder)'},
    252: {'name': 'Holy Trinity Church (the first, 1868)', 'names': OLD_HTC, 'born': '1870-12-17',   # Begg p19: opened unfinished Sun 17 Dec 1870
          'died': '1904-06-01',
          'born_basis': 'Mike: the 1870 addition on the east side', 'died_basis': 'Mike: 1904, condemned (day a placeholder)'},
    251: {'name': 'Holy Trinity Church (the second, 1875)', 'born': '1875-11-12', 'construction_months': 5, 'born_basis': 'Mike: the 1875 church east of the first; Begg pp117, 129: contract June 1875 (Bell & Johnston), dedicated 12 Nov 1875'},
    250: {'born': '1879-11-01', 'construction_months': 9, 'born_basis': 'MHS: built 1879 in the place of the first church (moved Jan 1879)'},
    1433: {'born': '1879-11-01', 'construction_months': 9, 'born_basis': 'MHS: built 1879 in the place of the first church (moved Jan 1879)'},
}
MOVE = '1879-01-01'   # the first Knox dragged to the rear: 1879 (MHS); month a placeholder
FIRST_KNOX = [[None, 1879.0, 'Knox Church (the first, 1869)'], [1879.0, None, 'Stable, blacksmith shop and garage (the first Knox Church)']]
feats = []
for f in json.load(open(os.path.join(DATA, 'mcphillips_1880.geojson')))['features']:
    p = f['properties']
    if p.get('id') not in ADD: continue
    q = {k: p[k] for k in ('name', 'material', 'floors', 'born', 'died', 'cause_of_death', 'notes') if p.get(k) is not None}
    q.update(ADD[p['id']]); u = p['pf_uid']
    q.update({'uid': u, 'pf_uid': u, 'cohort': 'manual', 'source_file': TAG, 'footprint_source': SRC % p['id'],
              'date_precision': {'born': 'year', 'died': 'year'}})
    feats.append({'type': 'Feature', 'geometry': f['geometry'], 'properties': q})
# the first Knox: the sheet's rear 'Stable' (254), and the same outline at the front where the second church stands (250)
from shapely.geometry import shape, mapping
from shapely import affinity
M = {f['properties']['id']: f for f in json.load(open(os.path.join(DATA, 'mcphillips_1880.geojson')))['features'] if f['properties'].get('id') in (250, 254)}
rear, kn = shape(M[254]['geometry']), shape(M[250]['geometry'])
front = affinity.translate(rear, kn.centroid.x - rear.centroid.x, kn.centroid.y - rear.centroid.y)
u = M[254]['properties']['pf_uid']; import uuid
base = {'name': 'Knox Church (the first, 1869)', 'names': FIRST_KNOX, 'material': 'log', 'floors': 1, 'cohort': 'manual', 'source_file': TAG,
        'notes': 'MHS: "a log and wood frame structure built in 1869 ... in 1879, the old church was dragged to the rear of the lot and turned into a stable, blacksmith shop, and garage."'}
fu = str(uuid.uuid5(uuid.UUID(u), 'first site'))
feats.append({'type': 'Feature', 'geometry': mapping(front), 'properties': {**base, 'uid': fu, 'pf_uid': fu, 'born': '1869-06-01', 'died': MOVE, 'died_by': 'moved',
    'born_basis': 'MHS: 1869', 'died_basis': 'MHS: dragged to the rear of the lot, 1879', 'date_precision': {'born': 'year', 'died': 'year'},
    'footprint_source': 'the rear stable (%s) moved to where the second church stands — the first church\'s outline at its first site is not known' % (SRC % 254)}})
feats.append({'type': 'Feature', 'geometry': M[254]['geometry'], 'properties': {**base, 'uid': u, 'pf_uid': u, 'born': MOVE, 'construction_months': 0.04,
    'born_basis': 'MHS: moved here 1879', 'died': '1883-06-01', 'died_basis': 'PLACEHOLDER: with the 1906 buildings on the site (1883, placeholder)',
    'date_precision': {'born': 'year', 'died': 'decade'}, 'footprint_source': SRC % 254}})
path = os.path.join(DATA, 'pastforward_2026_additions.geojson'); A = json.load(open(path))
A['features'] = [f for f in A['features'] if f['properties'].get('source_file') not in (TAG, 'tools/vr_warehouses.py')] + feats
json.dump(A, open(path, 'w'), ensure_ascii=False)
H = json.load(open(os.path.join(DATA, 'building_history.json'))); B = H['buildings']
def put(uid, name, sets, note):
    e = B.setdefault(uid, {'name': name}); dp = {**e.get('set', {}).get('date_precision', {}), **sets.get('date_precision', {})}
    e['set'] = {**e.get('set', {}), **sets, 'date_precision': dp}
    old = (e.get('notes') or '').split(' — ' + note)[0].replace(note, '').rstrip(' —')   # keep earlier notes (re-runs don't repeat ours)
    e['notes'] = (old + ' — ' if old else '') + note; e['sources'] = sorted(set(e.get('sources', []) + [TAG]))
PO = 'Post Office (Sixth): built 1904–07, opened 1908, demolished fall 1962 (https://www.mhs.mb.ca/docs/sites/winnipegpostoffice.shtml, https://winnipegarchitecture.ca/?p=3058); was 1880 from the 1880 match with Holy Trinity Church'
ids = {f['properties'].get('uid', '')[:8]: f['properties']['uid'] for f in json.load(open(os.path.join(DATA, 'pastforward_2026_assessment.geojson')))['features'] if f['properties'].get('uid')}
for u in ('300c9326', 'c3b60446'):
    put(ids[u], 'Post Office (Sixth)', {'born': '1908-01-01', 'construction_months': 40, 'born_basis': 'documented', 'died': '1962-10-01',
                                        'died_basis': 'documented_demolition', 'date_precision': {'born': 'year', 'died': 'year'}}, PO)
for u in ('d12115f1', '55589b11', 'a6eff8b9', '2e4ae109'):
    put(ids[u], B.get(ids[u], {}).get('name') or 'Goad piece', {'born': '1883-06-01', 'born_basis': 'placeholder', 'date_precision': {'born': 'decade'}},
        'On the Knox Church site (1879–82, McPhillips 1880); was 1879 from the 1880 match with Knox. PLACEHOLDER 1883: after the lot was sold in 1882 (tools/portage_garry_1880.py).')
# names from the McPhillips sheet for buildings already drawn from the other 1880 source (the sheet's own pieces were deduped
# against them — same buildings, so only the names were lost)
for u, nm, src in (('ba8b9d27', 'House of the Hon. J.W. Taylor, U.S. Consul', 258), ('67aac9ba', 'House of the Hon. J.W. Taylor, U.S. Consul', 259),
                   ('14c41230', 'House of the Hon. J.W. Taylor, U.S. Consul', 259), ('118886d0', 'House of the Hon. J.W. Taylor, U.S. Consul', 260),
                   ('da188c41', 'Livery stable (McGregor Bros. sale stable, 1880)', 255)):
    uid = ids[u]; e = B.setdefault(uid, {'name': nm}); e['set'] = {**e.get('set', {}), 'name': nm}
    note = f'Name from {SRC % src}.'
    if note not in (e.get('notes') or ''): e['notes'] = ((e.get('notes') or '') + ' ' + note).strip()
    e['sources'] = sorted(set(e.get('sources', []) + [TAG]))
json.dump(H, open(os.path.join(DATA, 'building_history.json'), 'w'), indent=1, ensure_ascii=False)
print(len(feats), 'added;', 'Post Office + 4 Knox-site pieces re-dated')
