/* Vidya Open: local, encrypted storage (no accounts, no server)
   Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
   Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
     Brunel University London, UK; (2) KP26 Research Lab, London, UK
   Conducted independently; not an official Brunel University London project.
   Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
   Profiles and progress are AES-GCM encrypted with a key derived (PBKDF2, 200k rounds) from the
   safety PIN, or from a random device secret when no PIN is set. Nothing ever leaves the device. */
(function (g) {
  "use strict";
  const KEY_DATA = "vo.data", KEY_SALT = "vo.salt", KEY_DEV = "vo.dev", KEY_PREFS = "vo.prefs";
  const enc = new TextEncoder(), dec = new TextDecoder();
  const subtle = g.crypto && g.crypto.subtle;
  // Base64 in chunks: one huge call breaks ("Maximum call stack size exceeded") once a learner's progress grows large (fix F6).
  const b64 = (u8) => { let s = ""; for (let i = 0; i < u8.length; i += 0x2000) s += String.fromCharCode.apply(null, u8.subarray(i, i + 0x2000)); return btoa(s); };
  const unb64 = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
  // Storage can be missing, full, or refused (private windows, embedded pages, strict settings). Nothing here may ever throw:
  // if the browser will not store something, it is kept in memory for this visit and `Store.persistent` turns false (fix F6).
  function ls() { try { return g.localStorage; } catch (e) { return null; } }
  const mem = {};
  let persistent = true;
  const failed = () => { if (persistent) { persistent = false; try { g.dispatchEvent(new CustomEvent("vidya-storage-failed")); } catch (e) { /* no window */ } } };
  const get = (k) => { if (k in mem) return mem[k]; try { const s = ls(); return s ? s.getItem(k) : null; } catch (e) { return null; } };
  const set = (k, v) => { try { const s = ls(); if (!s) throw new Error("no storage"); s.setItem(k, v); delete mem[k]; } catch (e) { mem[k] = v; failed(); } };
  const del = (k) => { delete mem[k]; try { const s = ls(); if (s) s.removeItem(k); } catch (e) { /* nothing to remove */ } };

  function randomB64(n) { const a = new Uint8Array(n); g.crypto.getRandomValues(a); return b64(a); }
  function salt() { let s = get(KEY_SALT); if (!s) { s = randomB64(16); set(KEY_SALT, s); } return unb64(s); }
  function deviceSecret() { let s = get(KEY_DEV); if (!s) { s = randomB64(32); set(KEY_DEV, s); } return s; }

  async function deriveKey(secret) {
    const base = await subtle.importKey("raw", enc.encode(secret), "PBKDF2", false, ["deriveKey"]);
    return subtle.deriveKey({ name: "PBKDF2", salt: salt(), iterations: 200000, hash: "SHA-256" }, base,
      { name: "AES-GCM", length: 256 }, false, ["encrypt", "decrypt"]);
  }

  const Store = {
    encrypted: !!subtle,
    key: null,
    data: { profiles: [], progress: {} },
    prefs() { try { return JSON.parse(get(KEY_PREFS) || "{}"); } catch (e) { return {}; } },
    savePrefs(p) { set(KEY_PREFS, JSON.stringify(p)); },
    hasData() { return !!get(KEY_DATA); },
    async unlock(pin) {
      // pin === null -> device-secret mode
      if (!subtle) { const raw = get(KEY_DATA); this.data = raw ? JSON.parse(raw) : this.data; return true; }
      this.key = await deriveKey(pin == null ? deviceSecret() : "pin:" + pin);
      const raw = get(KEY_DATA);
      if (!raw) return true;
      try {
        const { iv, ct } = JSON.parse(raw);
        const pt = await subtle.decrypt({ name: "AES-GCM", iv: unb64(iv) }, this.key, unb64(ct));
        this.data = JSON.parse(dec.decode(pt));
        return true;
      } catch (e) { this.key = null; return false; }  // wrong PIN
    },
    // Never rejects: a learner must always see their result even if this browser cannot store it. Returns true if stored on the device.
    async save() {
      try {
        if (!subtle) { set(KEY_DATA, JSON.stringify(this.data)); return persistent; }
        if (!this.key) { failed(); return false; }                   // no key: keep it in memory only, never write progress unencrypted
        const iv = new Uint8Array(12); g.crypto.getRandomValues(iv);
        const ct = new Uint8Array(await subtle.encrypt({ name: "AES-GCM", iv }, this.key, enc.encode(JSON.stringify(this.data))));
        set(KEY_DATA, JSON.stringify({ iv: b64(iv), ct: b64(ct) }));
        return persistent;
      } catch (e) { failed(); return false; }
    },
    get persistent() { return persistent; },
    async rekey(pin) { this.key = subtle ? await deriveKey(pin == null ? deviceSecret() : "pin:" + pin) : null; await this.save(); },
    wipe() { [KEY_DATA, KEY_SALT, KEY_DEV, KEY_PREFS].forEach(del); this.data = { profiles: [], progress: {} }; this.key = null; },
  };
  g.VidyaStore = Store;
})(typeof window !== "undefined" ? window : globalThis);
