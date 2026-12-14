#!/usr/bin/env python3
"""Memorial Boulevard (Mike, 2026-11-19: it was drawn from the 1880s because buildings stood near it).
- Portage → St Mary ("The Mall", segments 22874, 13284): construction announced 1925 after a land swap with the HBC
  (winnipegdowntownplaces.blogspot.com); "Memorial Boulevard opened 18 November" 1926, to streetcars too (MHS Transactions 3,
  A History of Transportation in Winnipeg, 1926).
- St Mary → Broadway (13283, 13282): the 1928 city directory lists Memorial Boulevard "from Broadway to Portage" (Manitoba
  History 51, Broadway site); born 1928-01-01 (placeholder: the year it's first listed). Twinned 1961–62 with Memorial Park. NB the assessment rolls end
  several buildings on its line in 1931 (White Star Mfg etc.) — maybe this stretch was only cut through then.
Road dates go in config.js roadHistory.segments by hand; this tool only kills whatever stands on the street the year before
(died = June of the year before it opens), writing data/building_history.json. --dry lists without writing."""
import os, sys, json
from shapely.geometry import shape
from shapely import transform as T
from pyproj import Transformer
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG = 'tools/memorial_blvd_2026_11_19.py'
SRC = 'Mike 2026-11-19: Memorial Blvd opened 1925–28; buildings on it die the year before'
BLOG = 'https://winnipegdowntownplaces.blogspot.com/search/label/Memorial%20Boulevard'
MHS = 'https://www.mhs.mb.ca/docs/mb_history/51/broadwaysite.shtml'
MHST = 'https://www.mhs.mb.ca/docs/transactions/3/transportation.shtml'
SEGS = {'22874': '1926-11-18', '13284': '1926-11-18', '13283': '1928-01-01', '13282': '1928-01-01'}
HALF = float(os.environ.get('HALF', 9))   # metres either side of the centreline counted as street
FW = Transformer.from_crs(4326, 32614, always_xy=True)
to_m = lambda g: T(g, lambda a: np.column_stack(FW.transform(a[:, 0], a[:, 1])))
yr = lambda s: int(str(s)[:4]) if s and str(s)[:4].isdigit() else None

road = {f['properties']['segment_id']: to_m(shape(f['geometry'])).buffer(HALF, cap_style=2)
        for f in json.load(open(os.path.join(DATA, 'wpg_roads_streetcar.geojson')))['features']
        if f['properties'].get('segment_id') in SEGS}
A = {}
for fn in ('pastforward_2026_assessment.geojson', 'pastforward_2026_additions.geojson', 'pastforward_2026_osm.geojson',
           'pastforward_2026_mcphillips1910.geojson'):
    for f in json.load(open(os.path.join(DATA, fn)))['features']:
        p = f['properties']; k = p.get('uid') or p.get('pf_uid')
        if k: A.setdefault(k, (fn, f))
hp = os.path.join(DATA, 'building_history.json'); HJ = json.load(open(hp)); H = HJ['buildings']
n = 0
for u, (fn, f) in A.items():
    e = H.get(u, {}); p = {**f['properties'], **e.get('set', {})}
    if e.get('remove') or p.get('type') == 'fence': continue
    try: g = to_m(shape(f['geometry']))
    except Exception: continue
    for sid, born in SEGS.items():
        ov = g.intersection(road[sid]).area
        if ov < max(4, 0.15 * g.area): continue
        open_y = yr(born); b, d = yr(p.get('born')), yr(p.get('died'))
        if b is not None and b >= open_y: continue          # built after the street opened (beside it)
        if d is not None and d < open_y: continue           # already gone
        died = f'{open_y - 1}-06-01'
        print(f"{u[:8]} {fn.split('_')[-1][:10]:10} {p.get('name') or '':32.32} born {p.get('born')} died {p.get('died')} "
              f"→ {died}  seg {sid} {ov:.0f}/{g.area:.0f} m²")
        n += 1
        if '--dry' not in sys.argv:
            e = H.setdefault(u, {}); s = e.setdefault('set', {})
            s['died'] = died; s['died_basis'] = f'on the line of Memorial Blvd, opened {born[:4]} (placeholder: the year before; {BLOG}, {MHS})'
            note = f'Stood on Memorial Blvd (segment {sid}), dies the year before it opened ({TAG}).'
            if note not in (e.get('notes') or ''): e['notes'] = ((e.get('notes') or '') + ' ' + note).strip()
            e['sources'] = sorted(set(e.get('sources', []) + [SRC, TAG]))
        break
print(n, 'buildings', '(dry run)' if '--dry' in sys.argv else '')
if '--dry' not in sys.argv: json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
