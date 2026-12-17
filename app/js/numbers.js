/* Vidya Open: numbers written the way each language writes them (decision D31)
   Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
   Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
     Brunel University London, UK; (2) KP26 Research Lab, London, UK
   Conducted independently; not an official Brunel University London project.
   Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.

   Lessons store numbers one way (0-9, decimal point, comma for thousands). On screen they are shown in the learner's own
   digits (૧૨૩, १२३, ١٢٣ ...), with the language's decimal mark and grouping, using data/locales.json (built from Unicode
   CLDR). Only the picture on screen changes: stored lessons, answers and fingerprints are untouched, and a typed answer is
   accepted in either style. Numbers stuck to Latin letters (H2O, x2, 5cm, code) are left alone. */
(function (g) {
  "use strict";
  let table = null, loading = null;
  async function load() {
    if (table) return table;
    if (!loading) loading = fetch("data/locales.json").then((r) => r.json()).then((j) => (table = j)).catch(() => (table = { digits: {}, languages: {} }));
    return loading;
  }
  // A formatter for one language, or null when nothing needs to change (0-9, decimal point).
  // choice: undefined = the language's own way; "intl" = 0-9; or the name of a digit system offered for this language's script.
  function formatter(code, T = table, choice) {
    let L = T && T.languages[code]; if (!L || choice === "intl") return null;
    if (L.opt) {                                                      // no number standard for this language: only if the learner chose it
      if (!L.opt.includes(choice)) return null;
      const ar = choice.startsWith("arab");
      L = { nu: choice, dec: ar ? "٫" : ".", grp: ar ? "٬" : ",", g1: 3, g2: 3, min: 1 };
    } else if (choice && choice !== "local" && choice !== L.nu) return null;
    const dg = L.nu ? [...T.digits[L.nu]] : null;
    if (!dg && L.dec === "." && L.grp === "," && L.g2 === 3) return null;
    const map = (s) => (dg ? s.replace(/[0-9]/g, (c) => dg[+c]) : s);
    const group = (s) => {                                            // "1234567" -> 12,34,567 or 1.234.567 ...
      if (s.length < 3 + L.min) return s;
      let out = s.slice(-L.g1), rest = s.slice(0, -L.g1);
      while (rest.length) { out = rest.slice(-L.g2) + L.grp + out; rest = rest.slice(0, -L.g2); }
      return out;
    };
    // D61: technical names keep Western digits: SHA-256, P-256, NLLB-200, AGPL-3.0, ISO 639-3, Licence v3.0
    // whole part (maybe with English thousands commas), optional decimals; not glued to Latin letters, not part of 1.2.3 or a date
    const RE = /(?<![A-Za-z0-9]|\d\.|[A-Za-z]\.|[A-Za-z]-|ISO |ISO \d+-|[A-Za-z] v)(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?(?![A-Za-z0-9]|\.\d)/g;
    const fmt = (text) => (/[0-9]/.test(text) ? text.replace(RE, (m, whole, frac) => {
      const w = whole.includes(",") ? group(whole.replace(/,/g, "")) : whole;
      return map(w) + (frac !== undefined ? L.dec + map(frac) : "");
    }) : text);
    return { fmt, sample: fmt("1,234,567.5"), digits: dg ? dg.join("") : null, everydayInternational: L.everyday === "latn" };
  }
  // What the Settings screen offers for a language: [{ id, sample }] (empty = this language simply uses 0-9).
  function choices(code, T = table) {
    const L = T && T.languages[code]; if (!L) return [];
    const intl = { id: "intl", sample: "1,234,567.5" };
    if (L.opt) return [intl, ...L.opt.map((o) => ({ id: o, sample: formatter(code, T, o).sample }))];
    const f = formatter(code, T); return f ? [{ id: "local", sample: f.sample }, intl] : [];
  }
  g.VidyaNumbers = { load, formatter, choices };
})(typeof window !== "undefined" ? window : globalThis);
