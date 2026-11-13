#!/usr/bin/env python3
"""add_facts.py — append facts to facts.jsonl (Begg & Nursey, Ten Years in Winnipeg, 1879). Reads a JSON list on stdin.
Each fact: {p (printed page), date ('1870', '1870-08', '1870-08-23'; '' if none), date_q ('exact'|'approx'|'before'|'after'|
'by'), kind, subject, place, fact, quote, tags[]}. Kinds: building, business, fire, street, bridge, ferry, steamboat, flood,
weather, church, school, institution, government, event, person, population, transport, map."""
import json, sys, os
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'facts.jsonl')
n = sum(1 for _ in open(path)) if os.path.exists(path) else 0
with open(path, 'a') as f:
    for x in json.load(sys.stdin):
        n += 1; x = {'id': n, **x}; f.write(json.dumps(x, ensure_ascii=False) + '\n')
print(n, 'facts')
