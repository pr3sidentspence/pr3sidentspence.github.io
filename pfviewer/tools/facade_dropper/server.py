#!/usr/bin/env python3
"""Facade dropper: a small top-down map of pfviewer's buildings; drag an image file from the file manager onto a wall and it is saved as
images/<uid>-<FACE>-<label>-<date>.<ext> (what the viewer's facade system expects), then data/facade_images.json is rebuilt.
Stdlib only.  Run:  python3 tools/facade_dropper/server.py   ->  http://<this machine>:8766/
Only machines on private networks (127/10/172.16-31/192.168) may use it.  Replaced/removed images are moved to images/_replaced and images/_removed, never deleted."""
import os, re, sys, json, math, glob, time, shutil, ipaddress, subprocess, mimetypes
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
IMG = os.environ.get('PF_IMAGES', os.path.join(ROOT, 'images')); PORT = int(os.environ.get('PORT', '8766'))
LON0, LAT0, KX, KY = -97.13848, 49.89553, 71500, 111000
UID = r'[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}'
FILE_RX = re.compile(rf'^({UID})(?:-(.+?))?-(\d{{4}}-\d{{2}}-\d{{2}}|undated)\.(jpe?g|png|webp)$', re.I)
FACES = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE', 'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW']

def year(v):
    if v is None or v == '': return None
    if isinstance(v, (int, float)): return float(v)
    m = re.match(r'(\d{4})(?:-(\d\d))?(?:-(\d\d))?', str(v))
    return int(m.group(1)) + ((int(m.group(2) or 1) - 1) * 31 + int(m.group(3) or 1)) / 372.0 if m else None

def load_files():
    cfg = open(os.path.join(ROOT, 'config.js'), encoding='utf-8').read()
    out = []
    for line in cfg.splitlines():
        m = re.match(r"\s*'\./data/(pastforward_2026[^']*\.geojson)'", line)
        if m: out.append(m.group(1))
    return out

def rings_of(g):
    c = g.get('coordinates')
    if g['type'] == 'Polygon': polys = [c]
    elif g['type'] == 'MultiPolygon': polys = c
    else: return []
    return [[[round((p[0] - LON0) * KX, 2), round((p[1] - LAT0) * KY, 2)] for p in poly[0][:-1]] for poly in polys if poly and len(poly[0]) >= 4]

S = []   # street segments [{name, born, lines:[[[x,y],..]], x, y}]
def build_streets():
    global S
    fp = os.path.join(ROOT, 'data', 'wpg_roads_streetcar.geojson'); out = []
    if os.path.exists(fp):
        for f in json.load(open(fp, encoding='utf-8')).get('features', []):
            p = f.get('properties') or {}; g = f.get('geometry') or {}; nm = p.get('full_name')
            if not nm or g.get('type') not in ('LineString', 'MultiLineString'): continue
            ls = [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']
            ls = [[[round((q[0] - LON0) * KX, 1), round((q[1] - LAT0) * KY, 1)] for q in l] for l in ls if len(l) > 1]
            if not ls: continue
            pts = [q for l in ls for q in l]
            out.append({'name': nm, 'type': p.get('type'), 'born': year(p.get('road_born')), 'lines': ls, 'x0': min(q[0] for q in pts), 'x1': max(q[0] for q in pts), 'y0': min(q[1] for q in pts), 'y1': max(q[1] for q in pts)})
    S = out; print(f'{len(S)} street segments loaded')

B = []   # [{uid, name, names, floors, born, died, rings, x, y}]
def build():
    global B
    hist = json.load(open(os.path.join(ROOT, 'data', 'building_history.json'), encoding='utf-8')).get('buildings', {})
    out, seen = [], set()
    for fn in load_files():
        fp = os.path.join(ROOT, 'data', fn)
        if not os.path.exists(fp): continue
        for f in json.load(open(fp, encoding='utf-8')).get('features', []):
            p = f.get('properties') or {}; key = p.get('uid') or p.get('pf_uid') or p.get('id')
            if key is None or key in seen or not f.get('geometry'): continue
            seen.add(key); h = hist.get(key) or {}
            if h.get('remove'): continue
            base = {**p, **(h.get('set') or {})}
            parts = [({**base}, f['geometry'], key)] if not h.get('phases') else [({**base, **{k: v for k, v in ph.items() if k != 'geometry'}}, ph.get('geometry') or f['geometry'], f'{key}#{i}') for i, ph in enumerate(h['phases'])]
            for props, geom, k in parts:
                rs = rings_of(geom)
                if not rs: continue
                xs = [q[0] for r in rs for q in r]; ys = [q[1] for r in rs for q in r]
                out.append({'uid': str(key), 'key': k, 'name': props.get('name'), 'names': props.get('names'), 'floors': props.get('floors'), 'born': year(props.get('born')), 'died': year(props.get('died')),
                            'rings': rs, 'x': sum(xs) / len(xs), 'y': sum(ys) / len(ys)})
    build_streets()
    B = out; print(f'{len(B)} building parts loaded from {len(load_files())} files')

def list_images(uid=None):
    res = []
    for fn in sorted(os.listdir(IMG)) if os.path.isdir(IMG) else []:
        m = FILE_RX.match(fn)
        if m and (uid is None or m.group(1).lower() == uid.lower()):
            label = m.group(2) or ''; t = re.split(r'[-_ ]', label)[0].upper() if label else ''
            res.append({'file': fn, 'uid': m.group(1).lower(), 'face': t if t in FACES else None, 'date': m.group(3)})
    return res

def rebuild_manifest():
    if os.environ.get('PF_NO_MANIFEST'): return 'manifest skipped'
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'build_facade_manifest.py')], capture_output=True, text=True, cwd=ROOT)
    return next((l for l in r.stdout.splitlines() if 'facade image' in l), r.stderr.strip()[:200])

