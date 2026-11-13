#!/usr/bin/env python3
"""
review_2026_11_10.py — applies Mike's Planimetro review of the 1869/1880/1906 match groups
(tools/sources/review_2026_11_10/verdicts.py; ids from tools/review_ambiguous_1880.py, kept in ids.json) to pfviewer.

    ~/.venvs/pfgis/bin/python tools/review_2026_11_10.py

Mike, 2026-11-10: "apply what we're relatively confident in" — verdicts marked yes / likely (and every 'gone'); the
possibly / maybe ones and the open questions are left as they were (the 1880 outline folded into the 1906 building).

Before this, build_pastforward.py drew each matched group once, with the 1906 outline from 1880 (the 1880 outlines
were dropped). Now:
  - 1880 pieces that were replaced, altered, or gone are drawn as their own buildings (McPhillips outline, storeys and
    material; born as the sheet has it, or present by 1880), in data/pastforward_2026_additions.geojson;
  - the 1906 buildings that follow them get a change date T in (1880, 1906] — the same centre-weighted procedural date
    build_pastforward.py gives the 1906-only buildings — unless they already carry a hand date after 1880;
  - a replaced piece dies before its successor's construction starts (pfviewer's construction-time formula); an
    altered one (expanded / addition / merged / split / shrink / part) changes outline at T in a day (died_by
    'altered', the new outline built in a day);
  - 'same' pairs (one building, both surveys) stay as they were: the 1906 outline from 1880;
  - any other 1906 piece that overlaps a drawn 1880 piece also gets a T, so the two never stand together;
  - Begg 1869 pieces: those the review links to an 1880 piece push that building back to the Begg date (1868-08-01,
    Mike's file) with Begg's name until the 1880 survey (when the name changed isn't known); those gone before 1880
    are drawn from Mike's footprints.
  - fixes: 677 and 686 removed, spikes taken out of 945, 1047 and 1373 (single-phase geometry), Ashdown re-dated.
Mike, 2026-11-12: "I think everything on the 1880 McPhillips sheets should be rendered at least in 1880" (a one-by-one review of
the 1880 buildings comes later). So every 1880 piece that no confident verdict accounts for gets a default by its group's match
class: 'ambiguous' → replaced by the 1906 pieces over it; 'base_addition' / 'shrink' → altered into them (the outline changes in a
day at T). A defaulted piece with no 1906 piece over it is gone at a procedural date in 1881–1906. The possibly / maybe verdicts
count as unreviewed here. The audit at the end checks the whole 1880 sheet stands on 1 Aug 1880.
Re-runnable: this tool's own additions and the history entries it wrote are replaced (history notes carry TAG).
"""
import json, os, sys, math, uuid, importlib.util
import warnings; warnings.filterwarnings('ignore', category=DeprecationWarning)   # shapely.ops.transform
from shapely.geometry import shape, mapping
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
SRC = os.path.join(HERE, 'sources', 'review_2026_11_10')
sys.path.insert(0, os.path.join(HERE, '..', 'matching'))
from build_pastforward import center_shifted_born, classify_date, iso_from_fraction, unit_hash, CENTER_BIAS_DEFAULT
spec = importlib.util.spec_from_file_location('verdicts', os.path.join(SRC, 'verdicts.py')); vm = importlib.util.module_from_spec(spec); spec.loader.exec_module(vm)
TAG = 'tools/review_2026_11_10.py'
CONF = {'yes', 'likely'}
BEGG_FILE = os.path.expanduser('~/sandbox/Ten_Years_in_Winnipeg.geojson')
SAME_AS = {'McIvor': [781, 782]}
IDS = {int(k): v for k, v in json.load(open(os.path.join(SRC, 'ids.json'))).items()}   # id → [pf_uid, '1880'|'1906'|'begg', group]
load = lambda fn: json.load(open(os.path.join(DATA, fn)))['features']
uidof = lambda p: p.get('uid') or p.get('pf_uid')
year = lambda iso: int(iso[:4]) + (int(iso[5:7]) - 1) / 12 + (int(iso[8:10]) - 1) / 365

