#!/usr/bin/env python3
# Python 3.8+ — stdlib only. Run: python3 server.py
import json, os, time
from http.server import BaseHTTPRequestHandler, HTTPServer
LOG = os.environ.get('HITS_FILE', '/var/log/verithea/hits.jsonl')
LIKES = os.environ.get('LIKES_FILE', '/var/log/verithea/likes.json')
PREFIX = 'verithea_'
def load():
    try: return json.load(open(LIKES, encoding='utf-8'))
    except Exception: return {}
def save(d):
    tmp = LIKES + '.tmp'; json.dump(d, open(tmp, 'w', encoding='utf-8')); os.replace(tmp, LIKES)
class H(BaseHTTPRequestHandler):
    def _json(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code); self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path.split('?')[0] == '/api/likes':
            return self._json(200, {k: len(v) for k, v in load().items()})
        self.send_response(404); self.end_headers()
    def do_POST(self):
        path = self.path.split('?')[0]
        try:
            n = min(int(self.headers.get('Content-Length', '0')), 4096)
            d = json.loads(self.rfile.read(n).decode('utf-8', 'replace') or '{}')
        except Exception: d = {}
        if path == '/api/hit':
            rec = {'t': time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime()), 'p': str(d.get('p', ''))[:200],
                   'r': str(d.get('r', ''))[:100], 'id': str(d.get('id', ''))[:40], 'l': str(d.get('l', ''))[:20]}
            try:
                os.makedirs(os.path.dirname(LOG), exist_ok=True)
                open(LOG, 'a', encoding='utf-8').write(json.dumps(rec, ensure_ascii=False) + '\n')
            except Exception: pass
            self.send_response(204); self.end_headers(); return
        if path == '/api/like':
            img = os.path.basename(str(d.get('img', ''))); vid = str(d.get('id', ''))[:40]
            if not img.startswith(PREFIX) or not vid: return self._json(400, {'error': 'bad'})
            L = load(); ids = L.get(img, []); already = vid in ids
            if not already: ids.append(vid); L[img] = ids; save(L)
            return self._json(200, {'img': img, 'count': len(ids), 'liked': True, 'already': already})
        self.send_response(404); self.end_headers()
    def log_message(self, *a): pass
HTTPServer(('127.0.0.1', int(os.environ.get('PORT', '8095'))), H).serve_forever()
