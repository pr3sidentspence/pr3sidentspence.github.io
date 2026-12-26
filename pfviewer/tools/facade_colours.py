#!/usr/bin/env python3
"""Mean wall colour per building from its facade photos -> data/facade_colours.json {uid: "#rrggbb"} (read by index.html: the building's other walls take
this colour unless the building has its own wall_color). Background = near-white flood-filled in from the image border (as the viewer does); the darkest 20% of the
rest (windows, shadow) and brightest 5% (sky glare, signs) are ignored. Needs numpy, scipy, PIL: ~/.venvs/pfgis/bin/python tools/facade_colours.py"""
import json, os, re, sys
import numpy as np
from PIL import Image
from scipy import ndimage
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
IMG = os.environ.get('PF_IMAGES', os.path.join(ROOT, 'images')); MAN = os.path.join(ROOT, 'data', 'facade_images.json'); OUT = os.path.join(ROOT, 'data', 'facade_colours.json')
def colour(path):
    im = Image.open(path).convert('RGBA'); im.thumbnail((400, 400)); a = np.asarray(im).astype(float); rgb = a[..., :3]
    bg = (a[..., 3] < 20) | (np.abs(255 - rgb).max(axis=2) <= 30); lab, _ = ndimage.label(bg)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    body = ~np.isin(lab, list(border)); px = rgb[body]
    if len(px) < 200: return None
    lum = px @ [0.299, 0.587, 0.114]; lo, hi = np.percentile(lum, [20, 95]); px = px[(lum >= lo) & (lum <= hi)]
    return px.mean(axis=0) if len(px) else None
by = {}
for m in json.load(open(MAN)):
    c = colour(os.path.join(IMG, m['file']))
    if c is not None: by.setdefault(m['uid'], []).append(c)
out = {u: '#%02x%02x%02x' % tuple(int(round(v)) for v in np.mean(cs, axis=0)) for u, cs in sorted(by.items())}
json.dump(out, open(OUT, 'w'), indent=1); print(f'{len(out)} facade wall colour(s) -> {os.path.relpath(OUT, ROOT)}')
for u, c in out.items(): print(' ', u[:8], c)
