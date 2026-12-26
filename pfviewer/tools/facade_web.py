#!/usr/bin/env python3
"""Web copies of the uid-named facade photos: images/_web/<stem>.webp, longest side <= 2048 px (the viewer's own texture cap), lossy q88 (alpha kept).
The viewer loads these (manifest field "web") instead of the multi-MB originals; originals stay untouched. Skips up-to-date copies.
Needs PIL: ~/.venvs/pfgis/bin/python tools/facade_web.py"""
import os, re, sys
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
IMG = os.environ.get('PF_IMAGES', os.path.join(ROOT, 'images')); WEB = os.path.join(IMG, '_web'); os.makedirs(WEB, exist_ok=True)
UID = r'[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}'
n = tot0 = tot1 = 0
for fn in sorted(os.listdir(IMG)):
    if not re.match(rf'^{UID}.*\.(jpe?g|png|webp)$', fn, re.I): continue
    src = os.path.join(IMG, fn); dst = os.path.join(WEB, os.path.splitext(fn)[0] + '.webp')
    if not (os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src)):
        im = Image.open(src); im = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB'); im.thumbnail((2048, 2048), Image.LANCZOS); im.save(dst, 'WEBP', quality=88, method=4); n += 1
    tot0 += os.path.getsize(src); tot1 += os.path.getsize(dst)
print(f'{n} web copies written; {tot0/1e6:.0f} MB originals -> {tot1/1e6:.0f} MB web')
