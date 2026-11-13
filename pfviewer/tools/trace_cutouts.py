#!/usr/bin/env python3
"""
trace_cutouts.py — vector outlines for the cut-out signs (index.html _CUT_SHAPES) from Mike's images in tools/sources/cutouts/:

    ~/.venvs/pfgis/bin/python tools/trace_cutouts.py        # prints the JS entries to paste into _CUT_SHAPES

  - rearing_horses.png (Mike, 2026-11-12, "use shot for inspiration, add manes though"): a white pair facing each other on a mound.
    The left horse (facing right = the shape's front) is cut off above the mound (y 516) and where its forelegs meet the other's (x 379), traced, and given
    a mane: strands hanging back from the crest of the neck (the leftmost horse pixel of each row from the ears to the withers).
  - boot_trace.png (Mike's rough trace of the Boots & Shoes sign: "a women's high-on-the-calf boot"; few pixels, so smoothed):
    heel to the left, toe to the right; traced, then rounded (Chaikin) and simplified.
Output: {a: width/height, p: [x0,y0,x1,y1,…]} with x, y in 0…1000 of the shape's box (y down, standing on y = 1000).
"""
import os, numpy as np
from PIL import Image
from rasterio.features import shapes
from shapely.geometry import shape, Polygon
from shapely.ops import unary_union
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sources', 'cutouts')

def trace(mask):
    polys = [shape(g) for g, v in shapes(mask.astype(np.uint8), mask=mask) if v]
    return max(unary_union(polys).buffer(0).geoms if hasattr(unary_union(polys), 'geoms') else [unary_union(polys)], key=lambda p: p.area)

def chaikin(pts, n):
    for _ in range(n):
        q = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            q += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        pts = q
    return pts

def out(name, poly):
    x0, y0, x1, y1 = poly.bounds; s = 1000 / max(x1 - x0, y1 - y0); W, H = (x1 - x0) * s, (y1 - y0) * s
    pts = list(poly.exterior.coords)[:-1]
    flat = [round(v) for x, y in pts for v in ((x - x0) * s * 1000 / W if W else 0, (y - y0) * s * 1000 / H)]
    print(f"  {name}: {{a: {W / H:.3f}, p: [{','.join(map(str, flat))}]}},   // {len(pts)} points")

# ── horse ──
a = np.array(Image.open(os.path.join(HERE, 'rearing_horses.png')))[:, :, 3] > 128
m = a.copy(); m[516:, :] = False; m[:, 379:] = False
horse = trace(m)
crest = []   # the back of the neck: leftmost horse pixel per row, ears → withers
for y in range(132, 252, 6):
    xs = np.where(m[y, 150:])[0]
    if len(xs): crest.append((150 + xs[0], y))
strands = []
rng = np.random.default_rng(7)
for i in range(len(crest) - 1):
    (xa, ya), (xb, yb) = crest[i], crest[i + 1]
    L = 9 + 12 * (0.6 + 0.4 * rng.random()) * (0.4 + 0.6 * np.sin(i / len(crest) * np.pi))   # longest mid-neck
    tip = ((xa + xb) / 2 - L, (ya + yb) / 2 + L * 0.7)                          # hangs back and down
    strands.append(Polygon([(xa + 4, ya - 1), tip, (xb + 4, yb + 1)]).buffer(1.2))
horse = unary_union([horse.simplify(1.2)] + strands)
horse = horse if horse.geom_type == 'Polygon' else max(horse.geoms, key=lambda p: p.area)
out('horse', Polygon(chaikin(list(horse.exterior.coords)[:-1], 1)).simplify(0.5))

# ── boot ──
im = np.array(Image.open(os.path.join(HERE, 'boot_trace.png')))
b = (im[:, :, 3] > 128) & (im[:, :, :3].sum(2) < 384)
boot = trace(b).simplify(0.7)
boot = Polygon(chaikin(list(boot.exterior.coords)[:-1], 3)).simplify(0.08)
out('boot', boot)
