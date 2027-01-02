// ধূসর পাণ্ডুলিপি — offline support
const V = "202701020739";
const PAGES = "dp-pages-" + V, STATIC = "dp-static-" + V, PDFS = "dp-pdfs";
const PRE = ["/", "/library/", "/reviews/", "/timeline/", "/stats/", "/canon/", "/offline/", "/assets/site.css?v=" + V, "/assets/lib.js?v=" + V, "/icon-192.png", "/favicon.svg"];
self.addEventListener("install", e => { e.waitUntil(caches.open(PAGES).then(c => c.addAll(PRE)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== PAGES && k !== STATIC && k !== PDFS).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  const r = e.request; if (r.method !== "GET") return;
  const u = new URL(r.url);
  // pages: newest from the internet, saved copy when offline
  if (r.mode === "navigate") {
    e.respondWith(fetch(r.url, {cache: "no-cache", credentials: "same-origin"}).then(res => { const c = res.clone(); caches.open(PAGES).then(x => x.put(r, c)); return res; })
      .catch(() => caches.match(r).then(m => m || caches.match("/offline/"))));
    return;
  }
  // dossiers & companions: keep once opened
  if (u.pathname.endsWith(".pdf")) {
    e.respondWith(caches.open(PDFS).then(c => c.match(r).then(m => m || fetch(r).then(res => { if (res.ok) c.put(r, res.clone()); return res; }))));
    return;
  }
  // covers, css, js, fonts: saved copy first, refreshed in the background
  if (u.origin === location.origin || /fonts\.(googleapis|gstatic)\.com$/.test(u.hostname)) {
    e.respondWith(caches.open(STATIC).then(c => c.match(r).then(m => {
      const f = fetch(r).then(res => { if (res.ok || res.type === "opaque") c.put(r, res.clone()); return res; }).catch(() => m);
      return m || f;
    })));
  }
});
