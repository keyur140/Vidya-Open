/* Vidya Open: tutor (calculation by code -> retrieval -> optional on-device LLM, always verified)
   Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
   Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
     Brunel University London, UK; (2) KP26 Research Lab, London, UK
   Conducted independently; not an official Brunel University London project.
   Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners. */
(function (g) {
  "use strict";
  const { BM25 } = g.VidyaSearch, { verifyAnswer } = g.VidyaVerifier;

  function packSources(pack) {
    const src = {}, docs = [];
    const add = (id, text, skill) => { src[id] = text; docs.push({ id, text, skill }); };
    pack.facts.forEach((f) => add(f.id, f.text, f.skill));
    pack.skills.forEach((s) => {
      s.body.forEach((p, j) => add(`${s.id}#b${j + 1}`, p, s.id));
      if (s.easy) add(`${s.id}#easy`, s.easy, s.id);
      if (s.deep) add(`${s.id}#deep`, s.deep, s.id);
      (s.glossary || []).forEach((g, j) => add(`${s.id}#g${j + 1}`, `${g.term}: ${g.definition}`, s.id));
      const ex = s.example; add(`${s.id}#ex`, `${ex.q} ${ex.steps.join(" ")} Answer: ${ex.a}`, s.id);
    });
    return { src, docs };
  }

  function looksLikeCalc(q) {
    const s = q.toLowerCase().replace(/what is|what's|calculate|work out|=|\?/g, " ").trim();
    return /^[\d\s+\-−*/×÷^().%,]*(sqrt\([^)]*\))?[\d\s+\-−*/×÷^().%,]*$/.test(s) && /\d/.test(s) && /[+\-−*/×÷^%]|sqrt/.test(s) ? s : null;
  }

  class Tutor {
    constructor(pack) {
      this.pack = pack; const { src, docs } = packSources(pack);
      this.sources = src; this.index = new BM25(docs); this.llm = null;
    }
    retrieve(question, skillId, k = 3) {
      let hits = this.index.search(question, 12);
      if (skillId) hits = hits.sort((a, b) => (b.doc.skill === skillId) - (a.doc.skill === skillId) || b.score - a.score);
      return hits.slice(0, k);
    }
    // Deterministic answer: only verbatim source passages. Passes the verifier by construction.
    retrievalAnswer(question, skillId) {
      const hits = this.retrieve(question, skillId);
      if (!hits.length) return { lines: [{ type: "chat", say: "I could not find that in your lessons yet. Try different words." }] };
      return { lines: hits.map((h) => ({ type: "fact", say: h.doc.text, quote: h.doc.text, source: h.doc.id })) };
    }
    async ask(question, skillId) {
      const expr = looksLikeCalc(question);
      if (expr) {
        try {
          const v = g.VidyaMath.evaluate(expr);
          return { mode: "calculation", lines: [{ type: "calc", say: `${expr.trim()} = ${v.toString()}${v.d !== 1n ? ` (≈ ${v.toNumber().toFixed(4)})` : ""}`, ok: true, rule: "calc" }] };
        } catch (e) { /* not a valid expression: fall through to retrieval */ }
      }
      if (this.llm) {
        const hits = this.retrieve(question, skillId, 4);
        const raw = await this.llm.generate(question, hits.map((h) => ({ id: h.doc.id, text: h.doc.text })));
        const v = verifyAnswer(raw, this.sources);
        if (!v.fallback) {
          v.lines.forEach((l) => { if (!l.ok) { const alt = this.retrieve(l.say || question, skillId, 1)[0]; l.replacement = alt ? { text: alt.doc.text, source: alt.doc.id } : null; } });
          return { mode: "llm", lines: v.lines, blocked: v.blocked };
        }
      }
      const a = this.retrievalAnswer(question, skillId);
      const v = verifyAnswer(a, this.sources);
      return { mode: "retrieval", lines: v.lines, blocked: v.blocked };
    }
  }

  // Optional on-device LLM via WebLLM (WebGPU). Downloaded once, then cached by the browser for offline use.
  // EXPERIMENTAL: not exercised by the automated tests in this release.
  const LLM_MODEL = "SmolLM2-1.7B-Instruct-q4f16_1-MLC"; // Apache-2.0 weights
  async function loadLLM(onProgress) {
    if (!("gpu" in navigator)) throw new Error("This device has no WebGPU, so the AI tutor cannot run here. Lessons, search and quizzes still work.");
    const webllm = await import("https://esm.run/@mlc-ai/web-llm");
    const engine = await webllm.CreateMLCEngine(LLM_MODEL, { initProgressCallback: (p) => onProgress && onProgress(p.text) });
    return {
      async generate(question, sources) {
        const sys = "You are a kind tutor. Answer ONLY using the SOURCES. Reply with JSON only: " +
          '{"lines":[{"type":"fact","say":"simple explanation","quote":"exact words copied from one source","source":"source id"},' +
          '{"type":"chat","say":"short encouragement, no numbers"}]}. Copy quotes exactly. Never invent numbers. Chat lines must be one of: Great question! | Great question, keep going! | Well done! | Nice work! | Good thinking. | Keep going! | You are doing well. | Take your time. | Don\'t give up. | Mistakes help us learn. | Let\'s look at your lesson. | Here is what your lesson says. | Let\'s try together. | Let\'s practise. | Try the next one. | Ask me again if you like..';
        const user = "SOURCES:\n" + sources.map((s) => `[${s.id}] ${s.text}`).join("\n") + "\n\nQUESTION: " + question;
        const r = await engine.chat.completions.create({ messages: [{ role: "system", content: sys }, { role: "user", content: user }], temperature: 0 });
        return r.choices[0].message.content;
      },
    };
  }

  g.VidyaTutor = { Tutor, loadLLM, packSources, looksLikeCalc };
})(typeof window !== "undefined" ? window : globalThis);
