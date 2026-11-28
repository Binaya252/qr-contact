// Update the cache name when any shell asset changes. Never cache account or card API responses.
const CACHE='qr-contact-shell-v0.2.1';
const SHELL=['/','/offline.html','/app.js','/api.js','/pwa.js','/style.css','/components/ui.js','/views/workspace.js','/components/contact-row.js','/components/digital-card.js','/components/forms.js','/components/primitives.js','/views/card-studio.js','/views/contacts.js','/views/events.js','/views/meetings.js','/views/overview.js','/views/timeline.js','/manifest.webmanifest','/assets/icon-192.png','/assets/icon-512.png','/assets/maskable-512.png'];
self.addEventListener('install',event=>event.waitUntil(caches.open(CACHE).then(c=>c.addAll(SHELL))));
self.addEventListener('activate',event=>event.waitUntil((async()=>{for(const key of await caches.keys())if(key.startsWith('qr-contact-shell-')&&key!==CACHE)await caches.delete(key);await self.clients.claim();})()));
self.addEventListener('message',event=>{if(event.data==='SKIP_WAITING')self.skipWaiting();});
self.addEventListener('fetch',event=>{
 const req=event.request, url=new URL(req.url);
 if(req.method!=='GET'||url.origin!==self.location.origin||url.pathname.startsWith('/api/'))return;
 if(req.mode==='navigate'){
  event.respondWith(fetch(req).catch(async()=>await caches.match('/offline.html')));return;
 }
 if(SHELL.includes(url.pathname))event.respondWith(caches.open(CACHE).then(async c=>await c.match(req)||fetch(req)));
});
