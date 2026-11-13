#!/usr/bin/env python3
"""
review_mcp1880.py — McPhillips 1880 buildings that went missing in the merge, for ?review=mcp1880 (index.html: the same
stepper as ?review=lots). Mike, 2026-11-09, after the Holy Trinity / Knox block: "yes" to a review of both lists.

    ~/.venvs/pfgis/bin/python tools/review_mcp1880.py

  - missing: pieces of data/mcphillips_1880.geojson with less than half their area covered by drawn buildings standing in
    October 1880 (any source — the same building is often drawn from the other 1880 data under another id). Pieces of one building (same name, touching) are one item. Y = add it, N = skip. Those inside a street
    as the viewer draws it today are flagged (the Golden Hotel stood where Portage Ave was later run through).
  - match: drawn buildings that took an undrawn 1880 piece's exact born date in the 1880 match (born_basis data_1880) — the
    way the Free Press Building got 1868. Y = a different, later building (re-date it), N = the same building (keep).
  - never: drawn buildings (any source) that die before they're born, or stand under 3 months — never really seen.
    Y = it stood (fix the dates), N = leave it.
Writes data/review_mcp1880.json.
"""
import os, re, json, math
import numpy as np
from shapely.geometry import shape, mapping
from shapely.ops import unary_union
from shapely import STRtree, transform as sh_transform
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
C_LON, C_LAT = -97.135515, 49.895396
MLON = 111320 * math.cos(math.radians(C_LAT)); MLAT = 111320
to_m = lambda g: sh_transform(g, lambda c: np.column_stack([(c[:, 0] - C_LON) * MLON, (c[:, 1] - C_LAT) * MLAT]))
FILES = ['pastforward_2026_assessment.geojson', 'pastforward_2026_osm.geojson', 'pastforward_2026_mcphillips1910.geojson',
         'pastforward_2026_stb1880.geojson', 'pastforward_2026_additions.geojson']
yr = lambda s: float(str(s)[:4]) if s and str(s)[:4].isdigit() else None
def yf(v):
    try: y, m, d = str(v)[:10].split('-'); return int(y) + (int(m) - 1) / 12 + (int(d) - 1) / 365
    except Exception: return yr(v)
T1880 = 1880.75
H = json.load(open(os.path.join(DATA, 'building_history.json')))['buildings']
D = []
for fn in FILES:
    for f in json.load(open(os.path.join(DATA, fn)))['features']:
        q = dict(f['properties']); u = q.get('pf_uid') or q.get('uid') or ''; h = H.get(u, {})
        if h.get('remove'): continue
        q.update(h.get('set') or {})
        try: s = to_m(shape(f['geometry'])).buffer(0)
        except Exception: continue
        if not s.is_empty: D.append((u, q, s, f['geometry'], fn))
ids = {d[0] for d in D}; T = STRtree([d[2] for d in D])
# streets as drawn (review_lots_streets.py's corridors, no edge slack)
cfg = open(os.path.join(HERE, '..', 'config.js')).read()
W = {k: float(v) for k, v in re.findall(r'(\w+): (\d+)', re.search(r'roadWidths: \{([^}]*)\}', cfg).group(1))}
streets = []
for f in json.load(open(os.path.join(DATA, 'wpg_roads_streetcar.geojson')))['features']:
    p = f['properties']; st = p.get('st_name') or ''
    major = st == 'Main' or (st == 'Portage' and int(p.get('from_right') or p.get('from_left') or 0) >= 200)
    try: streets.append((p.get('full_name') or st, to_m(shape(f['geometry'])).buffer(W.get(p.get('st_type'), 9) * (4 if major else 2) / 2, cap_style=2)))
    except Exception: pass
