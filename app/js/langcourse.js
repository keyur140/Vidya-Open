/* Vidya Open: "Learn a language" (every language a module; any language pair)
   Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
   Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
     Brunel University London, UK; (2) KP26 Research Lab, London, UK
   Conducted independently; not an official Brunel University London project.
   Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.

   Two choices: "I speak" (S) and "I want to learn" (T). Instructions and meanings are shown in S, the words, sounds and
   letters are practised in T. Data files come from vidya/langcourse (built automatically on every build).
   Practice: picture -> word, word -> meaning, listen -> choose, match pairs, numbers, letters, sentence order.
   Full courses (D90) also have lessons, conversations and reading texts. All of them share one list of texts with the same ids in
   every language, so the text of S is the meaning of the text of T. The words of these screens come from that list too (ui in the
   data files), and the explanations of the lessons from bank_<S>.json; what is not there yet is shown in English and says so. */
(function () {
  "use strict";
  let C = null;                                    // context from app.js: { show, esc, T, say, Store, S, I18N, home, confetti }
  const cache = {};                                // file -> its data, or null if there is no such file
  const UNIT_EXTRA = [["letters", "Letters and sounds", "🔤"], ["numbers", "Numbers", "🔢"], ["calendar", "Days and months", "📅"]];

  // con, prn, aux ... are device names on Windows and cannot be file names there: those modules are stored as <code>_.json
  const fileOf = (code) => /^(con|prn|aux|nul|com[0-9]|lpt[0-9])$/i.test(code) ? code + "_" : code;
  const load = async (code) => {
    if (cache[code] !== undefined) return cache[code];
    const url = "data/langcourse/" + fileOf(code) + ".json";
    try {
      const resp = await fetch(url);
      if (resp.ok) cache[code] = await resp.json(); else if (resp.status === 404) cache[code] = null;
    } catch (e) { /* no internet, or the download broke off: undefined, so the next visit tries again */ }
    keep(url);
    return cache[code];
  };
  // On the first visit the service worker is not in charge yet and does not see what is opened. So it gets these files again when it is.
  function keep(url) {
    const sw = navigator.serviceWorker;
    if (sw && !sw.controller) sw.addEventListener("controllerchange", () => fetch(url).catch(() => 0), { once: true });
  }
  const stopSound = () => { if ("speechSynthesis" in window) speechSynthesis.cancel(); };
  const show = (html) => { stopSound(); C.show(html, "Learn a language", "langs"); };
  const has = (el) => !!el && document.contains(el);                                    // is this part of the screen still there?
  // the next question comes after a moment, but not when the learner has gone to another screen meanwhile
  const later = (f, ms) => { const el = $(".lc-quiz"); setTimeout(() => { if (has(el)) f(); }, ms); };
  const index = async () => load("modules");          // not "all": "all" is a real ISO 639-3 code (Allar)
  const rng = (n) => Math.floor(Math.random() * n);
  const shuffle = (a) => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = rng(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const esc = (s) => C.esc(s == null ? "" : String(s));
  const TAGS = { eng: "en", hin: "hi", spa: "es", arb: "ar", fra: "fr", cmn: "zh-CN", ben: "bn", por: "pt", rus: "ru", urd: "ur", ind: "id",
    swh: "sw", pbt: "ps", prs: "fa-AF", guj: "gu", hau: "ha", amh: "am", swe: "sv", afr: "af", dan: "da", zsm: "ms", cat: "ca" };
  const tagOf = (code) => { if (TAGS[code]) return TAGS[code]; try { return Intl.getCanonicalLocales(code)[0]; } catch (e) { return code; } };   // deu -> de, jpn -> ja
  const dirOf = (d, code) => (d && d.direction) || (["arb", "urd", "pbt", "prs"].includes(code) ? "rtl" : "ltr");
  const picOf = (c) => !c.picture ? "" : c.picture.startsWith("<") ? c.picture : /^#[0-9a-f]{6}$/i.test(c.picture) ? `<span class="lc-swatch" style="background:${c.picture}"></span>` : `<span data-nonum>${esc(c.picture)}</span>`;

  function voiceFor(code) {
    if (!("speechSynthesis" in window)) return null;
    const tag = tagOf(code).toLowerCase(), base = tag.split("-")[0], norm = (v) => v.lang.toLowerCase().replace("_", "-");
    const vs = speechSynthesis.getVoices();
    return vs.find((v) => norm(v) === tag) || vs.find((v) => norm(v).split("-")[0] === base) || null;
  }
  function speak(text, code, then) {
    const v = voiceFor(code);
    if (!v) { C.say("No voice for this language on this device"); return false; }
    const u = new SpeechSynthesisUtterance(text.replace(/\s*\[[^\]]*\]/g, ""));       // the reading help in brackets is not spoken
    u.voice = v; u.lang = v.lang; u.rate = 0.85; if (then) u.onend = then;
    stopSound(); speechSynthesis.speak(u); return true;
  }

  // Can this device draw these letters? Compare each letter with a code point that no font has (it draws as an empty box).
  const glyphCache = {};
  function canRender(text) {
    try {
      const cv = document.createElement("canvas"); cv.width = cv.height = 40; const g = cv.getContext("2d");
      const font = '32px system-ui, sans-serif, "Vidya Scripts"';
      const pix = (ch) => { g.clearRect(0, 0, 40, 40); g.font = font; g.fillText(ch, 2, 32); return g.getImageData(0, 0, 40, 40).data.join(","); };
      const tofu = glyphCache.__tofu || (glyphCache.__tofu = pix("\u{10FFFD}"));
      for (const ch of [...new Set([...String(text)].filter((c) => /\p{L}/u.test(c)))].slice(0, 12)) {
        if (glyphCache[ch] === undefined) glyphCache[ch] = pix(ch) !== tofu;
        if (!glyphCache[ch]) return false;
      }
      return true;
    } catch (e) { return true; }
  }
  async function fontsReady(sample) {             // give a script font a moment to download the first time
    try { if (document.fonts && document.fonts.load) await Promise.race([document.fonts.load('32px "Vidya Scripts"', sample), new Promise((r) => setTimeout(r, 1500))]); } catch (e) { /* ignore */ }
  }

  function progress(T) {
    const p = C.S.profile; p.langs = p.langs || {}; p.langs[T] = p.langs[T] || {}; return p.langs[T];
  }
  function ring(pct, label) {
    const r = 22, c = 2 * Math.PI * r, d = Math.max(0, Math.min(1, pct)) * c;
    return `<svg viewBox="0 0 56 56" width="56" height="56" role="img" aria-label="${esc(label)}"><circle cx="28" cy="28" r="${r}" fill="none" stroke="var(--line)" stroke-width="6"/>
      <circle cx="28" cy="28" r="${r}" fill="none" stroke="var(--ok)" stroke-width="6" stroke-linecap="round" stroke-dasharray="${d} ${c}" transform="rotate(-90 28 28)"/>
      <text x="28" y="32" text-anchor="middle" font-size="13" font-weight="700" fill="currentColor">${Math.round(pct * 100)}%</text></svg>`;
  }

  // ------------------------------------------------------------------ choose the pair
  async function open(ctx) {
    C = ctx;
    const all = await index();
    if (!all) { show(`<h2>Learn a language</h2><div class="card">The language course files are not installed.</div>`); return; }
    const speakers = all.filter((x) => x.tier === 1);
    const pr = C.S.prefs;
    const S = pr.speak || (speakers.find((x) => x.code === pr.lang) ? pr.lang : "eng");
    const T = pr.learn && pr.learn !== S ? pr.learn : (S === "eng" ? "spa" : "eng");
    const tiers = { 1: 0, 2: 0, 3: 0, 4: 0 }; all.forEach((x) => tiers[x.tier]++);
    const nm = (code) => (all.find((x) => x.code === code) || { name: code }).name;
    show(`<h2>🌍 Learn a language</h2>
      <div class="card lc-pair">
        <label><span>I speak</span><select id="lcS">${speakers.map((x) => `<option value="${x.code}" ${x.code === S ? "selected" : ""}>${esc(x.name)}</option>`).join("")}</select></label>
        <div class="lc-arrow" aria-hidden="true">→</div>
        <div><span class="muted">I want to learn</span><button class="ghost lc-pick" id="lcT"><b data-notr>${esc(nm(T))}</b> <span class="muted">Change</span></button></div>
      </div>
      <div class="row"><button id="lcGo" class="grow">▶ Start learning</button></div>
      <div class="card"><b>Every language has a module</b>
        <div class="lc-tiers">${[[1, "Full course"], [2, "Basics course"], [3, "Word course"], [4, "Information only"]].map(([k, l]) => `<div class="lc-tier t${k}"><b dir="ltr">${tiers[k].toLocaleString()}</b><span>${l}</span></div>`).join("")}</div>
        <p class="muted">Full courses: letters, numbers, days, everyday words with pictures and sentences. Basics: letters, numbers and days from Unicode data. Word courses: everyday words written by Wiktionary editors. For the other languages there is not yet enough checked data. You can help by adding words as a native speaker.</p></div>`,
      "Learn a language", "langs");
    $("#lcS").onchange = (e) => { pr.speak = e.target.value; C.Store.savePrefs(pr); C.I18N && C.I18N.setLanguage(pr.speak, (speakers.find((x) => x.code === pr.speak) || {}).dir).then(() => open(C)); };
    $("#lcT").onclick = () => pickTarget(all, S);
    $("#lcGo").onclick = () => course(S, T);
    // the course files of the learner's own language are fetched now, so that a learner who updated the app has them when the internet is gone
    if (navigator.onLine !== false) load(S).then((d) => d && d.explanations && load("bank_" + S));
    if (C.I18N && C.I18N.language !== S) await C.I18N.setLanguage(S, (speakers.find((x) => x.code === S) || {}).dir);
  }
  const $ = (q) => document.querySelector(q);
  // how a word was checked, in words a learner understands (the raw code stays in the data file)
  const CHECK = { "two sources agree": "✓ Two sources agree", "one human source": "From Wiktionary editors", "machine translation": "Machine translation" };
  const checkLabel = (c) => CHECK[c] || "";

  function pickTarget(all, S) {
    const badge = (t) => ({ 1: "Full course", 2: "Basics", 3: "Words", 4: "Info" })[t];
    show(`<h2>I want to learn</h2>
      <div class="card"><input id="lcq" type="search" placeholder="Search languages…" aria-label="Search languages" autocomplete="off">
      <div class="lang-list" id="lcl" role="list"></div><p class="muted" id="lcn"></p></div>
      <div class="row"><button class="ghost" id="lcback">Back</button></div>`);
    const draw = (q) => {
      q = (q || "").toLowerCase();
      const hits = all.filter((x) => x.code !== S && (!q || x.name.toLowerCase().includes(q) || x.code === q))
        .sort((a, b) => a.tier - b.tier || b.words - a.words || a.name.localeCompare(b.name)).slice(0, 120);
      $("#lcl").innerHTML = hits.map((x) => `<button role="listitem" data-c="${x.code}" dir="ltr"><span data-notr>${esc(x.name)}</span><span class="badge lc-b${x.tier}">${badge(x.tier)}</span></button>`).join("");
      $("#lcn").textContent = C.T("Showing") + " " + hits.length + " / " + all.length;
      document.querySelectorAll("#lcl [data-c]").forEach((b) => (b.onclick = () => { C.S.prefs.learn = b.dataset.c; C.Store.savePrefs(C.S.prefs); open(C); }));
    };
    draw(""); $("#lcq").oninput = (e) => draw(e.target.value); $("#lcback").onclick = () => open(C);
  }

  // ------------------------------------------------------------------ course map
  function notYet(info) {
    show(`<h2 data-notr>${esc(info.name)}</h2><div class="card notice"><b>Course not yet available</b>
      <p>There is not yet enough checked data to teach this language here. Status: <span data-notr>${esc(info.status || "")}</span>. Language code: <span dir="ltr" data-notr>${esc(info.code || "")}</span>.</p>
      <p class="muted">If you speak this language, you can help: native speakers can add and check words for everyday things, and the course will be built from them.</p></div>
      <div class="row"><button class="ghost" id="lcback">Back</button></div>`);
    $("#lcback").onclick = () => open(C);
  }
  // a file that could not be loaded is not the same as a course that does not exist
  const LOST = () => navigator.onLine === false ? "You are offline, and this course has not been saved on this device yet. Open it once with internet and it stays for good."
    : "This course could not be downloaded just now. Please try again in a moment.";
  function notHere(S, T, info) {
    show(`<h2 data-notr>${esc(info.name)}</h2><div class="card notice" id="lclost"><p>${LOST()}</p></div>
      <div class="row"><button id="lcretry">Try again</button><button class="ghost" id="lcback">Back</button></div>`);
    $("#lcretry").onclick = () => course(S, T); $("#lcback").onclick = () => open(C);
  }
  async function course(S, T) {
    let wait = null;
    if ([S, T, "modules"].some((f) => cache[f] === undefined)) {                        // files that are not here yet can take a while
      show(`<div class="card loading" role="status"><p><b>Getting this course ready…</b></p><p class="muted">This happens once. After that it works with no internet.</p></div>`);
      wait = $(".loading");
    }
    const [src, dst, all] = await Promise.all([load(S), load(T), index(), load("eng")]), info = (all || []).find((x) => x.code === T) || { name: T, tier: 4 };
    const bank = src && src.explanations && dst && dst.lessons ? await load("bank_" + S) : null;
    if (wait && !has(wait)) return;                                                      // the learner has gone to another screen
    if (!src || dst === undefined || !all) return notHere(S, T, info);
    if (!dst) return notYet(info);
    if (dst.format === "vidya-langcourse/2") return fullCourse(await pair(S, T, src, dst, bank), info);
    const pg = progress(T);
    const units = [];
    if (dst.letters && dst.letters.length) units.push({ id: "letters", title: "Letters and sounds", icon: "🔤", n: Math.min(60, dst.letters.length) });
    if (dst.numbers && dst.numbers.length) units.push({ id: "numbers", title: "Numbers", icon: "🔢", n: dst.numbers.length });
    if (dst.days && dst.days.length) units.push({ id: "calendar", title: "Days and months", icon: "📅", n: dst.days.length + (dst.months || []).length });
    (dst.units || []).forEach((u) => { const n = dst.items.filter((i) => i.unit === u.id).length; if (n >= 3) units.push({ ...u, n }); });
    if (dst.sentences && dst.sentences.length) units.push({ id: "sentences", title: "Simple sentences", icon: "💬", n: dst.sentences.length });
    if (!units.length) return notYet(info);                                              // a few words, but not enough for one topic
    const learned = (u) => Object.keys(pg).filter((k) => k.startsWith(u.id + ":") && pg[k] >= 2).length;
    const total = units.reduce((a, u) => a + u.n, 0), done = units.reduce((a, u) => a + Math.min(u.n, learned(u)), 0);
    const bars = units.map((u) => { const v = Math.min(1, learned(u) / u.n); return `<div class="lc-bar"><span>${u.icon}</span><i style="inline-size:${Math.max(3, v * 100)}%"></i><b dir="ltr">${Math.round(v * 100)}%</b></div>`; }).join("");
    show(`<div class="row"><h2 class="grow"><span data-notr>${esc(info.name)}</span> <span class="muted" data-notr>${esc(dst.language_name_native || "")}</span></h2><button class="ghost small" id="lcchange">Change</button></div>
      <div class="lc-head card"><div>${ring(total ? done / total : 0, "Course progress")}</div><div class="grow"><b>Course progress</b><div class="muted"><span dir="ltr">${done} / ${total}</span></div>
        <div class="muted">${dst.tier && dst.tier > 1 ? "Basics from checked data. Not yet checked by a native speaker." : "Automatically built from checked data. Not yet checked by a native speaker."}</div></div></div>
      <div class="card"><b>Progress by unit</b><div class="lc-bars">${bars}</div></div>
      <div class="grid">${units.map((u) => `<button class="tile lc-unit" data-u="${u.id}"><span class="lc-icon" data-nonum>${u.icon}</span><b>${esc(u.title)}</b><div class="muted"><span dir="ltr">${Math.min(u.n, learned(u))} / ${u.n}</span></div></button>`).join("")}</div>
      <p class="muted small-print">Sources: ${esc(Object.values(dst.sources || {}).join(" · "))}</p>`);
    $("#lcchange").onclick = () => open(C);
    document.querySelectorAll("[data-u]").forEach((b) => (b.onclick = () => unit(S, T, src, dst, b.dataset.u)));
  }

  // ------------------------------------------------------------------ full courses: lessons, topics, conversations, reading
  async function pair(S, T, src, dst, bank) {
    const eng = await load("eng");
    const X = { S, T, src, dst, eng, bank, dir: dirOf(dst, T), tag: tagOf(T), sdir: dirOf(src, S), stag: tagOf(S), english: false };
    const by = (d, k) => Object.fromEntries(((d && d[k]) || []).map((x) => [x.id, x]));
    X.sent = by(X.src, "sentences"); X.esent = by(eng, "sentences"); X.dsent = by(dst, "sentences"); X.stext = by(X.src, "texts"); X.etext = by(eng, "texts");
    X.word = (k) => (src.ui && src.ui[k]) || (eng && eng.ui && eng.ui[k]) || k;
    X.ui = (k) => `<span data-notr>${esc(X.word(k))}</span>`;
    X.person = (k) => { const w = [X.src, eng].map((d) => ((d && d.items) || []).find((i) => i.id === "people:" + k)).find(Boolean); return `<span data-notr>${esc(w ? w.word : k)}</span>`; };   // the label of the word for a woman (or a man) is itself a word of the course
    X.mean = (id) => (X.sent[id] || (T === "eng" ? {} : X.esent[id]) || {}).text || "";                  // a shared sentence in S
    X.line = (t, n) => (((X.stext[t] || (T === "eng" ? {} : X.etext[t]) || {}).lines || [])[n] || {}).text || "";   // line n of a conversation or reading text in S
    X.unit = (u) => X.src.unit_titles && X.src.unit_titles[u.id];                                        // else the title goes through the interface texts
    X.r = (s) => esc(s).replace(/\s*\[([^\]]+)\]/g, (m, r, at) => r === "?" ? "" : `${at ? " " : ""}<bdi class="lc-roman" dir="ltr">${r}</bdi>`);   // [reading help] after a word
    X.t = (s, cls) => `<bdi class="${cls || "lc-f"}${/^\S{1,14}$/.test(s) ? " lc-nw" : ""}" lang="${X.tag}" dir="${X.dir}" data-notr>${X.r(s)}</bdi>`;   // text of the language that is learnt
    const named = (t) => ["days", "months"].map((k) => ((src[k] || [])[((eng && eng[k]) || []).indexOf(t)])).find(Boolean);   // a table with Monday, Tuesday ...: the names are in the data of S
    X.x = (e) => {                                                                                      // explanation in S, with fragments of T
      if (!e) return "";
      const own = S === "eng" ? e.t : (bank && bank[e.k]) || named(e.t);
      if (!own) X.english = true;
      return `<span data-notr lang="${own ? X.stag : "en"}" dir="${own ? X.sdir : "ltr"}">` + esc(own || e.t).replace(/\{(\d)\}([.。।።۔]?)/g, (m, i, dot) => {                                 // no second full stop after a sentence
        const f = (e.f || [])[+i] || "";
        return X.t(f) + (stop(f) && dot);
      }) + "</span>";
    };
    X.lost = bank === undefined && S !== "eng";                                                           // the explanations could not be loaded: say so, and do not say that there are none
    const pg = progress(T);                                                                              // the 12 sentences of the first version had other ids
    if ((dst.letter_cards || []).length) (dst.letters || []).forEach((l, i) => {                           // and the letters were counted by number
      const was = pg["letters:" + i], parts = (x) => x.letter.split(/[ ,]+/);
      if (was === undefined) return;
      const c = dst.letter_cards.find((x) => parts(x).includes(l) || parts(x).includes(l.toUpperCase())) || (/^\p{M}$/u.test(l) && dst.letter_cards.find((x) => x.letter.includes(l)));
      const k = c ? "letters:" + c.letter : "old-letters:" + i;                                           // a sign that has no card any more is kept, but not counted
      pg[k] = Math.max(pg[k] || 0, was); delete pg["letters:" + i];
    });
    (dst.old_sentences || []).forEach((id, i) => { if (pg["sentences:" + i] !== undefined) { pg["s:" + id] = Math.max(pg["s:" + id] || 0, pg["sentences:" + i]); delete pg["sentences:" + i]; } });
    return X;
  }

  const NEXT = '<span class="pg-arrow" aria-hidden="true">▶</span>', PREV = '<span class="pg-arrow" aria-hidden="true">◀</span>';   // these two turn round in right-to-left pages
  // under the heading of the lessons, and at the end of a lesson: why an explanation is in English
  const note = (X) => X.lost ? `<p class="muted">${LOST()}</p>` : X.english && X.S !== "eng" ? `<p class="muted">${X.ui("englishnote")}</p>` : "";

  function fullCourse(X, info) {
    const { S, T, src, dst } = X, pg = progress(T), units = [];
    if (dst.letter_cards && dst.letter_cards.length || dst.letters && dst.letters.length && T !== "cmn") units.push({ id: "letters", title: "Letters and sounds", icon: "🔤", n: cardsFor("letters", src, dst, X).length });
    if (dst.numbers && dst.numbers.length) units.push({ id: "numbers", title: "Numbers", icon: "🔢", n: dst.numbers.length });
    if (dst.days && dst.days.length) units.push({ id: "calendar", title: "Days and months", icon: "📅", n: dst.days.length + dst.months.length });
    dst.units.forEach((u) => units.push({ ...u, own: X.unit(u), n: dst.items.filter((i) => i.unit === u.id).length + dst.sentences.filter((s) => s.unit === u.id).length }));
    const learned = (u) => Object.keys(pg).filter((k) => (k.startsWith(u.id + ":") || k.startsWith("s:" + u.id + ":")) && pg[k] >= 2).length;
    const L = dst.lessons || { stages: [], list: [] }, texts = dst.texts || [], ok = (k) => pg[k] >= 2;
    const total = units.reduce((a, u) => a + u.n, 0) + L.list.length + texts.length;
    const done = units.reduce((a, u) => a + Math.min(u.n, learned(u)), 0) + L.list.filter((l) => ok("l:" + l.id)).length + texts.filter((t) => ok("t:" + t.id)).length;
    const next = L.list.find((l) => !ok("l:" + l.id));
    const row = (attr, id, icon, title, level, d) => `<button class="lc-row" ${attr}="${id}"><span class="lc-icon" data-nonum>${icon}</span><span class="grow">${title}</span><span class="muted" dir="ltr">${level}</span>${d ? `<span class="lc-tick" role="img" aria-label="${esc(X.word("done"))}">✅</span>` : `<span class="lc-tick" aria-hidden="true">○</span>`}</button>`;
    const box = (open, icon, title, a, b, body) => `<details class="card lc-stage" ${open ? "open" : ""}><summary><span class="lc-icon" data-nonum>${icon}</span><b class="grow">${title}</b><span class="muted" dir="ltr">${a} / ${b}</span></summary>${body}</details>`;
    const group = (kind) => { const g = texts.filter((t) => t.kind === kind); return g.map((t) => row("data-t", t.id, t.icon, X.t(t.title) + `<br><span class="muted" data-notr>${esc((X.stext[t.id] || X.etext[t.id] || {}).title || "")}</span>`, t.level, ok("t:" + t.id))).join(""); };
    const cnt = (kind, d) => texts.filter((t) => t.kind === kind && (!d || ok("t:" + t.id))).length;
    const stages = L.stages.map((s) => { const g = L.list.filter((l) => l.stage === s.id); return box(next && next.stage === s.id, s.icon, X.x(s.title), g.filter((l) => ok("l:" + l.id)).length, g.length, g.map((l) => row("data-l", l.id, l.icon, X.x(l.title), l.level, ok("l:" + l.id))).join("")); }).join("");
    show(`<div class="row"><h2 class="grow"><span data-notr>${esc(info.name)}</span> <span class="muted" data-notr>${esc(dst.language_name_native || "")}</span></h2><button class="ghost small" id="lcchange">Change</button></div>
      <div class="lc-head card"><div>${ring(total ? done / total : 0, "Course progress")}</div><div class="grow"><b>Course progress</b><div class="muted"><span dir="ltr">${done} / ${total}</span></div>
        <div class="muted" id="lcai">${X.ui("sourceai")}</div></div></div>
      ${stages ? `<h3>${X.ui("lessons")}</h3>${note(X)}${stages}` : ""}
      <h3>${X.ui("wordsentences")}</h3>
      <div class="grid">${units.map((u) => `<button class="tile lc-unit" data-u="${u.id}"><span class="lc-icon" data-nonum>${u.icon}</span>${u.own ? `<b data-notr>${esc(u.own)}</b>` : `<b>${esc(u.title)}</b>`}<div class="muted"><span dir="ltr">${Math.min(u.n, learned(u))} / ${u.n}</span></div></button>`).join("")}</div>
      ${texts.length ? `<div class="lc-gap"></div>${box(false, "💬", X.ui("talks"), cnt("talk", 1), cnt("talk"), group("talk"))}${box(false, "📖", X.ui("reads"), cnt("read", 1), cnt("read"), group("read"))}` : ""}
      <p class="muted small-print">Sources: ${esc(Object.values(dst.sources || {}).join(" · "))}</p>`);
    $("#lcchange").onclick = () => open(C);
    document.querySelectorAll("[data-u]").forEach((b) => (b.onclick = () => unit(S, T, src, dst, b.dataset.u, X)));
    document.querySelectorAll("[data-l]").forEach((b) => (b.onclick = () => lesson(X, b.dataset.l)));
    document.querySelectorAll("[data-t]").forEach((b) => (b.onclick = () => text(X, b.dataset.t)));
  }

  const stop = (s) => /[.!?。！？।።۔؟]$/.test(String(s).replace(/\s*\[[^\]]*\]$/, "")) ? "" : ".";             // no second full stop after a sentence
  const sayable = (X) => document.querySelectorAll("[data-say]").forEach((b) => (b.onclick = () => speak(b.dataset.say, X.T)));
  const listen = (s) => `<button class="ghost small lc-hear" data-say="${esc(s)}" aria-label="${esc(C.T("🔊 Listen"))}">🔊</button>`;
  function altLines(X, c) {                          // gender, one thing with its measure word, plural, other words, the forms for women, for several people ...
    const line = (k, t, rom) => `<div class="lc-alt">${k === "woman" || k === "man" ? X.person(k) : X.ui(k)}: ${X.t(t, "lc-b")}${rom ? ` <span class="lc-roman" dir="ltr" data-notr>${esc(rom)}</span>` : ""}</div>`;
    const g = (X.dst.genders || {})[c.gender], name = g && (X.S === "eng" ? g.t : (X.bank || {})[g.k]);   // in the language of the learner, or not at all
    return (name ? `<div class="lc-alt" data-gender data-notr>${esc(name)}</div>` : "") +
      (c.one ? `<div class="lc-alt" data-one><span dir="ltr" data-notr>1</span>: ${X.t(c.one, "lc-b")}${c.one_roman ? ` <span class="lc-roman" dir="ltr" data-notr>${esc(c.one_roman)}</span>` : ""}</div>` : "") +
      (c.plural ? line("plural", c.plural, c.plural_roman) : "") + (c.also ? line("also", c.also.join(" · ")) : "") +
      Object.entries(c.alt || {}).map(([k, v]) => line(k, v[0], v[1])).join("");
  }

  async function lesson(X, id) {
    const L = X.dst.lessons.list, l = L.find((x) => x.id === id), rd = l.read && (X.dst.texts || []).find((t) => t.id === l.read);
    await fontsReady(JSON.stringify(l.examples).slice(0, 80));
    const cell = (c) => typeof c === "object" ? (c.w ? `<span data-notr>${esc(meaningOf({ id: c.w }, X.src))}</span>` : X.x(c)) : c ? (/^[/\[]|%$|^[A-Z0-9 :.,+=→–-]*[0-9][A-Z0-9 :.,+=→–-]*$/.test(c) ? X.t(c, "lc-b") : `<button class="lc-cell" data-say="${esc(c)}">${X.t(c, "lc-b")}</button>`) : "";
    const body = l.body.map((b) => b.kind === "table"
      ? `<div class="lc-tablewrap"><table class="lc-table"><thead><tr>${b.head.map((h) => `<th>${h ? X.x(h) : ""}</th>`).join("")}</tr></thead><tbody>${b.rows.map((r) => `<tr>${r.map((c) => `<td>${cell(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`
      : b.kind === "tip" ? `<p class="lc-tip">💡 <b>${X.ui("tip")}:</b> ${X.x(b)}</p>` : `<p>${X.x(b)}</p>`).join("");
    const examples = l.examples.map((e) => {
      const d = e.ref ? X.dsent[e.ref] : e;
      if (!d) return "";
      const m = e.ref ? esc(X.mean(e.ref)) : e.en ? X.x(e.en) : "";
      return `<div class="lc-ex">${listen(d.text)}<div class="grow">${X.t(d.text, "lc-line")}${d.roman ? `<div class="lc-roman" dir="ltr" data-notr>${esc(d.roman)}</div>` : ""}${X.S === X.T || !m ? "" : `<div class="muted" data-notr>${m}</div>`}${e.ref ? altLines(X, d) : ""}</div></div>`;
    }).join("");
    const mistakes = l.mistakes.map((m) => `<div class="lc-miss"><div>❌ <span class="muted">${X.ui("wrong")}:</span> <s>${X.t(m.wrong, "lc-b")}</s></div><div>✅ <span class="muted">${X.ui("right")}:</span> ${X.t(m.right, "lc-b")}</div><div class="muted">${X.x(m.why)}</div></div>`).join("");
    show(`<div class="lc-lesson"><h2><span data-nonum>${l.icon}</span> ${X.x(l.title)} <span class="badge" dir="ltr">${l.level}</span></h2>
      <div class="card"><b>${X.ui("goal")}:</b> ${X.x(l.goal)}</div>
      <div class="card">${body}</div>
      ${rd ? `<div class="row"><button class="ghost" id="lcread">📖 ${X.ui("story")}</button></div>` : ""}
      ${examples ? `<div class="card"><b>${X.ui("examples")}</b>${examples}</div>` : ""}
      ${mistakes ? `<div class="card"><b>${X.ui("mistakes")}</b>${mistakes}</div>` : ""}
      ${note(X)}
      <div class="row">${l.practice.length ? `<button id="lcpractice" class="grow">✏️ ${X.ui("practise")}</button>` : ""}<button class="ghost" id="lcmap">Back to course</button></div></div>`);
    sayable(X);
    if (rd) $("#lcread").onclick = () => text(X, l.read);
    if (l.practice.length) $("#lcpractice").onclick = () => lessonPractice(X, l);
    $("#lcmap").onclick = () => course(X.S, X.T);
  }

  // every question comes until it was answered right once
  function lessonPractice(X, l) {
    const queue = shuffle(l.practice), N = queue.length, L = X.dst.lessons.list; let solved = 0, first = 0; const missed = new Set();
    const nextQ = () => {
      if (!queue.length) {
        const pg = progress(X.T), fresh = !(pg["l:" + l.id] >= 2), after = L[L.indexOf(l) + 1];
        pg["l:" + l.id] = 2; if (fresh) C.S.profile.stars = (C.S.profile.stars || 0) + first; C.Store.save(); if (first === N && C.confetti) C.confetti();
        show(`<div class="card" style="text-align:center"><div class="lc-pic">${first === N ? "🏆" : "🌟"}</div><h2>${X.ui("done")}</h2><p><span>Score:</span> <b dir="ltr">${first} / ${N}</b></p></div>
          <div class="row">${after ? `<button id="lcnext">${X.ui("next")} ${NEXT}</button>` : ""}<button class="ghost" id="lcagain">${X.ui("again")}</button><button class="ghost" id="lcmap">Back to course</button></div>`);
        if (after) $("#lcnext").onclick = () => lesson(X, after.id);
        $("#lcagain").onclick = () => lessonPractice(X, l); $("#lcmap").onclick = () => course(X.S, X.T); return;
      }
      const q = queue.shift(), gap = (s) => `<bdi class="lc-q" lang="${X.tag}" dir="${X.dir}" data-notr>${X.r(s).replace(/_{1,3}/g, '<span class="lc-blank">&nbsp;</span>')}</bdi>`;
      show(`<div class="lc-quiz"><div class="row"><span class="badge" dir="ltr">${solved + 1} / ${N}</span><span class="grow"></span><span class="badge ok" dir="ltr">⭐ ${first}</span></div>
        <div class="card"><b>${q.ask ? X.x(q.ask) : X.ui("choose")}</b>${q.q ? `<div>${gap(q.q)}</div>` : ""}</div>
        <div class="choices">${shuffle(q.options).map((o) => `<button class="lc-opt" data-o="${esc(o)}">${X.t(o, "lc-b")}</button>`).join("")}</div><div id="lcfb" aria-live="polite"></div></div>`);
      document.querySelectorAll(".lc-opt").forEach((b) => (b.onclick = () => {
        const ok = b.dataset.o === q.answer;
        document.querySelectorAll(".lc-opt").forEach((x) => { x.disabled = true; if (x.dataset.o === q.answer) x.classList.add("lc-right"); });
        if (ok) { solved++; if (!missed.has(q)) first++; } else { b.classList.add("lc-wrong"); missed.add(q); queue.push(q); }
        $("#lcfb").innerHTML = ok ? `<p class="feedback ok">Correct!</p>` : `<p class="feedback bad">Not quite. The answer is <b>${X.t(q.answer, "lc-b")}</b>${stop(q.answer)}</p>`;
        later(nextQ, ok ? 800 : 2200);
      }));
    };
    nextQ();
  }

  // a conversation or a reading text: the text, reading help, meaning on request, then practice with its sentences
  async function text(X, id) {
    const t = X.dst.texts.find((x) => x.id === id), names = X.dst.names || {}, pg = progress(X.T);
    await fontsReady(t.lines.map((x) => x.text).join("").slice(0, 80));
    show(`<div class="lc-text"><h2><span data-nonum>${t.icon}</span> ${X.t(t.title, "lc-b")} <span class="badge" dir="ltr">${t.level}</span></h2>
      <div class="row"><button class="ghost small" id="lcall" aria-pressed="false"><span aria-hidden="true">🔊</span> ${X.ui("playall")}</button><button class="ghost small" id="lcshow">${X.ui("showmeaning")}</button></div>
      <div class="card">${t.lines.map((x, n) => `<div class="lc-ex">${listen(x.text)}<div class="grow">${x.who ? `<div class="lc-who">${X.t(names[x.who] || x.who, "lc-b")}</div>` : ""}${X.t(x.text, "lc-line")}${x.roman ? `<div class="lc-roman" dir="ltr" data-notr>${esc(x.roman)}</div>` : ""}<div class="muted" data-mean hidden data-notr>${esc(X.line(t.id, n))}</div></div></div>`).join("")}</div>
      <div class="row"><button id="lcpractice" class="grow">✏️ ${X.ui("practise")}</button><button class="ghost" id="lcmap">Back to course</button></div></div>`);
    const all = $("#lcall"), playing = (on) => { all.setAttribute("aria-pressed", on); all.firstChild.textContent = on ? "⏹" : "🔊"; };
    let turn = 0;                                                                                        // each press of a Listen button ends the reading before it
    document.querySelectorAll("[data-say]").forEach((b) => (b.onclick = () => { turn++; playing(false); speak(b.dataset.say, X.T); }));
    const play = (n, mine) => { if (mine !== turn || !has(all)) return; if (n >= t.lines.length) return playing(false); if (speak(t.lines[n].text, X.T, () => play(n + 1, mine))) playing(true); };
    all.onclick = () => { turn++; if (all.getAttribute("aria-pressed") === "true") { stopSound(); return playing(false); } play(0, turn); };   // line by line, so it stops when the learner goes to another screen
    $("#lcshow").onclick = () => { const m = document.querySelectorAll("[data-mean]"), on = m[0].hidden; m.forEach((x) => (x.hidden = !on)); $("#lcshow").innerHTML = X.ui(on ? "hidemeaning" : "showmeaning"); };
    $("#lcpractice").onclick = () => practice(X.S, X.T, X.src, X.dst, "text", t.lines.map((x, n) => ({ id: "x:" + t.id + ":" + n, word: x.text, roman: x.roman, picture: "", meaning: X.line(t.id, n), sentence: true })), X.dir, X, () => { pg["t:" + t.id] = 2; });
    $("#lcmap").onclick = () => course(X.S, X.T);
  }

  // the words of a sentence for the exercise "put the words in order"; languages without spaces need the browser's word finder
  function pieces(s, tag) {
    const bare = s.replace(/[.!?。！？।۔؟።]+$/u, "").trim();
    let w = bare.split(/\s+/);
    if (w.length < 3 && /[\u3400-\u9fff]/.test(s) && window.Intl && Intl.Segmenter) w = [...new Intl.Segmenter(tag, { granularity: "word" }).segment(bare)].map((x) => x.segment).filter((x) => /[\p{L}\p{N}]/u.test(x));
    return w.length >= 3 && w.length <= 9 && new Set(w).size > 2 ? w : null;
  }

  // ------------------------------------------------------------------ cards for one unit, then practice
  function meaningOf(item, src) {
    if (!src) return item.id.split(":")[1];
    const m = (src.items || []).find((x) => x.id === item.id);
    return m ? m.show || m.word : item.id.split(":")[1];
  }
  function cardsFor(uid, src, dst, X) {
    if (uid === "letters" && (dst.letter_cards || []).length) return dst.letter_cards.map((l) => ({ id: "letters:" + l.letter, word: l.letter, roman: l.sound, example: l.example, picture: "", meaning: "",
      means: l.meaning ? meaningOf({ id: l.meaning }, src) : "" }));
    if (uid === "letters") return dst.letters.slice(0, 60).map((l, i) => ({ id: "letters:" + i, word: l, picture: "", meaning: "" }));
    if (uid === "numbers") return dst.numbers.map((n) => ({ id: "numbers:" + n.n, word: n.word, roman: n.roman, picture: `<span class="lc-num" dir="ltr">${n.n}</span>`, meaning: String(n.n), check: n.check }));
    if (uid === "calendar") {
      const sd = (src && src.days) || [], sm = (src && src.months) || [];
      return dst.days.map((d, i) => ({ id: "calendar:d" + i, word: d, picture: "📅", meaning: sd[i] || ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"][i] }))
        .concat(dst.months.map((m, i) => ({ id: "calendar:m" + i, word: m, picture: "🗓️", meaning: sm[i] || String(i + 1) })));
    }
    if (uid === "sentences") return dst.sentences.map((s, i) => {
      const ms = src && src.sentences ? (src.sentences.find((x) => x.en === s.en) || {}).text : null;
      return { id: "sentences:" + i, word: s.text, picture: s.picture, meaning: ms || s.en, check: s.check };
    });
    const also = (id) => (((src && src.items) || []).find((x) => x.id === id) || {}).also;
    const words = dst.items.filter((i) => i.unit === uid).map((i) => ({ ...i, meaning: meaningOf(i, src), meaning_also: also(i.id) }));
    if (!X) return words;
    return words.concat(dst.sentences.filter((s) => s.unit === uid).map((s) => ({ ...s, id: "s:" + s.id, word: s.text, picture: "", meaning: X.mean(s.id), sentence: true })));
  }

  async function unit(S, T, src, dst, uid, X) {
    const cards = cardsFor(uid, src, dst, X), dir = dirOf(dst, T);
    await fontsReady(cards.slice(0, 5).map((c) => c.word).join(""));
    const drawable = canRender(cards.slice(0, 8).map((c) => c.word).join(""));
    let i = 0;
    const draw = () => {
      const c = cards[i];
      show(`<div class="lc-study">
        ${drawable ? "" : `<div class="card notice"><b>This device cannot show some letters of this language.</b> <span class="muted">Romanised spelling is shown where available. Installing a font for this script will fix it.</span></div>`}
        <div class="row"><span class="badge" dir="ltr">${i + 1} / ${cards.length}</span><span class="grow"></span><button class="ghost small" id="lcpractice">${X ? `✏️ ${X.ui("practise")}` : "✏️ Practice now"}</button></div>
        <div class="card lc-card">
          ${c.picture ? `<div class="lc-pic">${picOf(c)}</div>` : ""}
          <div class="lc-word ${c.sentence ? "lc-sent" : ""}" lang="${tagOf(T)}" dir="${dir}" data-notr>${esc(c.full || c.word)}</div>
          ${c.definite ? `<div class="lc-marked" lang="${tagOf(T)}" dir="${dir}" data-notr>${esc(c.definite)}</div>` : ""}
          ${c.marked && c.marked !== c.word ? `<div class="lc-marked" lang="${tagOf(T)}" dir="${dir}" data-notr>${esc(c.marked)}</div>` : ""}
          ${c.roman ? `<div class="lc-roman" dir="ltr" data-notr>${esc(c.roman)}</div>` : ""}
          ${c.meaning && S !== T ? `<div class="lc-mean"><span class="muted">Meaning:</span> <b data-notr>${esc(c.meaning)}</b></div>` : ""}
          ${X ? altLines(X, c) : ""}
          ${c.example ? `<div class="lc-mean">${X.t(c.example, "lc-b")}${c.means ? ` <span class="muted" data-notr>${esc(c.means)}</span>` : ""}</div>` : ""}
          <div class="row" style="justify-content:center"><button class="small ghost" id="lcsay">🔊 Listen</button></div>
          ${X && X.T !== "eng" && !c.sentence && c.check ? `<div class="muted small-print">✓ ${X.ui("sourcedict")}</div>` : !X && checkLabel(c.check) ? `<div class="muted small-print">${checkLabel(c.check)}</div>` : ""}
        </div>
        <div class="row"><button class="ghost" id="lcprev" ${i ? "" : "disabled"}>${X ? `${PREV} <span>Back</span>` : "◀ Back"}</button><span class="grow"></span><button id="lcnext">${i < cards.length - 1 ? (X ? `${X.ui("next")} ${NEXT}` : "Next ▶") : X ? `✏️ ${X.ui("practise")}` : "✏️ Practice"}</button></div>
        <div class="row"><button class="ghost small" id="lcmap">Back to course</button></div></div>`);
      $("#lcsay").onclick = () => speak(c.example || c.word, T);
      $("#lcprev").onclick = () => { i--; draw(); };
      $("#lcnext").onclick = () => { if (i < cards.length - 1) { i++; draw(); } else practice(S, T, src, dst, uid, cards, dir, X); };
      $("#lcpractice").onclick = () => practice(S, T, src, dst, uid, cards, dir, X);
      $("#lcmap").onclick = () => course(S, T);
    };
    draw();
  }

  // two cards with the same word or the same meaning (boy and son are one word in some languages) never stand in one question
  const same = (a, b) => String(a || "").normalize("NFC").trim().toLowerCase() === String(b || "").normalize("NFC").trim().toLowerCase();
  // the same holds for the other correct words of a card ("also"): Swedish åka (go, also gå) never stands next to gå (walk)
  const meets = (a, b) => a.some((x) => x && b.some((y) => same(x, y)));
  const clash = (a, b) => a.id === b.id || meets([a.word, ...(a.also || [])], [b.word, ...(b.also || [])]) || meets([a.meaning, ...(a.meaning_also || [])], [b.meaning, ...(b.meaning_also || [])]);
  // the sounds of a letter: "/ɔ, o/" is two sounds, and so is "/k/, /s/"; "–" is no sound
  const sounds = (c) => String(c.roman || "").replace(/\//g, "").split(",").map((x) => x.trim()).filter((x) => x && x !== "–");
  const distinct = (list, start, k) => shuffle(list).reduce((r, c) => (r.length < k && !r.some((x) => clash(x, c)) ? r.concat(c) : r), start);

  function practice(S, T, src, dst, uid, cards, dir, X, onEnd) {
    const pg = progress(T), withMeaning = cards.filter((c) => c.meaning), hasVoice = !!voiceFor(T);
    const kinds = ["pic2word", "word2mean"].concat(hasVoice ? ["listen"] : []).concat(withMeaning.length >= 4 ? ["match"] : []);
    if (X && cards.some((c) => c.sentence && pieces(c.word, tagOf(T)))) kinds.push("order", "order");
    let n = 0, right = 0;
    const N = Math.min(10, Math.max(5, cards.length));
    const next = () => {
      if (n >= N) return finish();
      n++;
      const kind = withMeaning.length >= 4 ? kinds[rng(kinds.length)] : (uid === "letters" ? "letters" : "pic2word");
      const pool = withMeaning.length >= 4 ? withMeaning : cards;
      if (kind === "order") return order(pool.filter((c) => c.sentence && pieces(c.word, tagOf(T))));
      const target = pool[rng(pool.length)];
      const fits = (c) => !c.sentence === !target.sentence && (c.id === target.id ||
        (kind === "listen" ? !c.roman || !same(c.roman, target.roman)                                     // Chinese "he" and "she" sound the same
          : kind !== "letters" || !sounds(target).length || sounds(c).length && !meets(sounds(c), sounds(target))));
      const opts = shuffle(distinct(pool.filter(fits), [target], 4));
      const wordBtn = (c) => `<button class="lc-opt" data-id="${c.id}" lang="${tagOf(T)}" dir="${dir}" data-notr>${esc(c.word)}</button>`;
      const meanBtn = (c) => `<button class="lc-opt" data-id="${c.id}" data-notr>${esc(c.meaning)}</button>`;
      let q = "", body = "";
      if (kind === "match") return match(pool, () => { right++; next(); }, () => next());
      if (kind === "letters") { q = "Which letter is this?"; body = `<div class="lc-word big" dir="${dir}">${esc(target.word)}</div>`; return letterRound(target, opts); }
      if (kind === "pic2word") { q = X ? X.ui("whichword") : "Which word matches?"; body = `${target.picture ? `<div class="lc-pic">${picOf(target)}</div>` : ""}${target.meaning ? `<div class="lc-mean"><b data-notr>${esc(target.meaning)}</b></div>` : ""}`; }
      if (kind === "word2mean") { q = X ? X.ui("meaning") : "What does this mean?"; body = `<div class="lc-word ${target.sentence ? "lc-sent" : ""}" lang="${tagOf(T)}" dir="${dir}" data-notr>${esc(target.word)}</div>`; }
      if (kind === "listen") { q = X ? X.ui("listenchoose") : "Listen and choose the word"; body = `<div class="row" style="justify-content:center"><button id="lcplay" class="lc-play">🔊 Play</button></div>`; }
      show(`<div class="lc-quiz"><div class="row"><span class="badge" dir="ltr">${n} / ${N}</span><span class="grow"></span><span class="badge ok" dir="ltr">⭐ ${right}</span></div>
        <div class="card"><b>${q}</b>${body}</div>
        <div class="choices">${opts.map(kind === "word2mean" ? meanBtn : wordBtn).join("")}</div><div id="lcfb" aria-live="polite"></div></div>`);
      if (kind === "listen") { const play = () => speak(target.word, T); $("#lcplay").onclick = play; play(); }
      document.querySelectorAll(".lc-opt").forEach((b) => (b.onclick = () => {
        const ok = b.dataset.id === target.id;
        document.querySelectorAll(".lc-opt").forEach((x) => { x.disabled = true; if (x.dataset.id === target.id) x.classList.add("lc-right"); });
        if (!ok) b.classList.add("lc-wrong");
        pg[target.id] = Math.max(0, (pg[target.id] || 0) + (ok ? 1 : -1)); if (ok) right++;
        C.Store.save();
        $("#lcfb").innerHTML = ok ? `<p class="feedback ok">Correct!</p>` : `<p class="feedback bad">Not quite. The answer is <b data-notr>${esc(kind === "word2mean" ? target.meaning : target.word)}</b>${stop(kind === "word2mean" ? target.meaning : target.word)}</p>`;
        later(next, ok ? 700 : 1700);
      }));
    };
    const letterRound = (target, opts) => {
      const sound = sounds(target).length ? target.roman : "";      // the sound is asked, if we know it; letters with a sound in common do not stand in one question
      show(`<div class="lc-quiz"><div class="card"><b>${sound ? "Which letter is this?" : "Find the same letter"}</b><div class="lc-word big" dir="${sound ? "ltr" : dir}" data-notr>${esc(sound || target.word)}</div></div>
        <div class="choices">${opts.map((c) => `<button class="lc-opt" data-id="${esc(c.id)}" dir="${dir}" data-notr>${esc(c.word)}</button>`).join("")}</div><div id="lcfb" aria-live="polite"></div></div>`);
      document.querySelectorAll(".lc-opt").forEach((b) => (b.onclick = () => {
        const ok = b.dataset.id === target.id; pg[target.id] = Math.max(0, (pg[target.id] || 0) + (ok ? 1 : 0)); if (ok) right++; C.Store.save();
        document.querySelectorAll(".lc-opt").forEach((x) => { x.disabled = true; if (x.dataset.id === target.id) x.classList.add("lc-right"); });
        if (!ok) b.classList.add("lc-wrong");
        $("#lcfb").innerHTML = ok ? `<p class="feedback ok">Correct!</p>` : `<p class="feedback bad">Not quite. The answer is <b lang="${tagOf(T)}" dir="${dir}" data-notr>${esc(target.word)}</b>.</p>`;
        later(next, ok ? 500 : 1500);
      }));
    };
    const order = (list) => {
      const c = list[rng(list.length)], w = pieces(c.word, tagOf(T)), bank = shuffle(w.map((x, i) => ({ x, i }))), put = [];
      show(`<div class="lc-quiz"><div class="row"><span class="badge" dir="ltr">${n} / ${N}</span><span class="grow"></span><span class="badge ok" dir="ltr">⭐ ${right}</span></div>
        <div class="card"><b>${X.ui("order")}</b><div class="lc-mean"><b data-notr>${esc(c.meaning)}</b></div><div class="lc-build" id="lcput" dir="${dir}" aria-live="polite"></div></div>
        <div class="lc-build lc-from" id="lcfrom" dir="${dir}"></div>
        <div class="row"><button id="lccheck" class="grow" disabled>${X.ui("check")}</button></div><div id="lcfb" aria-live="polite"></div></div>`);
      const draw = (focus) => {                                                                          // only the two boxes are drawn again, so the place on the screen stays
        $("#lcput").innerHTML = put.map((p, i) => `<button class="lc-piece" data-out="${i}">${X.t(p.x, "lc-b")}</button>`).join("");
        $("#lcfrom").innerHTML = bank.map((p, i) => put.includes(p) ? "" : `<button class="lc-piece" data-in="${i}">${X.t(p.x, "lc-b")}</button>`).join("");
        $("#lccheck").disabled = put.length !== w.length;
        document.querySelectorAll("[data-in]").forEach((b) => (b.onclick = () => { put.push(bank[+b.dataset.in]); draw(true); }));
        document.querySelectorAll("[data-out]").forEach((b) => (b.onclick = () => { put.splice(+b.dataset.out, 1); draw(true); }));
        if (focus) ($("[data-in]") || $("#lccheck")).focus({ preventScroll: true });
      };
      draw();
      $("#lccheck").onclick = () => {
        const ok = put.map((p) => p.x).join(" ") === w.join(" ");
        document.querySelectorAll(".lc-piece").forEach((x) => (x.disabled = true)); $("#lccheck").disabled = true;
        if (ok) { right++; pg[c.id] = (pg[c.id] || 0) + 1; C.Store.save(); }                              // another order can be right too, so nothing is taken away
        $("#lcfb").innerHTML = ok ? `<p class="feedback ok">Correct!</p>` : `<p class="feedback">${X.ui("ourorder")} ${X.t(c.word, "lc-b")}</p>`;
        later(next, ok ? 900 : 3200);
      };
    };
    const match = (pool, onDone) => {
      const set = distinct(pool, [], 4), left = shuffle(set), rightCol = shuffle(set);
      let sel = null, solved = 0;
      show(`<div class="lc-quiz"><div class="card"><b>Match the pairs</b></div><div class="lc-match">
        <div>${left.map((c) => `<button class="lc-m" aria-pressed="false" data-side="w" data-id="${c.id}" lang="${tagOf(T)}" dir="${dir}" data-notr>${esc(c.word)}</button>`).join("")}</div>
        <div>${rightCol.map((c) => `<button class="lc-m" aria-pressed="false" data-side="m" data-id="${c.id}" data-notr>${esc(c.meaning)}</button>`).join("")}</div></div><div id="lcfb" aria-live="polite"></div></div>`);
      document.querySelectorAll(".lc-m").forEach((b) => (b.onclick = () => {
        if (b.disabled) return;
        document.querySelectorAll(".lc-m").forEach((x) => x.setAttribute("aria-pressed", x === b));
        if (!sel || sel.dataset.side === b.dataset.side) { document.querySelectorAll(".lc-m").forEach((x) => x.classList.remove("lc-sel")); sel = b; b.classList.add("lc-sel"); return; }
        if (sel.dataset.id === b.dataset.id) {
          [sel, b].forEach((x) => { x.disabled = true; x.classList.remove("lc-sel"); x.classList.add("lc-right"); });
          pg[b.dataset.id] = (pg[b.dataset.id] || 0) + 1; solved++; C.Store.save();
          if (solved === set.length) { $("#lcfb").innerHTML = `<p class="feedback ok">All matched!</p>`; later(onDone, 700); }
        } else { b.classList.add("lc-wrong"); setTimeout(() => b.classList.remove("lc-wrong"), 500); }
        document.querySelectorAll(".lc-m").forEach((x) => x.setAttribute("aria-pressed", "false"));
        sel = null;
      }));
    };
    const finish = () => {
      C.S.profile.stars = (C.S.profile.stars || 0) + right; C.Store.save();
      if (onEnd && right >= Math.ceil(N * 0.6)) { onEnd(); C.Store.save(); }
      if (right >= Math.ceil(N * 0.8) && C.confetti) C.confetti();
      show(`<div class="card" style="text-align:center"><div class="lc-pic">${right >= Math.ceil(N * 0.8) ? "🏆" : "🌱"}</div>
        <h2>${right >= Math.ceil(N * 0.8) ? "Great work!" : "Keep practising!"}</h2><p><span>Score:</span> <b dir="ltr">${right} / ${N}</b></p></div>
        <div class="row"><button id="lcagain">${X ? X.ui("again") : "Practise again"}</button><button class="ghost" id="lcmap">Back to course</button></div>`);
      $("#lcagain").onclick = () => practice(S, T, src, dst, uid, cards, dir, X, onEnd);
      $("#lcmap").onclick = () => course(S, T);
    };
    next();
  }

  window.VidyaCourse = { open, speak };
})();