def tidy(s, default): s = re.sub(r'[^A-Za-z0-9_]+', '_', s or '').strip('_'); return s or default

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _ok(self):
        try: return ipaddress.ip_address(self.client_address[0]).is_private
        except Exception: return False
    def _send(self, code, body, ctype='application/json'):
        if isinstance(body, (dict, list)): body = json.dumps(body, separators=(',', ':')).encode()
        elif isinstance(body, str): body = body.encode()
        self.send_response(code); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(body))); self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if not self._ok(): return self._send(403, {'error': 'private networks only'})
        u = urlparse(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path in ('/', '/index.html'): return self._send(200, open(os.path.join(HERE, 'index.html'), 'rb').read(), 'text/html; charset=utf-8')
        if u.path == '/api/buildings':
            x, y, r = float(q.get('x', 0)), float(q.get('y', 0)), float(q.get('r', 300)); yr = year(q.get('date', '1892-08-01'))
            res = [b for b in B if abs(b['x'] - x) < r and abs(b['y'] - y) < r and (b['born'] is None or yr is None or b['born'] <= yr) and (b['died'] is None or yr is None or b['died'] > yr)]
            return self._send(200, res)
        if u.path == '/api/streets':
            x, y, r = float(q.get('x', 0)), float(q.get('y', 0)), float(q.get('r', 300)); yr = year(q.get('date', '1892-08-01'))
            res = [{'name': s['name'], 'lines': s['lines']} for s in S if s['x1'] > x - r and s['x0'] < x + r and s['y1'] > y - r and s['y0'] < y + r]
            return self._send(200, res)
        if u.path == '/api/search':
            s = (q.get('q') or '').strip().lower(); res = []
            if len(s) >= 2:
                for b in B:
                    if b['uid'].lower().startswith(s) or (b['name'] and s in str(b['name']).lower()) or any(s in str(n[2]).lower() for n in (b['names'] or []) if len(n) > 2):
                        res.append({'uid': b['uid'], 'name': b['name'], 'x': b['x'], 'y': b['y'], 'born': b['born'], 'died': b['died']})
                        if len(res) >= 40: break
            return self._send(200, res)
        if u.path == '/api/images': return self._send(200, list_images(q.get('uid')))
        if u.path == '/api/reload': build(); return self._send(200, {'parts': len(B)})
        if u.path.startswith(('/images/', '/data/')):
            fp = os.path.abspath(os.path.join(IMG if u.path.startswith('/images/') else os.path.join(ROOT, 'data'), u.path.split('/', 2)[2]))
            base = os.path.abspath(IMG if u.path.startswith('/images/') else os.path.join(ROOT, 'data'))
            if fp.startswith(base + os.sep) and os.path.isfile(fp): return self._send(200, open(fp, 'rb').read(), mimetypes.guess_type(fp)[0] or 'application/octet-stream')
        self._send(404, {'error': 'not found'})
    def do_POST(self):
        if not self._ok(): return self._send(403, {'error': 'private networks only'})
        u = urlparse(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path == '/api/upload':
            uid = (q.get('uid') or '').lower(); face = (q.get('face') or '').upper(); date = q.get('date') or 'undated'; ext = (q.get('ext') or '').lower().lstrip('.')
            if not re.fullmatch(UID, uid): return self._send(400, {'error': 'bad uid'})
            if face and face not in FACES: return self._send(400, {'error': 'bad face'})
            if not (date == 'undated' or re.fullmatch(r'\d{4}-\d\d-\d\d', date)): return self._send(400, {'error': 'date must be YYYY-MM-DD or undated'})
            if ext == 'jpeg': ext = 'jpg'
            if ext not in ('jpg', 'png', 'webp'): return self._send(400, {'error': 'only jpg / png / webp'})
            n = int(self.headers.get('Content-Length') or 0)
            if n <= 0 or n > 40 * 1024 * 1024: return self._send(400, {'error': 'empty or over 40 MB'})
            body = self.rfile.read(n)
            name = f"{uid}-{face + '-' if face else ''}{tidy(q.get('label'), 'facia')}-{date}.{ext}"
            os.makedirs(IMG, exist_ok=True); fp = os.path.join(IMG, name); moved = None
            for other in list_images(uid):   # the same wall + date in another file type would load twice: set it aside too
                o = other['file']; same = (other['face'] or '') == face and other['date'] == date
                if same and os.path.exists(os.path.join(IMG, o)):
                    os.makedirs(os.path.join(IMG, '_replaced'), exist_ok=True); moved = o
                    shutil.move(os.path.join(IMG, o), os.path.join(IMG, '_replaced', f'{o}.{int(time.time())}'))
            open(fp, 'wb').write(body)
            return self._send(200, {'file': name, 'replaced': moved, 'manifest': rebuild_manifest()})
        if u.path == '/api/delete':
            fn = q.get('file') or ''
            if not FILE_RX.match(fn) or not os.path.isfile(os.path.join(IMG, fn)): return self._send(400, {'error': 'no such facade file'})
            os.makedirs(os.path.join(IMG, '_removed'), exist_ok=True); shutil.move(os.path.join(IMG, fn), os.path.join(IMG, '_removed', f'{fn}.{int(time.time())}'))
            return self._send(200, {'removed': fn, 'manifest': rebuild_manifest()})
        self._send(404, {'error': 'not found'})

if __name__ == '__main__':
    build(); print(f'Facade dropper on http://0.0.0.0:{PORT}/  (images -> {IMG})'); ThreadingHTTPServer(('0.0.0.0', PORT), H).serve_forever()
