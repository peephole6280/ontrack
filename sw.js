// Hors ligne : la page et ses fichiers sont gardés en cache.
// La page est d'abord demandée au réseau pour recevoir les mises à jour du plan, puis lue en cache sans réseau.
const VERSION = "prepa74-v145";
const FILES = ["./", "./index.html", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png", "./icon-maskable-512.png", "./apple-touch-icon.png"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES.map(f => new Request(f, { cache: "reload" })))).then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);

  // Page : réseau d'abord, cache si hors ligne
  if (req.mode === "navigate") {
    if (url.pathname.includes("/lecture/")) return; // ancienne page en lecture seule, supprimée : ne pas garder son erreur 404 à la place de l'app
    e.respondWith(
      fetch(req, { cache: "no-store" })
        .then(res => {
          // Adresse disparue ou site en panne : garder et montrer la dernière page valable, jamais l'erreur
          if (!res.ok) return caches.match("./index.html").then(hit => hit || res);
          const copy = res.clone(); caches.open(VERSION).then(c => c.put("./index.html", copy)); return res;
        })
        .catch(() => caches.match("./index.html"))
    );
    return;
  }

  // Polices Google et fichiers de l'app : cache d'abord, mis à jour en arrière-plan
  if (url.origin === location.origin || url.host.endsWith("fonts.googleapis.com") || url.host.endsWith("fonts.gstatic.com")) {
    e.respondWith(
      caches.open(VERSION).then(c =>
        c.match(req).then(hit => {
          const net = fetch(req).then(res => { if (res.ok || res.type === "opaque") c.put(req, res.clone()); return res; }).catch(() => hit);
          return hit || net;
        })
      )
    );
  }
});
