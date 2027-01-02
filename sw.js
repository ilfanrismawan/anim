// Mode offline. Tampilkan salinan tersimpan dulu, lalu perbarui di belakang layar.
// Naikkan VERSI kalau daftar BERKAS berubah.
const VERSI = "kursus-cerita-5";
const BERKAS = ["./", "materi.js", "bacaan.js", "buku-1.js", "buku-2.js", "buku-3.js", "buku-4.js", "buku-5.js", "contoh-1.js", "contoh-2.js", "app.js", "manifest.webmanifest", "ikon-192.png", "ikon-512.png", "ikon-apple.png"];
const FONT = ["fonts.googleapis.com", "fonts.gstatic.com"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(VERSI).then(c => c.addAll(BERKAS.map(b => new Request(b, { cache: "reload" })))).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x.startsWith("kursus-cerita-") && x !== VERSI).map(x => caches.delete(x)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  const u = new URL(e.request.url), sendiri = u.href.startsWith(self.registration.scope);
  if (e.request.method !== "GET" || !(sendiri || FONT.includes(u.hostname))) return;
  const kunci = e.request.mode === "navigate" ? self.registration.scope : e.request;
  const baru = caches.open(VERSI).then(c => fetch(e.request, sendiri ? { cache: "no-cache" } : undefined).then(r => { if (r.ok) return c.put(kunci, r.clone()).then(() => r); return r; }));
  e.waitUntil(baru.catch(() => {}));
  e.respondWith(caches.match(kunci).then(r => r || baru));
});
