/* Vidya Open: mathcore (exact rational arithmetic, answer checking, safe expression evaluator)
   Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
   Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
     Brunel University London, UK; (2) KP26 Research Lab, London, UK
   Conducted independently; not an official Brunel University London project.
   Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
   Calculations are done here by code, never by a language model. */
(function (g) {
  "use strict";
  const abs = (a) => (a < 0n ? -a : a);
  const gcd = (a, b) => { a = abs(a); b = abs(b); while (b) { [a, b] = [b, a % b]; } return a || 1n; };

  class Q {
    constructor(n, d = 1n) {
      if (d === 0n) throw new Error("division by zero");
      if (d < 0n) { n = -n; d = -d; }
      const k = gcd(n, d); this.n = n / k; this.d = d / k;
    }
    add(o) { return new Q(this.n * o.d + o.n * this.d, this.d * o.d); }
    sub(o) { return new Q(this.n * o.d - o.n * this.d, this.d * o.d); }
    mul(o) { return new Q(this.n * o.n, this.d * o.d); }
    div(o) { return new Q(this.n * o.d, this.d * o.n); }
    pow(o) {
      if (o.d !== 1n) throw new Error("only whole-number powers are exact");
      let e = o.n, r = new Q(1n), b = this; if (e < 0n) { b = new Q(this.d, this.n); e = -e; }
      if (e > 2000n) throw new Error("power too large");
      for (let i = 0n; i < e; i++) r = r.mul(b); return r;
    }
    eq(o) { return this.n === o.n && this.d === o.d; }
    toNumber() { return Number(this.n) / Number(this.d); }
    toString() { return this.d === 1n ? `${this.n}` : `${this.n}/${this.d}`; }
  }

  // Parse "3", "-3", "3/4", "0.25", "1 1/2" into an exact rational (null if not a number). Strict: one plain form only.
  function parseQ(s) {
    s = String(s).trim().replace(/[−–]/g, "-").replace(/\s+/g, " ");
    let m;
    if ((m = s.match(/^(-?)(\d+) (\d+)\/(\d+)$/))) {
      if (BigInt(m[4]) === 0n) return null;
      const q = new Q(BigInt(m[2])).add(new Q(BigInt(m[3]), BigInt(m[4])));
      return m[1] ? new Q(-q.n, q.d) : q;
    }
    s = s.replace(/ /g, "");
    if ((m = s.match(/^(-?\d+)\/(-?\d+)$/))) { if (BigInt(m[2]) === 0n) return null; return new Q(BigInt(m[1]), BigInt(m[2])); }
    if ((m = s.match(/^(-?)(\d*)\.(\d+)$/))) {
      const whole = BigInt(m[2] || "0"), frac = BigInt(m[3]), d = 10n ** BigInt(m[3].length);
      const q = new Q(whole * d + frac, d); return m[1] ? new Q(-q.n, q.d) : q;
    }
    if ((m = s.match(/^-?\d+$/))) return new Q(BigInt(s));
    return null;
  }

  // ---- how real people type numbers (fix F5, 2026-11-14) -------------------------------------------------------
  // Any script's digits (૩, ३, ٣, ۳, ৩ ...) -> 0-9. Unicode keeps each script's ten digits together, zero first.
  const isNd = (cp) => /\p{Nd}/u.test(String.fromCodePoint(cp));
  function asciiDigits(s) {
    return String(s).replace(/\p{Nd}/gu, (c) => {
      const cp = c.codePointAt(0); if (cp >= 48 && cp <= 57) return c;
      for (let v = 0; v <= 9; v++) if (isNd(cp - v) && !isNd(cp - v - 1)) return String(v);
      return c;
    });
  }
  // Every reasonable reading of what a learner typed as a number: "૧૨", "12 cm", "= 12", "+12", "2,842", "1,00,000",
  // "0,47" (decimal comma), "1.000" (dot for thousands), "½", "1½", "٣٫٥". Returns a list of exact rationals (may be empty).
  // The caller accepts the answer if ANY reading equals the correct value, so a strange reading can never make a wrong answer right
  // unless the typed text really does mean the correct number in some common way of writing it.
  function parseNumbers(input) {
    const ascii = asciiDigits(String(input));
    let s = ascii.normalize("NFKD").replace(/⁄/g, "/")          // ½ -> 1/2
      .replace(/[−–—]/g, "-").replace(/٫/g, ".").replace(/[٬  ']/g, " ").trim();
    s = s.replace(/(\d)(\d\/\d)/g, (m0, a, b) => /\d\/\d/.test(ascii) ? m0 : a + " " + b);   // "1½" -> "1 1/2" (only when the input used a fraction sign)
    if (s.includes("=")) s = s.slice(s.lastIndexOf("=") + 1).trim();                    // "x = 12" -> "12"
    s = s.replace(/^\+\s*/, "");
    const m = s.match(/^(-?\s*[\d][\d .,/]*)(.*)$/);
    if (!m) return [];
    let num = m[1].trim().replace(/^-\s+/, "-"); const rest = m[2];
    if (/\d/.test(rest)) return [];                                                     // "3 or 4", "3 cm 5": not one number
    num = num.replace(/[.,/]+$/, "").replace(/\s*\/\s*/g, "/");
    const out = [], add = (x) => { const q = parseQ(x); if (q && !out.some((o) => o.eq(q))) out.push(q); };
    add(num);
    const compact = num.replace(/ /g, "");
    if (!/\//.test(compact)) {
      add(compact);                                                                     // "1 000"
      if (/^-?\d{1,3}(,\d{2,3})+(\.\d+)?$/.test(compact)) add(compact.replace(/,/g, "")); // 2,842 · 1,00,000 · 1,234.5
      if (/^-?\d*,\d+$/.test(compact)) add(compact.replace(",", "."));                    // 0,47 · 2,5 (decimal comma)
      if (/^-?\d{1,3}(\.\d{3})+(,\d+)?$/.test(compact)) add(compact.replace(/\./g, "").replace(",", ".")); // 1.000 · 1.234,5
    }
    return out;
  }

  // Check a learner's answer against an item. Exact for int/frac.
  // Text answers: case, spaces, punctuation and a leading article are ignored; listed alternatives are accepted.
  function normText(s) {
    return String(s).normalize("NFKC").toLowerCase().replace(/[‘’]/g, "'").replace(/[^\p{L}\p{M}\p{N}' ]+/gu, " ")
      .replace(/\s+/g, " ").trim().replace(/^(the|a|an) /, "");
  }
  // Damerau-Levenshtein distance, stopping early above `max` (one slip of the finger: a missing, extra, wrong or swapped letter).
  function editDistance(a, b, max) {
    a = [...a]; b = [...b];
    if (Math.abs(a.length - b.length) > max) return max + 1;
    let prev2 = null, prev = Array.from({ length: b.length + 1 }, (_, i) => i);
    for (let i = 1; i <= a.length; i++) {
      const cur = [i]; let best = i;
      for (let j = 1; j <= b.length; j++) {
        let v = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
        if (prev2 && i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) v = Math.min(v, prev2[j - 2] + 1);
        cur.push(v); if (v < best) best = v;
      }
      if (best > max) return max + 1;
      prev2 = prev; prev = cur;
    }
    return prev[b.length];
  }
  // Full result: { ok, near }. `near` = right word with one small spelling slip (accepted, and the app shows the spelling).
  // opts.strictSpelling: no slips allowed (spelling lessons). opts.others: a Set of other normalised answers in the same
  // subject; a slip that lands exactly on another real answer (proton / photon) is NOT accepted.
  function gradeAnswer(item, given, opts = {}) {
    if (given == null) return { ok: false, near: false };
    const t = item.type;
    if (t === "choice") return { ok: String(given) === item.answer, near: false };
    if (t === "text") {
      // a symbol answer such as "=", "<" or "%" (Oak computing and maths quizzes): letters-and-digits cleaning would erase it,
      // so compare the typed text as it stands first, ignoring only spaces and letter case
      const bare = (s) => String(s).normalize("NFKC").replace(/\s+/g, "").toLowerCase();
      const raw = [item.answer, ...(item.alts || [])].map(bare);
      if (bare(given) && raw.includes(bare(given))) return { ok: true, near: false };
      const g = normText(given); if (!g) return { ok: false, near: false };
      const accepted = [item.answer, ...(item.alts || [])].map(normText);
      if (accepted.some((n) => g === n || g === n + "s" || g + "s" === n)) return { ok: true, near: false };
      if (opts.strictSpelling || item.exact || (opts.others && opts.others.has(g))) return { ok: false, near: false };
      const slip = accepted.some((n) => { const len = [...n].length; if (len < 6) return false; return editDistance(g, n, len >= 12 ? 2 : 1) <= (len >= 12 ? 2 : 1); });
      return { ok: slip, near: slip };
    }
    const a = parseQ(item.answer); if (!a) return { ok: false, near: false };
    const gs = parseNumbers(given); if (!gs.length) return { ok: false, near: false };
    if (t === "int" || t === "frac") return { ok: gs.some((g) => g.eq(a)), near: false };
    if (t === "dec") return { ok: gs.some((g) => Math.abs(g.toNumber() - a.toNumber()) <= (item.tol || 1e-9) + 1e-12), near: false };
    return { ok: false, near: false };
  }
  function checkAnswer(item, given, opts) { return gradeAnswer(item, given, opts).ok; }

  // Safe evaluator: numbers, + - * / ^ ( ), × ÷, sqrt(), percent "of". No eval().
  function evaluate(src) {
    const s = String(src).toLowerCase().replace(/[×x]/g, "*").replace(/÷/g, "/").replace(/[−–]/g, "-")
      .replace(/\bof\b/g, "*").replace(/,/g, "");
    const toks = s.match(/\d+\.\d+|\d+|sqrt|[+\-*/^()%]|\S/g) || [];
    let i = 0;
    const peek = () => toks[i], next = () => toks[i++];
    function primary() {
      const t = next();
      if (t === undefined) throw new Error("incomplete expression");
      if (t === "(") { const v = expr(); if (next() !== ")") throw new Error("missing )"); return v; }
      if (t === "-") return new Q(0n).sub(power());
      if (t === "+") return power();
      if (t === "sqrt") {
        if (next() !== "(") throw new Error("sqrt needs (");
        const v = expr(); if (next() !== ")") throw new Error("missing )");
        const r = sqrtExact(v); if (!r) throw new Error("square root is not exact"); return r;
      }
      const q = parseQ(t); if (!q) throw new Error(`unknown symbol "${t}"`);
      if (peek() === "%") { next(); return q.div(new Q(100n)); }
      return q;
    }
    function power() { let b = primary(); if (peek() === "^") { next(); b = b.pow(power()); } return b; }
    function term() { let v = power(); while (peek() === "*" || peek() === "/") { const op = next(); const r = power(); v = op === "*" ? v.mul(r) : v.div(r); } return v; }
    function expr() { let v = term(); while (peek() === "+" || peek() === "-") { const op = next(); const r = term(); v = op === "+" ? v.add(r) : v.sub(r); } return v; }
    const v = expr();
    if (i < toks.length) throw new Error(`unexpected "${toks[i]}"`);
    return v;
  }
  function isqrt(n) { if (n < 0n) return null; if (n < 2n) return n; let x = n, y = (x + 1n) / 2n; while (y < x) { x = y; y = (x + n / x) / 2n; } return x; }
  function sqrtExact(q) { const a = isqrt(q.n), b = isqrt(q.d); return a !== null && b !== null && a * a === q.n && b * b === q.d ? new Q(a, b) : null; }

  // Mastery rule v2 (decision D5; mirrored in vidya/study/learner_sim.py, parity tested).
  // `guess` = chance of answering correctly by luck for this lesson's question format.
  //   typed answers (guess < 0.2):  last 5 correct, OR >= 8 of the last 10 (with >= 8 attempts)
  //   ~4 choices   (0.2 <= g < 0.45): last 6 correct, OR >= 9 of the last 10 (with 10 attempts)
  //   2 choices    (g >= 0.45):       last 8 correct
  function isMastered(hist, guess = 0) {
    const h = hist.slice(-10), sum = (a) => a.filter(Boolean).length, lastN = (n) => hist.length >= n && hist.slice(-n).every(Boolean);
    if (guess >= 0.45) return lastN(8);
    if (guess >= 0.2) return lastN(6) || (h.length >= 10 && sum(h) >= 9);
    return lastN(5) || (h.length >= 8 && sum(h) >= 8);
  }
  // Average luck-chance of a lesson's items as the learner sees them (young learners get 4 big buttons for small numbers).
  function skillGuess(skill, young) {
    const g = skill.items.map((it) => it.type === "choice" ? 1 / it.choices.length : it.type === "text" ? 0.01
      : young && skill.level === 0 && it.type === "int" && /^\d+$/.test(it.answer) && +it.answer <= 20 ? 0.25 : 0.01);
    return g.length ? g.reduce((a, b) => a + b, 0) / g.length : 0.01;
  }

  // Common-mistake detector: returns a short, specific hint for a wrong numeric answer (or null).
  function diagnose(item, given) {
    if (!item || !["int", "frac", "dec"].includes(item.type)) return null;
    const g = parseNumbers(given)[0], a = parseQ(item.answer);
    if (!g || !a || g.eq(a)) return null;
    const p = item.prompt || "";
    if (g.eq(new Q(-a.n, a.d))) return "Check the sign: your answer has the opposite sign (+/−).";
    if (a.d === 1n && g.d === 1n && (g.n - a.n === 1n || a.n - g.n === 1n)) return "Very close! You are off by one; count again carefully.";
    if (g.eq(a.mul(new Q(10n))) || a.eq(g.mul(new Q(10n)))) return "Check the place value or the decimal point: your answer is 10 times too big or too small.";
    if (a.n !== 0n && g.eq(new Q(a.d, a.n))) return "You may have flipped the fraction upside down.";
    const m = p.match(/(\d+)\/(\d+)\s*\+\s*(\d+)\/(\d+)/);
    if (m && g.eq(new Q(BigInt(+m[1] + +m[3]), BigInt(+m[2] + +m[4])))) return "Do not add the bottom numbers. Make the bottoms the same first, then add the tops.";
    const pw = p.match(/(\d+)\^(\d+)/);
    if (pw && g.eq(new Q(BigInt(+pw[1] * +pw[2])))) return "A power means multiply the number by itself, not by the power.";
    return null;
  }

  // ---- "how close was it?" (decision D25). Friendly feedback only: a near miss is still NOT correct for mastery.
  // Returns { level: 0-3 (3 = one small slip away), note } and never reveals the answer itself.
  function closeness(item, given, opts = {}) {
    const none = { level: 0, note: "" };
    if (!item || given == null || item.type === "choice") return none;
    if (item.type === "text") {
      const g = normText(given); if (!g) return none;
      if (opts.others && opts.others.has(g)) return none;                // a different real word (proton / photon) is not "close"
      let best = 99, len = 0;
      for (const n of [item.answer, ...(item.alts || [])].map(normText)) { const d = editDistance(g, n, 3); if (d < best) { best = d; len = [...n].length; } }
      if (len >= 4 && best === 1) return { level: 3, note: "Almost! Just one letter is different. Check your spelling." };
      if (len >= 6 && best === 2) return { level: 2, note: "Close! Two letters are different. Check your spelling." };
      if (len >= 8 && best === 3) return { level: 1, note: "You are on the right track. Check your spelling." };
      return none;
    }
    const a = parseQ(item.answer), g = parseNumbers(given)[0];
    if (!a || !g || g.eq(a)) return none;
    const ten = new Q(10n), hundred = new Q(100n);
    if (g.eq(new Q(-a.n, a.d))) return { level: 3, note: "Almost! The number is right but the sign (+/−) is wrong." };
    if (a.d === 1n && g.d === 1n && (g.n - a.n === 1n || a.n - g.n === 1n)) return { level: 3, note: "Very close! You are off by just one. Count again carefully." };
    if (g.eq(a.mul(ten)) || a.eq(g.mul(ten)) || g.eq(a.mul(hundred)) || a.eq(g.mul(hundred))) return { level: 2, note: "Close! The digits are right, but check the place value or the decimal point." };
    if (a.n !== 0n && g.eq(new Q(a.d, a.n))) return { level: 2, note: "Close! You may have flipped the fraction upside down." };
    const digits = (q) => (q.d === 1n ? String(q.n < 0n ? -q.n : q.n).split("").sort().join("") : null), da = digits(a), dg = digits(g);
    if (da && dg && da.length >= 2 && da === dg && (a.n < 0n) === (g.n < 0n)) return { level: 2, note: "Close! You have the right digits, but in the wrong order." };
    const av = Math.abs(a.toNumber()), diff = Math.abs(g.toNumber() - a.toNumber());
    if (av > 0 && diff / av <= 0.1) return { level: 2, note: "Close! Your answer is a little too " + (g.toNumber() > a.toNumber() ? "big" : "small") + ". Check your working." };
    if (av > 0 && diff / av <= 0.25) return { level: 1, note: "Not far off. Your answer is too " + (g.toNumber() > a.toNumber() ? "big" : "small") + "." };
    return none;
  }

  g.VidyaMath = { closeness, Q, parseQ, parseNumbers, asciiDigits, checkAnswer, gradeAnswer, editDistance, evaluate, isMastered, skillGuess, diagnose, normText };
})(typeof window !== "undefined" ? window : globalThis);
