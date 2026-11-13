#!/usr/bin/env python3
"""
begg_1869_map.py — buildings from Mike's ~/sandbox/Ten_Years_in_Winnipeg.geojson: footprints that are his best guesses from the
1869 map in Begg & Nursey, Ten Years in Winnipeg (1879) — the original, not the PDF's redrawing. The map is relational, not to
scale (Mike), so the outlines are approximate. Written into data/pastforward_2026_additions.geojson (this tool's own features are
replaced on a re-run) with `remove` entries in data/building_history.json for the pieces they replace.

    ~/.venvs/pfgis/bin/python tools/begg_1869_map.py

So far only Red River Hall (Mike, 2026-11-09: "it should be on the northeast corner of portage and main"); the old piece
d9129c28 (a 75 m² rectangle from data/other_1.geojson, source unknown) is removed.
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
SRC_FILE = os.path.expanduser('~/sandbox/Ten_Years_in_Winnipeg.geojson')
TAG = 'tools/begg_1869_map.py'
FOOT = "Mike's Ten_Years_in_Winnipeg.geojson #%d (best guess from Begg's 1869 map, which is relational)"
# Mike's feature id → properties (his file gives the outline, name and material; the rest from Begg / the old piece)
ADD = {
    14: {'name': 'Red River Hall and Block (McDermott’s Row)', 'floors': 2, 'born': '1867-06-01', 'died': '1875-01-11', 'cause_of_death': 'fire',
         'born_basis': 'Begg 1879 (p7): Red River Hall held the services before Holy Trinity (1868) was built; Begg leased it after arriving in 1867',
         'died_basis': 'Begg 1879 (p109): McDermott’s Block fire, early Jan 1875',
         'date_precision': {'born': 'year', 'died': 'day'}, 'replaces': 'd9129c28-ccc7-41fe-8ed2-8f6d2961dccf',
         'notes': 'Begg p7: "immediately south of where the Merchant’s Bank is today". Mike: the north-east corner of Portage and Main. '
                  'Storeys (2) kept from the old piece (an upstairs hall).'},
}
src = {f['properties']['id']: f for f in json.load(open(SRC_FILE))['features']}
import uuid
feats, removed = [], []
for i, extra in ADD.items():
    p = src[i]['properties']; q = {'material': p.get('material') or 'wood', **extra}
    rep = q.pop('replaces', None)
    if rep: removed.append((rep, q['name']))
    u = str(uuid.uuid5(uuid.NAMESPACE_URL, 'ten_years_in_winnipeg/%d' % i))
    q.update({'uid': u, 'pf_uid': u, 'cohort': 'manual', 'source_file': TAG, 'footprint_source': FOOT % i})
    feats.append({'type': 'Feature', 'geometry': src[i]['geometry'], 'properties': q})
path = os.path.join(DATA, 'pastforward_2026_additions.geojson'); A = json.load(open(path))
A['features'] = [f for f in A['features'] if f['properties'].get('source_file') != TAG] + feats
json.dump(A, open(path, 'w'), ensure_ascii=False)
hp = os.path.join(DATA, 'building_history.json'); H = json.load(open(hp))
for u, name in removed:
    e = H['buildings'].setdefault(u, {'name': name}); e['remove'] = True
    note = f'Removed: replaced by {name} from Mike’s 1869-map footprint ({TAG}).'
    if note not in (e.get('notes') or ''): e['notes'] = ((e.get('notes') or '') + ' ' + note).strip()
json.dump(H, open(hp, 'w'), indent=1, ensure_ascii=False)
print(len(feats), 'added,', len(removed), 'removed')