# ── sources ──
m1880 = {f['properties']['pf_uid']: f for f in load('mcphillips_1880.died_corrected.geojson')}
begg = {str(uuid.uuid5(uuid.NAMESPACE_URL, 'ten_years_in_winnipeg/%d' % f['properties']['id'])): f for f in json.load(open(BEGG_FILE))['features']}
hp = os.path.join(DATA, 'building_history.json'); HJ = json.load(open(hp)); H = HJ['buildings']
# this tool's earlier history writes, undone so a re-run starts from the state before it
for u, e in list(H.items()):
    mine = e.pop('_review_2026_11_10', None)
    if mine is None: continue
    if mine.get('created'): del H[u]; continue
    e['set'] = {**{k: v for k, v in e.get('set', {}).items() if k not in mine.get('set_keys', [])}, **mine.get('set_before', {})}
    if not e['set']: e.pop('set')
    for k in ('remove', 'phases'):
        if k in mine.get('restore', {}): e[k] = mine['restore'][k]
        elif k in mine.get('added', []): e.pop(k, None)
    e['notes'] = (e.get('notes') or '').split(' [' + TAG)[0]
drawn = {}   # 1906 uid → feature as pfviewer draws it (history 'set' applied)
for f in load('pastforward_2026_assessment.geojson'):
    u = uidof(f['properties'])
    if u: drawn[u] = {**f, 'properties': {**f['properties'], **H.get(u, {}).get('set', {})}}

def geom(i):
    u, src, _ = IDS[i]
    if src == '1880': return shape(m1880[u]['geometry'])
    if src == 'begg': return shape(begg[u]['geometry'])
    return shape(drawn[u]['geometry']) if u in drawn else None
G = {i: (lambda g: g if g is None or g.is_valid else g.buffer(0))(geom(i)) for i in IDS}   # a few digitized outlines self-touch
# Begg pieces Mike drew as the whole parcel where the building was a small one on the street — Mike, 2026-11-12: Henry Coture,
# butcher, "should probably be a small structure fronting main st. (the footprint as mapped was the entire parcel)": a
# w × d m box on the parcel's Main St edge (sizes a guess: a one-storey frame shop)
FRONT_ON_MAIN = {1566: (6.0, 9.0)}
def _front_box():
    import pyproj
    from shapely.ops import transform, unary_union
    from shapely.geometry import Polygon, Point
    fw = pyproj.Transformer.from_crs(4326, 26914, always_xy=True).transform; bw = pyproj.Transformer.from_crs(26914, 4326, always_xy=True).transform
    main = unary_union([transform(fw, shape(f['geometry'])) for f in load('wpg_roads.geojson') if (f['properties'].get('st_name') or '').upper() == 'MAIN'])
    for i, (w, d) in FRONT_ON_MAIN.items():
        g = transform(fw, G[i]); g = max(g.geoms, key=lambda q: q.area) if g.geom_type == 'MultiPolygon' else g   # (Mike's outline is a multipolygon)
        cs = list(g.exterior.coords); c = g.centroid
        (ax, ay), (bx, by) = min(((cs[k], cs[k + 1]) for k in range(len(cs) - 1)), key=lambda e: Point((e[0][0] + e[1][0]) / 2, (e[0][1] + e[1][1]) / 2).distance(main))
        L = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L, (by - ay) / L; nx, ny = -uy, ux
        mx, my = (ax + bx) / 2, (ay + by) / 2
        if nx * (c.x - mx) + ny * (c.y - my) < 0: nx, ny = -nx, -ny   # inward
        w = min(w, L); box = Polygon([(mx - ux * w / 2, my - uy * w / 2), (mx + ux * w / 2, my + uy * w / 2),
                                      (mx + ux * w / 2 + nx * d, my + uy * w / 2 + ny * d), (mx - ux * w / 2 + nx * d, my - uy * w / 2 + ny * d)])
        G[i] = transform(bw, box)
_front_box()
def overlaps(n, src='1880', share=0.1):
    """review pieces of `src` overlapping piece n by more than `share` of either one's area"""
    g = G[n]
    return [i for i in IDS if IDS[i][1] == src and G[i] is not None and g.intersects(G[i])
            and g.intersection(G[i]).area > share * min(g.area, G[i].area)]
ids = lambda x: [j for i in x for j in SAME_AS.get(i, [i])] if isinstance(x, list) else x

