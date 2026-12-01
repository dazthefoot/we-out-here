#!/usr/bin/env python3
"""Weekly link check. Free, no AI: tests every https link in the site's data file.
Only a definite 404/410 (or a dead domain) counts as broken; sites that block robots are reported separately."""
import json, sys, urllib.request, urllib.error, socket, concurrent.futures as cf
path = sys.argv[1]
data = json.load(open(path))
urls = {}
def walk(o, where):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, str) and v.startswith('https://') and k in ('url', 'ra', 'audio'):
                urls.setdefault(v, where)
            else:
                walk(v, o.get('name') or o.get('artist') or o.get('title') or where if isinstance(o, dict) else where)
    elif isinstance(o, list):
        for x in o: walk(x, where)
walk(data, '')
UA = 'Mozilla/5.0 (compatible; dazthefoot-linkcheck/1.0; +https://github.com/dazthefoot)'
def check(u):
    for method in ('HEAD', 'GET'):
        try:
            req = urllib.request.Request(u, method=method, headers={'User-Agent': UA, 'Accept': '*/*'})
            with urllib.request.urlopen(req, timeout=20) as r:
                return u, r.status
        except urllib.error.HTTPError as e:
            if method == 'HEAD' and e.code in (403, 405, 429, 500, 501, 503): continue
            return u, e.code
        except (urllib.error.URLError, socket.timeout, ConnectionError) as e:
            reason = str(getattr(e, 'reason', e))
            if 'Name or service not known' in reason or 'nodename nor servname' in reason: return u, 'dead-domain'
            if method == 'HEAD': continue
            return u, 'error'
    return u, 'error'
with cf.ThreadPoolExecutor(12) as ex:
    res = list(ex.map(check, urls))
broken = [(u, s) for u, s in res if s in (404, 410, 'dead-domain')]
unsure = [(u, s) for u, s in res if s not in (404, 410, 'dead-domain') and not (isinstance(s, int) and s < 400)]
print(f'Checked {len(res)} links: {len(broken)} broken, {len(unsure)} could not be checked (usually sites that block robots).')
with open('linkcheck.md', 'w') as f:
    f.write(f'The weekly link check tested {len(res)} links in `{path}`.\n\n')
    if broken:
        f.write(f'**{len(broken)} broken** (page gone or domain dead). The next weekly refresh by Claude will replace or remove them:\n\n')
        for u, s in broken: f.write(f'- {urls[u] or "(link)"}: {u} ({s})\n')
    f.write(f'\n{len(unsure)} links could not be tested automatically (mostly Spotify, SoundCloud and ticket sites that block robots). That is normal.\n')
open('broken.count', 'w').write(str(len(broken)))
