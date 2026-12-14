#!/usr/bin/env python3
"""
review_1880_all.py — every building standing on 1 Aug 1880 (the McPhillips survey), one by one, for ?review=1880 (index.html:
the same stepper as ?review=lots). Mike, 2026-11-12: "everything on the 1880 McPhillips sheets should be rendered at least in
1880. Then we will do a one by one review of every building from 1880 to find out accurate born died addition etc dates."

    ~/.venvs/pfgis/bin/python tools/review_1880_all.py

  - Items: drawn buildings (any layer, history applied) standing on 15 Aug 1880, plus 1880 sheet pieces drawn only through a
    1906 outline (folded). Touching pieces with the same name are one item.
  - Each item lists its born / died as drawn and on what basis (hand, Begg, or a procedural placeholder), the 1880 sheet pieces it
    stands for (red outline, when they differ from the drawn one), and what replaces it.
  - Y = the dates are right, N = they need fixing (the viewer asks for a note: the right dates, an addition, a source).
  - Order: placeholders first (1880 sheet pieces, then others), walking the town in 120 m bands north → south, snaking east / west; then the hand-dated ones.
Writes data/review_1880_all.json.
"""
import os, json, math
import numpy as np
from shapely.geometry import shape
from shapely.ops import unary_union
from shapely import STRtree, transform as sh_transform
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
C_LON, C_LAT = -97.135515, 49.895396
MLON = 111320 * math.cos(math.radians(C_LAT)); MLAT = 111320
to_m = lambda g: sh_transform(g, lambda c: np.column_stack([(c[:, 0] - C_LON) * MLON, (c[:, 1] - C_LAT) * MLAT]))
FILES = ['pastforward_2026_assessment.geojson', 'pastforward_2026_osm.geojson', 'pastforward_2026_mcphillips1910.geojson',
         'pastforward_2026_stb1880.geojson', 'pastforward_2026_additions.geojson']
S = 1880 + 7 / 12 + 14 / 365   # 15 Aug 1880 — the view date too
def yf(v):   # tolerant: some sheet dates are malformed ('1895-0-01')
    if not v: return None
    try: return int(v[:4]) + (max(1, int(v[5:7])) - 1) / 12 + (max(1, int(v[8:10])) - 1) / 365
    except (ValueError, TypeError):
        try: return int(str(v)[:4])
        except ValueError: return None
PROCEDURAL = ('present_by_1880', 'data_1880', 'before review id', 'became review id', 'gone by 1906', 'absent_from_1906_survey',
              'placeholder', 'roll', 'neighbours', 'after_predecessor', 'procedural', "bird's-eye view 1880 (present by then; build date unk")
proc = lambda basis: not basis or any(str(basis).startswith(k) for k in PROCEDURAL)   # a born date from no source
H = json.load(open(os.path.join(DATA, 'building_history.json')))['buildings']

# ── drawn buildings, as pfviewer draws them ──
D = []   # (uid, props, shape_m, geometry, file)
for fn in FILES:
    for f in json.load(open(os.path.join(DATA, fn)))['features']:
        q = dict(f['properties']); u = q.get('pf_uid') or q.get('uid') or ''; h = H.get(u, {})
        if h.get('remove') or q.get('type') in ('fence', 'walkway', 'bridge'): continue
        q.update(h.get('set') or {})
        if h.get('phases'):   # standing from the first phase to the last one's end
            ph = h['phases']; q['born'] = min((p.get('born') or q.get('born') or '9999') for p in ph)
            ds = [p.get('died') for p in ph]; q['died'] = None if None in ds else max(ds)
            q['_phases'] = [f"{p.get('phase') or ''} {p.get('born') or ''}".strip() for p in ph]
        try: s = to_m(shape(f['geometry'])).buffer(0)
        except Exception: continue
        if not s.is_empty: D.append((u, q, s, f['geometry'], fn))
standing = lambda q: (yf(q.get('born')) or -1e9) <= S < (yf(q.get('died')) or 1e9)
byuid = {d[0]: d for d in D}
T = STRtree([d[2] for d in D])

# ── the 1880 sheet ──
m1880 = {f['properties']['pf_uid']: f for f in json.load(open(os.path.join(DATA, 'mcphillips_1880.died_corrected.geojson')))['features']
         if not f['properties'].get('type') and not H.get(f['properties']['pf_uid'], {}).get('remove')}
M = json.load(open(os.path.join(DATA, 'mcphillips_goad_1906.matches.json')))['matches']
partner = {}
for m in M:
    if m.get('classification') == 'no_match' or m.get('status') == 'rejected': continue
    for a in m.get('uids_1880') or []: partner.setdefault(a, set()).update(m.get('uids_1906') or [])
SURVEY = unary_union([to_m(shape(f['geometry'])).buffer(0).buffer(60) for f in m1880.values()])   # the sheets' reach, roughly
rep = {}   # drawn uid → 1880 pieces it stands for
for u, f in m1880.items():
    if u in byuid: rep.setdefault(u, []).append(u); continue
    for v in partner.get(u, ()):
        if v in byuid and standing(byuid[v][1]): rep.setdefault(v, []).append(u)

