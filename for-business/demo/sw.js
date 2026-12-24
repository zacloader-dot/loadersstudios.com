// The first demo saved itself on people's phones. This clears that copy so they get the current one.
addEventListener("install", () => skipWaiting());
addEventListener("activate", e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x.startsWith("visit-sheet-")).map(x => caches.delete(x)))).then(() => registration.unregister()).then(() => clients.matchAll()).then(c => c.forEach(w => w.navigate(w.url)))));
