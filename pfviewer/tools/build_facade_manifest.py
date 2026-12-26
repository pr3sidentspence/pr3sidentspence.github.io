#!/usr/bin/env python3
"""Scan images/ for uid-named facade photos and write data/facade_images.json (read by index.html).

File name:  <uid>[-<FACE>-<anything>]-<YYYY-MM-DD|undated>.<jpg|jpeg|png|webp>
  uid     the building's full uuid (hover a building, press U -> "uid-YYYY-MM-DD", the date part is the view date)
  FACE    optional compass direction of the wall the image belongs to: the 16 compass points (N NNE NE ENE E ... or north/west/...) (what follows it, e.g. "facia"/"corner", is ignored)
          no FACE = the building's main front: the street-facing wall not claimed by a labelled image
  date    when the source photo was taken, or "undated" (used as the fallback when the view date is not near a dated photo)
Several images per building are fine (one per wall); several for the same wall are picked between by date.
Run after adding or renaming images:  python3 tools/build_facade_manifest.py
"""
import json, os, re, sys, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, 'images'); OUT = os.path.join(ROOT, 'data', 'facade_images.json')
UID = r'[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}'
RX = re.compile(rf'^({UID})(?:-(.+?))?-(\d{{4}}-\d{{2}}-\d{{2}}|undated)\.(?:jpe?g|png|webp)$', re.I)
FACES = {'N': 0, 'NNE': 22.5, 'NE': 45, 'ENE': 67.5, 'E': 90, 'ESE': 112.5, 'SE': 135, 'SSE': 157.5, 'S': 180, 'SSW': 202.5, 'SW': 225, 'WSW': 247.5, 'W': 270, 'WNW': 292.5, 'NW': 315, 'NNW': 337.5}   # 16-point compass
WORDS = {'NORTH': 'N', 'EAST': 'E', 'SOUTH': 'S', 'WEST': 'W', 'NORTHEAST': 'NE', 'SOUTHEAST': 'SE', 'SOUTHWEST': 'SW', 'NORTHWEST': 'NW'}
META = json.load(open(os.path.join(ROOT, 'data', 'facade_meta.json'))) if os.path.exists(os.path.join(ROOT, 'data', 'facade_meta.json')) else {}   # optional wallTop / roofTop per file
out, bad = [], []
for fn in sorted(os.listdir(IMG)):
    if not re.match(r'^[0-9a-fA-F]{8}-', fn): continue
    m = RX.match(fn)
    if not m: bad.append(fn); continue
    uid, label, date = m.group(1).lower(), m.group(2), m.group(3)
    face = None
    if label:
        t = re.split(r'[-_ ]', label)[0].upper()
        t = WORDS.get(t, t)
        if t in ('FRONT', 'FACIA', 'FACADE'): t = None   # explicit "main front"
        if t in FACES: face = t
        elif t is None: pass
        else: print(f'  note: {fn}: label "{label}" does not start with a compass direction - treated as the main front')
    ent = {'file': fn, 'uid': uid, 'face': face, 'date': None if date == 'undated' else date, 'v': int(os.path.getmtime(os.path.join(IMG, fn))), **{k: v for k, v in META.get(fn, {}).items() if k in ('wallTop', 'roofTop', 'scaleY', 'from', 'until', 'bodyFrac', 'wallV', 'topM', 'liftM', 'capM')}}
    out.append(ent)
    for fc in META.get(fn, {}).get('faces', []):   # facade_meta.json "faces": ["SSW",…] — the same picture on more walls (a monument photographed once, used on all four sides)
        out.append({**ent, 'face': fc})
_py = os.path.expanduser('~/.venvs/pfgis/bin/python')
if os.path.exists(_py) and not os.environ.get('PF_NO_COLOURS'):   # web copies (images/_web/*.webp, <=2048 px) so the viewer downloads ~4x less
    r = subprocess.run([_py, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'facade_web.py')], capture_output=True, text=True); print(r.stdout.strip() or r.stderr.strip()[-200:])
for o in out:
    if os.path.exists(os.path.join(IMG, '_web', os.path.splitext(o['file'])[0] + '.webp')): o['web'] = '_web/' + os.path.splitext(o['file'])[0] + '.webp'
json.dump(out, open(OUT, 'w'), indent=1)
print(f'{len(out)} facade image(s) -> {os.path.relpath(OUT, ROOT)}')
for o in out: print(' ', o['uid'][:8], o['face'] or 'front', o['date'] or 'undated', o['file'])
for b in bad: print('  SKIPPED (name does not parse):', b)
# wall colours from the photos (needs numpy/scipy/PIL: use the pfgis venv if present; otherwise skipped)
import subprocess
_py = os.path.expanduser('~/.venvs/pfgis/bin/python')
if os.path.exists(_py) and not os.environ.get('PF_NO_COLOURS'):
    r = subprocess.run([_py, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'facade_colours.py')], capture_output=True, text=True)
    print(r.stdout.splitlines()[0] if r.stdout else '', r.stderr.strip()[-200:])
