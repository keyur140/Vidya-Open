// Vidya Open: storage must never throw (fix F6). Run: node tests/js/store_test.js
// Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
// Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
//   Brunel University London, UK; (2) KP26 Research Lab, London, UK
// Conducted independently; not an official Brunel University London project.
// Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
const path = require("path");
const load = (storage) => {
  const g = { crypto: globalThis.crypto, btoa, atob, TextEncoder, TextDecoder, dispatchEvent() {}, CustomEvent: class { constructor(t) { this.type = t; } } };
  Object.defineProperty(g, "localStorage", { get: storage });
  const src = require("fs").readFileSync(path.join(__dirname, "..", "..", "app", "js", "store.js"), "utf8");
  new Function("window", "globalThis", "btoa", "atob", "TextEncoder", "TextDecoder", "CustomEvent", src.replace('typeof window !== "undefined" ? window : globalThis', "window"))(g, g, btoa, atob, TextEncoder, TextDecoder, g.CustomEvent);
  return g.VidyaStore;
};
const mem = () => { const m = {}; return { getItem: (k) => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: (k) => { delete m[k]; } }; };
(async () => {
  let bad = 0; const check = (name, ok) => { if (!ok) { bad++; console.log("FAIL", name); } };
  // 1. normal storage: a very large progress file (2 MB) saves and loads again (the old code overflowed the call stack)
  let st = mem(), S = load(() => st);
  await S.unlock(null); S.data.profiles.push({ id: "a", name: "Big" }); S.data.progress.a = { blob: "x".repeat(2_000_000) };
  check("large save returns true", (await S.save()) === true);
  const S2 = load(() => st); check("large data loads again", (await S2.unlock(null)) && S2.data.progress.a.blob.length === 2_000_000);
  // 2. every write refused
  const refuse = { getItem: () => null, setItem: () => { throw new Error("SecurityError"); }, removeItem: () => {} };
  S = load(() => refuse); let threw = false;
  try { await S.unlock(null); S.data.profiles.push({ id: "b" }); check("refused save returns false", (await S.save()) === false); S.savePrefs({ lang: "guj" }); check("prefs readable from memory", S.prefs().lang === "guj"); } catch (e) { threw = true; }
  check("refused storage never throws", !threw); check("not persistent is reported", S.persistent === false);
  // 3. no storage object at all
  S = load(() => { throw new Error("denied"); }); threw = false;
  try { await S.unlock(null); await S.save(); S.savePrefs({ a: 1 }); S.wipe(); } catch (e) { threw = true; }
  check("missing storage never throws", !threw);
  console.log(JSON.stringify({ failures: bad })); process.exit(bad ? 1 : 0);
})();
