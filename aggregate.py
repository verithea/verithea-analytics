#!/usr/bin/env python3
"""aggregate.py — hits.jsonl + likes.json → latest.md (cron: every 30 min).
Usage: HITS_FILE=... LIKES_FILE=... OUT=latest.md python3 aggregate.py"""
import json, os, collections, datetime
HITS = os.environ.get('HITS_FILE', '/var/log/site/hits.jsonl')
LIKES = os.environ.get('LIKES_FILE', '/var/log/site/likes.json')
OUT = os.environ.get('OUT', 'latest.md')
hits = []
try:
    for ln in open(HITS, encoding='utf-8'):
        try: hits.append(json.loads(ln))
        except Exception: pass
except FileNotFoundError:
    pass
pages = collections.Counter(h.get('p') or '/' for h in hits)
refs = collections.Counter((h.get('r') or '(direct)') for h in hits)
langs = collections.Counter((h.get('l') or '?')[:2] for h in hits)
ids = {h.get('id') for h in hits if h.get('id')}
likes = {}
try:
    d = json.load(open(LIKES, encoding='utf-8'))
    likes = {k: len(v) for k, v in d.items()} if isinstance(d, dict) else {}
except Exception: pass
now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
lines = ['# latest.md — %s' % now, '',
         '- page views: %d' % len(hits),
         '- browser IDs: %d' % len(ids),
         '- views per ID: %.1f' % (len(hits) / len(ids) if ids else 0), '',
         '## Top pages']
lines += ['- %s — %d' % (k, v) for k, v in pages.most_common(10)]
lines += ['', '## Referrer hosts'] + ['- %s — %d' % (k, v) for k, v in refs.most_common(10)]
lines += ['', '## Languages'] + ['- %s — %d' % (k, v) for k, v in langs.most_common(6)]
lines += ['', '## Hearts'] + ['- %s — %d' % (k, v) for k, v in sorted(likes.items(), key=lambda x: -x[1])]
open(OUT, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print(OUT)