# ── verdicts → links ──
links, gone, skipped = [], {}, []   # links: (older, newer, 'replace'|'alter'|'same', note)
for v in vm.V:
    k = v[0]
    if k == 'same':
        _, old, new, how, cert, note = v
        if cert not in CONF: skipped.append(v); continue
        for n in ids(new):
            for o in (overlaps(n) if old == 'all' else ids(old)):
                links.append((o, n, 'same' if how == 'same' else 'alter', note))
    elif k in ('replaces', 'new'):
        new, old, exc, cert, note = (v[1], v[2], v[3], v[4], v[5]) if k == 'replaces' else (v[1], 'all', [], v[2], v[3])
        if cert not in CONF: skipped.append(v); continue
        for n in ids(new):
            for o in (overlaps(n) if old == 'all' else ids(old)):
                if o not in exc and IDS[o][1] != '1906': links.append((o, n, 'replace', note))
    elif k == 'gone':
        for o in v[1]: gone[o] = (v[2], v[3])

# Defaults for the rest (Mike, 2026-11-12: every 1880 building drawn at least in 1880): pieces no confident verdict covers
DEFAULT = {'ambiguous': 'replace', 'base_addition': 'alter', 'shrink': 'alter'}
_elsewhere = {uidof(f['properties']) for f in load('pastforward_2026_assessment.geojson')} | \
             {uidof(f['properties']) for f in load('pastforward_2026_additions.geojson') if f['properties'].get('source_file') != TAG}
_covered = {o for o, n, k, _ in links} | set(gone)
defaults = set()
for i, (u, src, grp) in IDS.items():
    how = DEFAULT.get(grp.split()[-1])
    if src != '1880' or not how or i in _covered or u in _elsewhere or G[i] is None: continue
    for n in IDS:
        if IDS[n][2] == grp and IDS[n][1] == '1906' and G[n] is not None and G[n].intersects(G[i]) \
                and G[n].intersection(G[i]).area > 0.05 * min(G[n].area, G[i].area):
            links.append((i, n, how, f'default for an unreviewed {grp.split()[-1]} group'))
    defaults.add(i)

# Begg → 1880 links: the Begg date and name go onto whatever pfviewer draws for the 1880 piece
begg_links = [(o, n) for o, n, kind, _ in links if IDS[o][1] == 'begg' and IDS[n][1] == '1880']
begg_for = lambda o: [b for b, n in begg_links if n == o]
links = [l for l in links if not (IDS[l[0]][1] == 'begg' and IDS[l[1]][1] == '1880')]
SPECIAL = {617}   # Ashdown: its own phases below
links = [l for l in links if l[1] not in SPECIAL]

# 1880 pieces drawn on their own: replaced, altered, or gone
draw = {o for o, n, kind, _ in links if kind != 'same' and IDS[o][1] != '1906'} | {o for o in gone if IDS[o][1] in ('1880', 'begg')} | defaults
# Begg pieces folded into a drawn 1880 piece aren't drawn themselves
draw -= {b for b, n in begg_links}

# ── change dates for the 1906 pieces ──
PLACEHOLDER = {'present_by_1880', 'data_1880', 'provisional_1880'}
def lead_years(p):
    """construction time before born, as index.html's constructionYears (CONFIG.construction: 1–24 months, masonry ×1.3)"""
    if (p.get('construction_months') or 0) > 0: return p['construction_months'] / 12
    fl, area = float(p.get('floors') or 1), float(p.get('area_m2') or 100)
    s = min(1, 0.55 * min(1, max(0, (fl - 1) / 5)) + 0.45 * min(1, area / 2000))
    m = 1 + 23 * s ** 1.5
    if p.get('material') in ('brick', 'brick_veneer', 'stone', 'concrete'): m = min(24, m * 1.3)
    return m / 12
