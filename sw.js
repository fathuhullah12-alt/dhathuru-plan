// The site has moved: throw away the old saved copy and stop.
addEventListener('install',()=>skipWaiting());
addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('dhathuru-')).map(x=>caches.delete(x)))).then(()=>registration.unregister())));
