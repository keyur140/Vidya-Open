// Vidya Open: lesson-finder evaluation on a given set of searches and a given build folder
// (registered plan, section 6d-3; decision D72 addendum 1).
// Run: node tests/js/search_eval_set.js <build folder> <searches.json> <out.json>
// Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
// Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
//   Brunel University London, UK; (2) KP26 Research Lab, London, UK
// Conducted independently; not an official Brunel University London project.
// Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
// The lines that build the lesson list, the three searches and the count are those of tests/js/search_eval.js
// (decision D27), unchanged. Only three things differ: the build folder, the file of searches and the result file are
// arguments; every search is stored with what it returned; lesson ids that occur twice in the build are reported.
const fs = require("fs"), path = require("path");
const [R, setFile, outFile] = process.argv.slice(2).map((p) => path.resolve(p));
if (!R || !setFile || !outFile) { console.error("usage: node search_eval_set.js <build folder> <searches.json> <out.json>"); process.exit(2); }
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
const set = JSON.parse(fs.readFileSync(setFile, "utf8")).queries;
const kinds = {}, miss = [], rows = [];
for (const [q, want, kind] of set) {
  const k = (kinds[kind] = kinds[kind] || { n: 0, old: 0, no_word_list: 0, finder: 0 }); k.n++;
  const o = oldSearch(q).includes(want); if (o) k.old++;
  const pl = plain.search(q, 3, kind === "prefix").hits.map((h) => h.doc.id).includes(want); if (pl) k.no_word_list++;
  const got = finder.search(q, 3, kind === "prefix").hits.map((h) => h.doc.id);
  const ok = got.includes(want); if (ok) k.finder++; else miss.push([q, want, got]);
  rows.push({ search: q, wanted: want, kind, old: o, no_word_list: pl, finder: ok, finder_top_3: got });
}
const seen = {}, twice = []; for (const d of docs) { if (seen[d.id]) twice.push(d.id); seen[d.id] = 1; }
const tot = Object.values(kinds).reduce((a, k) => ({ n: a.n + k.n, old: a.old + k.old, no_word_list: a.no_word_list + k.no_word_list, finder: a.finder + k.finder }), { n: 0, old: 0, no_word_list: 0, finder: 0 });
const out = { lessons: docs.length, lesson_ids_that_occur_twice: twice, wanted_lessons_not_in_this_build: [...new Set(set.map((x) => x[1]).filter((w) => !seen[w]))],
  queries: set.length, right_lesson_in_top_3: { all: tot, ...kinds }, finder_misses: miss, per_search: rows };
fs.mkdirSync(path.dirname(outFile), { recursive: true }); fs.writeFileSync(outFile, JSON.stringify(out, null, 1));
console.log(JSON.stringify({ lessons: out.lessons, queries: out.queries, right_lesson_in_top_3: out.right_lesson_in_top_3 }));
