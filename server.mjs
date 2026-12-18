// Node.js 18+ — no dependencies. Run: node server.mjs
import http from 'node:http';
import fs from 'node:fs';
const LOG = process.env.HITS_FILE || '/var/log/verithea/hits.jsonl';
const LIKES = process.env.LIKES_FILE || '/var/log/verithea/likes.json';
const PREFIX = 'verithea_';
const load = () => { try { return JSON.parse(fs.readFileSync(LIKES, 'utf8')); } catch { return {}; } };
const save = (d) => { fs.writeFileSync(LIKES + '.tmp', JSON.stringify(d)); fs.renameSync(LIKES + '.tmp', LIKES); };
const send = (res, code, obj) => { const b = JSON.stringify(obj); res.writeHead(code, {'Content-Type': 'application/json; charset=utf-8', 'Content-Length': Buffer.byteLength(b)}); res.end(b); };
http.createServer((req, res) => {
  const url = (req.url || '').split('?')[0];
  if (req.method === 'GET' && url === '/api/likes') {
    const L = load(); return send(res, 200, Object.fromEntries(Object.entries(L).map(([k, v]) => [k, v.length])));
  }
  if (req.method !== 'POST' || (url !== '/api/hit' && url !== '/api/like')) return send(res, 404, {error: 'not found'});
  let body = '';
  req.on('data', c => { body += c; if (body.length > 4096) req.destroy(); });
  req.on('end', () => {
    let d = {}; try { d = JSON.parse(body || '{}'); } catch {}
    if (url === '/api/hit') {
      const rec = { t: new Date().toISOString().slice(0, 19), p: String(d.p || '').slice(0, 200), r: String(d.r || '').slice(0, 100),
                    id: String(d.id || '').slice(0, 40), l: String(d.l || '').slice(0, 20) };
      try { fs.appendFileSync(LOG, JSON.stringify(rec) + '\n'); } catch {}
      res.writeHead(204); return res.end();
    }
    const img = String(d.img || '').split('/').pop(), id = String(d.id || '').slice(0, 40);
    if (!img.startsWith(PREFIX) || !id) return send(res, 400, {error: 'bad'});
    const L = load(), ids = L[img] || [];
    const already = ids.includes(id);
    if (!already) { ids.push(id); L[img] = ids; save(L); }
    send(res, 200, {img, count: ids.length, liked: true, already});
  });
}).listen(Number(process.env.PORT || 8095), '127.0.0.1', () => console.log('listening on 127.0.0.1:8095'));
