# Builds the date-dependent terrain layer for ?dem=hybrid (viewer: terrain starts as the 1848 map and turns into the LiDAR DEM as areas are developed).
#   data/dem_hybrid_D.bin  float32 1201²   D = (1848 terrain, edge-matched to the LiDAR) − LiDAR; zero outside the 1848 map and over the oxbow
#   data/dem_hybrid_Y.bin  float32 1201²   Y = year the ground "becomes developed": earliest building/road born within 180 m, smoothed (~2100 = never)
#   data/dem_hybrid.json   meta
# Run from pfviewer/ with ~/.venvs/pfgis/bin/python tools/dem_hybrid.py  (needs data/dem.bin, data/dem_1848.bin from tools/dem_1848_from_heightmap.py)
import sys, json, math, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, 'tools/facade_dropper'); import server
server.build(); server.build_streets()
S = 1201; CELL = 10.0; HALF = 6000.0
hM = np.fromfile('data/dem.bin', dtype=np.float32).reshape(S, S)
hA = np.fromfile('data/dem_1848.bin', dtype=np.float32).reshape(S, S)
# world → terrain-local (same transform as the viewer's terrain mesh: pivot group rotated by -terrainRotationDeg, mesh offset)
LON0, LAT0, KX, KY = server.LON0, server.LAT0, server.KX, server.KY
px, py = (-97.1283 - LON0) * KX, (49.8843 - LAT0) * KY; Pw = np.array([px, -py])
th = -1.5 * math.pi / 180; OFF = np.array([-29.0, 14.6])
def to_cell(x, y):                       # project() metres (x east, y north) → fractional (col, row) in the DEM grid
    w = np.stack([np.asarray(x, float), -np.asarray(y, float)], -1) - Pw
    c, s = math.cos(-th), math.sin(-th)  # Ry(-th): x' = x cos + z sin ; z' = -x sin + z cos
    lx = w[..., 0] * c + w[..., 1] * s; lz = -w[..., 0] * s + w[..., 1] * c
    lx = lx - OFF[0] + Pw[0]; lz = lz - OFF[1] + Pw[1]
    return (lx + HALF) / CELL, (lz + HALF) / CELL
Y0 = np.full((S, S), 3000.0, np.float32)
def stamp(xs, ys, yr):
    cx, cz = to_cell(xs, ys); ix = np.round(cx).astype(int); iz = np.round(cz).astype(int)
    ok = (ix >= 0) & (ix < S) & (iz >= 0) & (iz < S)
    np.minimum.at(Y0, (iz[ok], ix[ok]), yr)
nb = nr = 0
for b in server.B:
    yr = b.get('born')
    if yr is None or yr < 1700: continue
    for ring in b['rings']:
        r = np.array(ring + [ring[0]])
        for a, c in zip(r[:-1], r[1:]):
            n = max(1, int(np.hypot(*(c - a)) / 5)); t = np.linspace(0, 1, n + 1)[:, None]; p = a + (c - a) * t
            stamp(p[:, 0], p[:, 1], yr)
    nb += 1
for s in server.S:
    yr = s.get('born')
    if yr is None or yr < 1700: continue
    for l in s['lines']:
        l = np.array(l)
        for a, c in zip(l[:-1], l[1:]):
            n = max(1, int(np.hypot(*(c - a)) / 8)); t = np.linspace(0, 1, n + 1)[:, None]; p = a + (c - a) * t
            stamp(p[:, 0], p[:, 1], yr)
    nr += 1
print('buildings', nb, 'streets', nr, 'cells stamped', int((Y0 < 3000).sum()))
R = 18; yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; disk = (xx ** 2 + yy ** 2) <= R * R
Y1 = ndi.minimum_filter(Y0, footprint=disk, mode='nearest')
Y2 = ndi.gaussian_filter(np.minimum(Y1, 2100.0), 6).astype(np.float32)
# 1848 map coverage and the edge match
cov = ndi.binary_fill_holes(ndi.binary_closing(np.abs(hA - 0.5) > 1e-5, iterations=3))
dist = ndi.distance_transform_edt(cov) * CELL                      # metres in from the map edge
river = (hM < -3) | (hA < -3)
ring = (cov & (dist > 120) & (dist < 320) & ~river).astype(np.float32)
dd = np.where(ring > 0, hM - hA, 0).astype(np.float32)
G = lambda z: ndi.gaussian_filter(z, 30)
bias = np.where(G(ring) > 1e-4, G(dd) / np.maximum(G(ring), 1e-4), 0)   # normalised convolution: the border mismatch, carried inward
bias *= np.exp(-dist / 400.0)
hA2 = hA + bias
u = np.clip(dist / 300.0, 0, 1); wE = u * u * (3 - 2 * u)
Hh = np.where(cov, hM + wE * (hA2 - hM), hM)
D = (Hh - hM).astype(np.float32)
# the oxbow (bbox from CONFIG.terrain.oxbow) keeps the viewer's own date logic: no era change there
ox = (-97.12826, 49.87671, -97.10972, 49.88839)
ox_xy = [((lon - LON0) * KX, (lat - LAT0) * KY) for lon, lat in [(ox[0], ox[1]), (ox[2], ox[1]), (ox[2], ox[3]), (ox[0], ox[3])]]
cc = np.array([to_cell(x, y) for x, y in ox_xy]); x0, x1 = cc[:, 0].min() - 10, cc[:, 0].max() + 10; z0, z1 = cc[:, 1].min() - 10, cc[:, 1].max() + 10
mask = np.zeros((S, S), np.float32); mask[max(0, int(z0)):int(z1) + 1, max(0, int(x0)):int(x1) + 1] = 1
D *= (1 - ndi.gaussian_filter(mask, 5)).astype(np.float32)
D.tofile('data/dem_hybrid_D.bin'); Y2.tofile('data/dem_hybrid_Y.bin')
json.dump({'verts': S, 'size': 12000, 'ramp': 12, 'note': 'see tools/dem_hybrid.py'}, open('data/dem_hybrid.json', 'w'))
print('D range', float(D.min()), float(D.max()), 'mean |D| in map', float(np.abs(D[cov]).mean()), 'Y2 range', float(Y2.min()), float(Y2.max()))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 3, figsize=(24, 8))
a0 = ax[0].imshow(np.where(Y2 < 2090, Y2, np.nan), cmap='viridis', vmin=1860, vmax=2020); ax[0].set_title('year the ground switches to LiDAR (Y)'); plt.colorbar(a0, ax=ax[0], shrink=.6)
a1 = ax[1].imshow(D, cmap='RdBu_r', vmin=-6, vmax=6); ax[1].set_title('D = 1848 (edge-matched) − LiDAR, m'); plt.colorbar(a1, ax=ax[1], shrink=.6)
ax[2].imshow(Hh, cmap='gray', vmin=-9, vmax=5); ax[2].set_title('start terrain (before any development)')
fig.tight_layout(); fig.savefig('data/dem_hybrid_diag.png', dpi=50)
