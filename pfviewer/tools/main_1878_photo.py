#!/usr/bin/env python3
"""
main_1878_photo.py — the west side of Main St between Stobart, Eden & Co.'s block and the Court House, from two photos Mike
dated 1878 (2026-11-12: "I think 1878 is a good date for that photo"; one looks north up Main from Archibald Wright's, the
other across Main at the block with the rearing horses on the Rossin House roof at the right).

    ~/.venvs/pfgis/bin/python tools/main_1878_photo.py

Writes `set` entries in data/building_history.json (merged; notes once; re-runnable):
  - McPhillips 1880 pieces 602–610 (review ids of tools/review_2026_11_10.py, drawn by it from Aug 1880): standing by 1878
    (Mike: "date to standing in 1878") — born 1878-06-01, a 'present by' date;
  - the four on the street line (602, 603, 604, 609 — J. R. Cameron & Co. tailors and Boots & Shoes among them): false fronts
    (Mike: "peaked roofs with ridge running away from main, however also having facias to make them appear as 1 story taller
    flat roof buildings"), facing Main (bearing 80°, from the street centreline);
  - Stobart, Eden & Co. (426da092): the painted STOBART, EDEN & CO. high on its north wall (dark letters on a light band in both
    photos), from the block's completion (Nov 1877, Begg p171) to when the firm left it (1890, the same placeholder as its names).
  - canvas awnings over the shop fronts on Main (the four above and Stobart, Eden & Co.), plain off-white, 3.1 m up, 1.8 m out
    (shown April–October: CONFIG.signs.awningMonths);
  - the big boot cut-out (a woman's high boot, from Mike's trace: tools/trace_cutouts.py) on an iron bracket out over the street
    from the middle of Boots & Shoes' (609) front, just over the awning (3.6 m tall; Mike 2026-11-15: "larger by 2x and centred
    to the frontage", and a bracket — other images clearly show one);
    Boots & Shoes itself (Mike's lithograph, 2026-11-15; he'd taken it and the shop to the south (604) for one building): pale
    clapboard of its own (605/610, its rear pieces, too), two upper windows on the front, BOOTS & SHOES painted across the top
    of the false front (topM: metres down from its top). The boot hangs from 6.9 m, just under the lettering;
  - Stobart, Eden & Co. storeys 5.0 m (floor_height): three storeys about twice as tall as the two-storey frame shops beside it
    (Mike 2026-11-15, from the photo; a guess from proportions);
  - Rossin House (84db4e3e; Wright's block enlarged, opened as the Rossin House 1 March 1878, Begg p181 — was drawn from Aug 1880):
    two white rearing-horse cut-outs facing each other, forelegs meeting, on the roof at the north-east (front, Main St) corner, flat
    to the Main St face (Mike: "two rearing horses cutouts facing eachother at the NE corner of the roof"; outline traced from his
    picture with a mane added, tools/trace_cutouts.py); 2.4 m tall, a guess.
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG = 'tools/main_1878_photo.py'
IDS = json.load(open(os.path.join(HERE, 'sources', 'review_2026_11_10', 'ids.json')))
BY_1878 = range(602, 611)
FRONT = {602, 603, 604, 609}
hp = os.path.join(DATA, 'building_history.json'); HJ = json.load(open(hp)); H = HJ['buildings']
def put(u, name, sets, note):
    e = H.setdefault(u, {'name': name}); dp = {**e.get('set', {}).get('date_precision', {}), **sets.pop('date_precision', {})}
    e['set'] = {**e.get('set', {}), **sets}
    if dp: e['set']['date_precision'] = dp
    if note not in (e.get('notes') or ''): e['notes'] = ((e.get('notes') or '') + ' ' + note).strip()
    e['sources'] = sorted(set(e.get('sources', []) + [TAG]))
for i in BY_1878:
    u = IDS[str(i)][0]; s = {'born': '1878-06-01', 'born_basis': 'photo 1878 (Mike): standing by then', 'date_precision': {'born': 'year'}}
    if i in FRONT: s['false_front'] = {'bearing': 80}
    put(u, 'McPhillips 1880 piece', s, f'Standing in Mike\'s 1878 photos of Main St (review id {i})' + (', with a false front' if i in FRONT else '') + f' ({TAG}).')
BOOTS_WHITE = '#E6E1D3'   # pale clapboard in Mike's lithograph (2026-11-15)
AWNING = {'kind': 'awning', 'face': 80, 'x': [0.04, 0.96], 'z': 3.1, 'depth': 1.8, 'drop': 0.7, 'color': '#EFEBDF'}
for i in FRONT:
    u = IDS[str(i)][0]; sg = [AWNING]
    if i == 609:
        sg = sg + [{'kind': 'wall_ad', 't': 'BOOTS & SHOES', 'face': 80, 'topM': [1.05, 0.15], 'x': [0.06, 0.94], 'ink': '#2A2520'},
                   {'kind': 'cutout', 'shape': 'boot', 'mount': 'out', 'face': 80, 'x': 0.5, 'z': 3.2, 'h': 3.6, 'color': '#1C1A18'}]
        H[u]['set']['wall_color'] = BOOTS_WHITE
        H[u]['set']['window_sides'] = {'east': {'floors': [0], 'columns': [0.27, 0.73]}}   # two upper windows (lithograph)
    H[u]['set']['signs'] = sg
for i in (605, 610):   # Boots & Shoes' one-storey rear pieces: its paint, not the bigger neighbour's (matchPaint)
    H[IDS[str(i)][0]]['set']['wall_color'] = BOOTS_WHITE
put('426da092-ce00-415e-953a-c57fc5c77f05', 'Stobart, Eden & Co.',
    {'floor_height': 5.0, 'signs': [{'kind': 'wall_ad', 't': 'STOBART, EDEN & CO.', 'face': 'N', 'from': '1877-11-01', 'to': '1890-01-01',
                'x': [0.03, 0.97], 'y': [0.74, 0.9], 'bg': '#E4DDCB', 'ink': '#221D18'}, AWNING]},
    f'The painted STOBART, EDEN & CO. on the north wall, from Mike\'s 1878 photos ({TAG}).')
HORSE = {'kind': 'cutout', 'shape': 'horse', 'mount': 'roof', 'face': 80, 'end': 'N', 'h': 2.4, 'color': '#F2F0EA'}   # ~2.3 m wide
put('84db4e3e-d37e-4ecc-8b36-6d14a1f58ef1', 'Rossin House',
    {'born': '1878-03-01', 'born_basis': 'Begg 1879 (p181): Wright\'s block enlarged, opened as the Rossin House 1 March 1878',
     'date_precision': {'born': 'day'},
     'signs': [{**HORSE, 'xm': 1.4, 'facing': 'S'}, {**HORSE, 'xm': 3.69, 'facing': 'N'}]},   # one width apart: forelegs meet
    f'Opened 1 March 1878 (Begg p181); the two rearing horses on the roof from Mike\'s 1878 photos ({TAG}).')
json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
print(len(BY_1878), 'pieces standing by 1878,', len(FRONT), 'false fronts, 1 wall sign,', len(FRONT) + 1, 'awnings, 1 boot, 2 horses')