# ── what replaces each drawn building: a later drawn piece over at least a quarter of it, born after it ──
def successors(s, q):
    b = yf(q.get('born')) or 0; out = []
    for i in T.query(s):
        u2, q2, s2, g2, _ = D[i]; b2 = yf(q2.get('born'))
        if b2 is None or b2 <= max(b, S) or s2.intersection(s).area < 0.25 * min(s.area, s2.area): continue
        out.append((b2, q2.get('name') or 'unnamed', q2.get('born'), u2))
    return sorted(out)[:3]

# ── items: standing drawn buildings, same-name touching pieces grouped ──
cand = [d for d in D if standing(d[1])]
groups = []
for d in cand:
    nm = d[1].get('name')
    for G in groups:
        if nm and G['name'] == nm and G['x'].distance(d[2]) < 1.0: G['ds'].append(d); G['x'] = G['x'].union(d[2]); break
    else: groups.append({'name': nm, 'ds': [d], 'x': d[2]})
items = []
for G in groups:
    ds = G['ds']; c = G['x'].centroid; q0 = ds[0][1]
    reps = sorted({r for d in ds for r in rep.get(d[0], [])})
    folded = [r for r in reps if r not in byuid]
    bases = sorted({str(d[1].get(k)) for d in ds for k in ('born_basis', 'died_basis') if d[1].get(k)})
    hand = not all(proc(d[1].get('born_basis')) for d in ds)
    born = min(str(d[1].get('born')) for d in ds); died = max((str(d[1].get('died')) for d in ds if d[1].get('died')), default=None)
    succ = sorted({x for d in ds for x in successors(d[2], d[1])})[:3]
    phases = [p for d in ds for p in d[1].get('_phases', [])]
    src = sorted({d[4].replace('pastforward_2026_', '').replace('.geojson', '') for d in ds})
    fp = sorted({str(d[1].get('footprint_source')) for d in ds if d[1].get('footprint_source')})
    by = [f"{len(ds)} piece(s), {'/'.join(src)}" + (f" · {fp[0][:60]}" if fp else '') + (f" · on the 1880 sheet as {len(reps)} piece(s)" if reps else ' · not on the 1880 sheet'),
          'basis: ' + ('; '.join(b[:70] for b in bases[:3]) or 'none recorded') + ('' if hand else ' (all placeholders)')]
    if folded: by.append(f"{len(folded)} 1880 piece(s) drawn only through this outline (red: " + ', '.join(sorted({m1880[r]['properties'].get('name') or 'unnamed' for r in folded}))[:80] + ')')
    if not reps and SURVEY.contains(c): by.append('inside the 1880 survey but not on its sheets — built later?')
    if phases: by.append('phases: ' + ' · '.join(phases)[:160])
    if succ: by.append('then: ' + ' · '.join(f"{n} {b}" for _, n, b, _ in succ))
    geo = [g for d in ds for g in (d[3]['coordinates'] if d[3]['type'] == 'MultiPolygon' else [d[3]['coordinates']])]
    items.append({'uid': ds[0][0], 'uids': [d[0] for d in ds], 'ids': reps, 'kind': 'y1880', 'name': G['name'],
                  'born': born, 'died': died, 'floors': max((d[1].get('floors') or 0) for d in ds), 'material': q0.get('material'),
                  'file': '/'.join(src), 'cx': round(c.x, 1), 'cz': round(-c.y, 1), 'view_date': '1880-08-15', 'hand': hand,
                  'geo': geo, 'by_geo': [m1880[r]['geometry']['coordinates'] for r in folded if m1880[r]['geometry']['type'] == 'Polygon'] or None,
                  'by': '\n'.join(by), 'yes': 'dates ok', 'no': 'needs fixing', 'ask_note': 'no'})
# 1880 pieces with nothing standing for them (the audit should leave only the 1837–53 fort wall)
drawn_for = {r for v in rep.values() for r in v}
lost = [u for u in m1880 if u not in drawn_for and not (u in byuid and standing(byuid[u][1]))]
BAND = 120
def order(r):
    b = math.floor(-r['cz'] / BAND)   # north first (cz grows south)
    return (r['hand'], not r['ids'], -b, r['cx'] if b % 2 else -r['cx'])
items.sort(key=order)
json.dump({'note': 'tools/review_1880_all.py — ?review=1880', 'items': items}, open(os.path.join(DATA, 'review_1880_all.json'), 'w'), ensure_ascii=False)
print(len(items), 'items from', len(cand), 'standing pieces;', sum(not r['hand'] for r in items), 'all-placeholder,', sum(r['hand'] for r in items), 'with a hand date;',
      sum(bool(r['ids']) for r in items), 'stand for 1880 sheet pieces,', sum(not r['ids'] for r in items), 'from other sources;',
      sum(bool(r['by_geo']) for r in items), 'with folded 1880 pieces;', sum('inside the 1880 survey' in r['by'] for r in items), 'inside the survey but not on it')
print(len(lost), '1880 pieces with nothing standing for them:', [(u[:8], m1880[u]['properties'].get('name')) for u in lost[:10]])
