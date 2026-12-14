#!/usr/bin/env python3
"""Royal Alexandra Hotel and the CPR station, Higgins & Main (Mike, 2026-11-19: "double check the dates and make it so").
The Goad 1906 footprint 33fac7c9 is the whole complex — hotel and station as one 7-storey block, born 1897 from the rolls,
never dying. The station (OSM way/97655112, Neeginan Centre, 181 Higgins) still stands; the hotel doesn't. Split:
- hotel: 33fac7c9 minus the station; constructed 1904–06 (WAF), opened 19 July 1906 (Wikipedia; PCAD), closed end of 1967,
  demolished 1971 (WAF; Wikipedia: dismantled 1971–72). 7 storeys (WAF).
- station: 33fac7c9 within the OSM station outline; born 1905-06-27 (the rolls' date for its general waiting room, 5950e099),
  4 storeys (OSM building:levels). Standing.
- the 1882–83 CPR passenger station before them (Mike: south of the tracks, closer to Main, smaller): Thomas Scott's brick
  station for Van Horne, 211 × 55 ft, 2½ storeys (Winnipeg Real Estate News, CPR's new railway station); built 1882–83,
  gutted by fire 1 March 1886 and rebuilt (MHS); demolished for the Royal Alexandra (MHS first-station page, via search —
  not seen directly). Placed along the tracks side of the hotel's footprint, centred on it — a GUESS; died 1904-06-01 (placeholder:
  the new station and hotel begun 1904). The 1881 wood-frame depot at Main and Point Douglas Rd is not drawn.
The small Goad pieces of the hotel west of it (cafe 652dcb43 etc., roll years 1888–1905) get the hotel's dates too.
Writes (re-runnable): data/building_history.json, data/pastforward_2026_additions.geojson (source_file = this tool)."""
import os, json, uuid
from shapely.geometry import shape, Polygon, mapping
from shapely import transform as T
from pyproj import Transformer
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG = 'tools/royal_alexandra_2026_11_19.py'
SRC = 'Mike 2026-11-19: Royal Alexandra hotel dates'
WAF = 'https://winnipegarchitecture.ca/183-higgins-avenue/'
WP = 'https://en.wikipedia.org/wiki/Royal_Alexandra_Hotel'
NS = uuid.UUID('5d0e7a31-1119-4c2a-8b11-202611190a1e')
FW = Transformer.from_crs(4326, 32614, always_xy=True); BW = Transformer.from_crs(32614, 4326, always_xy=True)
to_m = lambda g: T(g, lambda a: np.column_stack(FW.transform(a[:, 0], a[:, 1])))
to_ll = lambda g: T(g, lambda a: np.round(np.column_stack(BW.transform(a[:, 0], a[:, 1])), 7))
A = {f['properties']['uid']: f for f in json.load(open(os.path.join(DATA, 'pastforward_2026_assessment.geojson')))['features']
     if f['properties'].get('uid')}
U = lambda pre: [u for u in A if u.startswith(pre)][0]
hp = os.path.join(DATA, 'building_history.json'); HJ = json.load(open(hp)); H = HJ['buildings']
HOTEL = {'born': '1906-07-19', 'construction_months': 24, 'died': '1971-06-01',
         'born_basis': f'constructed 1904–06 ({WAF}), opened 19 July 1906 ({WP})',
         'died_basis': f'closed end of 1967, demolished 1971 ({WAF}; {WP}: dismantled 1971–72)'}

ru = U('33fac7c9'); rp = A[ru]['properties']; rset = {k: v for k, v in H.get(ru, {}).get('set', {}).items() if k != 'remove'}
g = to_m(shape(A[ru]['geometry']))
for l in open(os.path.expanduser('~/gisdata/osm/wpg40_buildings.ndjson')):
    f = json.loads(l)
    if f['p'].get('id') == 'w97655112': st = to_m(Polygon(f['g'][0][0])).buffer(1.0, join_style=2); break
base = {**{k: rp[k] for k in ('material', 'address') if rp.get(k)}, **rset}
feats = []
def piece(key, geom, props, note):
    geom = geom if geom.geom_type == 'Polygon' else max(geom.geoms, key=lambda q: q.area)
    u = str(uuid.uuid5(NS, key))
    feats.append({'type': 'Feature', 'geometry': mapping(to_ll(geom.simplify(0.05))), 'properties': {**base, **props, 'uid': u, 'pf_uid': u,
        'source_file': TAG, 'cohort': 'manual', 'footprint_source': f"{rp.get('source_file')} piece {ru} split at OSM way/97655112 ({TAG})",
        'sources': [SRC, WAF, WP], 'notes': note}})
    print(key, round(geom.area), 'm²')