ST = STRtree([s for _, s in streets])
miss, match = [], []
for f in json.load(open(os.path.join(DATA, 'mcphillips_1880.geojson')))['features']:
    p = f['properties']; u = p.get('pf_uid', '')
    if p.get('type'): continue
    try: x = to_m(shape(f['geometry'])).buffer(0)
    except Exception: continue
    if x.is_empty or x.area < 4: continue
    cov = 0.0
    for i in T.query(x):
        du, q, s, g, fn = D[i]
        b, d = yf(q.get('born')) or -1e9, yf(q.get('died')) or 1e9
        if b <= T1880 < d: cov += s.intersection(x).area
        if s.intersection(x).area < 0.3 * min(s.area, x.area): continue
        if u not in ids and q.get('born_basis') == 'data_1880' and str(q.get('born'))[:10] == str(p.get('born'))[:10]:
            c = s.centroid
            match.append({'uid': du, 'kind': 'match', 'name': q.get('name'), 'born': q.get('born'), 'died': q.get('died'), 'floors': q.get('floors'),
                          'material': q.get('material'), 'file': fn, 'cx': round(c.x, 1), 'cz': round(-c.y, 1), 'view_year': 1881,
                          'geo': g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']], 'by_geo': [f['geometry']['coordinates']],
                          'by': f"1880 sheet: {p.get('name') or 'unnamed'} ({p.get('material')}, {p.get('floors')} fl, born {p.get('born')}, {p.get('source_sheet') or '?'})",
                          'yes': 'different (re-date)', 'no': 'same building', 'mcp_uid': u})
    if cov < 0.5 * x.area: miss.append((p, x, f['geometry']))
# group touching pieces with the same name
groups = []
for p, x, g in miss:
    for G in groups:
        if G['name'] == p.get('name') and G['x'].distance(x) < 1.0: G['ps'].append(p); G['x'] = G['x'].union(x); G['gs'].append(g); break
    else: groups.append({'name': p.get('name'), 'ps': [p], 'x': x, 'gs': [g]})
items = []
for G in groups:
    ps = G['ps']; c = G['x'].centroid; p0 = ps[0]
    born = min(str(p.get('born')) for p in ps); died = max((str(p.get('died')) for p in ps if p.get('died')), default=None)
    inst = [nm for i in ST.query(G['x']) for nm, s in [streets[i]] if s.intersection(G['x']).area > 0.4 * G['x'].area]
    vy = 1880 if not died or yr(died) > 1880.7 else max(1870, int(yr(died)) - 1)
    notes = '; '.join(sorted({str(p.get(k)) for p in ps for k in ('notes', 'cause_of_death') if p.get(k)}))
    items.append({'uid': p0['pf_uid'], 'uids': [p['pf_uid'] for p in ps], 'ids': [p['id'] for p in ps], 'kind': 'missing', 'name': G['name'],
                  'born': born, 'died': died, 'floors': max((p.get('floors') or 0) for p in ps), 'material': p0.get('material'),
                  'file': p0.get('source_sheet') or p0.get('source_file') or '?', 'cx': round(c.x, 1), 'cz': round(-c.y, 1), 'view_year': vy,
                  'geo': [g['coordinates'] for g in G['gs']], 'by_geo': None,
                  'by': f"{len(ps)} piece(s) on McPhillips 1880, not drawn" + (f" · in today's {', '.join(sorted(set(inst)))}" if inst else '') + (f" · {notes}" if notes else ''),
                  'yes': 'add', 'no': 'skip'})
never = []
for u, q, s, g, fn in D:
    b, d = yf(q.get('born')), yf(q.get('died'))
    if b is None or d is None or d - b >= 0.25 or q.get('type') in ('fence', 'walkway', 'bridge'): continue
    c = s.centroid
    never.append({'uid': u, 'kind': 'never', 'name': q.get('name'), 'born': q.get('born'), 'died': q.get('died'), 'floors': q.get('floors'),
                  'material': q.get('material'), 'file': fn, 'cx': round(c.x, 1), 'cz': round(-c.y, 1), 'view_year': int(b),
                  'geo': g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']], 'by_geo': None,
                  'by': f"{'dies before it is born' if d <= b else 'stands %d days' % round((d - b) * 365)} · born {q.get('born')} ({q.get('born_basis') or '?'}), died {q.get('died')} ({q.get('died_basis') or '?'})",
                  'yes': 'it stood (fix dates)', 'no': 'leave it'})
items.sort(key=lambda r: (r['cz'], r['cx'])); match.sort(key=lambda r: (r['cz'], r['cx'])); never.sort(key=lambda r: (r['cz'], r['cx']))
out = items + match + never
json.dump({'note': 'tools/review_mcp1880.py — ?review=mcp1880', 'items': out}, open(os.path.join(DATA, 'review_mcp1880.json'), 'w'), ensure_ascii=False)
print(len(items), 'missing buildings (from', len(miss), 'pieces);', len(match), 'matches;', len(never), 'never seen;', sum('in today' in r['by'] for r in items), 'missing ones in a street')
