# verithea-analytics

Cookie-free page views and likes for a small static site. One tiny client script, one server file, two files on disk. No cookies, no third-party requests, no IP addresses in the analytics log.

Companion code for the article **"How I Count Page Views and Likes on My Static Site Without Cookies or Google Analytics"** (verithea.org).

## Files

- `hit.js` — ~10 lines; sends a beacon with `{path, referrer hostname, visitor id, language}`. The id lives in `localStorage`, not a cookie.
- `server.mjs` — Node.js 18+, zero dependencies (default).
- `server.php` — PHP 7.4+, single file (alternative for shared hosting).
- `server.py` — Python 3.8+, stdlib only (alternative for a VPS).

## API

| Method | Path | Body | Response |
|---|---|---|---|
| POST | `/api/hit` | `{"p":"/","r":"example.com","id":"abc","l":"en-US"}` | `204` |
| POST | `/api/like` | `{"img":"verithea_1.jpg","id":"abc"}` | `{"img":...,"count":1,"liked":true,"already":false}` |
| GET | `/api/likes` | — | `{"verithea_1.jpg":1}` |

## What is stored

- `hits.jsonl` — one JSON line per page view: `t` (UTC), `p` (path), `r` (referrer **hostname** only), `id` (random local id), `l` (browser language). No IP, no cookies, no user-agent.
- `likes.json` — image name → list of visitor ids; rewritten atomically (`tmp` + `rename`).

## Run

```bash
# Node (default)
HITS_FILE=/tmp/hits.jsonl LIKES_FILE=/tmp/likes.json node server.mjs

# Python
HITS_FILE=/tmp/hits.jsonl LIKES_FILE=/tmp/likes.json python3 server.py

# PHP: route /api/* to server.php in nginx, e.g.
# location /api/ { fastcgi_pass unix:/run/php/php-fpm.sock; include fastcgi_params; fastcgi_param SCRIPT_FILENAME /var/www/verithea/server.php; }
```

## Honest limits

- Not a replacement for Google Analytics. It answers a few small questions: how many views, how many browser ids, which pages, which referrer hosts, what language, which images got hearts.
- Bots are not filtered; numbers are approximate.
- Cookie-free is not consent-free: a persistent id in `localStorage` may still fall under ePrivacy rules in your jurisdiction.
- Your web server's own access logs (nginx/CDN/hosting) usually contain IPs — check every layer before promising "no IP".
- The server's `http.server`/`Builtin` handler is fine for a low-traffic personal site; for anything bigger use a real WSGI/Node/PHP-FPM setup.

MIT.
