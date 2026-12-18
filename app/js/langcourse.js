/* Vidya Open: "Learn a language" (every language a module; any language pair)
   Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
   Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
     Brunel University London, UK; (2) KP26 Research Lab, London, UK
   Conducted independently; not an official Brunel University London project.
   Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.

   Two choices: "I speak" (S) and "I want to learn" (T). Instructions and meanings are shown in S, the words, sounds and
   letters are practised in T. Data files come from vidya/langcourse (built automatically on every build).
   Practice: picture -> word, word -> meaning, listen -> choose, match pairs, numbers, letters, sentence order. */
(function () {
  "use strict";
  let C = null;                                    // context from app.js: { show, esc, T, say, Store, S, I18N, home, confetti }
  const cache = {};
  const UNIT_EXTRA = [["letters", "Letters and sounds", "🔤"], ["numbers", "Numbers", "🔢"], ["calendar", "Days and months", "📅"]];

  // con, prn, aux ... are device names on Windows and cannot be file names there: those modules are stored as <code>_.json
  const fileOf = (code) => /^(con|prn|aux|nul|com[0-9]|lpt[0-9])$/i.test(code) ? code + "_" : code;
  const load = async (code) => {
    if (cache[code] !== undefined) return cache[code];
    try { cache[code] = await (await fetch("data/langcourse/" + fileOf(code) + ".json")).json(); } catch (e) { cache[code] = null; }
    return cache[code];
  };
  const index = async () => load("modules");          // not "all": "all" is a real ISO 639-3 code (Allar)
  const rng = (n) => Math.floor(Math.random() * n);
  const shuffle = (a) => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = rng(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const esc = (s) => C.esc(s == null ? "" : String(s));
  const TAGS = { eng: "en", hin: "hi", spa: "es", arb: "ar", fra: "fr", cmn: "zh-CN", ben: "bn", por: "pt", rus: "ru", urd: "ur", ind: "id",
    swh: "sw", pbt: "ps", prs: "fa-AF", guj: "gu", hau: "ha", amh: "am" };

  function voiceFor(code) {
    if (!("speechSynthesis" in window)) return null;
    const tag = (TAGS[code] || code).toLowerCase(), base = tag.split("-")[0];
    const vs = speechSynthesis.getVoices();
    return vs.find((v) => v.lang.toLowerCase() === tag) || vs.find((v) => v.lang.toLowerCase().startsWith(base)) || null;
  }
  function speak(text, code) {
    const v = voiceFor(code);
    if (!v) { C.say("No voice for this language on this device"); return false; }
    const u = new SpeechSynthesisUtterance(text); u.voice = v; u.lang = v.lang; u.rate = 0.85;
    speechSynthesis.cancel(); speechSynthesis.speak(u); return true;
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
    if (!all) { C.show(`<h2>Learn a language</h2><div class="card">The language course files are not installed.</div>`, "Learn a language", "langs"); return; }
    const speakers = all.filter((x) => x.tier === 1);
    const pr = C.S.prefs;
    const S = pr.speak || (speakers.find((x) => x.code === pr.lang) ? pr.lang : "eng");
    const T = pr.learn && pr.learn !== S ? pr.learn : (S === "eng" ? "spa" : "eng");
    const tiers = { 1: 0, 2: 0, 3: 0, 4: 0 }; all.forEach((x) => tiers[x.tier]++);
    const nm = (code) => (all.find((x) => x.code === code) || { name: code }).name;
    C.show(`<h2>🌍 Learn a language</h2>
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
    if (C.I18N && C.I18N.language !== S) await C.I18N.setLanguage(S, (speakers.find((x) => x.code === S) || {}).dir);
  }
  const $ = (q) => document.querySelector(q);
  // how a word was checked, in words a learner understands (the raw code stays in the data file)
  const CHECK = { "two sources agree": "✓ Two sources agree", "one human source": "From Wiktionary editors", "machine translation": "Machine translation" };
  const checkLabel = (c) => CHECK[c] || "";

  function pickTarget(all, S) {
    const badge = (t) => ({ 1: "Full course", 2: "Basics", 3: "Words", 4: "Info" })[t];
    C.show(`<h2>I want to learn</h2>
      <div class="card"><input id="lcq" type="search" placeholder="Search languages…" aria-label="Search languages" autocomplete="off">
      <div class="lang-list" id="lcl" role="list"></div><p class="muted" id="lcn"></p></div>
      <div class="row"><button class="ghost" id="lcback">Back</button></div>`, "Learn a language", "langs");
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
  async function course(S, T) {
    const [src, dst, all] = await Promise.all([load(S), load(T), index()]);
    const info = (all || []).find((x) => x.code === T) || { name: T, tier: 4 };
    if (!dst) {
      C.show(`<h2 data-notr>${esc(info.name)}</h2><div class="card notice"><b>Course not yet available</b>
        <p>There is not yet enough checked data to teach this language here. Status: <span data-notr>${esc(info.status || "")}</span>. Language code: <span dir="ltr" data-notr>${esc(T)}</span>.</p>
        <p class="muted">If you speak this language, you can help: native speakers can add and check words for everyday things, and the course will be built from them.</p></div>
        <div class="row"><button class="ghost" id="lcback">Back</button></div>`, "Learn a language", "langs");
      $("#lcback").onclick = () => open(C); return;
    }
    const pg = progress(T);
    const units = [];
    if (dst.letters && dst.letters.length) units.push({ id: "letters", title: "Letters and sounds", icon: "🔤", n: dst.letters.length });
    if (dst.numbers && dst.numbers.length) units.push({ id: "numbers", title: "Numbers", icon: "🔢", n: dst.numbers.length });
    if (dst.days && dst.days.length) units.push({ id: "calendar", title: "Days and months", icon: "📅", n: 19 });
    (dst.units || []).forEach((u) => { const n = dst.items.filter((i) => i.unit === u.id).length; if (n >= 3) units.push({ ...u, n }); });
    if (dst.sentences && dst.sentences.length) units.push({ id: "sentences", title: "Simple sentences", icon: "💬", n: dst.sentences.length });
    const learned = (u) => Object.keys(pg).filter((k) => k.startsWith(u.id + ":") && pg[k] >= 2).length;
    const total = units.reduce((a, u) => a + u.n, 0), done = units.reduce((a, u) => a + Math.min(u.n, learned(u)), 0);
    const bars = units.map((u) => { const v = Math.min(1, learned(u) / u.n); return `<div class="lc-bar"><span>${u.icon}</span><i style="inline-size:${Math.max(3, v * 100)}%"></i><b dir="ltr">${Math.round(v * 100)}%</b></div>`; }).join("");
    C.show(`<div class="row"><h2 class="grow"><span data-notr>${esc(info.name)}</span> <span class="muted" data-notr>${esc(dst.language_name_native || "")}</span></h2><button class="ghost small" id="lcchange">Change</button></div>
      <div class="lc-head card"><div>${ring(total ? done / total : 0, "Course progress")}</div><div class="grow"><b>Course progress</b><div class="muted"><span dir="ltr">${done} / ${total}</span> <span>learned</span></div>
        <div class="muted">${dst.tier && dst.tier > 1 ? "Basics from checked data. Not yet checked by a native speaker." : "Automatically built from checked data. Not yet checked by a native speaker."}</div></div></div>
      <div class="card"><b>Progress by unit</b><div class="lc-bars">${bars}</div></div>
      <div class="grid">${units.map((u) => `<button class="tile lc-unit" data-u="${u.id}"><span class="lc-icon">${u.icon}</span><b>${esc(u.title)}</b><div class="muted"><span dir="ltr">${Math.min(u.n, learned(u))} / ${u.n}</span></div></button>`).join("")}</div>
      <p class="muted small-print">Sources: ${esc(Object.values(dst.sources || {}).join(" · "))}</p>`, "Learn a language", "langs");
    $("#lcchange").onclick = () => open(C);
    document.querySelectorAll("[data-u]").forEach((b) => (b.onclick = () => unit(S, T, src, dst, b.dataset.u)));
  }

  // ------------------------------------------------------------------ cards for one unit, then practice
  function meaningOf(item, src) {
    if (!src) return item.id.split(":")[1];
    const m = (src.items || []).find((x) => x.id === item.id);
    return m ? m.word : item.id.split(":")[1];
  }
  function cardsFor(uid, src, dst) {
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
    return dst.items.filter((i) => i.unit === uid).map((i) => ({ ...i, meaning: meaningOf(i, src) }));
  }

  async function unit(S, T, src, dst, uid) {
    const cards = cardsFor(uid, src, dst), dir = dst.direction || (["arb", "urd", "pbt", "prs"].includes(T) ? "rtl" : "ltr");
    await fontsReady(cards.slice(0, 5).map((c) => c.word).join(""));
    const drawable = canRender(cards.slice(0, 8).map((c) => c.word).join(""));
    let i = 0;
    const draw = () => {
      const c = cards[i];
      C.show(`<div class="lc-study">
        ${drawable ? "" : `<div class="card notice"><b>This device cannot show some letters of this language.</b> <span class="muted">Romanised spelling is shown where available. Installing a font for this script will fix it.</span></div>`}
        <div class="row"><span class="badge" dir="ltr">${i + 1} / ${cards.length}</span><span class="grow"></span><button class="ghost small" id="lcpractice">✏️ Practice now</button></div>
        <div class="card lc-card">
          <div class="lc-pic">${c.picture && c.picture.startsWith("<") ? c.picture : esc(c.picture || "")}</div>
          <div class="lc-word" lang="${TAGS[T] || T}" dir="${dir}" data-notr>${esc(c.word)}</div>
          ${c.roman ? `<div class="lc-roman" dir="ltr" data-notr>${esc(c.roman)}</div>` : ""}
          ${c.meaning ? `<div class="lc-mean"><span class="muted">Meaning:</span> <b data-notr>${esc(c.meaning)}</b></div>` : ""}
          <div class="row" style="justify-content:center"><button class="small ghost" id="lcsay">🔊 Listen</button></div>
          ${checkLabel(c.check) ? `<div class="muted small-print">${checkLabel(c.check)}</div>` : ""}
        </div>
        <div class="row"><button class="ghost" id="lcprev" ${i ? "" : "disabled"}>◀ Back</button><span class="grow"></span><button id="lcnext">${i < cards.length - 1 ? "Next ▶" : "✏️ Practice"}</button></div>
        <div class="row"><button class="ghost small" id="lcmap">Back to course</button></div></div>`, "Learn a language", "langs");
      $("#lcsay").onclick = () => speak(c.word, T);
      $("#lcprev").onclick = () => { i--; draw(); };
      $("#lcnext").onclick = () => { if (i < cards.length - 1) { i++; draw(); } else practice(S, T, src, dst, uid, cards, dir); };
      $("#lcpractice").onclick = () => practice(S, T, src, dst, uid, cards, dir);
      $("#lcmap").onclick = () => course(S, T);
    };
    draw();
  }

  function practice(S, T, src, dst, uid, cards, dir) {
    const pg = progress(T), withMeaning = cards.filter((c) => c.meaning), hasVoice = !!voiceFor(T);
    const kinds = ["pic2word", "word2mean"].concat(hasVoice ? ["listen"] : []).concat(withMeaning.length >= 4 ? ["match"] : []);
    let n = 0, right = 0;
    const N = Math.min(10, Math.max(5, cards.length));
    const next = () => {
      if (n >= N) return finish();
      n++;
      const kind = withMeaning.length >= 4 ? kinds[rng(kinds.length)] : (uid === "letters" ? "letters" : "pic2word");
      const pool = withMeaning.length >= 4 ? withMeaning : cards;
      const target = pool[rng(pool.length)];
      const opts = shuffle([target].concat(shuffle(pool.filter((c) => c.id !== target.id)).slice(0, 3)));
      const wordBtn = (c) => `<button class="lc-opt" data-id="${c.id}" lang="${TAGS[T] || T}" dir="${dir}" data-notr>${esc(c.word)}</button>`;
      const meanBtn = (c) => `<button class="lc-opt" data-id="${c.id}" data-notr>${esc(c.meaning)}</button>`;
      let q = "", body = "";
      if (kind === "match") return match(pool, () => { right++; next(); }, () => next());
      if (kind === "letters") { q = "Which letter is this?"; body = `<div class="lc-word big" dir="${dir}">${esc(target.word)}</div>`; return letterRound(target, opts); }
      if (kind === "pic2word") { q = "Which word matches?"; body = `<div class="lc-pic">${target.picture && target.picture.startsWith("<") ? target.picture : esc(target.picture || "")}</div>${target.meaning ? `<div class="lc-mean"><b data-notr>${esc(target.meaning)}</b></div>` : ""}`; }
      if (kind === "word2mean") { q = "What does this mean?"; body = `<div class="lc-word" lang="${TAGS[T] || T}" dir="${dir}" data-notr>${esc(target.word)}</div>`; }
      if (kind === "listen") { q = "Listen and choose the word"; body = `<div class="row" style="justify-content:center"><button id="lcplay" class="lc-play">🔊 Play</button></div>`; }
      C.show(`<div class="lc-quiz"><div class="row"><span class="badge" dir="ltr">${n} / ${N}</span><span class="grow"></span><span class="badge ok" dir="ltr">⭐ ${right}</span></div>
        <div class="card"><b>${q}</b>${body}</div>
        <div class="choices">${opts.map(kind === "word2mean" ? meanBtn : wordBtn).join("")}</div><div id="lcfb" aria-live="polite"></div></div>`, "Learn a language", "langs");
      if (kind === "listen") { const play = () => speak(target.word, T); $("#lcplay").onclick = play; play(); }
      document.querySelectorAll(".lc-opt").forEach((b) => (b.onclick = () => {
        const ok = b.dataset.id === target.id;
        document.querySelectorAll(".lc-opt").forEach((x) => { x.disabled = true; if (x.dataset.id === target.id) x.classList.add("lc-right"); });
        if (!ok) b.classList.add("lc-wrong");
        pg[target.id] = Math.max(0, (pg[target.id] || 0) + (ok ? 1 : -1)); if (ok) right++;
        C.Store.save();
        $("#lcfb").innerHTML = ok ? `<p class="feedback ok">Correct!</p>` : `<p class="feedback bad">Not quite. The answer is <b data-notr>${esc(kind === "word2mean" ? target.meaning : target.word)}</b>.</p>`;
        setTimeout(next, ok ? 700 : 1700);
      }));
    };
    const letterRound = (target, opts) => {
      C.show(`<div class="lc-quiz"><div class="card"><b>Find the same letter</b><div class="lc-word big" dir="${dir}">${esc(target.word)}</div></div>
        <div class="choices">${opts.map((c) => `<button class="lc-opt" data-id="${c.id}" dir="${dir}">${esc(c.word)}</button>`).join("")}</div><div id="lcfb" aria-live="polite"></div></div>`, "Learn a language", "langs");
      document.querySelectorAll(".lc-opt").forEach((b) => (b.onclick = () => { const ok = b.dataset.id === target.id; pg[target.id] = Math.max(0, (pg[target.id] || 0) + (ok ? 1 : 0)); if (ok) right++; C.Store.save(); setTimeout(next, 500); }));
    };
    const match = (pool, onDone) => {
      const set = shuffle(pool).slice(0, 4), left = shuffle(set), rightCol = shuffle(set);
      let sel = null, solved = 0;
      C.show(`<div class="lc-quiz"><div class="card"><b>Match the pairs</b></div><div class="lc-match">
        <div>${left.map((c) => `<button class="lc-m" data-side="w" data-id="${c.id}" lang="${TAGS[T] || T}" dir="${dir}" data-notr>${esc(c.word)}</button>`).join("")}</div>
        <div>${rightCol.map((c) => `<button class="lc-m" data-side="m" data-id="${c.id}" data-notr>${esc(c.meaning)}</button>`).join("")}</div></div><div id="lcfb" aria-live="polite"></div></div>`, "Learn a language", "langs");
      document.querySelectorAll(".lc-m").forEach((b) => (b.onclick = () => {
        if (b.disabled) return;
        if (!sel || sel.dataset.side === b.dataset.side) { document.querySelectorAll(".lc-m").forEach((x) => x.classList.remove("lc-sel")); sel = b; b.classList.add("lc-sel"); return; }
        if (sel.dataset.id === b.dataset.id) {
          [sel, b].forEach((x) => { x.disabled = true; x.classList.remove("lc-sel"); x.classList.add("lc-right"); });
          pg[b.dataset.id] = (pg[b.dataset.id] || 0) + 1; solved++; C.Store.save();
          if (solved === set.length) { $("#lcfb").innerHTML = `<p class="feedback ok">All matched!</p>`; setTimeout(onDone, 700); }
        } else { b.classList.add("lc-wrong"); setTimeout(() => b.classList.remove("lc-wrong"), 500); }
        sel = null;
      }));
    };
    const finish = () => {
      C.S.profile.stars = (C.S.profile.stars || 0) + right; C.Store.save();
      if (right >= Math.ceil(N * 0.8) && C.confetti) C.confetti();
      C.show(`<div class="card" style="text-align:center"><div class="lc-pic">${right >= Math.ceil(N * 0.8) ? "🏆" : "🌱"}</div>
        <h2>${right >= Math.ceil(N * 0.8) ? "Great work!" : "Keep practising!"}</h2><p><span>Score:</span> <b dir="ltr">${right} / ${N}</b></p></div>
        <div class="row"><button id="lcagain">Practise again</button><button class="ghost" id="lcmap">Back to course</button></div>`, "Learn a language", "langs");
      $("#lcagain").onclick = () => practice(S, T, src, dst, uid, cards, dir);
      $("#lcmap").onclick = () => course(S, T);
    };
    next();
  }

  window.VidyaCourse = { open, speak };
})();
