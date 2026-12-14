#!/usr/bin/env python3
"""Run AFTER the issue_batch10/11, davis_house and blue_store tools. Keeps hand-placed wall_ad signs off the procedural window rows.
Windows (index.html addWindows): floor f rows at f*FH+0.9 .. +1.75 (ground: 0.4..0.4+0.78 FH for shopfronts) - so a wall sign set by 'y' fractions
of the wall height lands on glass. For every wall_ad in a history set (src b10/b11, or Davis House):
  * topM pairs are [lower, upper] metres down from the false front's top (main_1878_photo convention); an inverted pair is swapped;
  * a y-band that overlaps a window row is moved: false-front building -> the board on the false front above the roof (topM [0.85, 0.1]);
    otherwise into the widest gap between window rows that fits it (shrunk to the gap); no gap >= 0.45 m -> a roof board."""
import os, json
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'); FHM = {'wood': 3.2, 'wood_residential': 3.2, 'log': 2.8, 'wood_industrial': 3.8}
hp = os.path.join(D, 'building_history.json'); HJ = json.load(open(hp)); H = HJ['buildings']; P = {}
for fn in ('pastforward_2026', 'pastforward_2026_additions'):
    for f in json.load(open(os.path.join(D, fn + '.geojson')))['features']:
        p = f['properties']; u = p.get('uid') or p.get('pf_uid')
        if u: P[u] = p
moved = swapped = 0
ap = os.path.join(D, 'pastforward_2026_additions.geojson'); AJ = json.load(open(ap))
items = [(P.get(u, {}), e.get('set') or {}) for u, e in H.items()] + [({}, f['properties']) for f in AJ['features'] if str(f['properties'].get('source_file', '')).startswith('tools/issue_batch1')]
for base, s in items:
    if not s.get('signs'): continue
    q = {**base, **s}; fl = float(q.get('floors') or 1); fh = float(q.get('floor_height') or FHM.get(q.get('material'), 3.2)); h = fl * fh
    rows = [(0.4, max(0.9 + 1.75, 0.9 + 0.78 * fh))] + [(f * fh + 0.9, f * fh + 2.65) for f in range(1, int(-(-fl // 1)))]
    gaps = []; y = 0.0
    for a, b in rows:
        if a - y >= 0.45: gaps.append((y, a))
        y = max(y, b)
    if h - y >= 0.45: gaps.append((y, h))
    for x in s['signs']:
        if x.get('kind') != 'wall_ad' or not (x.get('src') in ('b10', 'b11') or 'DAVIS' in str(x.get('t'))): continue
        if 'topM' in x:
            if x['topM'][0] < x['topM'][1]: x['topM'] = [x['topM'][1], x['topM'][0]]; swapped += 1
            continue
        y0, y1 = (x.get('y') or [0.72, 0.88]); a, b = y0 * h, y1 * h
        if not any(min(b, w1) - max(a, w0) > 0.15 for w0, w1 in rows): continue
        mid = (a + b) / 2; x.pop('y', None)
        if s.get('false_front') or q.get('false_front'): x['topM'] = [0.85, 0.1]
        else:
            fit = [g for g in gaps if g[1] - g[0] >= 0.45]
            if fit:
                g = min(fit, key=lambda g: abs((g[0] + g[1]) / 2 - mid)); x['y'] = [round((g[0] + 0.05) / h, 3), round((g[1] - 0.05) / h, 3)]
            else: x['topM'] = [0.1, -1.5]
        moved += 1
json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False); json.dump(AJ, open(ap, 'w'), ensure_ascii=False); print('moved', moved, 'swapped', swapped)
