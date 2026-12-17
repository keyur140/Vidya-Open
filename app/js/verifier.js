/* Vidya Open: tutor answer verifier (the "no unverified claim" gate)
   Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
   Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
     Brunel University London, UK; (2) KP26 Research Lab, London, UK
   Conducted independently; not an official Brunel University London project.
   Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.

   PROTOCOL (mirrored exactly in vidya/verifier.py; parity is tested):
   A tutor answer is JSON {"lines":[...]} where each line is either
     {"type":"fact","say":str,"quote":str,"source":id}  or  {"type":"chat","say":str}
   R1 fact.source must be a known source id in the pack.
   R2 fact.quote must appear VERBATIM (after normalisation) in that source, and be >= 4 words
      or one whole sentence of the source.                                     [v2, decision D1]
   R3 every number in fact.say must appear in fact.quote at least as often.    [v2, decision D2]
   R4 >= 50% of the content words of fact.say must appear in the source text.
   R5 chat lines: no digits, <= 20 words, at most 2 per answer, and must be one of the
      approved encouragement phrases (CHAT_PHRASES).                         [v3, decision D3]
   Any failing line is BLOCKED and replaced by the source passage itself. Invalid JSON -> fallback. */
(function (g) {
  "use strict";
  const VERSION = "verifier/3";
  const CHAT_PHRASES = ["Great question!", "Great question, keep going!", "Well done!", "Nice work!", "Good thinking.", "Keep going!", "You are doing well.", "Take your time.", "Don't give up.", "Mistakes help us learn.", "Let's look at your lesson.", "Here is what your lesson says.", "Let's try together.", "Let's practise.", "Try the next one.", "Ask me again if you like.", "I could not find that in your lessons yet. Try different words."];
  const STOP = new Set(("a an the is are was were be been of to in on and or for with what how why does do it this that as at by from " +
    "can so we you your our they their them its into than then there here not no yes if when which who will just very also all any each " +
    "about more most some such only own same too").split(" "));

  function norm(s) {
    return String(s).normalize("NFKC").toLowerCase().replace(/[‘’`´]/g, "'").replace(/[“”]/g, '"')
      .replace(/[−–—]/g, "-").replace(/\s+/g, " ").trim();
  }
  function words(s) { return norm(s).match(/[\p{L}\p{N}]+/gu) || []; }
  function content(s) { return words(s).filter((w) => !STOP.has(w) && !/^\d/.test(w)); }
  function numbers(s) { return (norm(s).match(/-?\d+(?:\.\d+)?(?:\/\d+)?/g) || []).map((n) => n.replace(/^-0$/, "0")); }
  function sentences(s) { return norm(s).split(/(?<=[.!?])\s+/).filter(Boolean); }
  function count(arr) { const m = new Map(); arr.forEach((x) => m.set(x, (m.get(x) || 0) + 1)); return m; }
  function stripPunct(s) { return norm(s).replace(/[^\p{L}\p{N}\s\-\/.]/gu, " ").replace(/\s+/g, " ").trim(); }

  function checkLine(line, sources) {
    if (!line || typeof line.say !== "string") return { ok: false, rule: "R0", why: "malformed line" };
    if (line.type === "chat") {
      if (/\d/.test(line.say)) return { ok: false, rule: "R5", why: "chat line contains a number" };
      if (words(line.say).length > 20) return { ok: false, rule: "R5", why: "chat line too long" };
      const key = words(line.say).join(" ");
      if (!CHAT_PHRASES.some((x) => words(x).join(" ") === key)) return { ok: false, rule: "R5", why: "chat line is not an approved phrase" };
      return { ok: true, rule: "chat" };
    }
    if (line.type !== "fact") return { ok: false, rule: "R0", why: "unknown line type" };
    const src = sources[line.source];
    if (src == null) return { ok: false, rule: "R1", why: "unknown source" };
    const q = stripPunct(line.quote || "");
    if (!q || !stripPunct(src).includes(q)) return { ok: false, rule: "R2", why: "quote not found verbatim in source" };
    if (words(q).length < 4 && !sentences(src).map(stripPunct).includes(q)) return { ok: false, rule: "R2", why: "quote shorter than 4 words and not a whole sentence" };
    const qn = count(numbers(line.quote || "")), sn = count(numbers(line.say));
    for (const [n, c] of sn) if ((qn.get(n) || 0) < c) return { ok: false, rule: "R3", why: `number ${n} not in quote (or used more often than in the quote)` };
    const cw = content(line.say);
    if (cw.length) {
      const sw = new Set(content(src));
      const hit = cw.filter((w) => sw.has(w) || sw.has(w.replace(/s$/, "")) || sw.has(w + "s")).length;
      if (hit / cw.length < 0.5) return { ok: false, rule: "R4", why: "wording drifts too far from the source" };
    }
    return { ok: true, rule: "fact" };
  }

  // Returns {valid, lines:[{...line, ok, rule, why}], blocked, fallback}
  function verifyAnswer(raw, sources) {
    let obj = raw;
    if (typeof raw === "string") {
      const m = raw.match(/\{[\s\S]*\}/);
      try { obj = JSON.parse(m ? m[0] : raw); } catch (e) { return { valid: false, fallback: true, lines: [], blocked: 0, why: "invalid JSON" }; }
    }
    if (!obj || !Array.isArray(obj.lines) || obj.lines.length === 0) return { valid: false, fallback: true, lines: [], blocked: 0, why: "no lines" };
    let chats = 0, blocked = 0;
    const lines = obj.lines.map((l) => {
      const r = checkLine(l, sources);
      if (r.ok && l.type === "chat" && ++chats > 2) { r.ok = false; r.rule = "R5"; r.why = "more than 2 chat lines"; }
      if (!r.ok) blocked++;
      return Object.assign({}, l, r);
    });
    return { valid: true, fallback: false, lines, blocked };
  }

  g.VidyaVerifier = { VERSION, CHAT_PHRASES, verifyAnswer, checkLine, norm, numbers, content };
  if (typeof module !== "undefined") module.exports = g.VidyaVerifier;
})(typeof window !== "undefined" ? window : globalThis);
