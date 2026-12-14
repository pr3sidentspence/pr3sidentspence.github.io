#!/usr/bin/env python3
"""
begg_1869_map.py — buildings from Mike's ~/sandbox/Ten_Years_in_Winnipeg.geojson: footprints that are his best guesses from the
1869 map in Begg & Nursey, Ten Years in Winnipeg (1879) — the original, not the PDF's redrawing. The map is relational, not to
scale (Mike), so the outlines are approximate. Written into data/pastforward_2026_additions.geojson (this tool's own features are
replaced on a re-run) with `remove` entries in data/building_history.json for the pieces they replace.

    ~/.venvs/pfgis/bin/python tools/begg_1869_map.py

Red River Hall (Mike, 2026-11-09: "it should be on the northeast corner of portage and main"); the old piece
d9129c28 (a 75 m² rectangle from data/other_1.geojson, source unknown) is removed.
2026-12-03 (Mike, with the labelled 1869 map): the rest of the map's buildings that pfviewer lacked. Dates are GUESSES: born 1868-08-01
(the date his file carries for the whole map), died 1876-01-01 so they're gone before the 1880 sheet, except where Begg says otherwise
(McDermott's Mill burned 7 Dec 1872, Begg fact 161). Footprints are scaled about their centroid down to <= 600 m² (Mike's schematic squares run
to 1,900 m²). Left out because pfviewer already has them: Holy Trinity, Knox, Engine House, Bannatyne's house, Bannatyne & Begg's store
(AGB Bannatyne Groceries), Lyon, Coture, McKenney's storehouse (= the 1868 Liquor store), Post Office Block and Monchamp's (the
'Commercial hotel…' pieces), Drever's house / convent (Convent Chapel). Two houses on the labelled map aren't in Mike's file — A. Logan's
and Sheriff Ross's — placed from the map's pixels against his mill (relational only) with guessed dates.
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
MORE = {   # Mike's id → name override / extras (all wood unless said)
    1: {}, 3: {}, 5: {'name': 'William Drever’s'}, 6: {'name': 'H.B.Co. store in Winnipeg'}, 11: {}, 12: {'died': '1872-12-07', 'cause_of_death': 'fire',
        'died_basis': 'Begg 1879: McDermott’s Mill (leased by Chisholm & Bubar) burned 7 Dec 1872'},
    15: {}, 16: {'material': 'log', 'notes': 'Begg p39: Garrett’s Hotel, the log house this side of Houde’s Hotel.'}, 17: {}, 18: {}, 20: {}, 23: {},
    24: {'name': 'W. G. Fonseca’s store', 'notes': 'Unnamed in Mike’s file; named Fonseca’s store (map key 26) because the labelled 1869 map has Fonseca’s and Barber’s together at the top.'},
}
for i, extra in MORE.items():
    ADD[i] = {'name': None, 'floors': 1.5, 'born': '1868-08-01', 'died': '1876-01-01', 'date_precision': {'born': 'year', 'died': 'year'},
              'born_basis': 'placeholder: on Begg’s 1869 map (Mike’s file dates the whole map 1868-08-01)',
              'died_basis': 'placeholder: not on the 1880 sheet, so gone before it', **extra}
src = {f['properties']['id']: f for f in json.load(open(SRC_FILE))['features']}
import uuid
feats, removed = [], []
for i, extra in ADD.items():
    p = src[i]['properties']; q = {'material': p.get('material') or 'wood', **extra}
    if q.get('name') is None: q['name'] = (p.get('name') or '').strip()
    if p.get('notes') and 'notes' not in q: q['notes'] = p['notes'] + '. Very low fidelity map.'
    rep = q.pop('replaces', None)
    if rep: removed.append((rep, q['name']))
    u = str(uuid.uuid5(uuid.NAMESPACE_URL, 'ten_years_in_winnipeg/%d' % i))
    q.update({'uid': u, 'pf_uid': u, 'cohort': 'manual', 'source_file': TAG, 'footprint_source': FOOT % i})
    geom = src[i]['geometry']
    if i not in (14,):   # shrink Mike's schematic squares about their centroid
        from shapely.geometry import shape, mapping
        from shapely import affinity
        g = shape(geom); a = g.area * 71500 * 111000
        if a > 600: geom = mapping(affinity.scale(g, (600 / a) ** 0.5, (600 / a) ** 0.5, origin='centroid'))
    feats.append({'type': 'Feature', 'geometry': geom, 'properties': q})
import math
def house(key, name, lon, lat, born, bb, notes, bearing=340, w=9, d=11):
    a = math.radians(bearing); U = (math.sin(a), math.cos(a)); E = (U[1], -U[0])
    pts = [(-d/2, -w/2), (d/2, -w/2), (d/2, w/2), (-d/2, w/2)]
    ring = [[round(lon + (u*U[0] + v*E[0]) / 71500, 7), round(lat + (u*U[1] + v*E[1]) / 111000, 7)] for u, v in pts]; ring.append(ring[0])
    u_ = str(uuid.uuid5(uuid.NAMESPACE_URL, 'ten_years_in_winnipeg/' + key))
    feats.append({'type': 'Feature', 'geometry': {'type': 'Polygon', 'coordinates': [ring]}, 'properties': {
        'name': name, 'material': 'wood', 'floors': 1.5, 'born': born, 'died': '1876-01-01', 'born_basis': bb,
        'died_basis': 'placeholder: not on the 1880 sheet, so gone before it', 'notes': notes, 'uid': u_, 'pf_uid': u_, 'cohort': 'manual',
        'source_file': TAG, 'footprint_source': 'placed from the labelled 1869 map by eye, against Mike’s mill footprint (relational only)'}})
house('logan', 'A. Logan’s house', -97.1336, 49.89934, '1860-01-01', 'GUESS: the Logan family home at Point Douglas (Robert Logan, from the 1830s); Begg p68 has Alex. Logan building on the main road in 1872',
      'Labelled "A. Logan’s House" on the 1869 map; position and date are guesses.')
house('ross', 'Sheriff Ross’s house', -97.1336, 49.89756, '1850-01-01', 'GUESS: labelled "Sheriff Ross House" on the 1869 map; the Ross house at Point Douglas dates from the 1850s',
      'Labelled "Sheriff Ross House" on the 1869 map; which Ross and the date are unresolved.')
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
