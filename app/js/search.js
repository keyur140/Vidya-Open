/* Vidya Open: offline BM25 search over pack text (deterministic)
   Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
   Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
     Brunel University London, UK; (2) KP26 Research Lab, London, UK
   Conducted independently; not an official Brunel University London project.
   Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners. */
(function (g) {
  "use strict";
  const STOP = new Set("a an the is are was be of to in on and or for with what how why does do i me my you it this that as at by from can".split(" "));
  // Unicode-aware tokeniser so non-Latin scripts work too.
  function tokens(s) {
    return (String(s).toLowerCase().normalize("NFKC").match(/[\p{L}\p{N}]+/gu) || []).filter((t) => !STOP.has(t))
      .map((t) => (t.length > 4 && t.endsWith("s") ? t.slice(0, -1) : t));
  }
  class BM25 {
    constructor(docs, k1 = 1.4, b = 0.75) {
      this.docs = docs; this.k1 = k1; this.b = b;
      this.tf = docs.map((d) => { const m = new Map(); tokens(d.text).forEach((t) => m.set(t, (m.get(t) || 0) + 1)); return m; });
      this.len = this.tf.map((m) => [...m.values()].reduce((a, c) => a + c, 0));
      this.avg = this.len.reduce((a, c) => a + c, 0) / Math.max(1, docs.length);
      this.df = new Map(); this.tf.forEach((m) => m.forEach((_, t) => this.df.set(t, (this.df.get(t) || 0) + 1)));
    }
    search(q, k = 5) {
      const qt = tokens(q), N = this.docs.length;
      const scores = this.docs.map((d, i) => {
        let s = 0;
        for (const t of qt) {
          const f = this.tf[i].get(t); if (!f) continue;
          const n = this.df.get(t), idf = Math.log(1 + (N - n + 0.5) / (n + 0.5));
          s += idf * (f * (this.k1 + 1)) / (f + this.k1 * (1 - this.b + this.b * this.len[i] / this.avg));
        }
        return { doc: d, score: s };
      });
      return scores.filter((x) => x.score > 0).sort((a, b) => b.score - a.score || (a.doc.id < b.doc.id ? -1 : 1)).slice(0, k);
    }
  }
  // ------------------------------------------------------------------ smart lesson finder (decision D27)
  // Finds LESSONS from loosely typed words. It never writes an answer: it only ranks lessons that already exist.
  // Four layers, all on the device: (1) spelling slips and sound-alike spellings, (2) everyday words -> lesson words
  // (a checked word list), (3) words still being typed (prefixes), (4) ranking with titles counted more than body text.
  function edit(a, b, max) {
    a = [...a]; b = [...b]; if (Math.abs(a.length - b.length) > max) return max + 1;
    let p2 = null, p = Array.from({ length: b.length + 1 }, (_, i) => i);
    for (let i = 1; i <= a.length; i++) {
      const c = [i]; let best = i;
      for (let j = 1; j <= b.length; j++) {
        let v = Math.min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
        if (p2 && i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) v = Math.min(v, p2[j - 2] + 1);
        c.push(v); if (v < best) best = v;
      }
      if (best > max) return max + 1; p2 = p; p = c;
    }
    return p[b.length];
  }
  // How a word sounds, roughly (English spelling habits only; other scripts pass through unchanged).
  function sound(w) {
    return w.replace(/tion|sion|shun|cian/g, "S").replace(/ph/g, "f").replace(/ck/g, "k").replace(/dg|dj/g, "j").replace(/c(?=[eiy])/g, "s").replace(/[cq]/g, "k")
      .replace(/x/g, "ks").replace(/z/g, "s").replace(/y/g, "i").replace(/(.)\1+/g, "$1").replace(/(?!^)[aeiou]+/g, "a");
  }
  class Finder {
    // docs: [{ id, title, terms: [..], text, level }]; words: { "everyday phrase": ["lesson word", ...] }
    constructor(docs, words = {}) {
      this.docs = docs; this.words = Object.entries(words).map(([k, v]) => [" " + tokens(k).join(" ") + " ", v.flatMap((x) => tokens(x))]).filter((x) => x[0].trim());
      this.tf = docs.map((d) => { const m = new Map(), add = (s, w) => tokens(s).forEach((t) => m.set(t, (m.get(t) || 0) + w));
        add(d.title, 4); (d.terms || []).forEach((x) => add(x, 2)); add(d.text || "", 1); return m; });
      this.len = this.tf.map((m) => [...m.values()].reduce((a, c) => a + c, 0));
      this.avg = this.len.reduce((a, c) => a + c, 0) / Math.max(1, docs.length);
      this.df = new Map(); this.tf.forEach((m) => m.forEach((_, t) => this.df.set(t, (this.df.get(t) || 0) + 1)));
      this.strong = new Map();                                        // words that appear in a title or glossary: best targets for corrections
      docs.forEach((d) => [d.title, ...(d.terms || [])].forEach((s) => tokens(s).forEach((t) => this.strong.set(t, (this.strong.get(t) || 0) + 1))));
      this.vocab = [...this.df.keys()]; this.snd = new Map(this.vocab.map((v) => [v, sound(v)]));
    }
    // Which lesson words does one typed word stand for? Returns [[word, weight, how]].
    expand(tok, typing) {
      const out = [], has = this.df.has(tok);
      if (has) out.push([tok, 1, "exact"]);
      if (tok.length >= 3 && (typing || !has)) {                      // still typing: words that start with it
        const pre = this.vocab.filter((v) => v !== tok && v.startsWith(tok)).sort((a, b) => (this.strong.get(b) || 0) - (this.strong.get(a) || 0) || a.length - b.length).slice(0, 6);
        pre.forEach((v) => out.push([v, this.strong.has(v) ? 0.8 : 0.4, "prefix"]));
      }
      if (!has && [...tok].length >= 4) {                             // spelling slip or sound-alike spelling
        const max = [...tok].length >= 8 ? 2 : 1, st = sound(tok); let best = null;
        for (const v of this.vocab) {
          if (Math.abs(v.length - tok.length) > max + 1) continue;
          const d = Math.min(edit(tok, v, max), st === this.snd.get(v) ? 0.5 : edit(st, this.snd.get(v), 1) <= 1 && tok[0] === v[0] ? 1.5 : 9);
          if (d > max) continue;
          const score = d - (this.strong.has(v) ? 0.6 : 0) - Math.min(0.3, (this.df.get(v) || 0) / 100);
          if (!best || score < best[1]) best = [v, score];
        }
        if (best) out.push([best[0], 0.9, "spelling"]);
      }
      return out;
    }
    search(q, k = 12, typing = false) {
      const qt = tokens(q), N = this.docs.length, want = new Map(), fixed = [];
      const put = (w, wt) => want.set(w, Math.max(want.get(w) || 0, wt));
      const flat = " " + qt.join(" ") + " ";
      for (const [phrase, targets] of this.words) if (flat.includes(phrase)) targets.forEach((x) => put(x, 1.2));   // everyday words
      qt.forEach((tok, i) => this.expand(tok, typing && i === qt.length - 1).forEach(([w, wt, how]) => { put(w, wt); if (how === "spelling") fixed.push([tok, w]); }));
      const hits = this.docs.map((d, i) => {
        let s = 0;
        for (const [t, wt] of want) {
          const f = this.tf[i].get(t); if (!f) continue;
          const n = this.df.get(t), idf = Math.log(1 + (N - n + 0.5) / (n + 0.5));
          s += wt * idf * (f * 2.4) / (f + 1.4 * (0.25 + 0.75 * this.len[i] / this.avg));
        }
        return { doc: d, score: s };
      }).filter((x) => x.score > 0).sort((a, b) => b.score - a.score || (a.doc.level || 0) - (b.doc.level || 0) || (a.doc.id < b.doc.id ? -1 : 1));
      return { hits: hits.slice(0, k), fixed, total: hits.length };
    }
  }
  g.VidyaSearch = { BM25, tokens, Finder, sound };
})(typeof window !== "undefined" ? window : globalThis);
