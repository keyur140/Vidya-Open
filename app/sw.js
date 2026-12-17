/* Vidya Open: service worker (offline-first cache; the learner decides when to update). Written by vidya/build_app.py.
   Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
   Conducted independently; not an official Brunel University London project.

   This file does not change from build to build. Which version of the app is shown is decided by a small note
   ("current") kept on the device, and that note changes only when the learner presses Update (decision D28). */
const META = "vidya-meta", PREFIX = "vidya-v-";
const current = async () => { const r = await (await caches.open(META)).match("current"); return r ? r.text() : null; };
const savedLater = (path) => path.includes("/packs/") || path.includes("/langcourse/") || path.includes("/data/ui/") || path.includes("/fonts/");
self.addEventListener("install", (e) => e.waitUntil((async () => {
  if (!(await current())) {                                           // first visit only: save the app for offline use
    const resp = await fetch("version.json", { cache: "no-store" }), m = await resp.clone().json();
    const c = await caches.open(PREFIX + m.version);
    await c.addAll(["./", ...Object.keys(m.files)]); await c.put("version.json", resp);
    await (await caches.open(META)).put("current", new Response(m.version));
  }
  await self.skipWaiting();
})()));
self.addEventListener("activate", (e) => e.waitUntil((async () => {
  const cur = await current();
  for (const k of await caches.keys()) if (k.startsWith("vidya-") && k !== META && k !== PREFIX + cur && !k.startsWith(PREFIX + "next-")) await caches.delete(k);
  await self.clients.claim();
})()));
self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET") return;
  const url = new URL(e.request.url);
  if (url.origin !== location.origin) return;
  if (url.searchParams.has("fresh")) { e.respondWith(fetch(e.request, { cache: "no-store" })); return; }   // update check and update download
  e.respondWith((async () => {
    const cur = await current(), c = cur ? await caches.open(PREFIX + cur) : null;
    const hit = c && (await c.match(e.request, { ignoreSearch: true }));
    if (hit) return hit;
    const resp = await fetch(e.request);
    // Lesson packs in other languages, course files and fonts are saved the first time they are opened, then work offline.
    if (c && resp.ok && savedLater(url.pathname)) c.put(e.request, resp.clone());
    return resp;
  })());
});