def iso(y):
    yy = int(y); d = (y - yy) * 365; mm = min(12, 1 + int(d // 30.4)); dd = min(28, 1 + int(d - (mm - 1) * 30.4))
    return f'{yy:04d}-{mm:02d}-{dd:02d}'

T, conflicts = {}, []   # 1906 id → (born iso, re-dated?)
def date_1906(n):
    u = IDS[n][0]; f = drawn.get(u)
    if f is None or H.get(u, {}).get('remove') or n in SPECIAL: return
    p = f['properties']; h = H.get(u, {})
    if h.get('phases'):   # hand phases (Leland, McIntyre Block): the earliest phase's born
        b = min((ph.get('born') or p.get('born') or '') for ph in h['phases'])
        if b > '1880-08-01': T[n] = (b, False)
        else: conflicts.append((n, f'phases from {b}; left as is')); T[n] = (None, False)
        return
    hand = 'born' in h.get('set', {}) or p.get('born_basis') not in PLACEHOLDER
    if hand and p.get('born') and p['born'] > '1880-08-01': T[n] = (p['born'], False)
    elif hand: conflicts.append((n, f"hand-dated {p.get('born')} ({p.get('born_basis')}); left as is")); T[n] = (None, False)
    else:
        # build_pastforward's centre-weighted date in 1880–1906, squeezed to start after the survey (Aug 1880) plus this
        # building's construction time and a season, so the 1880 building it replaces stands at least until the survey
        t = year(center_shifted_born(u, f['geometry'], CENTER_BIAS_DEFAULT)); lo = 1880.6 + lead_years(p) + 0.25
        T[n] = (iso(lo + (t - 1880) / 26.5 * (1906.5 - lo)), True)
# to a fixed point: 1906 pieces on drawn pieces get a date; an 1880 'same' piece of a re-dated 1906 piece is drawn until then
while True:
    need = {n for o, n, kind, _ in links if o in draw}
    for o in draw:
        if IDS[o][1] == '1880': need |= set(overlaps(o, '1906', 0.05)) - SPECIAL
    for n in sorted(need - set(T)): date_1906(n)
    more = {o for o, n, kind, _ in links if kind == 'same' and n in T and T[n][1] and o not in draw and IDS[o][1] == '1880'}
    # unreviewed 1880 pieces under a re-dated 1906 piece: drawn until it is built (else a gap 1880 → T)
    more |= {o for n in T if T[n][1] for o in overlaps(n) if o not in draw}
    if not more: break
    draw |= more
reviewed = {o for o, n, k, _ in links} | set(gone) | {n for b, n in begg_links}
gaps = sorted(o for o in draw if o not in reviewed)
# Begg → an 1880 piece pfviewer still folds into a 1906 building from 1880: the 1880 outline from the Begg date to the survey
begg_only = {n for b, n in begg_links if n not in draw and not any(oo == n and k == 'same' for oo, nn, k, _ in links)}
draw |= begg_only
# an 1880 piece with a real died date (the sheet's notes: Courthouse & Gaol 1884) stands until then; the 1906 piece over it waits
def real_died(o):
    if IDS[o][1] != '1880': return None
    d = m1880[IDS[o][0]]['properties'].get('died'); k, _ = classify_date(d)
    return year(d) if k == 'real' else None
waited = []
for n, (b, redate) in list(T.items()):
    if not redate: continue
    p = drawn[IDS[n][0]]['properties']; fl = [x for x in (real_died(o) for o in overlaps(n) if o in draw) if x]
    if fl and year(b) < max(fl) + lead_years(p) + 0.1:
        T[n] = (iso(max(fl) + lead_years(p) + 0.1), True); waited.append(n)

# ── features for the drawn 1880 / Begg pieces ──
def born_of(o):
    u, src, _ = IDS[o]
    if src == 'begg': return begg[u]['properties'].get('born') or '1868-08-01', 'Begg 1869 map (Mike: present by 1869)'
    b = m1880[u]['properties'].get('born'); kind, _ = classify_date(b)
    if kind in ('real', 'provisional'): return b, 'data_1880'
    return '1880-08-01', 'present_by_1880'
feats, report, covered_early = [], [], []
for o in sorted(draw):
    u, src, grp = IDS[o]
    sp = (m1880[u] if src == '1880' else begg[u])['properties']
    q = {k: sp[k] for k in ('name', 'material', 'floors', 'roof_type', 'notes', 'cause_of_death') if sp.get(k) not in (None, '')}
    if isinstance(q.get('name'), str): q['name'] = q['name'].strip().replace('Watces', 'Watches')
    born, bb = born_of(o)
    bo = begg_for(o)
    if bo:
        bp = begg[IDS[bo[0]][0]]['properties']; born, bb = bp.get('born') or '1868-08-01', f'Begg 1869 map (review id {bo[0]}, linked by Mike)'
        q['names'] = [[None, 1880.6, bp['name'].strip()], [1880.6, None, q.get('name') or bp['name'].strip()]]
    deaths = []
    for oo, n, kind, note in links:
        if oo != o or n not in T or not T[n][0]: continue
        t = year(T[n][0])
        deaths.append((t - lead_years(drawn[IDS[n][0]]['properties']), 'replaced', n) if kind == 'replace' else (t, 'altered', n))   # 'same' too: outline swap
    if src == '1880':
        for n in overlaps(o, '1906', 0.05):
            if n in T and T[n][0] and all(d[2] != n for d in deaths): deaths.append((year(T[n][0]) - lead_years(drawn[IDS[n][0]]['properties']), 'replaced', n))
    if o in gone:
        when, note = gone[o]
        if isinstance(when, str) and when[:1].isdigit() and '-' in when: deaths.append((year(when), 'fire', None))
        elif when == 1880: deaths.append((year(iso_from_fraction(unit_hash(u, 'died'), 1870, 1880)), 'gone before 1880', None))
        elif isinstance(when, str):
            n = int(when)
            if n in T and T[n][0]: deaths.append((year(T[n][0]) - lead_years(drawn[IDS[n][0]]['properties']), 'replaced', n))
        if not deaths: deaths.append((year(iso_from_fraction(unit_hash(u, 'died'), 1881, 1906)), 'gone by 1906', None))
    if o in begg_only: deaths.append((1880.58, 'altered', None))   # the folded 1906 building takes over at the survey
    if o in defaults:
        mine = [n for oo, n, k, _ in links if oo == o]
        if mine and all(n in T and T[n][0] is None for n in mine): covered_early.append(o); continue   # a hand-dated 1906 piece already stands there in 1880
        if not deaths: deaths.append((year(iso_from_fraction(unit_hash(u, 'died'), 1881, 1906)), 'gone by 1906', None))
    dsrc = sp.get('died'); dk, _ = classify_date(dsrc)
    if src == '1880' and dk == 'real': deaths = [(year(dsrc), 'data_1880', None)]   # the sheet's own date beats a procedural one
    q.update({'born': born, 'born_basis': bb})
    if deaths:
        t, why, n = min(deaths, key=lambda d: d[0])
        if t <= year(born): conflicts.append((o, f'dies {iso(t)} before born {born}; skipped')); continue
        q['died'] = iso(t)
        q['died_basis'] = {'replaced': f'before review id {n} (built from {T.get(n, ("?",))[0]})', 'altered': f'became review id {n}' if n else 'drawn from 1880 as the 1906 outline (folded match)',
                           'fire': gone.get(o, ('', ''))[1], 'data_1880': 'data_1880'}.get(why, why)
        if why == 'altered': q['died_by'] = 'altered'
        if why == 'fire': q['died_by'] = 'fire'
    q.update({'uid': u, 'pf_uid': u, 'cohort': 'manual', 'source_file': TAG,
              'footprint_source': (f'McPhillips 1880 (review id {o}, {grp})' if src == '1880' else f"Mike's Ten_Years_in_Winnipeg.geojson (review id {o})"
                                   + (' — a %g x %g m box on its Main St edge (Mike: the parcel, not the building)' % FRONT_ON_MAIN[o] if o in FRONT_ON_MAIN else '')),
              'date_precision': {'born': 'year', 'died': 'decade'}})
    feats.append({'type': 'Feature', 'geometry': mapping(G[o]), 'properties': q})

# ── history: re-dated 1906 pieces, Begg names onto 'same' 1906 pieces, fixes ──
def put(u, name, sets=None, note='', **raw):
    created = u not in H
    e = H.setdefault(u, {'name': name}); mine = e.setdefault('_review_2026_11_10', {'created': created})
    if sets:
        mine['set_before'] = {k: e.get('set', {})[k] for k in sets if k in e.get('set', {})}
        mine['set_keys'] = sorted(set(mine.get('set_keys', [])) | set(sets))
        e['set'] = {**e.get('set', {}), **sets}
    for k, v in raw.items():
        if k in e: mine.setdefault('restore', {})[k] = e[k]
        else: mine.setdefault('added', []).append(k)
        e[k] = v
    e['notes'] = ((e.get('notes') or '') + f' [{TAG}: {note}]').strip()
alter_to = {n for o, n, kind, _ in links if kind != 'replace' and o in draw}
for n, (b, redate) in T.items():
    if not redate: continue
    u = IDS[n][0]; p = drawn[u]['properties']
    s = {'born': b, 'born_basis': 'procedural_infill', 'born_low': '1880', 'born_high': '1906', 'date_precision': {**p.get('date_precision', {}), 'born': 'decade'}}
    if n in alter_to: s['construction_months'] = 0.04   # the altered outline replaces the old one in a day
    put(u, p.get('name') or 'Goad piece', s, f'review id {n}: built after the 1880 survey (Mike\'s review 2026-11-10), date procedural in 1880–1906')
for b, o in begg_links:   # Begg → 1880 piece that stays folded into a 1906 one ('same')
    if o in draw: continue
    for oo, n, kind, _ in links:
        if oo == o and kind == 'same' and IDS[n][0] in drawn and n not in T:
            u = IDS[n][0]; p = drawn[u]['properties']; bp = begg[IDS[b][0]]['properties']
            put(u, p.get('name') or 'Goad piece', {'born': bp.get('born') or '1868-08-01', 'born_basis': 'Begg 1869 map',
                'names': [[None, 1880.6, bp['name'].strip()], [1880.6, None, p.get('name') or bp['name'].strip()]],
                'date_precision': {**p.get('date_precision', {}), 'born': 'year'}}, f'review id {n} = 1880 id {o} = Begg {bp["name"].strip()} (id {b})')
            report.append(f'Begg {b} → 1880 {o} → 1906 {n}: born 1868')
            break
    else:
        if o not in draw: report.append(f'Begg {b} → 1880 {o}: not applied (the 1880 piece is not drawn on its own and has no confident "same" 1906 piece)')
for i, why in ((677, 'a 1906 piece entirely inside 678 (Mike: "677 just shouldn\'t exist")'), (686, 'a sliver on the property line (Mike)')):
    put(IDS[i][0], drawn[IDS[i][0]]['properties'].get('name') or 'Goad piece', None, f'review id {i} removed: {why}', remove=True)
def despike(ring, tol=0.15, ang=20):
    k = math.cos(math.radians(ring[0][1])); P = [(x * 111320 * k, y * 110540) for x, y in ring[:-1]]; R = list(ring[:-1])
    changed = True
    while changed and len(P) > 3:
        changed = False
        for j in range(len(P)):
            a, b, c = P[j - 1], P[j], P[(j + 1) % len(P)]
            v1, v2 = (a[0] - b[0], a[1] - b[1]), (c[0] - b[0], c[1] - b[1]); l1, l2 = math.hypot(*v1), math.hypot(*v2)
            if l1 < tol or (l1 * l2 and math.degrees(math.acos(max(-1, min(1, (v1[0] * v2[0] + v1[1] * v2[1]) / (l1 * l2))))) < ang):
                del P[j], R[j]; changed = True; break
    return R + [R[0]]
for i in (945, 1047, 1373):
    u = IDS[i][0]; g = drawn[u]['geometry']; ring = despike(g['coordinates'][0])
    put(u, drawn[u]['properties'].get('name') or 'Goad piece', None, f'review id {i}: spike removed ({len(g["coordinates"][0]) - len(ring)} vertices)',
        phases=[{'phase': 'outline without the digitizing spike', 'geometry': {'type': 'Polygon', 'coordinates': [ring] + g['coordinates'][1:]}}])
# Ashdown (617): Begg p126 brick block finished Oct 1875, 3 storeys (MHS: "an existing, three-storey 1880s building" in 1904);
# McPhillips: expanded 1880. The existing phases (fire 11 Oct 1904, rebuilt) keep their dates; the first gets Begg's born
# and 3 storeys (it had 4, inferred from "two storeys taller" than before).
u = IDS[617][0]; e = H[u]; ph = [dict(x) for x in e['phases']]
ph[0].update({'born': '1875-10-01', 'floors': 3, 'material': 'brick', 'born_basis': 'Begg 1879 (p126): brick corner block finished Oct 1875, 72 x 28 ft, 3 storeys',
              'date_precision': {**ph[0].get('date_precision', {}), 'born': 'month'}})
put(u, e['name'], None, 'Begg p126: 1875 block 3 storeys, Oct 1875; MHS: three storeys before the 1904 fire (was 4)', phases=ph)

# 1880-only pieces whose procedural removal (build_pastforward: 'absent_from_1906_survey', spread over 1880–1906) fell before the
# survey: the same spread, squeezed to start after it (Aug 1880), so they stand on the sheet's date
early_died = []
for f in load('pastforward_2026_assessment.geojson'):
    p = f['properties']; u = uidof(p)
    if p.get('died_basis') != 'absent_from_1906_survey' or 'died' in H.get(u, {}).get('set', {}) or not p.get('died'): continue
    if year(p['died']) < 1880.6:
        put(u, p.get('name') or 'McPhillips piece', {'died': iso(1880.75 + (year(p['died']) - 1880) / 26.5 * (1906.5 - 1880.75))},
            'procedural removal fell before the 1880 survey; squeezed to after it'); early_died.append(u[:8])

json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
path = os.path.join(DATA, 'pastforward_2026_additions.geojson'); A = json.load(open(path))
already = {uidof(f['properties']) for f in A['features'] if f['properties'].get('source_file') != TAG}
dup = [f for f in feats if f['properties']['uid'] in already]
feats = [f for f in feats if f['properties']['uid'] not in already]
A['features'] = [f for f in A['features'] if f['properties'].get('source_file') != TAG] + feats
json.dump(A, open(path, 'w'), ensure_ascii=False)
print(len(feats), 'pieces drawn (1880 / Begg);', sum(1 for t in T.values() if t[1]), '1906 pieces re-dated;', len(skipped), 'verdicts skipped (possibly / maybe)')
for f in dup: print('  already drawn by another tool, left:', f['properties'].get('name'), f['properties']['uid'][:8])
for c in conflicts: print('  conflict:', *c)
for r in report: print(' ', r)
print(len(gaps), 'unreviewed 1880 pieces drawn because a 1906 piece over them was re-dated:', gaps)
print(len(waited), '1906 pieces moved later to wait for a real 1880 died date:', waited)
print(len(begg_only), 'Begg-linked 1880 pieces drawn to the survey:', sorted(begg_only))
print(len(early_died), '1880-only pieces whose procedural removal fell before the survey, moved after it')
print(len(defaults), 'unreviewed 1880 pieces drawn by default;', len(covered_early), 'left folded (a hand-dated 1906 piece stands there by 1880):', covered_early)

# ── audit: is every 1880 building standing on 1 Aug 1880? ──
S = 1880 + 7 / 12
def year(v):   # tolerant: some sheet dates are malformed ('1895-0-01')
    try: return int(v[:4]) + (max(1, int(v[5:7])) - 1) / 12 + (max(1, int(v[8:10])) - 1) / 365
    except (ValueError, TypeError): return int(str(v)[:4])
hist = lambda u, p: {**p, **H.get(u, {}).get('set', {})}
stand = {}
for fn in ('pastforward_2026_assessment.geojson', 'pastforward_2026_additions.geojson'):
    for f in load(fn):
        u = uidof(f['properties']); p = hist(u, f['properties']); e = H.get(u, {})
        if e.get('remove'): continue
        b = min([ph.get('born') or p.get('born') or '' for ph in e.get('phases', [])] + [p.get('born') or '']) if e.get('phases') else p.get('born')
        ok = (not b or year(b) <= S) and (not p.get('died') or year(p['died']) > S)
        stand[u] = stand.get(u, False) or ok
M = json.load(open(os.path.join(DATA, 'mcphillips_goad_1906.matches.json')))['matches']
partner = {}
for m in M:
    if m.get('classification') == 'no_match' or m.get('status') == 'rejected': continue
    for a in m.get('uids_1880') or []: partner.setdefault(a, set()).update(m.get('uids_1906') or [])
miss = {'not drawn, folded into 1906 pieces not standing in 1880': [], 'drawn but not standing in 1880': [], 'nowhere': []}
for u, f in m1880.items():
    p = f['properties']
    if p.get('type') or H.get(u, {}).get('remove'): continue
    if stand.get(u): continue
    if u in stand: miss['drawn but not standing in 1880'].append(u)
    elif any(stand.get(v) for v in partner.get(u, ())): continue   # folded: its 1906 outline stands in 1880
    elif partner.get(u): miss['not drawn, folded into 1906 pieces not standing in 1880'].append(u)
    else: miss['nowhere'].append(u)
print('audit, McPhillips 1880 pieces not standing on 1 Aug 1880:', {k: len(v) for k, v in miss.items()})
for k, v in miss.items():
    for u in v[:12]: print('   ', k[:20], u[:8], (m1880[u]['properties'].get('name') or '')[:40], m1880[u]['properties'].get('born'), m1880[u]['properties'].get('died'))