piece('hotel', g.difference(st).buffer(-1.5, join_style=2).buffer(1.5, join_style=2).buffer(1.0, join_style=2).buffer(-1.0, join_style=2),   # opening then closing: drops slivers along the cut and the Goad outline's 1 m nub on the east courtyard wall (Mike, 2026-11-19)
      {'name': 'Royal Alexandra Hotel', 'floors': 7, **HOTEL},
      'The hotel part of the Goad 1906 CPR station-and-hotel block (the station part is a separate piece).')
piece('station', g.intersection(st), {'name': 'Canadian Pacific Railway Station', 'address': '181 Higgins Avenue', 'floors': 4,
      'born': '1905-06-27', 'construction_months': 14, 'died': None, 'osm_id': 'way/97655112',
      'born_basis': 'roll date of its general waiting room (5950e099); station and hotel constructed 1904–06 (WAF)'},
      'The station part of the Goad 1906 block, within the OSM outline of the surviving station (Neeginan Centre).')
# ── the 1882–83 station ──
import math
REN = 'https://www.winnipegregionalrealestatenews.com/publications/real-estate-news/1014'
MHSC = 'https://mhs.mb.ca/docs/sites/cprwinnipeg.shtml'
hot = g.difference(st).buffer(-1.5, join_style=2).buffer(1.5, join_style=2); hot = hot if hot.geom_type == 'Polygon' else max(hot.geoms, key=lambda q: q.area)
rr = list(st.minimum_rotated_rectangle.exterior.coords)
ed = max(((rr[i], rr[i + 1]) for i in range(4)), key=lambda e: math.dist(*e))   # the station's long side: along Higgins / the tracks
L0 = math.dist(*ed); ax = ((ed[1][0] - ed[0][0]) / L0, (ed[1][1] - ed[0][1]) / L0); nv = (-ax[1], ax[0])
if nv[1] < 0: nv = (-nv[0], -nv[1])   # nv: toward the tracks (north)
c = hot.centroid; vmax = max((x - c.x) * nv[0] + (y - c.y) * nv[1] for x, y in hot.exterior.coords)
LS, DS = 64.3, 16.8
P = lambda a, b: (c.x + a * ax[0] + b * nv[0], c.y + a * ax[1] + b * nv[1])
old = Polygon([P(-LS / 2, vmax - DS), P(LS / 2, vmax - DS), P(LS / 2, vmax), P(-LS / 2, vmax)])
piece('station 1883', old, {'name': 'Canadian Pacific Railway Station', 'material': 'brick', 'floors': 2, 'floor_height': 4.5,
      'roof_type': 'hip', 'born': '1883-06-01', 'construction_months': 12, 'died': '1904-06-01', 'sources': [SRC, REN, MHSC],
      'born_basis': f'built 1882–83 to Thomas Scott\'s design ({REN}); month a placeholder',
      'died_basis': 'placeholder: demolished for the Royal Alexandra Hotel, begun 1904'},
      'Scott\'s 1882–83 brick passenger station, 211 × 55 ft, 2½ storeys (the half in the hip roof). Position a guess: the tracks '
      'side of the later hotel, centred on it (Mike: south of the tracks, closer to Main than the 1905 station). Gutted by fire 1886, rebuilt.')
e = H.setdefault(ru, {}); e['remove'] = True
e['notes'] = ((e.get('notes') or '') + f' Split into hotel and station ({TAG}).').strip() if TAG not in (e.get('notes') or '') else e['notes']
e['sources'] = sorted(set(e.get('sources', []) + [SRC, TAG]))
for pre in ('86b2003b', '652dcb43', 'b680715a', '38186dad', '722d62cc'):
    e = H.setdefault(U(pre), {}); e['set'] = {**e.get('set', {}), **HOTEL}
    e['sources'] = sorted(set(e.get('sources', []) + [SRC, TAG]))
json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
ap = os.path.join(DATA, 'pastforward_2026_additions.geojson'); AD = json.load(open(ap))
AD['features'] = [f for f in AD['features'] if f['properties'].get('source_file') != TAG] + feats
json.dump(AD, open(ap, 'w'), ensure_ascii=False)
print(len(feats), 'pieces')
