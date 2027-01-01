/* Vidya Open: updates that the learner controls (decision D28)
   Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
   Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
     Brunel University London, UK; (2) KP26 Research Lab, London, UK
   Conducted independently; not an official Brunel University London project.
   Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.

   Nothing updates by itself. The app asks the website it came from "is there a newer version?" only when updates are On
   (at most once every 30 days) or when the learner presses "Check now". Nothing about the learner is sent. A new version is
   downloaded next to the old one, every file is checked against its SHA-256 fingerprint (and the signature, when the build
   has a release key), and only then does the app switch. If anything is wrong or the connection drops, the old version stays. */
(function (g) {
  "use strict";
  const META = "vidya-meta", PREFIX = "vidya-v-", DAYS30 = 30 * 864e5;
  const hex = (buf) => [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("");
  const sha256 = async (buf) => hex(await crypto.subtle.digest("SHA-256", buf));
  const supported = () => "serviceWorker" in navigator && "caches" in g && !!(g.crypto && crypto.subtle) && location.protocol !== "file:";
  const currentName = async () => { const r = await (await caches.open(META)).match("current"); return r ? r.text() : null; };
  async function installed() {
    try { const cur = await currentName(); if (!cur) return null; const r = await (await caches.open(PREFIX + cur)).match("version.json"); return r ? r.json() : { version: cur }; } catch (e) { return null; }
  }
  // The text that is fingerprinted and signed: every file name with its fingerprint, in order.
  const listText = (m) => Object.entries({ ...m.files, ...m.extra }).sort((a, b) => (a[0] < b[0] ? -1 : 1)).map(([k, v]) => `${k} ${v}\n`).join("");
  async function trusted(m) {
    if (!m || !m.version || !m.files || (await sha256(new TextEncoder().encode(listText(m)))) !== m.digest) return { ok: false, why: "The update list is damaged." };
    const jwk = g.VIDYA_UPDATE_KEY;
    if (!jwk) return { ok: true, signed: false };
    if (!m.signature) return { ok: false, why: "This update is not signed." };
    try {
      const key = await crypto.subtle.importKey("jwk", jwk, { name: "ECDSA", namedCurve: "P-256" }, false, ["verify"]);
      const sig = Uint8Array.from(atob(m.signature), (c) => c.charCodeAt(0));
      const ok = await crypto.subtle.verify({ name: "ECDSA", hash: "SHA-256" }, key, sig, new TextEncoder().encode(m.version + "\n" + m.digest));
      return ok ? { ok: true, signed: true } : { ok: false, why: "The signature on this update is wrong." };
    } catch (e) { return { ok: false, why: "The signature on this update could not be checked." }; }
  }
  // Ask the website for its newest version. Returns { state: "none" | "available" | "offline" | "unsupported" | "refused", manifest?, why? }.
  async function check() {
    if (!supported()) return { state: "unsupported" };
    const have = await installed(); if (!have) return { state: "unsupported" };
    let m;
    try { const r = await fetch("version.json?fresh=" + Date.now(), { cache: "no-store" }); if (!r.ok) throw new Error(r.status); m = await r.json(); } catch (e) { return { state: "offline" }; }
    if (m.version === have.version) return { state: "none", installed: have };
    const t = await trusted(m);
    return t.ok ? { state: "available", manifest: m, installed: have, signed: t.signed } : { state: "refused", why: t.why, installed: have };
  }
  // Download, check and switch. onProgress(done, total). Returns { ok } or { ok: false, why }. The old version is untouched until the end.
  async function apply(m, onProgress) {
    const t = await trusted(m); if (!t.ok) return { ok: false, why: t.why };
    const cur = await currentName(), old = cur ? await caches.open(PREFIX + cur) : null, tmpName = PREFIX + "next-" + m.version;
    await caches.delete(tmpName); const next = await caches.open(tmpName);
    // also bring along what this learner had saved for later use (their language's lessons, fonts)
    const had = old ? (await old.keys()).map((r) => decodeURIComponent(new URL(r.url).pathname)) : [];
    const want = { ...m.files }; for (const [k, v] of Object.entries(m.extra || {})) if (had.some((p) => p.endsWith("/" + k))) want[k] = v;
    const names = Object.keys(want); let done = 0;
    try {
      for (const name of names) {
        const r = await fetch(name + "?fresh=" + encodeURIComponent(m.version), { cache: "no-store" }); if (!r.ok) throw new Error("A file could not be downloaded: " + name);
        const buf = await r.arrayBuffer();
        if ((await sha256(buf)) !== want[name]) throw new Error("A file did not match its fingerprint: " + name);
        const headers = { "Content-Type": r.headers.get("Content-Type") || "application/octet-stream" };
        await next.put(name, new Response(buf, { headers }));
        if (name === "index.html") await next.put("./", new Response(buf, { headers }));
        if (onProgress) onProgress(++done, names.length);
      }
      // The small language modules are not in the list of the update, so they have no fingerprint there, as when they are first opened (D90).
      // Those that this learner opened are fetched again; if that does not work, the saved copy goes along.
      const listed = new Set([...Object.keys(m.files), ...Object.keys(m.extra || {})]);
      for (const r of old ? await old.keys() : []) {
        const path = decodeURIComponent(new URL(r.url).pathname), i = path.indexOf("data/langcourse/");
        if (i < 0 || listed.has(path.slice(i))) continue;
        let copy = null; try { copy = await fetch(path.slice(i) + "?fresh=" + encodeURIComponent(m.version), { cache: "no-store" }); } catch (e) { /* the saved copy */ }
        await next.put(r, copy && copy.ok ? copy : await old.match(r));
      }
      await next.put("version.json", new Response(JSON.stringify(m), { headers: { "Content-Type": "application/json" } }));
      // switch: copy into the final place, then move the "current" note; only after that remove the old version
      const fin = await caches.open(PREFIX + m.version);
      for (const req of await next.keys()) await fin.put(req, await next.match(req));
      await (await caches.open(META)).put("current", new Response(m.version));
      await caches.delete(tmpName); if (cur && cur !== m.version) await caches.delete(PREFIX + cur);
      return { ok: true, signed: t.signed };
    } catch (e) { await caches.delete(tmpName); return { ok: false, why: String(e.message || e) }; }
  }
  const dueForCheck = (prefs) => prefs.updates !== "off" && navigator.onLine !== false && Date.now() - (prefs.updateChecked || 0) >= DAYS30;
  g.VidyaUpdate = { supported, installed, check, apply, dueForCheck, trusted };
})(window);
