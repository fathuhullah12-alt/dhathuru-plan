// Keeps a copy of the page so it opens without internet, such as on an island. Newer pages win when there is a connection.
const C='dhathuru-e761186fc0';
addEventListener('install',e=>{skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(['./','icon.png'])))});
addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('dhathuru-')&&x!==C).map(x=>caches.delete(x)))).then(()=>clients.claim())));
addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin)return;
 e.respondWith(fetch(e.request).then(r=>{if(r.ok){const k=r.clone();e.waitUntil(caches.open(C).then(c=>c.put(e.request.mode==='navigate'?'./':e.request,k)))}return r}).catch(()=>caches.match(e.request.mode==='navigate'?'./':e.request).then(r=>r||Response.error())))});
