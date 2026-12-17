// Vidya Open: numbers in each language's own digits and format (decision D31). Run: node tests/js/numbers_test.js
// Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
// Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
//   Brunel University London, UK; (2) KP26 Research Lab, London, UK
// Conducted independently; not an official Brunel University London project.
// Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
// 1. Fixed examples per language. 2. For EVERY language with number data and EVERY number in EVERY maths exercise:
// show it the local way, read it back with the answer marker, and require exactly the same value (nothing may change a number).
// 3. Compare with the browser's own international formatter (Intl), an independent implementation of the same standard.
const fs = require("fs"), path = require("path"), R = path.join(__dirname, "..", "..");
global.window = global; require(path.join(R, "app", "js", "mathcore.js")); require(path.join(R, "app", "js", "numbers.js"));
const M = global.VidyaMath, T = JSON.parse(fs.readFileSync(path.join(R, "app", "data", "locales.json"), "utf8"));
const F = (code) => global.VidyaNumbers.formatter(code, T);
let bad = 0; const fail = (...a) => { bad++; if (bad < 25) console.log("FAIL", ...a); };
const EX = [["guj", "12 + 7 = 19", "૧૨ + ૭ = ૧૯"], ["guj", "1,234,567.5", "૧૨,૩૪,૫૬૭.૫"], ["hin", "3/4 of 20", "३/४ of २०"], ["hin", "100,000", "१,००,०००"],
  ["arb", "2.5", "٢٫٥"], ["arb", "1,000", "١٬٠٠٠"], ["ben", "2026", "২০২৬"], ["urd", "45", "۴۵"], ["prs", "3.14", "۳٫۱۴"], ["spa", "2.5 + 1.25", "2,5 + 1,25"],
  ["spa", "12,500", "12.500"], ["spa", "1,000", "1000"], ["fra", "0.5", "0,5"], ["rus", "3.75", "3,75"], ["tha", "15", "๑๕"], ["tam", "90", "௯௦"],
  // must NOT change: glued to Latin letters, versions, dates with dots, code-like text
  ["guj", "H2O and CO2", "H2O and CO2"], ["guj", "x2 + 5x", "x2 + ૫x".replace("૫x", "5x")], ["spa", "version 1.2.3", "version 1.2.3"], ["guj", "5cm", "5cm"], ["spa", "13.11.2026", "13.11.2026"]];
for (const [code, src, want] of EX) { const f = F(code); const got = f ? f.fmt(src) : src; if (got !== want) fail("example", code, JSON.stringify(src), "got", got, "want", want); }
if (F("eng") !== null || F("cmn") !== null || F("amh") !== null) fail("English, Chinese and Amharic must keep international numbers");
// every number in every maths exercise, in every language with number data
let checks0 = 0;
const maths = JSON.parse(fs.readFileSync(path.join(R, "app", "packs", "maths-en.json"), "utf8"));
const items = maths.skills.flatMap((s) => s.items).filter((it) => ["int", "dec", "frac"].includes(it.type));
const codes = Object.keys(T.languages).filter((c) => T.languages[c].t); let checks = 0, active = 0;
// languages with no number standard: 0-9 unless the learner chooses their script's digits; Latin-script languages are never offered any
const C = (c) => global.VidyaNumbers.choices(c, T).map((x) => x.id);
if (F("mwr") !== null) fail("Marwari must default to 0-9");
if (global.VidyaNumbers.formatter("mwr", T, "deva").fmt("12") !== "१२") fail("Marwari with Devanagari digits chosen");
if (C("mwr").join() !== "intl,deva" || C("aaa").length || C("eng").length || C("guj").join() !== "local,intl") fail("choices", C("mwr"), C("aaa"), C("eng"), C("guj"));
for (const [c, e] of Object.entries(T.languages)) if (e.opt) for (const o of e.opt) {
  if (!T.digits[o]) fail("offered digits missing", c, o);
  const f = global.VidyaNumbers.formatter(c, T, o); for (const it of items.slice(0, 300)) { checks++; if (!M.checkAnswer(it, f.fmt(String(it.answer)))) fail("round trip (offered)", c, o, it.answer); }
}
for (const code of codes) {
  const f = F(code); if (!f) continue; active++;
  for (const it of items) {
    const shown = f.fmt(String(it.answer)); checks++;
    if (!M.checkAnswer(it, shown)) fail("round trip", code, it.answer, "shown as", shown);
    if (/[0-9]/.test(shown) && f.digits) fail("mixed digits", code, it.answer, shown);
  }
  for (const n of ["1,234,567.5", "12,345", "0.25", "1,000", "999"]) {                       // against Intl (independent)
    const L = T.languages[code]; let want;
    if (!Intl.NumberFormat.supportedLocalesOf([L.t]).length) continue;      // this Node has no data for the language: nothing to compare
    try { want = new Intl.NumberFormat(L.t + "-u-nu-" + (L.nu || "latn"), { maximumFractionDigits: 6 }).format(Number(n.replace(/,/g, ""))); } catch (e) { continue; }
    const got = f.fmt(n); checks++;
    const clean = (s) => s.replace(/[   ']/g, " ").replace(/’/g, " ");
    if (clean(got) !== clean(want)) (global.DIFF = global.DIFF || []).push([code, n, got, want]);
  }
}
const diff = global.DIFF || [];
const out = { languages_with_number_data: codes.length, more_languages_offered_their_scripts_digits: Object.values(T.languages).filter((e) => e.opt).length, languages_that_change_how_numbers_look: active, with_own_digits: codes.filter((c) => T.languages[c].nu).length,
  maths_numbers_checked: items.length, checks, failures: bad, differences_from_browser_formatter: diff.length, examples_of_differences: diff.slice(0, 8) };
fs.mkdirSync(path.join(R, "runs", "numbers"), { recursive: true });
fs.writeFileSync(path.join(R, "runs", "numbers", "results.json"), JSON.stringify(out, null, 1));
console.log(JSON.stringify(out));
process.exit(bad ? 1 : 0);
