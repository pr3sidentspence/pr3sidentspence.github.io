#!/usr/bin/env python3
"""
union_station_tracks.py — the tracks through Union Station, as rail_history.json extras (ids 1020…; this tool's own are
replaced on a re-run, nothing else is touched — date_rails.py would undo clear_forks.py's edits if re-run).

    ~/.venvs/pfgis/bin/python tools/union_station_tracks.py

Mike, 2026-11-09 (satellite picture, tracks traced in red): "Each red line is a railway ... They should be present by the
birth date of the station." Taken from OSM (~/gisdata/osm/feat/wpg_rails_osm.json) rather than the screenshot: the main
lines, sidings and the old (abandoned) yard tracks between the south throat (where the high line over the Assiniboine,
extra 1010, comes in) and the north approach (where it meets the 1906 Canadian Northern yard sidings), plus the high
line's second track over the Assiniboine bridge.
  - born: the first train into the station, 7 August 1911 (MHS, Union Station); the second track over the Assiniboine
    takes the high line's own date (extra 1010, cn_highline).
  - OSM 'abandoned' yard tracks are drawn too ("where the tracks lie/lay"); when they were lifted isn't known, so no died.
  - the museum's preserved display tracks and a 29 m disused stub are left out.
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
OSM = os.path.expanduser('~/gisdata/osm/feat/wpg_rails_osm.json')
BORN = '1911-08-07'
BASIS = 'Union Station tracks from OSM (Mike, 2026-11-09: present by the station\'s birth) — first train into the station 7 Aug 1911 (MHS)'
# OSM way → (rail_class, what)
WAYS = {
    25716048: ('through', 'main (Redditt Subdivision)'), 96522266: ('through', 'main (Redditt Subdivision)'),
    784833488: ('through', 'main, south throat'), 140617535: ('through', 'main, south throat'),
    13800134: ('through', 'main, north end'), 96522287: ('through', 'main, north end'),
    5029655: ('through', 'main, north approach'), 96522367: ('through', 'main, north approach'),
    96522326: ('siding', 'platform track'), 96522343: ('siding', 'platform track'), 96522359: ('siding', 'platform track'), 96522365: ('siding', 'platform track'),
    784833489: ('siding', 'south throat'), 784833490: ('siding', 'south throat'), 106475553: ('siding', 'south throat'),
    784833491: ('siding', 'north throat'), 250705096: ('siding', 'north throat'), 250705097: ('siding', 'north throat'),
    96522264: ('siding', 'north throat'), 96522303: ('siding', 'north throat'),
    96522269: ('siding', 'north approach'), 96522376: ('siding', 'north approach'),
    96522276: ('siding', 'old yard track (OSM: abandoned)'), 96522296: ('siding', 'old yard track (OSM: abandoned)'),
    106475556: ('siding', 'old yard track (OSM: abandoned)'),
}
SECOND_TRACK = [106475554, 97193583]   # the high line's other track over the Assiniboine (extra 1010 is the first)
FIRST_ID = 1020

osm = {f['properties']['id']: f for f in json.load(open(OSM))['features']}
path = os.path.join(DATA, 'rail_history.json'); H = json.load(open(path))
hl = next(e for e in H['extras'] if e['id'] == 1010)
H['extras'] = [e for e in H['extras'] if not (FIRST_ID <= e['id'] < FIRST_ID + 100)]
import math
def length(cs):
    k = 111320 * math.cos(math.radians(cs[0][1]))
    return round(sum(math.hypot((b[0] - a[0]) * k, (b[1] - a[1]) * 111320) for a, b in zip(cs, cs[1:])))
new = []
for i, (w, (rc, what)) in enumerate(WAYS.items()):
    cs = [[round(x, 7), round(y, 7)] for x, y in osm[w]['geometry']['coordinates']]
    new.append({'id': FIRST_ID + i, 'name': f'Union Station {what}', 'rail_class': rc, 'line': 'union_station', 'born': BORN, 'died': None,
                'basis': BASIS + f'; OSM way/{w}', 'confidence': 'medium', 'coordinates': cs, 'length_m': length(cs)})
cs = []
for w in SECOND_TRACK:
    c = [[round(x, 7), round(y, 7)] for x, y in osm[w]['geometry']['coordinates']]
    cs = c if not cs else cs + (c[1:] if c[0] == cs[-1] else c)
new.append({'id': FIRST_ID + len(WAYS), 'name': 'CN over the Assiniboine to Union Station (second track)', 'rail_class': 'through', 'line': 'cn_highline',
            'born': hl['born'], 'died': None, 'basis': hl['basis'] + '; second track: OSM ' + ', '.join(f'way/{w}' for w in SECOND_TRACK),
            'confidence': 'low', 'coordinates': cs, 'length_m': length(cs)})
H['extras'] += new
H['lines']['union_station'] = {'born': BORN, 'died': None, 'confidence': 'medium', 'basis': 'Union Station: first train 7 Aug 1911, official opening 24 Jun 1912 (MHS)'}
json.dump(H, open(path, 'w'), ensure_ascii=False, indent=1)
print(len(new), 'extras,', sum(e['length_m'] for e in new), 'm of track')
