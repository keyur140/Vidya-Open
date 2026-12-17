// Vidya Open: answer-marking tests (fix F5). Run: node tests/js/answers_test.js
// Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
// Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
//   Brunel University London, UK; (2) KP26 Research Lab, London, UK
// Conducted independently; not an official Brunel University London project.
// Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
const fs = require("fs"), path = require("path");
global.window = global; require(path.join(__dirname, "..", "..", "app", "js", "mathcore.js"));
const M = global.VidyaMath, others = new Set(["photon", "meiosis"]);
// [type, correct answer, what the learner typed, should it be accepted?]
const CASES = [
  ["int", "12", "૧૨", 1], ["int", "12", "१२", 1], ["int", "12", "١٢", 1], ["int", "12", "۱۲", 1], ["int", "12", "১২", 1], ["int", "12", "௧௨", 1],
  ["int", "12", "12 cm", 1], ["int", "12", "= 12", 1], ["int", "12", "x = 12", 1], ["int", "12", "+12", 1], ["int", "12", " 12. ", 1], ["int", "12", "12.0", 1],
  ["int", "2842", "2,842", 1], ["int", "2842", "2 842", 1], ["int", "100000", "1,00,000", 1], ["int", "1000", "1.000", 1], ["int", "-5", "−5", 1],
  ["dec", "0.47", "0,47", 1], ["dec", "2.5", "٢٫٥", 1], ["dec", "2.5", "૨.૫", 1], ["dec", "1234.5", "1.234,5", 1], ["dec", "1234.5", "1,234.5", 1],
  ["frac", "1/2", "½", 1], ["frac", "3/2", "1½", 1], ["frac", "3/2", "1 1/2", 1], ["frac", "3/4", "6/8", 1], ["frac", "13/12", "૧૩/૧૨", 1], ["frac", "3/4", "3 / 4", 1],
  // must stay WRONG
  ["int", "12", "13", 0], ["int", "12", "", 0], ["int", "12", "abc", 0], ["int", "12", "12 or 13", 0], ["int", "12", "1/0", 0], ["int", "12", "12.5", 0],
  ["int", "-5", "5", 0], ["int", "5", "-5", 0], ["int", "30", "3,0", 0], ["int", "12", "21", 0], ["int", "12", "૧૩", 0], ["frac", "11/2", "1½", 0],
  ["dec", "2.5", "25", 0], ["int", "1000", "1,00", 0], ["frac", "3/4", "4/3", 0],
  ["text", "photosynthesis", "photosinthesis", 1], ["text", "evaporation", "evaporatoin", 1], ["text", "Blue", " the blue. ", 1], ["text", "વાદળી", "વાદળી", 1],
  ["text", "proton", "photon", 0], ["text", "mitosis", "meiosis", 0], ["text", "blue", "glue", 0], ["text", "cat", "cot", 0], ["text", "નીલો", "નીલી", 0],
];
let bad = 0;
for (const [type, answer, typed, want] of CASES) {
  const r = M.gradeAnswer({ type, answer }, typed, { others });
  if (+r.ok !== want) { bad++; console.log("FAIL", type, answer, JSON.stringify(typed), "accepted:", r.ok, "expected:", !!want); }
}
// "how close was it?" (D25): level and that the note never contains the answer
const CLOSE = [["int", "-5", "5", 3], ["int", "12", "13", 3], ["int", "120", "12", 2], ["dec", "2.5", "25", 2], ["frac", "3/4", "4/3", 2], ["int", "132", "123", 2],
  ["int", "200", "210", 2], ["int", "200", "240", 1], ["int", "200", "900", 0], ["int", "12", "abc", 0], ["int", "12", "12", 0],
  ["text", "atom", "atim", 3], ["text", "mitosis", "meiosis", 0], ["text", "cat", "cot", 0], ["text", "evaporation", "evaporashun", 1], ["text", "condensation", "condensashon", 2]];
for (const [type, answer, typed, want] of CLOSE) {
  const c = M.closeness({ type, answer }, typed, { others });
  if (c.level !== want || (c.note && c.note.includes(answer) && answer.length > 2)) { bad++; console.log("FAIL closeness", type, answer, typed, "level", c.level, "expected", want, c.note); }
}
// spelling lessons allow no slips
if (M.gradeAnswer({ type: "text", answer: "necessary" }, "neccessary", { strictSpelling: true }).ok) { bad++; console.log("FAIL strict spelling"); }
// every stored answer in every shipped pack must be accepted as typed, and in Gujarati digits where it is a number
const dir = path.join(__dirname, "..", "..", "app", "packs"); let n = 0;
const guj = (s) => s.replace(/\d/g, (c) => "૦૧૨૩૪૫૬૭૮૯"[+c]);
for (const f of fs.readdirSync(dir).filter((x) => x.endsWith(".json"))) {
  const p = JSON.parse(fs.readFileSync(path.join(dir, f), "utf8")); if (!p.skills) continue;
  for (const s of p.skills) for (const it of [...(s.items || []), ...(s.quiz || [])]) {
    n++;
    if (!M.checkAnswer(it, it.answer)) { bad++; if (bad < 20) console.log("FAIL stored answer rejected", f, it.id); }
    if (it.type === "choice" && !(it.choices || []).includes(it.answer)) { bad++; if (bad < 20) console.log("FAIL answer not among choices", f, it.id); }
    if (["int", "dec", "frac"].includes(it.type) && !M.checkAnswer(it, guj(String(it.answer)))) { bad++; if (bad < 20) console.log("FAIL Gujarati digits", f, it.id, it.answer); }
  }
}
console.log(JSON.stringify({ cases: CASES.length + 1, pack_items: n, failures: bad }));
process.exit(bad ? 1 : 0);
