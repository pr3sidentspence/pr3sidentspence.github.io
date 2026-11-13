#!/usr/bin/env python3
"""build_timeline.py — facts.jsonl (Begg & Nursey, Ten Years in Winnipeg, 1879) → facts.json (sorted list) and timeline.md
(by year; undated facts last). Run after add_facts.py batches:  python3 build_timeline.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
F = [json.loads(l) for l in open(os.path.join(H, 'facts.jsonl'))]
key = lambda f: (f['date'] or '9999', f['p'])
F.sort(key=key)
json.dump(F, open(os.path.join(H, 'facts.json'), 'w'), ensure_ascii=False, indent=1)
Q = {'approx': '~', 'by': 'by ', 'before': 'before ', 'after': 'after ', 'exact': ''}
out = ['# Ten Years in Winnipeg (Begg & Nursey, 1879) — timeline', '',
       f'{len(F)} facts from the narrative (pp. 1–226) and the 1869 map; the 1879 business directory (pp. 227–274) is scanned '
       'images only and was not read. Page = printed page. "~" = approximate date (placed by context), "by" = no later than. '
       'Places are as Begg gives them (often "where X stands today" = 1879). Source: ~/sandbox/tenyearsinwinnipeg.pdf.', '']
year = None
for f in F:
    y = (f['date'] or 'Undated')[:4]
    if y != year: year = y; out += ['', f'## {y}', '']
    d = Q.get(f.get('date_q'), '') + (f['date'] or '')
    out.append(f"- **{d or '—'}** · *{f['kind']}* · **{f['subject']}** — {f['fact']} ({f['place']}) — p. {f['p']}: “{f['quote']}”")
open(os.path.join(H, 'timeline.md'), 'w').write('\n'.join(out) + '\n')
print(len(F), 'facts →', 'facts.json, timeline.md')
