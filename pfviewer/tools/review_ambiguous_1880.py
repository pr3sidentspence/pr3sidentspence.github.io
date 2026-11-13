#!/usr/bin/env python3
"""
review_ambiguous_1880.py — a review layer for Planimetro: the 1880↔1906 match groups classed 'ambiguous' (not rejected), which
build_pastforward.py treated as one building drawn with the 1906 outline from 1880 (so the 1880 building's own outline was lost),
plus Mike's ~/sandbox/Ten_Years_in_Winnipeg.geojson (footprints guessed from Begg's 1869 map, never in pfviewer before).
Mike, 2026-11-10: "your list for me to review will actually be a geojson file that I will look at in planimetro with beggs = log,
1880 = wood, and 1906 = brick (we will never use these materials in pfviewer, they are just for ease of me reviewing them)."

    ~/.venvs/pfgis/bin/python tools/review_ambiguous_1880.py [OUT]     (default ~/sandbox/review_1869_1880_1906.geojson)

Nothing in data/ is changed. Groups: 'ambiguous', 'base_addition' and 'shrink' (not rejected) — the second Holy Trinity
(m0129) shows base_addition can be two buildings too. Uses only fields Planimetro shows (Mike: "otherwise they are pretty much
invisible to me"):
  material       log = Begg 1869 (Mike's footprints), wood = McPhillips 1880, brick = Goad 1906 — review colours only
  _review_source '1880' / '1906' (Planimetro's colour-by-source and active-layer toggle); 'begg' for Mike's
  group          'm0129 base_addition' — the match group and how the matcher classed it (search group:m0129); 'begg1869'
  source_sheet   (Source notes) source · the group's overlap: IoU, % of the 1880 side inside 1906 and v.v. · pieces per side
  notes          pfviewer now: 'drawn 1875-11-12 → 1904-08-01' or 'NOT drawn'; then the source's own notes
  born / died    pfviewer's dates where it draws the piece, else the source's own (Begg: Mike's 1868-08-01)
  id             1…N, unique in this file; pf_uid the source piece's own (Begg: uuid5, as tools/begg_1869_map.py mints them)
1906 outlines are pfviewer's current ones where it draws the piece (hand edits included), else data/goad_1906.geojson.
"""
import json, os, sys, uuid
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/sandbox/review_1869_1880_1906.geojson')
BEGG = os.path.expanduser('~/sandbox/Ten_Years_in_Winnipeg.geojson')
load = lambda fn: json.load(open(os.path.join(DATA, fn)))['features']
uidof = lambda p: p.get('pf_uid') or p.get('uid') or ''

H = json.load(open(os.path.join(DATA, 'building_history.json')))['buildings']
drawn = {}   # uid → (feature, born, died) as pfviewer has it now
for fn in ('pastforward_2026_assessment.geojson', 'pastforward_2026_additions.geojson', 'pastforward_2026_osm.geojson',
           'pastforward_2026_stb1880.geojson', 'pastforward_2026_mcphillips1910.geojson'):
    if not os.path.exists(os.path.join(DATA, fn)): continue
    for f in load(fn):
        u = uidof(f['properties']); h = H.get(u, {})
        if not u or h.get('remove'): continue
        s = h.get('set', {}); drawn[u] = (f, s.get('born', f['properties'].get('born')), s.get('died', f['properties'].get('died')))
m1880 = {uidof(f['properties']): f for f in load('mcphillips_1880.geojson')}
g1906 = {uidof(f['properties']): f for f in load('goad_1906.geojson')}

CLASSES = ('ambiguous', 'base_addition', 'shrink')
def feat(geom, sp, material, rsrc, group, srcnote, u):
    d = drawn.get(u)
    p = {k: sp[k] for k in ('name', 'floors', 'roof_type', 'cause_of_death') if sp.get(k) not in (None, '')}
    now = f"pfviewer: drawn {d[1] or '?'} \u2192 {d[2] or 'standing'}" if d else 'pfviewer: NOT drawn'
    p.update({'id': len(out) + 1, 'pf_uid': u, 'material': material, '_review_source': rsrc, 'group': group, 'source_sheet': srcnote,
              'notes': now + (' | ' + sp['notes'] if sp.get('notes') else ''),
              'born': d[1] if d else sp.get('born'), 'died': d[2] if d else sp.get('died')})
    return {'type': 'Feature', 'geometry': geom, 'properties': {k: v for k, v in p.items() if v is not None}}

out, ng = [], Counter()
for m in json.load(open(os.path.join(DATA, 'mcphillips_goad_1906.matches.json')))['matches']:
    if m['classification'] not in CLASSES or m.get('status') == 'rejected' or not m.get('uids_1880') or not m.get('uids_1906'): continue
    ng[m['classification']] += 1; mt = m['metrics']
    grp = f"{m['match_id']} {m['classification']}"
    ov = (f"IoU {mt['iou']:.2f}, 1880 {mt['containment_1880']:.0%} inside 1906, 1906 {mt['containment_1906']:.0%} inside 1880, "
          f"{len(m['uids_1880'])}\u00d71880 / {len(m['uids_1906'])}\u00d71906")
    for u in m['uids_1880']:
        f = m1880.get(u)
        if f: out.append(feat(f['geometry'], f['properties'], 'wood', '1880', grp, 'McPhillips 1880 \u00b7 ' + ov, u))
    for u in m['uids_1906']:
        f = drawn[u][0] if u in drawn else g1906.get(u)
        if f: out.append(feat(f['geometry'], f['properties'], 'brick', '1906', grp, 'Goad 1906 \u00b7 ' + ov, u))
nb = 0
for f in json.load(open(BEGG))['features']:
    p = f['properties']; u = str(uuid.uuid5(uuid.NAMESPACE_URL, 'ten_years_in_winnipeg/%d' % p['id']))
    q = {**p, 'name': (p.get('name') or '').strip() or None}
    out.append(feat(f['geometry'], q, 'log', 'begg', 'begg1869', f"Begg 1869 map, Mike's footprint #{p['id']} (relational map)", u)); nb += 1
json.dump({'type': 'FeatureCollection', 'features': out}, open(OUT, 'w'), ensure_ascii=False)
from collections import Counter
print(OUT); print(dict(ng), 'groups;', Counter(f['properties']['material'] for f in out), ';', nb, 'Begg pieces')
print('1880 pieces drawn in pfviewer now:', sum(1 for f in out if f['properties']['material'] == 'wood' and not f['properties']['notes'].startswith('pfviewer: NOT')))
