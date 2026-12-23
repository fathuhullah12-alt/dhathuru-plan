"""Makes the online site from the prototype. Use: python3 build.py <supabase url> <publishable key> <output folder> [check every ms]"""
import base64, hashlib, json, re, shutil, sys
from pathlib import Path
url, key, out = sys.argv[1].rstrip('/'), sys.argv[2], Path(sys.argv[3])
src = (Path(__file__).parent.parent / 'prototype/index.html').read_text()
conf = {'url': url, 'key': key}
if len(sys.argv) > 4: conf['every'] = int(sys.argv[4])
s = src.replace('<title>Dhathuru Plan prototype</title>', '<title>Dhathuru Plan</title>')
s = re.sub(r'<meta name="claude:search"[^>]*>', '', s)
s = s.replace('<script>{', '<script>window.DHATHURU=' + json.dumps(conf) + ';{', 1)
js = re.search(r'<script>(.*?)</script>', s, re.S).group(1)
digest = base64.b64encode(hashlib.sha256(js.encode()).digest()).decode()
csp = (f"default-src 'none'; script-src 'sha256-{digest}'; style-src 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; "
       f"img-src 'self' data: blob:; connect-src 'self' {url}; worker-src 'self'; base-uri 'none'; form-action 'none'")
head = (f'<meta http-equiv="Content-Security-Policy" content="{csp}"><meta name="referrer" content="no-referrer">'
        '<meta name="description" content="Plan island trips and picnics together with family and friends.">'
        '<meta property="og:title" content="Dhathuru Plan"><meta property="og:description" content="Plan island trips and picnics together with family and friends.">'
        '<meta name="theme-color" content="#f2f3f8"><link rel="icon" href="icon.png"><link rel="apple-touch-icon" href="icon.png">')
s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8">' + head, 1)
out.mkdir(parents=True, exist_ok=True)
(out / 'index.html').write_text(s)
fonts = Path(__file__).parent.parent / 'prototype/fonts'
shutil.copytree(fonts, out / 'fonts', dirs_exist_ok=True)
files = json.dumps(['./', 'icon.png'] + sorted(f'fonts/{f.name}' for f in fonts.glob('*.woff2')))
version = hashlib.sha256(s.encode()).hexdigest()[:10]
(out / 'sw.js').write_text(f"""// Keeps a copy of the page so it opens without internet, such as on an island. Newer pages win when there is a connection.
const C='dhathuru-{version}';
addEventListener('install',e=>{{skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll({files})))}});
addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('dhathuru-')&&x!==C).map(x=>caches.delete(x)))).then(()=>clients.claim())));
addEventListener('fetch',e=>{{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin)return;
 e.respondWith(fetch(e.request).then(r=>{{if(r.ok){{const k=r.clone();e.waitUntil(caches.open(C).then(c=>c.put(e.request.mode==='navigate'?'./':e.request,k)))}}return r}}).catch(()=>caches.match(e.request.mode==='navigate'?'./':e.request).then(r=>r||Response.error())))}});
""")
(out / '.nojekyll').write_text('')
