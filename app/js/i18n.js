/* Vidya Open: interface translation at run time
   Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
   Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
     Brunel University London, UK; (2) KP26 Research Lab, London, UK
   Conducted independently; not an official Brunel University London project.
   Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.

   How it works: the app is written in English. When another language is chosen, this module loads
   data/ui/<language>.json ({English text: translated text}) and replaces interface text on the page,
   including text that appears later. Text it does not know (lesson content, names, anything that failed a
   translation check) is left exactly as it is, so a missing translation shows English, never a blank.
   Elements marked data-notr are never touched (learner names, typed answers). */
(function () {
  "use strict";
  let dict = null, patterns = [], lang = "eng", dir = "ltr", meta = null, busy = false, obs = null, avail = null;
  // Plural words (B2): for a counted text, data/ui/<language>.json may give one form per plural category of THAT language
  // ("plurals": {"{0} lessons found": {"one": ..., "few": ..., "many": ..., "other": ...}}). The category comes from
  // Intl.PluralRules for the app's chosen language (not the phone's), so Russian says "21 урок" but "25 уроков".
  let plurals = null, pr = null;
  const stats = { hit: 0, miss: 0 };                   // for the automatic coverage test
  const seen = new WeakMap();                         // text node -> { src, out }
  const ATTRS = ["aria-label", "placeholder", "title", "alt"];
  const SKIP = "script,style,svg,textarea,[data-notr],.calc";
  // Numbers (decision D31): shown in the language's own digits and format. Applies also inside pictures (svg), never to code or typed text.
  let num = null;
  const SKIP_NUM = "script,style,textarea,input,code,pre,kbd,[data-notr]:not([data-num]),[data-nonum],.calc";   // D61: data-num = not translated, but digits shown in the language's own form
  const norm = (s) => s.replace(/\s+/g, " ").trim();
  const escRe = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

  function compile() {
    patterns = [];
    for (const key of Object.keys(dict)) {
      if (!/\{\d+\}/.test(key)) continue;
      const literal = key.replace(/\{\d+\}/g, "");
      if (norm(literal).replace(/[^\p{L}]/gu, "").length < 4) continue;     // too little fixed text to match safely
      const order = [];
      const re = new RegExp("^" + key.split(/(\{\d+\})/).map((part) => {
        const m = part.match(/^\{(\d+)\}$/);
        if (m) { order.push(+m[1]); return "(.*?)"; }
        return escRe(part);
      }).join("") + "$", "s");
      patterns.push({ re, order, out: dict[key] });
    }
    patterns.sort((a, b) => b.out.length - a.out.length);
  }

  function lookup(text) {
    const key = norm(text);
    if (!key || !dict) return null;
    const r = lookup1(key);
    if (r != null) return r;
    // D60: "📚 Course page", "✓ Right!", "Course page ▶": look up the words without the leading/trailing symbols, then put the symbols back
    const m = key.match(/^([^\p{L}\p{N}]*)(.*?)([^\p{L}\p{N}.!?)]*)$/u);
    if (m && (m[1] || m[3]) && m[2]) { const core = lookup1(m[2]); if (core != null) return m[1] + core + m[3]; }
    return null;
  }
  function lookup1(key) {
    if (Object.prototype.hasOwnProperty.call(dict, key)) return dict[key];
    const nums = [];                                    // "Lesson 3 of 12" -> "Lesson {0} of {1}"
    const k2 = key.replace(/\d+(?:[.,]\d+)?/g, (m) => { nums.push(m); return "{" + (nums.length - 1) + "}"; });
    if (nums.length && Object.prototype.hasOwnProperty.call(dict, k2)) {
      let out = dict[k2];
      if (plurals && pr && plurals[k2]) { const f = plurals[k2][pr.select(parseFloat(String(nums[0]).replace(",", ".")))]; if (f) out = f; }
      return out.replace(/\{(\d+)\}/g, (m, i) => (nums[+i] !== undefined ? nums[+i] : m));
    }
    for (const p of patterns) {
      const m = key.match(p.re);
      if (!m) continue;
      const vals = {};
      p.order.forEach((slot, i) => { const v = m[i + 1], k = norm(v); vals[slot] = (k && Object.prototype.hasOwnProperty.call(dict, k)) ? dict[k] : v; });
      return p.out.replace(/\{(\d+)\}/g, (mm, i) => (vals[+i] !== undefined ? vals[+i] : mm));
    }
    return null;
  }

  function textNode(node, numbersOnly) {
    const cur = node.nodeValue;
    const rec = seen.get(node);
    if (rec && rec.out === cur) return;
    let out = cur;
    if (dict && !numbersOnly && /\p{L}/u.test(cur)) {
      const t = lookup(cur);
      if (t == null) stats.miss++; else { stats.hit++; out = cur.match(/^\s*/)[0] + t + cur.match(/\s*$/)[0]; }
    }
    if (num) out = num.fmt(out);
    if (out === cur) return;
    seen.set(node, { src: cur, out });
    node.nodeValue = out;
  }

  function element(el) {
    for (const a of ATTRS) {
      if (!el.hasAttribute(a)) continue;
      const cur = el.getAttribute(a), src = el.getAttribute("data-i18n-" + a);
      if (src !== null && el.getAttribute("data-i18n-out-" + a) === cur) continue;
      const t = lookup(cur);
      if (t == null) continue;
      el.setAttribute("data-i18n-" + a, cur); el.setAttribute("data-i18n-out-" + a, t); el.setAttribute(a, t);
    }
  }

  function apply(root) {
    if ((!dict && !num) || !root) return;
    busy = true;
    try {
      if (root.nodeType === 3) { const pe = root.parentElement; if (pe && !pe.closest(SKIP_NUM)) textNode(root, !!pe.closest(SKIP)); return; }
      if (root.nodeType !== 1) return;
      if (root.closest(SKIP_NUM)) { if (dict && !root.closest(SKIP)) element(root); return; }   // D61: inputs keep their typed text, but their placeholder/label is translated
      const inSkip = !!root.closest(SKIP);
      if (!inSkip && dict) element(root);
      const w = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, {
        acceptNode: (n) => {
          if (n.nodeType === 1 && n.matches(SKIP_NUM)) { if (dict && !inSkip && !n.closest(SKIP)) element(n); return NodeFilter.FILTER_REJECT; }   // D61: e.g. <input placeholder>
          return NodeFilter.FILTER_ACCEPT;
        },
      });
      for (let n = w.nextNode(); n; n = w.nextNode()) {
        if (n.nodeType === 3) textNode(n, inSkip || !!n.parentElement.closest(SKIP));
        else if (dict && !inSkip && !n.closest(SKIP)) element(n);
      }
    } finally { busy = false; }
  }

  function restore() {                                  // back to English: put the original interface text back
    document.querySelectorAll("*").forEach((el) => {
      for (const a of ATTRS) { const src = el.getAttribute("data-i18n-" + a); if (src !== null) { el.setAttribute(a, src); el.removeAttribute("data-i18n-" + a); el.removeAttribute("data-i18n-out-" + a); } }
    });
    const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (let n = w.nextNode(); n; n = w.nextNode()) { const r = seen.get(n); if (r && r.out === n.nodeValue) n.nodeValue = r.src; seen.delete(n); }
  }

  function watch() {
    if (obs) return;
    obs = new MutationObserver((list) => {
      if (busy || (!dict && !num)) return;
      for (const m of list) {
        if (m.type === "characterData") apply(m.target);
        else if (m.type === "attributes") { if (dict && m.target.nodeType === 1 && !m.target.closest(SKIP)) { busy = true; try { element(m.target); } finally { busy = false; } } }
        else m.addedNodes.forEach((n) => apply(n));
      }
    });
    obs.observe(document.documentElement, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATTRS });
  }

  let generation = 0;                                   // only the latest call may change the page: an earlier call still waiting for
  // screen readers know "es", not "spa" (ISSUES LC3)
  const shortCode = (c) => { if (c === "pbt") return "ps"; try { return Intl.getCanonicalLocales(c)[0]; } catch (e) { return c === "eng" ? "en" : c; } };
  async function setLanguage(code, direction, numbers, tag) {   // its file (e.g. the course screen's) must not win after leaving it
    const mine = ++generation;
    restore(); num = numbers || null; plurals = null; pr = null;
    lang = code || "eng"; dir = direction || "ltr"; dict = null; meta = null; patterns = [];
    if (avail === null) { let a = []; try { a = await (await fetch("data/ui/index.json")).json(); } catch (e) { a = []; } if (avail === null) avail = a; }
    if (mine !== generation) return false;
    if (lang !== "eng" && avail.includes(lang)) {             // languages without an interface file stay in English (no failed request)
      let j = null;
      try { j = await (await fetch("data/ui/" + lang + ".json")).json(); } catch (e) { j = null; }   // no interface file for this language: stay in English
      if (mine !== generation) return false;
      if (j) {
        dict = j.strings || null; dir = j.direction || dir;
        plurals = j.plurals || null;
        try { pr = plurals && tag && window.Intl && Intl.PluralRules ? new Intl.PluralRules(tag) : null; } catch (e) { pr = null; }
        meta = { translated: j.translated, total: j.strings_total, status: j.status };
        if (dict) compile();
      }
    }
    document.documentElement.lang = shortCode(lang);
    document.documentElement.dir = dict ? dir : "ltr";
    document.body.classList.toggle("ui-translated", !!dict);
    watch();
    apply(document.body);
    return !!dict;
  }

  window.VidyaI18n = {
    setLanguage, apply,
    t: (s) => { const r = dict ? lookup(s) : null; return r == null ? s : r; },
    stats, resetStats: () => { stats.hit = 0; stats.miss = 0; },
    get language() { return lang; }, get direction() { return dict ? dir : "ltr"; }, get active() { return !!dict; }, get meta() { return meta; },
  };
})();
