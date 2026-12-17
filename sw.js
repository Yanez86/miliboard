// Aumenta la versione a ogni modifica di file o suoni: forza l'aggiornamento della cache.
const CACHE = 'miliboard-v7';
const FILES = [
  './',
  'index.html',
  'loop.html',
  'manifest.webmanifest',
  'icons/logo.svg',
  'icons/icon-192.png',
  'icons/icon-512.png',
  'icons/icon-maskable-512.png',
  'icons/apple-touch-icon.png',
  'sounds/risate.mp3',
  'sounds/risatina.mp3',
  'sounds/risatona.mp3',
  'sounds/risata-applausi.mp3',
  'sounds/applausi.mp3',
  'sounds/uooo.mp3',
];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

// Cache-first: l'app funziona offline dopo la prima apertura.
self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET') return;
  e.respondWith(
    caches.match(e.request, { ignoreSearch: true }).then((hit) => hit || fetch(e.request))
  );
});
