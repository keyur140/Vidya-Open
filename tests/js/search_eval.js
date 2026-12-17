// Vidya Open: lesson-finder evaluation (decision D27). Run: node tests/js/search_eval.js [--json]
// Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
// Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
//   Brunel University London, UK; (2) KP26 Research Lab, London, UK
// Conducted independently; not an official Brunel University London project.
// Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
// Measures, on a test set written before the finder was built, how often the right lesson is in the top 3:
// the old search (every typed word must appear exactly) against the new finder.
const fs = require("fs"), path = require("path"), R = path.join(__dirname, "..", "..");
global.window = global; require(path.join(R, "app", "js", "search.js"));
const { Finder } = global.VidyaSearch;
const docs = [];
for (const f of fs.readdirSync(path.join(R, "app", "packs")).filter((x) => x.endsWith("-en.json")).sort()) {
  const p = JSON.parse(fs.readFileSync(path.join(R, "app", "packs", f), "utf8"));
  for (const s of p.skills) docs.push({ id: s.id, title: s.title, level: s.level, terms: (s.glossary || []).map((g) => (Array.isArray(g) ? g[0] : g.term || g.word || "")),
    text: [...(s.body || []), ...(s.facts || []), ...(s.objectives || []), s.summary || ""].join(" "), old: [s.title, ...(s.body || []), ...(s.facts || [])].join(" ").toLowerCase(), oldTitle: s.title.toLowerCase() });
}
const words = JSON.parse(fs.readFileSync(path.join(R, "app", "data", "search_words.json"), "utf8")).words;
const finder = new Finder(docs, words), plain = new Finder(docs, {});
const oldSearch = (q) => { const w = q.toLowerCase().split(/\s+/).filter(Boolean);
  return docs.filter((d) => w.every((x) => d.old.includes(x))).map((d) => ({ d, s: w.reduce((a, x) => a + (d.oldTitle.includes(x) ? 3 : 0) + 1, 0) })).sort((a, b) => b.s - a.s || a.d.level - b.d.level).slice(0, 3).map((x) => x.d.id); };
const set = JSON.parse(fs.readFileSync(path.join(R, "data", "search", "dev_queries.json"), "utf8")).queries;
const kinds = {}, miss = [];
for (const [q, want, kind] of set) {
  const k = (kinds[kind] = kinds[kind] || { n: 0, old: 0, no_word_list: 0, finder: 0 }); k.n++;
  if (oldSearch(q).includes(want)) k.old++;
  if (plain.search(q, 3, kind === "prefix").hits.map((h) => h.doc.id).includes(want)) k.no_word_list++;
  const got = finder.search(q, 3, kind === "prefix").hits.map((h) => h.doc.id);
  if (got.includes(want)) k.finder++; else miss.push([q, want, got]);
}
// Second measure (decision D35): lessons of England-curriculum courses not yet downloaded are searched in a SEPARATE list and shown
// in a second group, because mixing 1,272 course titles into one list pushed built-in lessons out of the top 3 (71/80 instead of 78/80).
// Recorded here: how many of the test searches also get at least one course lesson in that second group.
let withCourses = null;
try { const ct = JSON.parse(fs.readFileSync(path.join(R, "app", "data", "course_titles.json"), "utf8"));
  const f2 = new Finder(ct.map(([pid, sid, title, level]) => ({ id: pid + "|" + sid, title, level, terms: [], text: "" })), words);
  // Second measure, course group: type the lesson's own words with the longest word's last two letters swapped (a realistic slip),
  // and, separately, only its two longest words. Sampled across all course packs.
  let n = 0, top1 = 0, top8 = 0, part = 0; const stepN = Math.max(1, Math.floor(ct.length / 300));
  for (let i = 0; i < ct.length; i += stepN) {
    const [pid, sid, title] = ct[i], ws = title.split(" ").filter((x) => x.length > 2); if (ws.length < 2) continue;
    const longest = ws.reduce((a, b) => (b.length > a.length ? b : a)), want = pid + "|" + sid;
    const q = ws.map((w) => (w === longest && w.length >= 6 ? w.slice(0, -2) + w.slice(-1) + w.slice(-2, -1) : w)).join(" ");
    const hits = f2.search(q, 8, false).hits.map((h) => h.doc.id); n++;
    if (hits[0] === want) top1++; if (hits.includes(want)) top8++;
    const two = (ws.filter((w) => w.length >= 5).slice(0, 2).join(" ") || ws.slice(0, 2).join(" "));
    if (f2.search(two, 8, false).hits.map((h) => h.doc.id).includes(want)) part++;
  }
  withCourses = { course_lessons_searchable: ct.length, sampled_course_lessons: n, found_from_own_words_with_one_typo_first: top1,
    found_from_own_words_with_one_typo_in_8: top8, found_from_two_words_only_in_8: part, test_searches_that_also_find_a_course_lesson: set.filter(([q, , kind]) => f2.search(q, 8, kind === "prefix").hits.length).length, of: set.length,
    mixed_single_list_was: "71/80 with 1,272 course lessons (rejected design)" };
} catch (e) { withCourses = { error: String(e) }; }
const tot = Object.values(kinds).reduce((a, k) => ({ n: a.n + k.n, old: a.old + k.old, no_word_list: a.no_word_list + k.no_word_list, finder: a.finder + k.finder }), { n: 0, old: 0, no_word_list: 0, finder: 0 });
const out = { lessons: docs.length, queries: set.length, right_lesson_in_top_3: { all: tot, ...kinds }, finder_misses: miss, england_course_group: withCourses };
fs.mkdirSync(path.join(R, "runs", "search"), { recursive: true }); fs.writeFileSync(path.join(R, "runs", "search", "dev_eval.json"), JSON.stringify(out, null, 1));
console.log(JSON.stringify(out, null, process.argv.includes("--json") ? 0 : 1));
