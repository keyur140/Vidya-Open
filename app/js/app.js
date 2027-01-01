/* Vidya Open: main application
   Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
   Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
     Brunel University London, UK; (2) KP26 Research Lab, London, UK
   Conducted independently; not an official Brunel University London project.
   Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners. */
(function () {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const main = $("#main"), live = $("#live");
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const Store = window.VidyaStore, M = window.VidyaMath;
  const LEVELS = ["Early childhood (0–5)", "Primary (5–12)", "Lower secondary (11–15)", "Upper secondary (14–18)",
    "Post-secondary", "Short tertiary", "University: Bachelor's", "Master's", "Doctorate"];
  const REVIEW_DAYS = [1, 3, 7, 21, 60];
  const S = { prefs: Store.prefs(), packs: {}, isced: [], languages: [], profile: null, tutors: {}, llm: null, session: new Set(), escAt: 0 };
  S.firstLang = !S.prefs.lang;                                    // no saved choice yet: the phone's language may be used (B1)
  S.prefs.lang = S.prefs.lang || "eng";

  // ------------------------------------------------------------------ helpers
  const I18N = window.VidyaI18n;
  const T = (text) => (I18N ? I18N.t(text) : text);            // interface text in the chosen language (English if unknown)
  function say(msg) { live.textContent = ""; setTimeout(() => (live.textContent = T(msg)), 30); }
  const blank = (s) => String(s ?? "").replace(/\{\{\s*\}\}/g, "____");     // Oak fill-in-the-blank questions mark the gap as {{ }}
  const tAlert = (msg) => window.alert(T(msg)), tConfirm = (msg) => window.confirm(T(msg));
  async function applyLanguage() {                               // translate buttons and menus, and mirror the page for right-to-left languages
    if (!I18N) return;
    await rememberLanguage();
    await window.VidyaNumbers.load();
    S.numChoices = window.VidyaNumbers.choices(S.prefs.lang);          // [] when this language simply uses 0-9
    const pick = (S.prefs.numStyles || {})[S.prefs.lang];              // remembered per language
    S.numFmt = window.VidyaNumbers.formatter(S.prefs.lang, undefined, S.numChoices.some((c) => c.id === pick) ? pick : undefined);
    await I18N.setLanguage(S.prefs.lang, S.prefs.lang === "eng" ? "ltr" : S.prefs.langDir || "ltr", S.numFmt, LANG_TAGS[S.prefs.lang]);
  }
  function setNav(key) {
    if (key !== "langs" && I18N && S.prefs && S.prefs.speak && I18N.language !== S.prefs.lang) applyLanguage(); document.querySelectorAll("#nav [data-nav]").forEach((b) => { if (b.dataset.nav === key) b.setAttribute("aria-current", "page"); else b.removeAttribute("aria-current"); }); }
  function applyPrefs() {
    document.documentElement.dataset.theme = S.prefs.theme || "auto";
    const tc = document.querySelector('meta[name="theme-color"]'); if (tc) tc.content = S.prefs.theme === "saver" ? "#000000" : "#2b2f77";
    document.body.classList.toggle("big", !!S.prefs.big); document.documentElement.classList.toggle("big", !!S.prefs.big);
    document.body.classList.toggle("contrast", !!S.prefs.contrast);
    document.body.classList.toggle("calm", !!S.prefs.calm);
  }
  function setTitle(t) { $("#title").textContent = t; document.title = S.prefs.safety?.on ? "Calculator" : `${t} · Vidya Open`; }
  // D59b: every bottom-tab label is shown in full: the text shrinks a little on narrow phones (not below 9px) and only then wraps to 2 lines
  function fitNav() {
    document.querySelectorAll("#nav button span").forEach((sp) => {
      sp.style.fontSize = ""; sp.classList.remove("wrap2"); let px = parseFloat(getComputedStyle(sp).fontSize);
      const room = () => sp.parentElement.clientWidth - 4;
      while (sp.scrollWidth > room() && px > 9) { px -= 0.5; sp.style.fontSize = px + "px"; }
      if (sp.scrollWidth > room()) sp.classList.add("wrap2");
    });
  }
  window.addEventListener("resize", () => requestAnimationFrame(fitNav));
  // D59c: a picture label that is wider than its picture (often a longer translation) is shrunk until it fits, in any language or direction
  function fitPics(scope) {
    (scope || document).querySelectorAll(".pic svg").forEach((svg) => {
      if (svg.dataset.fit) return; svg.dataset.fit = "1";
      const vb = (svg.getAttribute("viewBox") || "").split(/[\s,]+/).map(Number); if (vb.length !== 4 || !vb[2]) return;
      svg.querySelectorAll("text").forEach((tx) => {
        try { let b = tx.getBBox(); const fs0 = parseFloat(tx.getAttribute("font-size") || getComputedStyle(tx).fontSize) || 12; let fs = fs0;
          const over = () => b.x < vb[0] - 1 || b.x + b.width > vb[0] + vb[2] + 1;
          while (over() && fs > fs0 * 0.55) { fs -= 0.5; tx.setAttribute("font-size", fs); b = tx.getBBox(); }
        } catch (e) { /* not drawn yet (hidden): nothing to measure */ }
      });
    });
  }
  new MutationObserver(() => requestAnimationFrame(() => fitPics(main))).observe(main, { childList: true, subtree: true });
  function show(html, title, nav) {
    if (S.locked) return;                                            // disguised: nothing may draw over the calculator or the blank screen
    main.innerHTML = html; setTitle(T(title || "Vidya Open"));
    $("#nav").hidden = !S.profile || $("#topbar").hidden; document.body.classList.toggle("has-nav", !$("#nav").hidden); if (nav) S.nav = nav; setNav(S.nav || "home");
    main.focus({ preventScroll: true }); window.scrollTo(0, 0); requestAnimationFrame(fitNav);
  }
  function speak(text, lang = "en") {
    try {
      if (!("speechSynthesis" in window)) return;
      speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(String(text).replace(/[−]/g, " minus ").replace(/×/g, " times ").replace(/÷/g, " divided by "));
      // B4: use one of the phone's own voices for this language; never read a language aloud with another language's voice
      const vs = speechSynthesis.getVoices(), base = String(lang).toLowerCase().split("-")[0];
      const v = vs.find((x) => x.lang.toLowerCase() === String(lang).toLowerCase()) || vs.find((x) => x.lang.toLowerCase().split(/[-_]/)[0] === base);
      if (vs.length && !v && base !== "en") { say("This phone has no voice for this language yet. You can add one in the phone's language settings."); return; }
      if (v) u.voice = v;
      u.lang = lang; u.rate = 0.9; speechSynthesis.speak(u);
    } catch (e) { /* audio is optional */ }
  }
  const LANG_TAGS = { eng: "en", hin: "hi", spa: "es", arb: "ar", ara: "ar", fra: "fr", cmn: "zh-Hans", ben: "bn", por: "pt", rus: "ru", urd: "ur", ind: "id",
    swh: "sw", swa: "sw", pbt: "ps", pus: "ps", prs: "fa-AF", guj: "gu", hau: "ha", amh: "am" };
  const langTag = (pack, s) => (s && s.translation && s.translation.status === "english-fallback") ? "en" : LANG_TAGS[pack.language] || "en";

  // Allow-list SVG sanitiser (imported packs could contain unsafe markup).
  const SVG_TAGS = new Set(["svg", "g", "circle", "rect", "line", "polygon", "polyline", "path", "text", "title", "ellipse", "tspan"]);
  const SVG_ATTRS = /^(xmlns|viewBox|role|aria-label|cx|cy|r|rx|ry|x|y|x1|y1|x2|y2|width|height|points|d|fill|stroke|stroke-width|stroke-linecap|stroke-dasharray|font-size|font-weight|text-anchor|transform|opacity|class)$/;
  function safeSvg(s) {
    if (!s) return "";
    const doc = new DOMParser().parseFromString(s, "image/svg+xml");
    const root = doc.documentElement;
    if (root.nodeName !== "svg") return "";
    (function walk(el) {
      [...el.children].forEach((c) => { if (!SVG_TAGS.has(c.nodeName)) c.remove(); else walk(c); });
      [...el.attributes].forEach((a) => { if (!SVG_ATTRS.test(a.name) || /javascript:/i.test(a.value)) el.removeAttribute(a.name); });
    })(root);
    return new XMLSerializer().serializeToString(root);
  }

  // Canonical JSON (matches Python json.dumps(sort_keys=True, separators=(",",":"), ensure_ascii=False)).
  function canon(v) {
    if (Array.isArray(v)) return "[" + v.map(canon).join(",") + "]";
    if (v && typeof v === "object") return "{" + Object.keys(v).sort().map((k) => JSON.stringify(k) + ":" + canon(v[k])).join(",") + "}";
    return JSON.stringify(v);
  }
  async function sha256Hex(text) {
    if (!(window.crypto && crypto.subtle)) return null;
    const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
    return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("");
  }
  // SHA-256 of what a reviewer reads (must match lesson_fingerprint in vidya/apply_verification.py)
  async function lessonFingerprint(s) {
    const keep = {}; for (const k of ["id", "title", "body", "easy", "deep", "example", "facts", "glossary", "items", "story"]) keep[k] = s[k] === undefined ? null : s[k];
    return sha256Hex(canon(keep));
  }
  async function fingerprintLessons() {
    const all = Object.values(S.packs).filter((p) => p.requires_verification);
    const tag = (s, k, v) => { if (s[k] === undefined) Object.defineProperty(s, k, { value: v, enumerable: false, writable: true }); };
    for (const p of all.filter((x) => !x.translation)) for (const s of p.skills) { if (!s._fp) tag(s, "_fp", await lessonFingerprint(s)); tag(s, "_src", p.id); }
    // a facts approval of the English lesson also covers its translations (same facts; same rule as vidya/apply_verification.py)
    for (const p of all.filter((x) => x.translation)) { const src = S.packs[p.translation.source_pack];
      for (const s of p.skills) { const e = src && src.skills.find((x) => x.id === s.id); if (e && e._fp) { tag(s, "_fp", e._fp); tag(s, "_src", src.id); } } }
  }
  async function verifyPack(p) {
    if (p.format !== "vidya-pack/1" || !Array.isArray(p.skills) || !Array.isArray(p.facts)) return "invalid";
    const h = await sha256Hex(canon({ skills: p.skills, facts: p.facts }));
    if (h === null) return "unchecked";
    return h === p.content_sha256 ? "verified" : "tampered";
  }

  // ------------------------------------------------------------------ mascot, celebrations, stars
  const vidi = (mood = "happy", size = 72) => `<img src="img/vidi-${mood}.svg" width="${size}" height="${size}" alt="" class="vidi">`;
  function bubble(text, mood = "happy") {
    return `<div class="mascot-row">${vidi(mood)}<div class="bubble" role="note">${esc(text)}</div></div>`;
  }
  function confetti() {
    if (S.prefs.calm || S.prefs.theme === "saver" || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const box = document.createElement("div"); box.className = "confetti"; box.setAttribute("aria-hidden", "true");
    const cols = ["#1f4fa8", "#e8892b", "#1e9e6a", "#c43d5b", "#ffd400", "#7a52c7"];
    for (let i = 0; i < 40; i++) {
      const c = document.createElement("i");
      c.style.left = Math.random() * 100 + "vw"; c.style.background = cols[i % cols.length];
      c.style.animationDelay = Math.random() * 0.3 + "s"; c.style.transform = `rotate(${Math.random() * 360}deg)`;
      box.appendChild(c);
    }
    document.body.appendChild(box); setTimeout(() => box.remove(), 1800);
  }
  // A short message that never blocks the screen (and is never shown while the app is disguised as a calculator).
  function toast(msg, ms = 7000) {
    if ($("#topbar").hidden) return;
    document.querySelectorAll(".toast").forEach((x) => x.remove());
    const d = document.createElement("div"); d.className = "toast"; d.setAttribute("role", "status"); d.textContent = T(msg);
    const x = document.createElement("button"); x.className = "toast-x"; x.setAttribute("aria-label", T("Close")); x.textContent = "✕"; x.onclick = () => d.remove(); d.appendChild(x);
    document.body.appendChild(d); say(msg); setTimeout(() => d.remove(), ms);
  }
  // Fix F6: if the browser refuses to store progress, say so once and carry on; and never leave a learner on a frozen screen.
  window.addEventListener("vidya-storage-failed", () => setTimeout(() => toast("This browser window cannot save your progress. You can keep learning, and your progress stays until you close this page.", 12000), 400));
  let lastOops = 0;
  const oops = (e) => { console.error("Vidya Open error", e && (e.reason || e.error || e.message)); if (Date.now() - lastOops < 30000) return; lastOops = Date.now(); toast("Something went wrong on this screen. Tap the home button to carry on."); };
  window.addEventListener("unhandledrejection", oops); window.addEventListener("error", oops);
  // ------------------------------------------------------------------ updates the learner controls (decision D28)
  // Returns a short sentence for the Settings screen. Shows the "Update available" card when there is one.
  async function checkForUpdate(manual) {
    const U = window.VidyaUpdate, r = await U.check();
    if (r.state !== "offline" && r.state !== "unsupported") { S.prefs.updateChecked = Date.now(); Store.savePrefs(S.prefs); }
    if (r.state === "available") { updateCard(r.manifest, r.signed); return "An update is available."; }
    return { none: "You have the newest version.", offline: "No internet right now. Try again later.", unsupported: "Updates work when the app is opened from a website and saved for offline use.",
      refused: "An update was found but it failed the safety check, so it was not used." }[r.state];
  }
  function updateCard(m, signed) {
    if ($("#topbar").hidden) return;                                  // never while disguised as a calculator
    document.querySelectorAll(".sheet-wrap").forEach((x) => x.remove());
    const d = document.createElement("div"); d.className = "sheet-wrap"; d.setAttribute("role", "dialog"); d.setAttribute("aria-modal", "true"); d.setAttribute("aria-labelledby", "updtitle");
    d.innerHTML = `<div class="sheet"><h2 id="updtitle">${esc(T("Update available"))}</h2>
      <p class="muted" data-notr>${esc(m.version)}${m.built ? " · " + esc(m.built) : ""}</p>
      ${(m.notes || []).length ? `<p><b>${esc(T("What is new"))}</b></p><ul>${m.notes.slice(0, 8).map((n) => `<li>${esc(n)}</li>`).join("")}</ul>` : ""}
      <p class="muted">${esc(T(signed ? "This update is signed by the project and every file is checked before it is used." : "Every file is checked against its fingerprint before it is used."))} ${esc(T("Your progress stays on this device."))}</p>
      <div class="bar" hidden id="updbar"><i style="inline-size:0%"></i></div><p class="muted" id="updstat" role="status"></p>
      <div class="row"><button id="updyes">${esc(T("Update"))}</button><button class="ghost" id="updlater">${esc(T("Later"))}</button></div></div>`;
    document.body.appendChild(d); d.querySelector("#updyes").focus();
    d.querySelector("#updlater").onclick = () => d.remove();
    d.querySelector("#updyes").onclick = async () => {
      d.querySelector("#updyes").disabled = true; d.querySelector("#updlater").disabled = true; d.querySelector("#updbar").hidden = false;
      const r = await window.VidyaUpdate.apply(m, (a, b) => { d.querySelector("#updbar i").style.inlineSize = Math.round((100 * a) / b) + "%"; });
      if (r.ok) { d.querySelector("#updstat").textContent = T("Updated. Opening the new version…"); setTimeout(() => location.reload(), 700); }
      else { d.querySelector("#updstat").textContent = T("The update was not used, and nothing was changed.") + " " + r.why; d.querySelector("#updlater").disabled = false; d.querySelector("#updlater").textContent = T("Close"); }
    };
  }
  function badgeModal(title, text) {
    const d = document.createElement("div"); d.className = "modal"; d.setAttribute("role", "dialog"); d.setAttribute("aria-modal", "true");
    d.innerHTML = `<div class="modal-card">${vidi("cheer", 120)}<h2>${esc(title)}</h2><p>${esc(text)}</p><button id="mclose">Yay! Continue</button></div>`;
    document.body.appendChild(d); confetti(); d.querySelector("#mclose").focus();
    d.querySelector("#mclose").onclick = () => d.remove();
  }
  // Tap-to-count: tapping a picture object numbers it and says the number aloud.
  function enableTapToCount(root, lang) {
    const svg = root.querySelector(".pic svg"); if (!svg) return;
    const objs = [...svg.querySelectorAll(".obj")]; if (!objs.length) return;
    svg.setAttribute("role", "group");  // contains buttons, so it must not be a single image
    let n = 0;
    objs.forEach((o) => {
      o.style.cursor = "pointer"; o.setAttribute("tabindex", "0"); o.setAttribute("role", "button"); o.setAttribute("aria-label", "count this one");
      const tap = () => {
        if (o.dataset.counted) return; o.dataset.counted = "1"; n++;
        const b = o.getBBox(), t = document.createElementNS("http://www.w3.org/2000/svg", "text");
        t.setAttribute("x", b.x + b.width / 2); t.setAttribute("y", b.y + b.height / 2 + 6); t.setAttribute("text-anchor", "middle");
        t.setAttribute("font-size", "16"); t.setAttribute("font-weight", "bold"); t.setAttribute("fill", "#fff"); t.setAttribute("stroke", "#14306b"); t.setAttribute("stroke-width", "0.8");
        t.textContent = n; o.appendChild(t); speak(String(n), lang);  // inside the group, so the number sits on the object
      };
      o.addEventListener("click", tap); o.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); tap(); } });
    });
  }

  // ------------------------------------------------------------------ data
  async function getJSON(url) { const r = await fetch(url); if (!r.ok) throw new Error(url); return r.json(); }
  const tickLoad = () => { S.loading.done++; const b = $("#loadbar"); if (b) b.style.inlineSize = Math.min(100, Math.round((100 * S.loading.done) / Math.max(1, S.loading.total))) + "%"; };
  async function loadPacks() {
    let builtIn = ["maths-en"];
    try { builtIn = await getJSON("data/packs.json"); } catch (e) { /* fall back to maths only */ }
    const ids = [...builtIn, ...(S.prefs.importedPacks || [])];
    S.loading = { done: 0, total: ids.length };
    const tick = tickLoad;
    const loadOne = async (id) => {                                  // all packs are fetched at the same time, not one after another
      try {
        let p;
        if (builtIn.includes(id)) p = await getJSON(`packs/${id}.json`);
        else { const c = await caches.open("vo-packs"); const r = await c.match(`imported/${id}.json`); if (!r) return null; p = await r.json(); }
        p._integrity = await verifyPack(p);
        return p._integrity === "tampered" || p._integrity === "invalid" ? null : p;
      } catch (e) { console.warn("pack load failed", id, e); return null; } finally { tick(); }
    };
    const idx = getJSON("data/packs_index.json").catch(() => []);
    const put = (p) => { if (p) S.packs[p.id] = p; return p; };
    // The first pack (maths, where every learner starts) is fetched ALONE, then the home screen can open; the other
    // subjects follow behind it. Fetching all 19 at once shares a slow line between them, so the one pack the learner
    // needs first arrives last: the home screen took 7.3 s that way and about 2 s this way (simulated cheap phone, 50 kB/s).
    await Promise.all([loadOne(ids[0]).then(put), idx.then((i) => { S.packIndex = i; })]);
    await fingerprintLessons();
    S.packsFirstDone();                                               // the home screen may open now
    // D71: an added pack in which every lesson still waits for the fact check is of use only to a reviewer. A learner's
    // device does not fetch it at start (these packs were 63% of what a first visit downloaded). It is fetched when reviewer
    // mode is on, when the review list is opened, or when this device holds an approval of one of its lessons.
    const approvedHere = new Set(Object.values((Store.data && Store.data.reviews) || {}).map((r) => r && r.pack));
    S.waitingPacks = S.prefs.reviewer ? [] : ids.slice(1).filter((id) => waitsOnly(id) && !approvedHere.has(id));
    for (let i = 0; i < S.waitingPacks.length; i++) tick();
    await Promise.all(ids.slice(1).filter((id) => !S.waitingPacks.includes(id)).map((id) => loadOne(id).then(put)));
    if (S.prefs.reviewer) S.waitingPacks = ids.slice(1).filter((id) => waitsOnly(id) && !S.packs[id]);   // a reviewer's start without a connection and without copies: asked for again, and said, when the review list is opened
    S.packOrder = ids; orderPacks();
    await fingerprintLessons();
    await loadLanguagePacks(S.prefs.lang);
    await loadApprovedTopicPacks();
    // D71: a device that used reviewer mode keeps its copies of these packs. Copies that no reviewer fetched (the app saved
    // them on every device from 18 to 25 Dec 2026) are removed once, so that they are not carried from update to update.
    // Done last, so that no lesson waits for it; a fetch for a reviewer starts only after this function has ended.
    if (S.prefs.reviewer && !S.prefs.reviewerPacks && ids.slice(1).some(waitsOnly)) { notePref("reviewerPacks"); }
    if (S.waitingPacks.length && !S.prefs.reviewerPacks && !S.prefs.waitingDropped) await dropUnusedCopies(S.waitingPacks);
  }
  // D71: the packs left out at start. Fetched together, checked like every pack, then kept on the device by the service worker.
  const waitsOnly = (id) => (S.packIndex || []).some((x) => x.id === id && x.added && !x.lessons_shown);
  const waitingLeft = (code) => (S.prefs.lang !== "eng" ? [] : (S.packIndex || []).filter((x) => x.added && x.language === "eng" && !S.packs[x.id] && (S.waitingPacks || []).includes(x.id) && x.fields.some((f) => f.startsWith(code || ""))));
  // The packs arrive in any order. They are kept in the order of the list, so that subject tiles do not change places from one start to the next.
  const orderPacks = () => { const ids = S.packOrder || [], all = Object.entries(S.packs), first = ids.filter((id) => S.packs[id]).map((id) => [id, S.packs[id]]);
    for (const [k] of all) delete S.packs[k];
    for (const [k, v] of [...first, ...all.filter(([k]) => !ids.includes(k))]) S.packs[k] = v; };
  // These two notes are written by the app itself, not by a choice on the settings page. Only the one key is written into the
  // stored settings as they are now, so that a setting changed elsewhere in the same moment (another tab) is not overwritten.
  const notePref = (k) => { S.prefs[k] = true; const now = Store.prefs(); now[k] = true; Store.savePrefs(now); };
  const dropUnusedCopies = async (ids) => {
    try {
      if (!window.caches) return;
      for (const k of await caches.keys()) {
        if (!k.startsWith("vidya-v-") || k.startsWith("vidya-v-next-")) continue;
        const c = await caches.open(k);
        for (const id of ids) await c.delete(`packs/${id}.json`, { ignoreSearch: true });
      }
      notePref("waitingDropped");
    } catch (e) { /* the copies stay; nothing depends on their removal */ }
  };
  function loadWaitingPacks(only) {
    const run = async () => {                                       // never fails: a screen that waits for it must always go on
      try {
        if (S.packsReady) await S.packsReady;                         // never beside the packs of the start
        const ids = (S.waitingPacks || []).filter((id) => !S.packs[id] && (!only || only.includes(id)));
        if (!ids.length) return 0;
        S.waitingBusy = true; S.loading = { done: 0, total: ids.length };
        const got = await Promise.all(ids.map(async (id) => {
          try {
            const p = await getJSON(`packs/${id}.json`); p._integrity = await verifyPack(p);
            if (p._integrity === "tampered" || p._integrity === "invalid") return null;
            S.packs[id] = p; return p;
          } catch (e) { console.warn("waiting pack not on this device yet", id); return null; } finally { tickLoad(); }
        }));
        const n = got.filter(Boolean).length;
        if (n) { orderPacks(); S.finder = null; await fingerprintLessons(); }
        if (n && !S.prefs.reviewerPacks) { notePref("reviewerPacks"); }   // this device's copies are a reviewer's: never removed
        return n;
      } catch (e) { console.warn("waiting packs", e); return 0; } finally { S.waitingBusy = false; }
    };
    return (S.waitingLoad = (S.waitingLoad || Promise.resolve()).then(run, run));   // one fetch at a time: a second caller waits for the first
  }
  // A reviewer is told when these packs could not be fetched (offline and never saved); the text is one the app already has in every language.
  const waitingMissing = () => (S.waitingPacks || []).some((id) => !S.packs[id]);
  const tellWaitingMissing = () => { if (waitingMissing() && !S.waitingTold) { S.waitingTold = true; toast("The lesson list could not be loaded. Connect to the internet once and it stays on this device."); } };   // once, until reviewer mode is switched on again
  // Packs in other languages are fetched when that language is chosen, then kept on the device for offline use.
  async function loadLanguagePacks(lang) {
    if (!lang || lang === "eng") return 0;
    let n = 0;
    const got = await Promise.all((S.packIndex || []).filter((x) => x.language === lang && !x.lazy && !S.packs[x.id]).map(async (e) => {
      try {
        const p = await getJSON(`packs/${e.id}.json`);
        p._integrity = await verifyPack(p);
        return p._integrity === "tampered" || p._integrity === "invalid" ? null : p;
      } catch (err) { console.warn("language pack not available offline yet", e.id); return null; }
    }));
    got.forEach((p) => { if (p) { S.packs[p.id] = p; n++; } });
    return n;
  }
  // One topic pack (D69), fetched without a screen of its own. Returns the pack, or null when it cannot be had (offline and never opened here, or a failed safety check).
  async function fetchTopicPack(id) {
    if (S.packs[id]) return S.packs[id];
    if (!/^topics-/.test(id || "") || !(S.packIndex || []).some((x) => x.id === id && x.topics)) return null;
    try {
      const p = await getJSON(`packs/${id}.json`); p._integrity = await verifyPack(p);
      if (p._integrity === "tampered" || p._integrity === "invalid") return null;
      S.packs[id] = p; S.finder = null; return p;
    } catch (e) { return null; }
  }
  // A topic lesson that a named expert approved on this device must stay visible, countable and searchable after a restart,
  // like every approved lesson (D61). Topic packs are not loaded at start, so the ones that hold such an approval are fetched here.
  async function loadApprovedTopicPacks() {
    const ids = [...new Set(Object.values((Store.data && Store.data.reviews) || {}).map((r) => r && r.pack).filter((id) => /^topics-/.test(id || "") && !S.packs[id]))];
    if (!ids.length) return 0;
    const got = (await Promise.all(ids.map(fetchTopicPack))).filter(Boolean).length;
    if (got) await fingerprintLessons();
    return got;
  }
  // Screens that need the lessons wait here; the learner sees a short "getting lessons ready" bar instead of a blank page.
  // The lessons are fetched in the background, but ONLY after the first screen is painted: on a slow link those downloads
  // otherwise take the whole line and the first screen waits for them (measured: 8.9 s against 2.5 s on a simulated cheap phone).
  function startPacks() {
    if (!S.packsReady) {
      S.packsDone = false;
      S.packsFirst = new Promise((go) => { S.packsFirstDone = go; });  // made here, so a screen can wait for it straight away
      S.packsReady = loadPacks().then(() => { S.packsDone = true; }).finally(() => S.packsFirstDone());
    }
    return S.packsReady;
  }
  async function needPacks(all) {
    startPacks();
    const wait = () => { const L = S.loading || { done: 0, total: 1 };
      show(`<div class="card loading" role="status"><p><b>Getting your lessons ready…</b></p><div class="bar"><i id="loadbar" style="inline-size:${Math.min(100, Math.round((100 * L.done) / Math.max(1, L.total)))}%"></i></div><p class="muted">This happens once. After that Vidya Open works with no internet.</p></div>`, "Vidya Open"); };
    if (S.packsDone) {
      if (S.prefs.reviewer && S.waitingBusy) { wait(); await S.waitingLoad; }   // D71: reviewer mode was switched on a moment ago and its packs are still arriving
      return;
    }
    if (!all && S.packsFirst) { await S.packsFirst; return; }         // the home screen needs the first pack and the index, not all 19
    wait();
    await S.packsReady;
  }
  function progressFor(packId) {
    const pid = S.profile.id, P = Store.data.progress;
    P[pid] = P[pid] || {}; P[pid][packId] = P[pid][packId] || {}; return P[pid][packId];
  }
  function skillState(packId, skillId) { const pr = progressFor(packId); return (pr[skillId] = pr[skillId] || { hist: [], mastered: false, box: 0, due: null }); }
  // Mastery uses the luck-chance of the lesson's questions AND of how the last answers were really given (a word bank of 4 = 25% luck).
  const isMastered = (rec, skill, young) => { const g = (rec.g || []).slice(-10); return M.isMastered(rec.hist, Math.max(M.skillGuess(skill, young), g.length ? g.reduce((a, b) => a + b, 0) / g.length : 0)); };
  // A lesson whose facts have not passed the 3-source check is hidden from learners (shown only in reviewer mode).
  // Re-checking is continuous; a lesson not re-checked for 30+ days is flagged "re-check due" (safety net).
  const checkDue = (s) => { const t = Date.parse((s.verification && s.verification.checked_utc) || ""); return !isNaN(t) && Date.now() - t > 30 * 864e5; };
  // An approval made in this app on this device (decision D34): valid only for the exact lesson text that was read.
  // keyed by English pack + lesson, so two subjects with the same lesson id never share an approval (older records keyed by lesson id still count if their pack matches)
  const revKey = (s) => (s._src || "") + ":" + s.id;
  // D61: bumped on every approve, withdraw and import, and part of every cache key, so lists, counts, labels and search are rebuilt at once
  const revBump = () => { S.revVer = (S.revVer || 0) + 1; S.finder = null; };
  const localReview = (s) => { const all = (Store.data && Store.data.reviews) || {}; const r = all[revKey(s)] || (all[s.id] && all[s.id].pack === s._src ? all[s.id] : null); return r && r.lesson_sha256 === s._fp ? r : null; };
  const expertOk = (s) => !!(s.review && s.review.facts === "approved" && reviewOf(s).reviewer) || !!localReview(s);
  // who approved: the shared record first, then an approval made on this device
  const reviewOf = (s) => (s.review && s.review.facts === "approved" && s.review.reviewer ? s.review : localReview(s) ? { ...localReview(s), local: true } : {});
  // Decision D36: a lesson from the England national curriculum body (Oak) is shown on that source's authority, labelled as such.
  const official = (s) => !!(s.verification && /^official-/.test(s.verification.status || ""));
  // how many of an Oak lesson's key points other, unrelated publishers also confirm (never Oak or another UK government site)
  const oakNote = (s) => { const pf = (s.verification.per_fact_other_families || []), k = pf.filter((x) => x > 0).length;
    return !s.verification.facts_checked ? "official source, not yet cross-checked by another publisher"
      : k ? `${k} of ${pf.length} key points also confirmed by other independent publishers` : "official source, no other publisher has confirmed it yet"; };
  const verified = (p, s) => !p.requires_verification || (s.verification && s.verification.status === "verified") || official(s) || expertOk(s);
  const mtLow = (s) => s.translation && !["machine-ok", "reviewed", "english-fallback"].includes(s.translation.status);
  const enFallback = (s) => !!(s.translation && s.translation.status === "english-fallback");
  const vis = (p) => p.skills.filter((s) => (verified(p, s) && !mtLow(s)) || S.prefs.reviewer);
  const mtNote = (p, s) => !p.translation ? "" : enFallback(s) ? `<div class="card notice mtnote" dir="auto"><b>🌐 This lesson is shown in English</b>
      <p class="muted"><span>Its translation did not pass every automatic check yet, so you see the clean English lesson instead of a half-translated one.</span></p></div>` : `<div class="card notice mtnote"><b>${p.translation.reviewed_by_native_speaker ? "🌐 Machine translation · checked by a native speaker" : "🌐 Machine translation · not yet checked by a native speaker"}</b>
      <p class="muted"><span>This text was made by an open translation model and passed automatic checks (numbers kept, meaning kept in a round trip). It can still contain mistakes. Every sentence of this lesson passed the checks; names of terms may stay in English.</span></p>
      <p>${tierBadge(p, s)}</p>${tierParts(s)}
      ${S.packs[p.translation.source_pack] ? `<button class="small ghost" id="toEng">Show this lesson in English</button>` : ""}</div>`;
  const pendingCount = (p) => p.skills.filter((s) => !verified(p, s)).length;
  // D61 translation labels, worked out fresh every time a screen is drawn (never stored): 🟢 built by code from checked words and
  // patterns · 🔵 checked by a native speaker, or passed the language's recorded audit · 🟡 AI-translated, passed every check, audit
  // pending · 🛠️ still being checked (not shown as a lesson in this language yet).
  function tierOf(p, s) {
    if (!p.translation || S.prefs.lang === "eng") return null;
    if (enFallback(s)) return { k: "pending", icon: "🛠️", text: "Translation being checked", short: "Translation being checked", cls: "warn" };
    if (s.translation && s.translation.status === "reviewed") return { k: "reviewed", icon: "🔵", text: "Translation checked by a native speaker", short: "Checked by a native speaker", cls: "ok" };
    const m = (s.translation && s.translation.methods) || {}, total = Object.values(m).reduce((a, b) => a + b, 0), code = m["code-built"] || 0;
    if (total && code === total) return { k: "code", icon: "🟢", text: "Built by code from checked words and patterns", short: "Built by code", cls: "ok" };
    if (p.translation.audit && p.translation.audit.passed) return { k: "audited", icon: "🔵", text: "AI-translated · passed every check and the audit", short: "AI-translated · audited", cls: "ok" };
    return { k: "checks", icon: "🟡", text: "AI-translated · passed every check · audit pending", short: "AI-translated · checked", cls: "" };
  }
  const tierBadge = (p, s, short) => { const t = tierOf(p, s); return t ? `<span class="badge ${t.cls} tier tier-${t.k}" data-tier="${t.k}">${t.icon} <span>${short ? t.short : t.text}</span></span>` : ""; };
  function tierParts(s) {                                            // how the sentences of this lesson were made
    const m = (s.translation && s.translation.methods) || {}, code = m["code-built"] || 0, total = Object.values(m).reduce((a, b) => a + b, 0);
    return total ? `<p class="muted tierparts"><span>🟢 Built by code:</span> <bdi>${code}</bdi> · <span>🟡 AI-translated and checked:</span> <bdi>${total - code}</bdi></p>` : "";
  }
  function nextSkill(pack) {
    const shown = new Set(vis(pack).map((x) => x.id));
    const done = (id) => skillState(pack.id, id).mastered || skillState(pack.id, id).placed || !shown.has(id);
    return vis(pack).find((s) => !skillState(pack.id, s.id).mastered && (s.prereq || []).every(done) && s.items.length) || null;
  }
  function dueReviews(pack) {
    const now = Date.now();
    return vis(pack).filter((s) => { const r = skillState(pack.id, s.id); return r.mastered && r.due && r.due <= now; });
  }
  function testsFor() { const P = Store.data.progress; P[S.profile.id] = P[S.profile.id] || {}; return (P[S.profile.id].__tests = P[S.profile.id].__tests || {}); }

  // ------------------------------------------------------------------ boot & safety
  async function boot() {
    applyPrefs();
    try { S.isced = await getJSON("data/isced.json"); } catch (e) { S.isced = []; }
    if (S.prefs.safety?.on) return lockToCalculator();
    await Store.unlock(null);
    await start();
  }
  async function start() {
    S.locked = false; $("#topbar").hidden = false;
    S.packsDone = false; S.packsReady = null;
    S.qualityReady = getJSON("data/language_quality.json").then((q) => q.languages).catch(() => ({}));
    if (S.firstLang) await phoneLanguage();
    await applyLanguage();
    viewProfiles();                                                  // the first screen does not wait for the lessons
    requestAnimationFrame(() => setTimeout(startPacks, 0));          // ...and the lesson downloads do not compete with it
  }
  function NAV_reset() { try { if (typeof NAV !== "undefined") { NAV.stack.length = 0; NAV.at = -1; } } catch (e) { /* not ready yet */ } }
  function lockToCalculator() {
    S.locked = true; NAV_reset();
    $("#topbar").hidden = true; $("#nav").hidden = true; document.body.classList.remove("has-nav");
    Store.data = { profiles: [], progress: {} }; Store.key = null; S.profile = null;
    window.VidyaCalc.renderCalculator(main, async (pin) => {
      const ok = await Store.unlock(pin);
      if (ok) { await start(); return true; }
      return false;
    });
  }
  function quickHide() {
    try { speechSynthesis.cancel(); } catch (e) { /* ignore */ }
    if (S.prefs.safety?.on) return lockToCalculator();
    S.locked = true; S.profile = null; $("#topbar").hidden = true; $("#nav").hidden = true; document.body.classList.remove("has-nav");
    main.innerHTML = `<div class="card" style="margin-top:30vh;text-align:center"><button id="back" class="ghost">•</button></div>`;
    document.title = "New tab";
    $("#back").onclick = () => { S.locked = false; $("#topbar").hidden = false; viewProfiles(); };
  }
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape") return;
    const now = Date.now(); if (now - S.escAt < 800) quickHide(); S.escAt = now;
  });
  $("#btn-hide").onclick = quickHide;
  const hush = () => { try { speechSynthesis.cancel(); } catch (e) { /* no speech here */ } };      // reading aloud ends when the learner goes to another part of the app
  $("#btn-home").onclick = () => (hush(), S.profile ? viewHome() : viewProfiles());
  $("#btn-settings").onclick = () => viewSettings();
  $("#btn-theme").onclick = () => {                              // light -> dark -> follow the device
    const order = ["auto", "light", "dark", "saver"], cur = S.prefs.theme || "auto";
    S.prefs.theme = order[(order.indexOf(cur) + 1) % 4]; Store.savePrefs(S.prefs); applyPrefs();
    const msg = { auto: "Colours follow this device", light: "Light colours", dark: "Dark colours", saver: "Battery saver: black screen, no moving effects" }[S.prefs.theme]; say(msg); toast(msg, 2500);
  };
  document.querySelectorAll("#nav [data-nav]").forEach((b) => (b.onclick = () => {
    hush();
    if (!S.profile) return viewProfiles();
    S.nav = b.dataset.nav;
    ({ home: viewHome, langs: openCourse, practice: () => mixedPractice(), cards: viewFlashcards, certs: viewCertificates, settings: viewSettings })[b.dataset.nav]();
  }));
  document.addEventListener("keydown", (e) => {                  // "/" jumps to search, like many apps
    if (e.key !== "/" || /^(INPUT|TEXTAREA|SELECT)$/.test((document.activeElement || {}).tagName || "") || !S.profile) return;
    e.preventDefault(); const q = $("#find"); if (q) q.focus(); else viewHome().then(() => $("#find") && $("#find").focus());
  });

  // ------------------------------------------------------------------ profiles
  const EMOJI = ["🦁", "🐯", "🐼", "🦊", "🐢", "🦉", "🐬", "🌻", "⭐", "🚀"];
  function viewProfiles() {
    S.profile = null;
    const ps = Store.data.profiles;
    show(`<h2>Who is learning?</h2>
      <div class="grid">${ps.map((p) => `<button class="tile" data-p="${p.id}"><div style="font-size:2rem">${p.emoji}</div><b>${esc(p.name)}</b><div class="muted">${esc(p.age)}</div></button>`).join("")}
      <button class="tile" id="add"><div style="font-size:2rem">＋</div><b>Add a learner</b></button></div>
      <div class="row" style="margin-top:14px"><button class="ghost" id="teacher">👩‍🏫 Parent / teacher view</button><button class="ghost" id="about">ℹ️ About Vidya Open</button></div>
      <p class="muted">Everything stays on this device. No account, no internet needed.${Store.encrypted ? " Progress is encrypted." : ""}</p>
      ${S.prefs.langAuto && S.prefs.lang !== "eng" ? `<p class="muted"><span>Language chosen from your phone's settings:</span> <b data-notr>${esc(langName(S.prefs.lang))}</b> <button class="linkish" id="chlang">Change language</button></p>` : ""}
      ${ps.length ? "" : `<p class="muted first-promise">Made for learning, never against learners: no adverts, no tracking, never a charge. <button class="linkish" id="promise">Read our promise</button></p>`}`, "Vidya Open");
    main.querySelectorAll("[data-p]").forEach((b) => (b.onclick = () => { S.profile = ps.find((p) => p.id === b.dataset.p); viewHome(); }));
    $("#add").onclick = viewAddProfile; $("#teacher").onclick = viewTeacher; $("#about").onclick = viewAbout;
    if ($("#chlang")) $("#chlang").onclick = () => viewLanguages();
    if ($("#promise")) $("#promise").onclick = () => { viewAbout(); setTimeout(() => { const c = $("#charter"); if (c) c.scrollIntoView({ block: "start" }); }, 50); };
  }
  function viewAddProfile() {
    show(`<h2>Add a learner</h2><div class="card">
      <label>Name or nickname<input id="nm" maxlength="30" autocomplete="off"></label>
      <label>Age group<select id="age">${["0–5", "6–10", "11–14", "15–18", "Adult"].map((a) => `<option value="${a}">${a}</option>`).join("")}</select></label>
      <p>Picture</p><div class="row">${EMOJI.map((e, i) => `<button class="ghost em" data-e="${e}" aria-pressed="${i === 0}">${e}</button>`).join("")}</div>
      <div class="row" style="margin-top:12px"><button id="save">Save</button><button class="ghost" id="cancel">Cancel</button></div></div>`, "Add a learner");
    let emoji = EMOJI[0];
    main.querySelectorAll(".em").forEach((b) => (b.onclick = () => { emoji = b.dataset.e; main.querySelectorAll(".em").forEach((x) => x.setAttribute("aria-pressed", x === b)); }));
    $("#cancel").onclick = viewProfiles;
    $("#save").onclick = async () => {
      const name = $("#nm").value.trim() || "Learner";
      const p = { id: "p" + Date.now().toString(36), name, age: $("#age").value, emoji, created: Date.now() };
      Store.data.profiles.push(p); await Store.save(); S.profile = p; viewHome();
    };
  }
  const isYoung = () => S.profile && S.profile.age === "0–5";
  // Children's safeguard: for age groups that can include under-13s, the generative AI tutor stays off unless a grown-up
  // (parent, guardian or teacher) has switched it on for this device. Lessons, quizzes and tests never need it.
  const mayBeUnder13 = () => !S.profile || ["0–5", "6–10", "11–14"].includes(S.profile.age);
  const aiAllowed = () => !!S.llm && (!mayBeUnder13() || S.prefs.aiGrownUpOk === true);

  // ------------------------------------------------------------------ home: language + subjects
  function langName(code) { if (code === "eng") return "English"; if (code === S.prefs.lang && S.prefs.langName) return S.prefs.langName; const l = S.languages.find((x) => x.code === code); return l ? l.name : code; }
  // B1: on the very first start, use the phone's language if the app has it; a choice the learner makes later always wins.
  async function phoneLanguage() {
    S.firstLang = false;
    const tags = (navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || ""]).map((x) => String(x).toLowerCase());
    if (!tags[0] || tags[0].startsWith("en")) return;                  // the phone prefers English: nothing to load before the first screen
    try {
      const [have, loc] = await Promise.all([getJSON("data/ui/index.json"), getJSON("data/locales.json")]);
      const byTag = {}; Object.entries(loc.languages || {}).forEach(([iso, v]) => { if (v.t && have.includes(iso)) byTag[v.t.toLowerCase()] = iso; });
      for (const t of tags) {
        const iso = byTag[t] || byTag[t.split("-")[0]];
        if (t.startsWith("en")) break;                                  // the phone prefers English: stay in English
        if (iso) { S.prefs.lang = iso; S.prefs.langAuto = true; Store.savePrefs(S.prefs); await rememberLanguage(); break; }
      }
    } catch (e) { /* offline first start without the files: stay in English */ }
  }
  // The full list of languages (living and constructed, ISO 639-3) is only fetched when it is needed: the name and direction of the chosen language are kept in the settings.
  async function rememberLanguage() {
    const c = S.prefs.lang; if (c === "eng" || (S.prefs.langFor === c && S.prefs.langDir)) return;
    await ensureLanguages(); const l = S.languages.find((x) => x.code === c);
    S.prefs.langFor = c; S.prefs.langName = l ? l.name : c; S.prefs.langDir = l ? l.dir || "ltr" : "ltr"; Store.savePrefs(S.prefs);
  }
  async function ensureLanguages() { if (!S.languages.length) { try { S.languages = await getJSON("data/languages.json"); } catch (e) { S.languages = [{ code: "eng", name: "English", dir: "ltr" }]; } } }
  // Honest quality card for the chosen language (decision D32): the counts themselves, no star rating.
  function qualityCard(lang) {
    const q = S.quality && S.quality[lang]; if (!q) return "";
    const pct = (a, b) => (b ? Math.round((100 * a) / b) : 0), row = (label, a, b) => `<div class="q-row"><div class="tv-top"><span>${label}</span><b dir="ltr">${a} / ${b}</b></div><div class="tv-bar" role="progressbar" aria-valuemin="0" aria-valuemax="${b}" aria-valuenow="${a}" aria-label="${label}"><i style="inline-size:${pct(a, b)}%"></i></div></div>`;
    return `<details class="card quality"><summary><b>How good is this language in Vidya Open?</b> <span class="badge ${q.reviewed_by ? "ok" : "warn"}">${q.reviewed_by ? "✓ Checked by a native speaker" : "Not yet checked by a native speaker"}</span></summary>
      ${row("Lessons offered", q.lessons_offered, q.lessons)}${row("Sentences that passed the automatic checks", q.sentences_ok, q.sentences)}${row("Menu and button texts translated", q.menus_translated, q.menus)}
      <p class="muted"><span>Translated by an open machine-translation model and checked by code. A lesson is offered only if every sentence in it passed; the rest stay in English.</span>${q.reviewed_by ? "" : " <span>No native speaker has checked it yet. If you speak this language well, you can help.</span>"}</p></details>`;
  }
  async function viewHome() {
    await rememberLanguage(); await needPacks();
    const painting = ++S.homePaint;                                   // only the newest home screen may redraw itself
    if (!S.quality) S.quality = await S.qualityReady;                // fetched at startup: asking for it here would queue behind the lesson downloads
    const lang = S.prefs.lang;
    const packs = Object.values(S.packs);
    const inLang = packs.filter((p) => p.language === lang);
    const broad = [...new Map(S.isced.map((f) => [f.broad, f.broad_name])).entries()];
    const reviews = packs.flatMap((p) => dueReviews(p).map((s) => ({ p, s })));
    const last = S.profile.resume && S.packs[S.profile.resume.p] && S.packs[S.profile.resume.p].skills.find((x) => x.id === S.profile.resume.s);
    show(`<div class="row"><h2 class="grow"><span>Hello</span> <span data-notr>${esc(S.profile.name)} ${S.profile.emoji}</span></h2><button class="ghost small" id="switch">👥 Switch learner</button></div>
      <div class="home-top">${starsCard()}
      ${last ? `<div class="card continue"><div class="muted">Continue where you left off</div><b>${esc(last.title)}</b><div class="row"><button id="cont">▶ Continue</button></div></div>` : ""}</div>
      <button class="card lc-promo" id="langcourse"><span class="lc-icon">🌍</span><span><b>Learn a language</b><br><span class="muted">Choose the language you speak and the one you want to learn</span></span></button>
      <form class="card searchbar" id="findform" role="search"><input id="find" type="search" class="grow" placeholder="Search lessons" aria-label="Search lessons" autocomplete="off"><button class="small">Search</button></form>
      <div class="chips fpills"><button type="button" class="chip pill" id="filters" title="Filter lessons and make a test">🎛️ Filter &amp; test</button>${(S.prefs.savedFilters || []).slice(0, 3).map((x, i) => `<button type="button" class="chip" data-hsf="${i}">⭐ ${esc(x.name)}</button>`).join("")}${S.prefs.lastFilter && Object.values(S.prefs.lastFilter).some((v) => Array.isArray(v) ? v.length : v && v !== "best") ? '<button type="button" class="chip" id="lastf">↩ Last filter</button>' : ""}${mistakesDue().length ? `<button type="button" class="chip pill" id="retrym">${mistakesDue().length === 1 ? "🔁 1 mistake to retry today" : mistakesDue().length <= RETRY_MAX ? `🔁 ${mistakesDue().length} mistakes to retry today` : `🔁 Retry ${RETRY_MAX} mistakes today (the rest can wait)`}</button>` : ""}</div>
      <div class="card row"><div class="grow"><div class="muted">Learning language</div><b>${esc(langName(lang))}</b></div><button class="ghost small" id="lang">Change</button></div>
      ${qualityCard(lang)}
      ${reviews.length ? `<div class="card"><b>🔁 Time to review</b><div class="row">${reviews.slice(0, 4).map((r) => `<button class="small" data-rev="${r.p.id}|${r.s.id}">${esc(r.s.title)}</button>`).join("")}</div></div>` : ""}
      ${inLang.length ? "" : `<div class="card"><b>No lesson packs in ${esc(langName(lang))} yet.</b><p class="muted">Vidya Open is built for every language. Packs in this language can be added by translators and teachers. Meanwhile you can learn with the English packs.</p><button class="small" id="useEng">Show English packs</button></div>`}
      <div class="row"><button class="small" id="flash">🧠 Flashcards</button><button class="small" id="mixed">🔀 Mixed practice</button><button class="small ghost" id="certs">🎓 My certificates</button></div>
      ${S.packsDone ? "" : '<p class="muted" id="more-coming">More subjects are still arriving. They appear here as they finish; you can start now.</p>'}
      <h3>Subjects</h3>
      <div class="grid">${broad.map(([code, name]) => {
        const ps = (inLang.length ? inLang : []).filter((p) => p.isced_fields.some((f) => f.startsWith(code)));
        const shown = ps.reduce((a, p) => a + vis(p).length, 0), waiting = ps.reduce((a, p) => a + pendingCount(p), 0);
        const lz = lang === "eng" ? lazyIn(code).filter((x) => !S.packs[x.id]) : [], lzn = lz.reduce((a, x) => a + x.lessons, 0);
        const tp = lang === "eng" ? topicsIn(code).filter((x) => !S.packs[x.id]) : [];   // topic packs not opened yet: counted from the index (D69)
        const tShown = tp.reduce((a, x) => a + (S.prefs.reviewer ? x.lessons : x.lessons_shown), 0);
        const tWait = [...tp, ...waitingLeft(code)].reduce((a, x) => a + x.lessons - x.lessons_shown, 0);   // D71: also the added packs left out at start
        const names = [...new Set(ps.map((p) => esc(p.title.split(":")[0])))].join(", ");
        return `<button class="tile ${ps.length || lz.length || tShown ? "" : "locked"}" data-broad="${code}"><b>${esc(name)}</b><div class="muted">${ps.length ? `<span>${names}</span> <span>· ${shown + tShown} lessons</span>` : tShown ? `<span>${tShown} lessons</span>` : lz.length ? "" : "Topics mapped · packs coming"}${(waiting + tWait) && !S.prefs.reviewer ? ` <span>· ⏳ ${waiting + tWait} awaiting check</span>` : ""}${lz.length ? `${ps.length || tShown || tWait ? " · " : ""}🇬🇧 ${lzn} England-curriculum lessons` : ""}</div></button>`;
      }).join("")}</div>
      <div class="row" style="margin-top:14px"><label class="btn ghost" style="display:inline-block">📦 Add a lesson pack (from file or SD card)<input type="file" id="imp" accept=".json,application/json" hidden></label></div>`, "Home", "home");
    // the other subjects are still downloading: redraw this screen once, when they are all in
    if (!S.packsDone && S.packsReady) S.packsReady.then(() => { if (painting === S.homePaint && $("#more-coming")) viewHome(); });
    $("#langcourse").onclick = openCourse;
    if ($("#cont")) $("#cont").onclick = () => viewLesson(S.profile.resume.p, S.profile.resume.s);
    $("#findform").onsubmit = (e) => { e.preventDefault(); const q = $("#find").value.trim(); if (q) viewSearch(q); };
    $("#filters").onclick = () => viewFinder(); if ($("#lastf")) $("#lastf").onclick = () => viewFinder(S.prefs.lastFilter);
    if ($("#retrym")) $("#retrym").onclick = () => retryMistakes();
    main.querySelectorAll("[data-hsf]").forEach((b) => (b.onclick = () => viewFinder(S.prefs.savedFilters[+b.dataset.hsf].f)));
    $("#lang").onclick = viewLanguages;
    $("#switch").onclick = viewProfiles;
    if ($("#useEng")) $("#useEng").onclick = async () => { S.prefs.lang = "eng"; Store.savePrefs(S.prefs); await applyLanguage(); viewHome(); };
    main.querySelectorAll("[data-rev]").forEach((b) => (b.onclick = () => { const [p, s] = b.dataset.rev.split("|"); viewPractice(p, s, true); }));
    main.querySelectorAll("[data-broad]").forEach((b) => (b.onclick = () => {
      const ps = inLang.filter((p) => p.isced_fields.some((f) => f.startsWith(b.dataset.broad)));
      const lz = S.prefs.lang === "eng" ? lazyIn(b.dataset.broad).filter((x) => !S.packs[x.id]) : [];
      const tp = S.prefs.lang === "eng" ? topicsOffered(b.dataset.broad).filter((x) => !S.packs[x.id]) : [];
      const wl = S.prefs.reviewer ? [] : waitingLeft(b.dataset.broad);   // D71: the chooser says how many lessons of the area wait in a pack that was left out
      if (ps.length === 1 && !lz.length && !tp.length && !wl.length) viewSubject(ps[0].id); else if (ps.length || lz.length || tp.length) viewPackChooser(ps, b.dataset.broad); else viewFieldInfo(b.dataset.broad);
    }));
    $("#flash").onclick = viewFlashcards; $("#mixed").onclick = () => mixedPractice(); $("#certs").onclick = viewCertificates;
    $("#imp").onchange = importPack;
  }
  // ---- gentle motivation (decision D30): a small daily goal and a break reminder. No streaks to lose, no guilt, no adverts.
  const today = () => new Date().toISOString().slice(0, 10);
  const goalSize = () => (S.profile && S.profile.goal === 0 ? 0 : (S.profile && S.profile.goal) || 5);
  const dayCount = () => (S.profile && S.profile.day && S.profile.day.date === today() ? S.profile.day.n : 0);
  function countForGoal() {                                          // called after a correct first-try answer
    const g = goalSize(); if (!S.profile) return;
    const n = dayCount() + 1; S.profile.day = { date: today(), n };
    if (g && n === g) setTimeout(() => toast("🎯 You reached today's goal. Well done! You can stop here or keep going.", 6000), 900);
  }
  function goalHtml() {
    const g = goalSize(); if (!g) return "";
    const n = Math.min(dayCount(), g), pct = Math.round((100 * n) / g);
    return `<div class="goal" aria-label="Today's goal"><div class="goal-top"><span>🎯 Today's goal</span><b dir="ltr">${n} / ${g}</b></div><div class="tv-bar" role="progressbar" aria-valuemin="0" aria-valuemax="${g}" aria-valuenow="${n}" aria-label="Today's goal"><i style="inline-size:${pct}%"></i></div>
      <div class="muted small-print">${n >= g ? "Goal reached. See you tomorrow, or carry on if you like!" : "Correct answers today. A little every day is best."}</div></div>`;
  }
  const BREAK_MS = 25 * 60 * 1000; let activeSince = Date.now(), lastActive = Date.now();
  function noteActivity() {                                           // 25 minutes of steady use -> one kind reminder (never in a test)
    const now = Date.now(); if (now - lastActive > 5 * 60 * 1000) activeSince = now; lastActive = now;
    if (S.prefs.breaks !== false && now - activeSince >= BREAK_MS && !S.inTest) { activeSince = now; toast("⏰ You have been learning for 25 minutes. A short break helps you remember more.", 9000); }
  }
  function starsCard() {
    const stars = S.profile.stars || 0, badges = [];
    Object.values(S.packs).forEach((p) => [...new Set(p.skills.map((x) => x.level))].forEach((L) => {
      const sk = p.skills.filter((x) => x.level === L && x.items.length);
      if (sk.length && sk.every((x) => skillState(p.id, x.id).mastered)) badges.push(`🏅 ${LEVELS[L].split(" (")[0]}`);
    }));
    return `<div class="card stars-card">${vidi(stars ? "wink" : "happy", 56)}<div class="grow"><div class="stars-n">${stars === 1 ? "⭐ 1 star" : `⭐ ${stars} stars`}</div>
      <div class="muted">${badges.length ? badges.map(esc).join(" · ") : "Earn a star for every correct answer. Finish a whole level to win a medal!"}</div>${goalHtml()}</div></div>`;
  }
  // England-curriculum courses (decision D35): listed from the index, downloaded and checked only when opened.
  const lazyIn = (code) => (S.packIndex || []).filter((x) => x.lazy && !x.topics && x.language === "eng" && x.fields.some((f) => f.startsWith(code)));
  // Lessons for open-curriculum topics (decision D69): one pack for each subject and level, listed from the index and downloaded
  // only when opened. A learner is offered a pack when it holds a lesson that passed the 3-source check, or when it was opened
  // on this device before (a teacher may have approved lessons in it); reviewer mode lists every pack.
  const topicsIn = (code) => (S.packIndex || []).filter((x) => x.topics && x.language === "eng" && x.fields.some((f) => f.startsWith(code)));
  const topicsOffered = (code) => topicsIn(code).filter((x) => S.prefs.reviewer || x.lessons_shown > 0 || S.packs[x.id] || (S.prefs.topicsOpened || []).includes(x.id));
  const mb = (b) => (b >= 1e6 ? `${(b / 1e6).toFixed(1)} MB` : `${Math.round(b / 1e3)} kB`);
  // Has this course already been downloaded once? Then it is in the offline store and needs no internet again.
  async function isSaved(id) {
    if (S.packs[id]) return true;
    try { const c = await caches.open("vidya-meta"); const cur = await c.match("current"); if (!cur) return false;
      const k = await caches.open("vidya-v-" + (await cur.text()));
      return !!(await k.match(new URL(`packs/${id}.json`, location.href).href, { ignoreSearch: true })); } catch (e) { return false; }
  }
  async function markSaved() {                                        // fills in "saved on this device" after the screen is drawn
    for (const b of main.querySelectorAll("[data-lz]")) {
      const s = await isSaved(b.dataset.lz), tag = b.querySelector(".save-state");
      if (tag) tag.textContent = s ? "✓ saved on this device" : `needs internet once · ${tag.dataset.mb}`;
    }
  }
  async function saveCourses(ids, label) {                            // download now, so the learner can use them with no internet later
    let done = 0, failed = 0;
    for (const id of ids) {
      show(`<div class="card loading" role="status"><p><b>Saving ${esc(label)}…</b></p><p class="muted">${done} of ${ids.length} saved. This happens once.</p></div>`, "Saving");
      try { await getJSON(`packs/${id}.json`); done++; } catch (e) { failed++; }
    }
    toast(failed ? `${done} saved, ${failed} could not be downloaded. Try again when the internet is steady.` : (done === 1 ? "Saved. 1 course now works with no internet." : `Saved. ${done} courses now work with no internet.`));
  }
  async function openLazy(id) {
    const topic = /^topics-/.test(id);                                // a pack of topic lessons (D69), not a course
    if (!S.packs[id]) {
      show(`<div class="card loading" role="status"><p><b>${topic ? "Getting these lessons ready…" : "Getting this course ready…"}</b></p><p class="muted">This happens once. After that it works with no internet.</p></div>`, topic ? "Lessons" : "Course");
      try {
        const p = await getJSON(`packs/${id}.json`); p._integrity = await verifyPack(p);
        if (p._integrity === "tampered" || p._integrity === "invalid") { toast(topic ? "This lesson file failed its safety check, so it was not opened." : "This course file failed its safety check, so it was not opened."); return viewHome(); }
        S.packs[id] = p; await fingerprintLessons(); S.finder = null;
        if (topic && !(S.prefs.topicsOpened || []).includes(id)) { S.prefs.topicsOpened = [...(S.prefs.topicsOpened || []), id]; Store.savePrefs(S.prefs); }
      } catch (e) {
        toast(navigator.onLine === false
          ? (topic ? "You are offline, and these lessons have not been saved on this device yet. Open them once with internet and they stay for good."
            : "You are offline, and this course has not been saved on this device yet. Open it once with internet and it stays for good.")
          : (topic ? "These lessons could not be downloaded just now. Please try again in a moment." : "This course could not be downloaded just now. Please try again in a moment."));
        return viewHome();
      }
    }
    viewSubject(id);
  }
  function viewPackChooser(ps, code) {
    const lz = lazyIn(code), left = lz.filter((x) => !S.packs[x.id]);
    const eng = S.prefs.lang === "eng", tp = eng ? topicsOffered(code) : [];                  // topic packs (D69) have a section of their own
    const tWait = (eng ? [...topicsIn(code), ...waitingLeft(code)] : []).reduce((a, x) => a + (S.packs[x.id] ? pendingCount(S.packs[x.id]) : x.lessons - x.lessons_shown), 0);
    const tFields = [...new Set(tp.map((x) => x.fields[0]))].sort().map((f) => tp.filter((x) => x.fields[0] === f).sort((a, b) => a.level - b.level));
    const tLabel = (x) => { const p = S.packs[x.id], n = p ? vis(p).length : S.prefs.reviewer ? x.lessons : x.lessons_shown, w = p ? pendingCount(p) : x.lessons - x.lessons_shown;
      return `${esc(LEVELS[x.level].split(" (")[0])} · ${!p && !n ? "saved on this device" : n === 1 ? "1 lesson" : `${n} lessons`}${S.prefs.reviewer && w ? ` (${w} waiting)` : ""}`; };
    ps = ps.filter((p) => !p.topics);
    show(`<h2>${esc(S.isced.find((f) => f.broad === code)?.broad_name || "Subjects")}</h2><div class="grid">${ps.map((p) => `<button class="tile" data-p="${p.id}"><b>${esc(p.title.split(":")[0])}</b><div class="muted">${vis(p).length} lessons${pendingCount(p) && !S.prefs.reviewer ? ` · ⏳ ${pendingCount(p)} awaiting 3-source check` : ""}</div></button>`).join("")}</div>
      ${S.prefs.lang === "eng" && lz.length ? `<h3>England curriculum courses</h3><p class="muted">Lessons from Oak National Academy (UK Department for Education). A course is downloaded the first time you open it, then it stays on this device and needs no internet again.</p>
        <div class="grid">${lz.map((x) => `<button class="tile" data-lz="${x.id}"><b>${esc(x.title.split(":")[0])}</b><div class="muted">${esc(x.key_stage)} · ${x.lessons} lessons</div><div class="muted save-state" data-mb="${mb(x.bytes)}">checking…</div></button>`).join("")}</div>
        ${left.length ? `<button class="small" id="saveall" style="margin-top:8px">⬇ Save all ${left.length} for offline (${mb(left.reduce((n, x) => n + x.bytes, 0))})</button>` : ""}` : ""}
      ${tp.length ? `<h3 id="topich">Lessons for more topics</h3><p class="muted">Drafted by an AI model for the topics of open curricula, then read and corrected by separate AI readers. A lesson appears for learners only after 3 independent publishers confirm every fact, or a named expert approves it. A set is downloaded the first time you open it, then it stays on this device.</p>
        ${tFields.map((xs) => `<div class="card topicfield"><b>${esc(xs[0].field_name)}</b><div class="row">${xs.map((x) => `<button class="small ghost" data-lz="${x.id}" title="${mb(x.bytes)}">${tLabel(x)}</button>`).join("")}</div></div>`).join("")}` : ""}
      ${tWait && !S.prefs.reviewer ? `<p class="muted" id="topicwait">${tWait === 1 ? "⏳ 1 more lesson in this area is waiting for the 3-source check. Teachers can preview it in Settings → Reviewer mode." : `⏳ ${tWait} more lessons in this area are waiting for the 3-source check. Teachers can preview them in Settings → Reviewer mode.`}</p>` : ""}
      <button class="ghost small" id="map" style="margin-top:12px">🗺️ See every topic in this area</button>`, "Subjects");
    main.querySelectorAll("[data-p]").forEach((b) => (b.onclick = () => viewSubject(b.dataset.p)));
    main.querySelectorAll("[data-lz]").forEach((b) => (b.onclick = () => openLazy(b.dataset.lz)));
    if ($("#saveall")) $("#saveall").onclick = async () => { await saveCourses(left.map((x) => x.id), "England curriculum courses"); viewPackChooser(ps, code); };
    $("#map").onclick = () => viewFieldInfo(code);
    markSaved();
  }
  async function viewFieldInfo(code) {
    const rows = S.isced.filter((f) => f.broad === code);
    let topics = []; try { topics = await getJSON("data/curriculum_map.json"); } catch (e) { /* offline map missing */ }
    const band = { early: "Early childhood", primary: "Primary", lower_sec: "Lower secondary", upper_sec: "Upper secondary", vocational: "Vocational", bachelor: "Bachelor's", master: "Master's", doctoral: "Doctoral" };
    show(`<h2>${esc(rows[0]?.broad_name || "Subject")}</h2><p class="muted">Every subject in this area is mapped (UNESCO ISCED-F 2013). Lessons are added as they pass the 3-source check.</p>
      ${rows.map((r) => { const ts = topics.filter((t) => t.field === r.detailed); return `<div class="card"><b>${esc(r.detailed_name)}</b> <span class="badge">${r.detailed}</span>${ts.length ? `<ul>${Object.keys(band).filter((b) => ts.some((t) => t.band === b)).map((b) => `<li><b>${band[b]}:</b> ${ts.filter((t) => t.band === b).map((t) => esc(t.topic)).join(" · ")}</li>`).join("")}</ul>` : ""}</div>`; }).join("")}`, "Subject map");
  }
  async function importPack(e) {
    const f = e.target.files[0]; if (!f) return;
    try {
      const p = JSON.parse(await f.text());
      const integ = await verifyPack(p);
      if (integ === "invalid" || integ === "tampered") { tAlert(integ === "tampered" ? "This pack has been changed since it was made (fingerprint mismatch). Not installed." : "This is not a Vidya Open pack."); return; }
      const c = await caches.open("vo-packs");
      await c.put(`imported/${p.id}.json`, new Response(JSON.stringify(p), { headers: { "content-type": "application/json" } }));
      S.prefs.importedPacks = [...new Set([...(S.prefs.importedPacks || []), p.id])]; Store.savePrefs(S.prefs);
      p._integrity = integ; S.packs[p.id] = p; say("Pack installed"); viewHome();
    } catch (err) { tAlert("Could not read that file."); }
  }
  // B3: the language's own name for itself, from the phone (Intl.DisplayNames), only where we know its tag; else our registry name alone
  function autonym(code) { const t = LANG_TAGS[code]; if (!t || !window.Intl || !Intl.DisplayNames) return ""; try { const n = new Intl.DisplayNames([t], { type: "language" }).of(t); return n && n.toLowerCase() !== t.toLowerCase() ? n : ""; } catch (e) { return ""; } }
  async function viewLanguages() {
    await ensureLanguages();
    const withPacks = new Set([...Object.values(S.packs).map((p) => p.language), ...(S.packIndex || []).map((x) => x.language)]);
    const machine = new Set((S.packIndex || []).filter((x) => x.machine && !x.reviewed).map((x) => x.language));
    show(`<h2>Choose a language</h2><p class="muted">${S.languages.length.toLocaleString()} languages (ISO 639-3). ✓ = lesson packs available on this device.</p>
      <input id="q" placeholder="Search languages…" aria-label="Search languages"><div class="lang-list" id="ll" role="list"></div>`, "Language");
    const ll = $("#ll");
    const draw = (q) => {
      q = q.trim().toLowerCase();
      const list = S.languages.filter((l) => !q || l.name.toLowerCase().includes(q) || l.code === q)
        .sort((a, b) => withPacks.has(b.code) - withPacks.has(a.code) || a.name.localeCompare(b.name)).slice(0, 200);
      ll.innerHTML = list.map((l) => `<button role="listitem" data-c="${l.code}"><span>${esc(l.name)}${autonym(l.code) ? ` <span lang="${esc(LANG_TAGS[l.code])}" data-notr>· ${esc(autonym(l.code))}</span>` : ""}${l.dir === "rtl" ? ' <span class="badge">right-to-left</span>' : ""}</span><span>${withPacks.has(l.code) ? `<span class="badge ok">✓ lessons${machine.has(l.code) ? " (machine translation)" : ""}</span>` : ""} <span class="muted">${l.code}</span></span></button>`).join("");
      ll.querySelectorAll("button").forEach((b) => (b.onclick = async () => {
        S.prefs.lang = b.dataset.c; S.prefs.langAuto = false; Store.savePrefs(S.prefs); await applyLanguage();
        const want = (S.packIndex || []).filter((x) => x.language === S.prefs.lang).length;
        if (want) { say("Getting lessons in this language…"); const got = await loadLanguagePacks(S.prefs.lang); if (got < want && !Object.values(S.packs).some((p) => p.language === S.prefs.lang)) say("Connect to the internet once to download this language."); }
        viewHome();
      }));
    };
    $("#q").oninput = (e) => draw(e.target.value); draw("");
  }

  // ------------------------------------------------------------------ learn a language (app/js/langcourse.js)
  function openCourse() {
    S.nav = "langs";
    if (!window.VidyaCourse) return tAlert("The language course is not installed.");
    return window.VidyaCourse.open({ show, esc, T, say, Store, S, I18N, confetti });
  }

  // ------------------------------------------------------------------ search lessons (offline, in the learning language)
  // Smart lesson finder (decision D27): forgives spelling, understands everyday words, suggests while you type. It only finds lessons.
  async function finderFor(lang) {
    const key = lang + "|" + Object.keys(S.packs).length + "|" + (S.prefs.reviewer ? 1 : 0) + "|" + (S.revVer || 0);
    if (S.finder && S.finder.key === key) return S.finder;
    const pend = [];                                                  // D61: lessons whose translation is still being checked are not normal results
    let words = {};
    if (lang === "eng") { try { words = (await getJSON("data/search_words.json")).words || {}; } catch (e) { /* the finder still works without the word list */ } }
    const docs = [];
    const isCourse = (p) => /^oak-/.test(p.id), cdocs = [];           // course lessons go in a SEPARATE list so they never push a built-in lesson out of the top results
    const tdocs = [];                                                 // fact-checked topic lessons (D69) whose pack is not on this device yet: a third list
    Object.values(S.packs).filter((p) => p.language === lang).forEach((p) => vis(p).forEach((s) => (lang !== "eng" && enFallback(s) && !S.prefs.reviewer ? pend : isCourse(p) ? cdocs : docs).push({ id: p.id + "|" + s.id, p, s, title: s.title_tr || s.title, level: s.level,
      terms: (s.glossary || []).map((x) => x.term || ""), text: [...(s.body || []), ...(s.facts || []), ...(s.objectives || []), s.summary || ""].join(" "), pending: lang !== "eng" && enFallback(s) })));
    if (lang === "eng") {                                             // lessons of England-curriculum courses not downloaded yet: found by title and key words
      try { const idx = Object.fromEntries((S.packIndex || []).filter((x) => x.lazy && !x.topics).map((x) => [x.id, x]));
        (await getJSON("data/course_titles.json")).forEach(([pid, sid, title, level]) => { if (!S.packs[pid] && idx[pid])
          cdocs.push({ id: pid + "|" + sid, p: { id: pid, title: idx[pid].title, direction: "ltr", notLoaded: true }, s: { title, level }, title, level, terms: [], text: "" }); });
      } catch (e) { /* the finder still works without the course list */ }
      try { const idx = Object.fromEntries((S.packIndex || []).filter((x) => x.topics).map((x) => [x.id, x]));
        (await getJSON("data/topic_titles.json")).forEach(([pid, sid, title, level]) => { if (!S.packs[pid] && idx[pid])
          tdocs.push({ id: pid + "|" + sid, p: { id: pid, title: idx[pid].title, direction: "ltr", notLoaded: true, topics: true }, s: { title, level }, title, level, terms: [], text: "" }); });
      } catch (e) { /* the finder still works without the list of topic lessons */ }
    }
    S.finder = { key, f: new window.VidyaSearch.Finder(docs, words), docs, c: cdocs.length ? new window.VidyaSearch.Finder(cdocs, words) : null, pend: pend.length ? new window.VidyaSearch.Finder(pend, words) : null,
      t: tdocs.length ? new window.VidyaSearch.Finder(tdocs, words) : null };
    return S.finder;
  }
  const enOnly = (p) => S.prefs.lang !== "eng" && (/^oak-/.test(p.id || "") || p.language === "eng");   // D61: English-only content in another language's app
  const enTag = (p, html) => (enOnly(p) ? `<span lang="en" data-notr>${html}</span> <span class="badge">🇬🇧 English</span>` : html);
  const hitTile = (d) => `<button class="tile" data-go="${d.id}" dir="${enOnly(d.p) ? "ltr" : d.p.direction || "ltr"}"><b>${enTag(d.p, esc(d.s.title))}</b><div class="muted">${enTag(d.p, esc(d.p.title.split(" (")[0]))} <span>· ${esc(LEVELS[d.s.level].split(" (")[0])}</span>${d.p.notLoaded ? (d.p.topics ? " <span>· opens these lessons</span>" : " <span>· 🇬🇧 opens the course</span>") : ""}</div></button>`;
  async function searchResults(q, typing) {
    const F = await finderFor(S.prefs.lang), r = q.trim() ? F.f.search(q, 24, typing) : { hits: [], fixed: [], total: 0 };
    const fixed = [...new Map(r.fixed).entries()].filter(([a, b]) => a !== b);
    let html = "";
    if (fixed.length) html += `<p class="didyoumean" data-notr><span>${esc(T("Showing lessons for"))}</span> <b>${fixed.map(([, b]) => esc(b)).join(", ")}</b> <span class="muted">(${esc(T("you typed"))}: ${fixed.map(([a]) => esc(a)).join(", ")})</span></p>`;
    if (r.hits.length) html += `<p class="muted" id="found">${r.total === 1 ? "1 lesson found" : `${r.total} lessons found`}</p><div class="grid">${r.hits.map((h) => hitTile(h.doc)).join("")}</div>`;
    else {                                                            // nothing matched: never a dead end, offer good places to start
      const starts = [], per = {};                                   // easiest lessons first, at most three from one subject
      F.docs.slice().sort((a, b) => a.level - b.level).forEach((d) => { if ((per[d.p.id] || 0) < 3 && starts.length < 6) { per[d.p.id] = (per[d.p.id] || 0) + 1; starts.push(d); } });
      html += `<p class="muted" id="found">${q.trim() ? "No lesson matches those words yet. Try one simple word, or start with one of these:" : "Type a word, a question or a topic. Spelling does not have to be perfect."}</p><div class="grid">${starts.map(hitTile).join("")}</div>`;
    }
    if (F.pend && q.trim()) {                                        // D61: matching lessons still being translated, behind one clear line
      const rp = F.pend.search(q, 12, typing);
      if (rp.hits.length) html += `<div class="card pending" id="pendhits"><p><span>${rp.total === 1 ? "1 more lesson matches, but its translation is still being checked." : `${rp.total} more lessons match, but their translation is still being checked.`}</span></p>
        <details><summary>🛠️ <span>Show them</span></summary><div class="grid">${rp.hits.map((h) => hitTile(h.doc)).join("")}</div></details></div>`;
    }
    if (F.c && q.trim()) {                                           // second group: lessons inside England-curriculum courses not on this device yet
      const rc = F.c.search(q, 8, typing);
      if (rc.hits.length) html += `<h3>In England curriculum courses</h3><p class="muted">${rc.total === 1 ? "1 more lesson" : `${rc.total} more lessons`}. Opening one downloads its course once.</p><div class="grid" id="coursehits">${rc.hits.map((h) => hitTile(h.doc)).join("")}</div>`;
    }
    if (F.t && q.trim()) {                                           // third group: fact-checked topic lessons not on this device yet
      const rt = F.t.search(q, 8, typing);
      if (rt.hits.length) html += `<h3>In lessons for more topics</h3><p class="muted">${rt.total === 1 ? "1 more lesson" : `${rt.total} more lessons`}. Opening one downloads its set of lessons once.</p><div class="grid" id="topichits">${rt.hits.map((h) => hitTile(h.doc)).join("")}</div>`;
    }
    return html;
  }
  async function viewSearch(q) {
    await needPacks(true);
    show(`<h2><span>Search lessons</span></h2>
      <form class="card searchbar" id="findform" role="search"><input id="find" type="search" class="grow" value="${esc(q)}" aria-label="Search lessons" autocomplete="off" autocapitalize="none" spellcheck="false"><button class="small">Search</button></form>
      <div id="results" aria-live="polite">${await searchResults(q, false)}</div>
      <div class="row" style="margin-top:12px"><button class="ghost" id="backhome">Back</button></div>`, "Search", "home");
    const wire = () => main.querySelectorAll("[data-go]").forEach((b) => (b.onclick = async () => { const [pp, ss] = b.dataset.go.split("|"); if (S.packs[pp]) return viewLesson(pp, ss);
      await openLazy(pp); if (S.packs[pp] && S.packs[pp].skills.some((x) => x.id === ss)) viewLesson(pp, ss); }));
    wire();
    let timer = null, seq = 0;
    $("#find").oninput = () => { clearTimeout(timer); timer = setTimeout(async () => {          // suggestions while typing
      const mine = ++seq, html = await searchResults($("#find").value, true); if (mine !== seq || !$("#results")) return;
      $("#results").innerHTML = html; I18N.apply && I18N.apply($("#results")); wire(); }, 180); };
    $("#findform").onsubmit = async (e) => { e.preventDefault(); clearTimeout(timer); ++seq; $("#results").innerHTML = await searchResults($("#find").value, false); wire(); };
    $("#backhome").onclick = viewHome;
  }

  // ------------------------------------------------------------------ subject map
  function units(p) { const v = vis(p).filter((s) => s.items.length), out = []; for (let i = 0; i < v.length; i += 4) out.push(v.slice(i, i + 4)); return out; }
  function startLevelTest(p, L) {
    runTest({ p, skills: vis(p).filter((x) => x.level === L && x.items.length), n: 15, title: `${LEVELS[L].split(" (")[0]} level test`, key: `${p.id}:level${L}`, level: L });
  }
  // D59: where a learner goes after a lesson — next lesson, the level test/certificate at the end of a level, or the course page
  function nextStep(p, s) {
    const { next } = lessonNeighbours(p, s), T = testsFor(), t = T[`${p.id}:level${s.level}`];
    const levelEnds = !next || next.level !== s.level, hasTest = vis(p).some((x) => x.level === s.level && x.items.length);
    return { next, levelEnds, hasTest, passed: !!(t && t.passed), levelName: LEVELS[s.level].split(" (")[0] };
  }
  // D59b: questions of THIS lesson that are still in the mistakes list (wrong, not yet right twice); retried now, the 1-3-7 day queue stays as it is
  const missedHere = (p, s) => { const W = (S.profile && S.profile.wrong) || []; return (s.items || []).filter((it) => W.some((w) => w.p === p.id && w.s === s.id && w.q === it.id)); };
  function retryMissed(p, s) {
    const items = missedHere(p, s); if (!items.length) return viewLesson(p.id, s.id);
    const sk = Object.assign(Object.create(s), { items });
    runTest({ p, skills: [sk], n: items.length, title: "Retry missed questions", key: `${p.id}:retry:${s.id}`, passMark: 0.8, back: () => viewLesson(p.id, s.id) });
  }
  function finishCard(p, s) {
    const r = skillState(p.id, s.id), right = r.hist.filter(Boolean).length, tried = r.hist.length, ns = nextStep(p, s);
    const kw = (s.glossary || []).map((g) => g.term).slice(0, 8);
    const btns = [], miss = missedHere(p, s);
    if (miss.length) btns.push(`<button id="fin-retry">🔁 ${miss.length === 1 ? "Retry the 1 missed question" : `Retry the ${miss.length} missed questions`}</button>`);
    if (ns.levelEnds && ns.hasTest) btns.push(ns.passed ? `<button id="fin-cert">🎓 See my ${esc(ns.levelName)} certificate</button>` : `<button id="fin-test">🏆 Take the ${esc(ns.levelName)} test for a certificate</button>`);
    if (ns.next) btns.push(`<button class="${btns.length ? "ghost" : ""}" id="fin-next">Next lesson: ${esc(ns.next.title)} ▶</button>`);
    btns.push(`<button class="ghost" id="fin-course">📚 ${ns.next ? "Course page" : "Course finished: back to the course page"}</button>`);
    return `<div class="card finish o8" id="finish"><b>🏁 Finish this lesson</b>
      <p>${tried ? (tried === 1 ? `So far you have answered 1 question in this lesson: ${right ? "right" : "not yet right"}.` : `So far you have answered ${tried} questions in this lesson; ${right} right.`) : "Try the questions above or a quick check before you move on."}${r.mastered ? " ⭐ Mastered." : ""}</p>
      ${kw.length ? `<p class="small-print"><b>Key words:</b> <span data-notr data-num>${kw.map(esc).join(" · ")}</span></p>` : ""}
      <div class="row">${btns.join("")}</div></div>`;
  }
  function wireFinish(p, s) {
    const ns = nextStep(p, s);
    if ($("#fin-retry")) $("#fin-retry").onclick = () => retryMissed(p, s);
    if ($("#fin-next")) $("#fin-next").onclick = () => viewLesson(p.id, ns.next.id);
    if ($("#fin-course")) $("#fin-course").onclick = () => viewSubject(p.id);
    if ($("#fin-test")) $("#fin-test").onclick = () => startLevelTest(p, s.level);
    if ($("#fin-cert")) $("#fin-cert").onclick = () => viewCertificate(p.id, s.level);
  }
  function viewSubject(packId) {
    const p = S.packs[packId], nx = nextSkill(p), shownSkills = vis(p);
    const levels = [...new Set(shownSkills.map((s) => s.level))];
    const allDone = shownSkills.filter((s) => skillState(p.id, s.id).mastered).length, T = testsFor();
    show(`<h2>${esc(p.title)}</h2>
      <div class="row"><span class="badge ${p._integrity === "verified" ? "ok" : "warn"}">${p._integrity === "verified" ? "✓ integrity verified (SHA-256)" : "integrity not checked"}</span><span class="badge">${p.stats.skills} lessons · ${p.stats.items} exercises</span></div>
      ${pendingCount(p) && !S.prefs.reviewer ? `<div class="card" style="border-color:var(--warn)"><b>${pendingCount(p) === 1 ? "⏳ 1 lesson is waiting for the 3-source check." : `⏳ ${pendingCount(p)} lessons are waiting for the 3-source check.`}</b><p class="muted">Lessons appear here only after 3 independent publishers confirm every fact. Teachers can preview them in Settings → Reviewer mode.</p></div>` : ""}
      ${shownSkills.length ? `<div class="card"><div class="row"><div class="grow">Mastered ${allDone} of ${shownSkills.length}</div></div><div class="bar"><i style="width:${(100 * allDone) / Math.max(1, shownSkills.length)}%"></i></div>
      ${nx ? `<p>Recommended next: <b>${esc(nx.title)}</b></p><div class="row"><button id="go">Start “${esc(nx.title)}”</button><button class="ghost" id="place">🎯 Placement quiz</button></div>` : "<p>🎉 Everything mastered!</p>"}</div>` : ""}
      ${units(p).length ? `<h3>📝 Unit tests</h3><div class="grid">${units(p).map((u, i) => { const t = T[`${p.id}:unit${i + 1}`]; return `<button class="tile ${t && t.passed ? "done" : ""}" data-unit="${i}"><b>${t && t.passed ? "✅ " : ""}Unit ${i + 1} test</b><div class="muted">${u.map((x) => esc(x.title)).join(", ")}${t ? ` · best ${Math.round(100 * t.best)}%` : ""}</div></button>`; }).join("")}</div>` : ""}
      ${levels.length ? `<h3>🏆 Level tests (pass to earn a certificate)</h3><div class="row">${levels.map((L) => { const t = T[`${p.id}:level${L}`]; return `<button class="small ${t && t.passed ? "" : "ghost"}" data-level="${L}">${t && t.passed ? "🎓 " : ""}${esc(LEVELS[L].split(" (")[0])}${t ? ` (${Math.round(100 * t.best)}%)` : ""}</button>`; }).join("")}</div>` : ""}
      ${levels.map((L) => `<h3>${esc(LEVELS[L])}</h3><div class="grid">${shownSkills.filter((s) => s.level === L).map((s) => {
        const r = skillState(p.id, s.id), ready = (s.prereq || []).every((q) => skillState(p.id, q).mastered);
        const cls = r.mastered ? "done" : nx && nx.id === s.id ? "next" : ready ? "" : "locked";
        return `<button class="tile ${cls}" data-s="${s.id}"><b>${r.mastered ? "✅ " : r.placed ? "🎯 " : ""}${titleOf(p, s)}</b>${tierBadge(p, s, true)}<div class="muted"><span>Ages</span> <bdi>${esc(s.ages)}</bdi>${ready || r.mastered ? "" : " · needs earlier lessons"}${verified(p, s) ? "" : " · ⏳ awaiting check"}</div></button>`;
      }).join("")}</div>`).join("")}`, p.title.split(":")[0]);
    if (nx) { $("#go").onclick = () => viewLesson(p.id, nx.id); $("#place").onclick = () => placement(p.id); }
    main.querySelectorAll("[data-s]").forEach((b) => (b.onclick = () => viewLesson(p.id, b.dataset.s)));
    main.querySelectorAll("[data-unit]").forEach((b) => (b.onclick = () => { const u = units(p)[+b.dataset.unit]; runTest({ p, skills: u, n: 10, title: `Unit ${+b.dataset.unit + 1} test`, key: `${p.id}:unit${+b.dataset.unit + 1}` }); }));
    main.querySelectorAll("[data-level]").forEach((b) => (b.onclick = () => startLevelTest(p, +b.dataset.level)));
  }

  // ------------------------------------------------------------------ lesson + tutor
  function tutorFor(p) { return (S.tutors[p.id] = S.tutors[p.id] || new window.VidyaTutor.Tutor(p)); }
  // ---- moving between lessons: Previous / Next bar, a "lesson k of n" strip, swipe, and the arrow keys
  function lessonNeighbours(p, s) { const list = vis(p), i = list.indexOf(s); return { list, i, prev: i > 0 ? list[i - 1] : null, next: i >= 0 && i < list.length - 1 ? list[i + 1] : null }; }
  function pagerHtml(p, s) {
    const { list, i, prev, next } = lessonNeighbours(p, s); if (i < 0) return "";
    const pct = Math.round((100 * (i + 1)) / list.length);
    return `<nav class="pager" aria-label="Move between lessons" dir="${p.direction || "ltr"}">
      <button class="ghost" id="pg-prev" ${prev ? "" : "disabled"} aria-label="Previous lesson${prev ? ": " + esc(prev.title) : ""}"><span class="pg-arrow" aria-hidden="true">◀</span><span class="pg-word">Previous</span></button>
      <div class="pg-mid"><span class="pg-count" dir="ltr">${i + 1} / ${list.length}</span><div class="pg-strip" role="progressbar" aria-valuemin="1" aria-valuemax="${list.length}" aria-valuenow="${i + 1}" aria-label="Lesson ${i + 1} of ${list.length}"><i style="inline-size:${pct}%"></i></div></div>
      <button id="pg-next" aria-label="${next ? "Next lesson: " + esc(next.title) : "Course finished: go to the course page"}"><span class="pg-word">${next ? "Next" : "Course ✓"}</span><span class="pg-arrow" aria-hidden="true">▶</span></button></nav>`;
  }
  function wirePager(p, s) {
    const { prev, next } = lessonNeighbours(p, s), box = main.querySelector(".lesson"); if (!box) return;
    const go = (x) => { if (x) viewLesson(p.id, x.id); };
    if ($("#pg-prev")) $("#pg-prev").onclick = () => go(prev);
    if ($("#pg-next")) $("#pg-next").onclick = () => (next ? go(next) : viewSubject(p.id));   // D59: never a dead end
    const rtl = (p.direction || "ltr") === "rtl";
    // D59: the bar slides away while reading down and comes back on scroll up or at the end (one listener for the whole app)
    if (!S.pagerScrollOn) {
      S.pagerScrollOn = true; let lastY = window.scrollY;
      window.addEventListener("scroll", () => { const bar = document.querySelector(".pager"); const y = window.scrollY; if (!bar) { lastY = y; return; }
        const nearEnd = window.innerHeight + y >= document.documentElement.scrollHeight - 140;
        if (y > lastY + 6 && !nearEnd) bar.classList.add("away"); else if (y < lastY - 6 || nearEnd) bar.classList.remove("away");
        lastY = y; }, { passive: true });
      window.addEventListener("keydown", (e) => { if (e.key === "Tab") { const bar = document.querySelector(".pager"); if (bar) bar.classList.remove("away"); } });   // keyboard users can always reach it
    }
    let x0 = null, y0 = null, t0 = 0;
    const skip = (el) => !!el.closest("input, textarea, select, #sim, .sim, .pic, svg, table, [data-noswipe]");   // do not steal drags from simulations and pictures
    box.addEventListener("touchstart", (e) => { if (e.touches.length !== 1 || skip(e.target)) { x0 = null; return; } x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; t0 = Date.now(); }, { passive: true });
    box.addEventListener("touchend", (e) => {
      if (x0 === null) return; const dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0; x0 = null;
      if (Math.abs(dx) < 70 || Math.abs(dy) > 50 || Date.now() - t0 > 700) return;      // a clear, quick, sideways swipe only
      go((dx < 0) !== rtl ? next : prev);
    }, { passive: true });
    S.lessonKeys = (e) => {
      if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey || S.locked || /^(INPUT|TEXTAREA|SELECT)$/.test((e.target && e.target.tagName) || "") || !main.querySelector(".pager")) return;
      const a = e.target && e.target.closest ? e.target : null;                // D59b: never while on answer choices, a radio group or editable text
      if (a && a.closest("[contenteditable], [role=radio], [role=radiogroup], [role=slider], [role=tab], .choices, .lv-try")) return;
      if (e.key === "ArrowRight") go(rtl ? prev : next); else if (e.key === "ArrowLeft") go(rtl ? next : prev);
    };
  }
  // "Why trust this?" (decision D29): under every key fact, who confirms it and when it was last checked. Opens on tap.
  function trustHtml(p, s, i) {
    const v = s.verification, link = (e) => { const u = (e.url || "").split(" ")[0]; return /^https:\/\//.test(u) ? `<a href="${esc(u)}" target="_blank" rel="noopener noreferrer">${esc(e.publisher)}</a>` : esc(e.publisher); };
    let inner;
    if (!p.requires_verification || !v) inner = `<p>${p.id.startsWith("maths") ? "Maths answers are worked out and checked twice by code. They are not looked up and not written by AI." : "This lesson is not part of the 3-publisher fact check."}</p>`;
    else if (official(s)) inner = `<p><b>✓ Official curriculum source</b> · <span>This text comes from Oak National Academy, the body that writes lessons for England's national curriculum. Its teachers wrote and checked it.</span></p>
          <p>${(v.per_fact_other_families || [])[i] > 0 ? `<span>This key point is also confirmed by ${v.per_fact_other_families[i]} other independent publisher group(s).</span>` : v.facts_checked ? "<span>No other publisher group has confirmed this key point yet.</span>" : "<span>Not yet cross-checked by another publisher. Vidya Open keeps checking.</span>"}</p>
          ${s.source && /^https:\/\//.test(s.source.url || "") ? `<p><a href="${esc(s.source.url)}" target="_blank" rel="noopener noreferrer">Original lesson</a> · <span data-notr>${esc(s.source.licence || "")}</span></p>` : ""}`;
    else {
      const f = (v.facts || []).length === s.facts.length ? v.facts[i] : null;
      if (!f) inner = `<p>The record for this fact is kept with the English lesson.</p>`;
      else {
        const fams = (f.publishers || []).length, ok = f.status === "verified";
        inner = `<p><b>${ok ? "✓ Confirmed" : "⏳ Still being checked"}</b> · <span>${fams === 1 ? "1 independent publisher group agrees so far" : `${fams} independent publisher groups agree so far`}</span>. <span>A fact needs 3 groups, and none may disagree.</span></p>
          ${(f.evidence || []).length ? `<ul>${f.evidence.map((e) => `<li data-notr>${link(e)}</li>`).join("")}</ul>` : ""}
          ${expertOk(s) ? `<p>✓ Approved by an expert reviewer: <span data-notr>${esc(reviewOf(s).reviewer)}</span></p>` : ""}
          <p class="muted"><span>Last checked</span>: <span dir="ltr" data-notr>${esc((v.checked_utc || "").slice(0, 10))}</span>. <span>Each source sentence is fingerprinted, so anyone can repeat the check.</span>${isTranslated(p) ? " <span>The check was done on the English sentence.</span>" : ""}</p>`;
      }
    }
    return inner;
  }
  // D59: one "Why trust this lesson?" panel instead of a link under every fact
  function trustPanel(p, s) {
    if (!(s.facts || []).length) return "";
    const items = s.facts.map((t, i) => `<div class="trust-item"><p><b>${i + 1}.</b> ${esc(t)}</p><div class="trust-body">${trustHtml(p, s, i)}</div></div>`).join("");
    return `<details class="card trust-all o10"><summary><b>🛡️ Why trust this lesson?</b></summary>${items}</details>`;
  }
  // D48: the same topic in other curricula ("country views"), with every difference shown, never hidden.
  const myCountry = () => { for (const t of navigator.languages || [navigator.language || ""]) { const m = /-([A-Z]{2})\b/i.exec(t); if (m) return m[1].toUpperCase(); } return null; };
  async function otherCurricula(p, s) {
    const box = document.getElementById("xcur"); if (!box) return;
    const key = (p.translation && p.translation.source_pack ? p.translation.source_pack : p.id) + "|" + s.id;
    try { S.curLinks = S.curLinks || await getJSON("data/curriculum_links.json"); } catch (e) { return; }
    const rows = (S.curLinks.links || {})[key]; if (!rows || !rows.length) return;
    const cn = (c) => (S.curLinks.curricula[c] || [c])[0], cc = (c) => (S.curLinks.curricula[c] || [])[1], mine = myCountry();
    const seen = new Set(), list = rows.filter((r) => !seen.has(r.p + r.s) && seen.add(r.p + r.s)).sort((a, b) => (cc(b.c) === mine) - (cc(a.c) === mine));
    const diffs = list.flatMap((r) => r.d.map((d) => ({ ...d, c: r.c }))).filter((d) => d.strength !== "weak" || S.prefs.reviewer);   // weak (one judge) = reviewers only
    box.innerHTML = `<div class="card"><b>🌍 Also taught in other curricula</b>
      ${list.map((r) => `<p><button class="linkish" data-xgo="${esc(r.p + "|" + r.s)}">${/^oak-/.test(r.p) ? `<span lang="en" data-notr>${esc(r.t)}</span>` : esc(r.t)}</button>${/^oak-/.test(r.p) ? ' <span class="badge">🇬🇧 English</span>' : ""} <span class="muted"><span>· ${esc(cn(r.c))}</span>${cc(r.c) && cc(r.c) === mine ? " <span>· your country's version</span>" : ""}${r.same ? (r.same === 1 ? " <span>· 1 point the same</span>" : ` <span>· ${r.same} points the same</span>`) : ""}</span></p>`).join("")}
      ${diffs.length ? `<div class="notice"><b>Countries teach this differently</b>${diffs.map((d) => `<p><span class="badge ${d.type === "convention" ? "ok" : "warn"}">${d.type === "convention" ? "Different units or spelling" : d.type === "contested" ? "Different perspectives" : "Held for review"}</span><br>Here: “${esc(d.mine)}”<br><span>${esc(cn(d.c))}:</span> “<span lang="en" data-notr>${esc(d.theirs)}</span>”<br><span class="muted">${esc(d.note)}</span></p>`).join("")}</div>` : ""}</div>`;
    box.querySelectorAll("[data-xgo]").forEach((b) => (b.onclick = async () => { const [pp, ss] = b.dataset.xgo.split("|"); if (!S.packs[pp]) await openLazy(pp); if (S.packs[pp]) viewLesson(pp, ss); }));
  }
  // D59: question text, with **word** drawn in bold (escaped first, so no HTML can get in)
  const qText = (x) => esc(blank(x)).replace(/\*\*([^*<>]{1,60}?)\*\*/g, "<b>$1</b>");
  const normTxt = (x) => String(x || "").toLowerCase().replace(/[^a-z0-9\u0080-\uffff]+/g, " ").trim();
  const repeats = (x, list) => { const n = normTxt(x); return list.some((y) => { const m = normTxt(y); return m && (m === n || m.includes(n) || n.includes(m)); }); };
  // D59 "Why?": the lesson's own key point that a question tests (pointer to checked text, never new text)
  const STOPW = new Set("the a an and or of to in on for is are was were be it its this that with as by at from can will which what how why when not do does has have they their there than you your we our".split(" "));
  const cwords = (x) => new Set(normTxt(x).split(" ").filter((w) => w.length > 2 && !STOPW.has(w)));
  function whyOf(s, it) {
    if (!s || !it || !(s.body || []).length) return "";
    const proto = Object.getPrototypeOf(s); if (proto && proto !== Object.prototype && proto.items) s = proto;   // built tests use a filtered copy
    const k = (s.items || []).indexOf(it), D = (s.levels || {}).deep;
    const w = cwords(`${it.prompt} ${it.answer} ${it.explain || ""} ${it.hint || ""}`);
    const score = (b) => { const bw = cwords(b); let n = 0; w.forEach((x) => bw.has(x) && n++); return n / Math.max(1, Math.min(w.size, bw.size)); };
    const ok = (b) => b && score(b) >= 0.2 && !(it.explain && repeats(b, [it.explain]));   // D59: only a sentence that really shares words with the question, never a guess
    if (D && k >= 0) { const pt = D.points.find((x) => x.q.includes(k)); if (pt && ok(s.body[pt.b])) return s.body[pt.b]; }
    let best = "", bs = 0; for (const b of s.body) { const sc = score(b); if (sc > bs) { bs = sc; best = b; } }
    return ok(best) ? best : "";
  }
  const whyHtml = (s, it) => { const w = whyOf(s, it); return w ? `<p class="small-print why"><b>Why?</b> ${esc(w)}</p>` : ""; };
  const factsDiffer = (s) => (s.facts || []).length && !s.facts.every((f) => repeats(f, s.body));    // England lessons: facts = key points, so no second list
  // D59c "Lesson map": the lesson's own key points in order, each with the key words found in it (the Go deeper links).
  // Drawn on the device from data the lesson already has: no new text, nothing downloaded. A step gets a tick once one of
  // its questions has been answered right.
  // D59c warm-up: one question from the previous lesson (retrieval practice). Only if that lesson was opened before, at most once a
  // day per lesson, skippable; a question still in the mistakes list comes first. A wrong answer joins the 1-3-7 day list; mastery is unchanged.
  function warmUp(p, s) {
    const { prev } = lessonNeighbours(p, s); if (!prev || !(prev.items || []).length || S.locked) return null;
    const pr = skillState(p.id, prev.id), r = skillState(p.id, s.id), today = new Date().toISOString().slice(0, 10);
    if (!pr.seen || r.warm === today) return null;
    const W = (S.profile.wrong || []).filter((w) => w.p === p.id && w.s === prev.id), right = new Set(pr.right || []);
    const pool = prev.items.filter((it) => W.some((w) => w.q === it.id));
    const rest = prev.items.filter((it) => !right.has(it.id)), all = pool.length ? pool : rest.length ? rest : prev.items;
    let h = 0; for (const c of s.id + today) h = (h * 31 + c.codePointAt(0)) >>> 0;
    return { prev, it: all[h % all.length] };
  }
  function warmHtml(w) {
    if (!w) return ""; const q = w.it, ch = q.type === "choice" && (q.choices || []).length ? q.choices : null;
    return `<div class="card warm o1" id="warm" role="region" aria-label="${esc(T("Warm-up from the last lesson"))}"><b>🔥 Warm-up from the last lesson</b>
      <p class="muted small-print"><span>From the lesson:</span> <span data-notr data-num>${esc(w.prev.title)}</span>. <span>Remembering helps it stick.</span></p>
      <p class="lv-tq">${qText(q.prompt)}</p>${q.svg ? `<div class="pic">${safeSvg(q.svg)}</div>` : ""}
      ${ch ? `<div class="choices">${ch.map((c) => `<button type="button" class="ghost small" data-wc="${esc(c)}">${qText(c)}</button>`).join("")}</div>`
           : `<div class="row"><input class="grow" id="warmin" aria-label="Your answer" autocomplete="off"><button type="button" class="small" id="warmcheck">Check</button></div>`}
      <div id="warmfb" aria-live="polite"></div><div class="row"><button type="button" class="ghost small" id="warmskip">Skip the warm-up</button></div></div>`;
  }
  function wireWarm(p, s, w) {
    if (!w || !$("#warm")) return; const q = w.it, box = $("#warm");
    skillState(p.id, s.id).warm = new Date().toISOString().slice(0, 10); Store.save();
    const done = () => { const b = $("#warmskip"); b.textContent = T("Start the lesson ▼"); b.onclick = () => { box.remove(); $("#bodytext").focus(); }; };
    const mark = (given) => {
      const ok = M.gradeAnswer(q, given, gradeOpts(p, q)).ok; noteAnswer(p.id, w.prev.id, q, ok); Store.save();
      box.querySelectorAll("[data-wc], #warmin, #warmcheck").forEach((x) => (x.disabled = true));
      box.querySelectorAll("[data-wc]").forEach((x) => { if (x.dataset.wc === String(q.answer)) x.classList.add("right"); else if (x.dataset.wc === String(given) && !ok) x.classList.add("wrong"); });
      $("#warmfb").innerHTML = `<p class="${ok ? "ok" : "bad"}"><b>${ok ? "✓ Right! You remembered." : "✗ Not yet."}</b>${ok ? "" : ` The answer is <b>${qText(String(q.answer))}</b>. <span>It will come back in a few days.</span>`}</p>`
        + (!ok ? whyHtml(w.prev, q) : ""); say($("#warmfb").textContent); done();
    };
    box.querySelectorAll("[data-wc]").forEach((b) => (b.onclick = () => mark(b.dataset.wc)));
    if ($("#warmcheck")) { $("#warmcheck").onclick = () => { const v = $("#warmin").value.trim(); if (v) mark(v); }; $("#warmin").onkeydown = (e) => { if (e.key === "Enter") $("#warmcheck").click(); }; }
    $("#warmskip").onclick = () => box.remove();
  }
  function lessonMap(p, s) {
    const D = s.levels && s.levels.deep; if (!D || !D.points || D.points.length < 2 || s.visual) return "";
    const r = skillState(p.id, s.id), right = new Set(r.right || []), G = s.glossary || [];
    const steps = D.points.map((pt, i) => { const qs = (pt.q || []).map((k) => (s.items || [])[k]).filter(Boolean);
      const done = qs.some((it) => right.has(it.id)) || (r.pts || []).includes(i), kw = (pt.g || []).map((k) => G[k] && G[k].term).filter(Boolean);
      return `<li class="lm-step${done ? " done" : ""}"><button type="button" class="lm-go" data-pt="${i}">
        <span class="lm-n" aria-hidden="true">${done ? "✓" : i + 1}</span><span class="sr-only">${done ? `Key point ${i + 1}, done:` : `Key point ${i + 1}:`} </span><span class="lm-t">${esc(s.body[pt.b] || "")}</span></button>
        ${kw.length ? `<span class="lm-kw" data-notr>${kw.map((k) => `<span class="chip small">${esc(k)}</span>`).join("")}</span>` : ""}</li>`; });
    const nd = D.points.filter((pt, i) => (pt.q || []).some((k) => s.items[k] && right.has(s.items[k].id)) || (r.pts || []).includes(i)).length;
    return `<details class="card lmap o2"${D.points.length <= 5 ? " open" : ""}><summary><b>🗺️ Lesson map</b> <span class="muted small-print">${D.points.length === 1 ? "1 key point" : `${D.points.length} key points`}${nd ? ` · ${nd} done` : ""}</span></summary>
      <ol class="lm">${steps.join("")}</ol><p class="muted small-print">The lesson's own key points in order. Tap one to go to it in Go deeper.</p></details>`;
  }
  // D60: the learner's language first, the English original small underneath (titles and key-word terms).
  const srcSkill = (p, s) => { const sp = p.translation && S.packs[p.translation.source_pack]; return sp ? sp.skills.find((x) => x.id === s.id) : null; };
  const dual = (shown, english) => { const a = String(shown || ""), b = String(english || "");
    return a && b && a.trim() !== b.trim() ? `<span data-notr data-num>${esc(a)}</span><small class="en-sub" lang="en" dir="ltr" data-notr>${esc(b)}</small>` : `<span>${esc(a || b)}</span>`; };
  const titleOf = (p, s) => {                                     // translated lesson: its own title; English fallback: the interface dictionary's title
    if (S.prefs.lang === "eng" || !p.translation) return `<span>${esc(s.title)}</span>`;
    const en = (srcSkill(p, s) || s).title, tr = enFallback(s) ? (s.title_tr || I18N.t(s.title)) : s.title;
    return dual(tr, en);
  };
  const termOf = (p, s, i) => { const src = srcSkill(p, s), en = src && src.glossary && src.glossary[i] ? src.glossary[i].term : null;
    return S.prefs.lang === "eng" || !p.translation || enFallback(s) ? `<span>${esc(s.glossary[i].term)}</span>` : dual(s.glossary[i].term, en); };
  const agesBadge = (s) => s.ages ? `<span class="badge"><span>Ages</span> <bdi>${esc(s.ages)}</bdi></span>` : "";
  // D60: a lesson whose translation is not complete is never shown silently in English. The learner sees, in their language,
  // that the translation is still being checked, and may choose to read the English lesson meanwhile.
  function viewPending(p, s) {
    const t = s.translation || {};
    show(`<div class="lesson" dir="${p.direction || "ltr"}"><div class="lesson-head"><div class="row"><span class="badge">${esc(LEVELS[s.level])}</span>${agesBadge(s)}</div>
      <h2>${titleOf(p, s)}</h2></div>
      <div class="card pending" role="status"><b>🛠️ The translation of this lesson is still being checked</b>
        <p><span>Every sentence must pass our automatic checks before we show a lesson in your language, so you never see a half-translated lesson.</span></p>
        ${t.sentences ? `<p class="muted"><span>Sentences ready so far:</span> <bdi>${t.sentences_ok} / ${t.sentences}</bdi></p>` : ""}
        <div class="row"><button id="readen">📖 Read it in English for now</button></div></div>
      ${pagerHtml(p, s)}</div>`, I18N.t(s.title));
    $("#readen").onclick = () => { (S.readEn = S.readEn || {})[p.id + ":" + s.id] = true; viewLesson(p.id, s.id); };
    wirePager(p, s);
  }
  function viewLesson(packId, skillId) {
    const p = S.packs[packId], s = p.skills.find((x) => x.id === skillId), r = skillState(p.id, s.id);
    if (enFallback(s) && S.prefs.lang !== "eng" && !(S.readEn && S.readEn[p.id + ":" + s.id])) return viewPending(p, s);
    if (!r.seen) r.seen = true;
    const WARM = warmUp(p, s);                                  // D59c: decided before seen is set, so a first visit never warms up on itself
    S.profile.resume = { p: p.id, s: s.id }; Store.save();
    const lessonText = [s.title, ...s.body, "Example. " + s.example.q, ...s.example.steps, "Answer: " + s.example.a].join(". ");
    setTimeout(() => otherCurricula(p, s), 0);
    show(`<div class="lesson ${isYoung() ? "young" : ""}" dir="${enFallback(s) ? "ltr" : p.direction || "ltr"}" lang="${langTag(p, s)}"${enFallback(s) ? " data-nonum" : ""}>
      <div class="lesson-head"><div class="row"><span class="badge">${esc(LEVELS[s.level])}</span>${agesBadge(s)}${s.england ? `<span class="badge eng" data-notr>🇬🇧 England · ${esc(s.england.key_stage)}${s.england.year ? " · " + esc(s.england.year) : ""}${s.england.exam_board ? " · " + esc(s.england.exam_board) : ""}</span>` : ""}${r.mastered ? '<span class="badge ok">Mastered</span>' : ""}</div>
        ${s.england ? `<p class="muted small-print">Unit: <span data-notr>${esc(s.england.unit)}</span></p>` : ""}
        ${s.guidance ? `<p class="notice small-print">A grown-up may want to look at this lesson first: <span data-notr>${s.guidance.map(esc).join("; ")}</span>.</p>` : ""}
      <h2>${titleOf(p, s)}</h2>
      ${mtNote(p, s)}
      <div id="xcur"></div>
      ${expertOk(s) && !(s.verification && (s.verification.status === "verified" || official(s))) ? `<span class="badge ok" dir="ltr">✓ facts approved by an expert reviewer: ${esc(reviewOf(s).reviewer)} · ${esc(reviewOf(s).date || "")}</span>` : ""}
      ${isYoung() || s.level === 0 ? bubble(`Hi ${S.profile.name}! Let's learn “${s.title}” together. Tap 🔊 and I will read it to you.`, "happy") : ""}
      ${official(s) ? `<span class="badge ok">✓ From Oak National Academy, England's national curriculum body · ${oakNote(s)}</span>` : p.requires_verification ? (verified(p, s) ? `<span class="badge ok"><span>✓ facts confirmed by ${s.verification.n_min_publishers || 3}+ independent publishers · checked ${esc((s.verification.checked_utc || "").slice(0, 10))}</span>${checkDue(s) ? " <span>· re-check due</span>" : ""}</span>` : '<span class="badge warn">⏳ reviewer preview: facts not yet confirmed by 3 sources</span>') : '<span class="badge ok">✓ answers checked twice by code</span>'}
      ${/^09|^0421/.test(s.field || "") ? '<div class="card notice">ℹ️ This lesson is general education. It is not medical or legal advice. For a health or legal problem, ask a qualified professional.</div>' : ""}
      <div class="row"><button class="ghost small" id="read">🔊 Read aloud</button>
        ${s.easy || s.deep || s.levels ? `<div class="seg" role="tablist" aria-label="How to explain this lesson">
          <button role="tab" class="small" data-mode="std" aria-selected="true">Standard</button><button role="tab" class="small ghost" data-mode="easy" aria-selected="false">🙂 Easy words</button><button role="tab" class="small ghost" data-mode="deep" aria-selected="false">🔎 Go deeper</button></div>` : ""}</div></div>
      <div class="lesson-side">
      ${warmHtml(WARM)}      ${s.visual ? `<div class="card visual o2"><div class="pic big">${safeSvg(s.visual)}</div></div>` : ""}${lessonMap(p, s)}
      ${s.story && (isYoung() || s.level === 0) ? `<div class="card story o2">${vidi("wink", 48)}<p><b>Story time:</b> ${esc(s.story)}</p></div>` : ""}
      ${s.example ? (s.example.steps.length > 1 ? `<div class="card example o5"><b>Worked example</b><p>${esc(s.example.q)}</p><ol id="steps">${s.example.steps.map((t, i) => `<li ${i ? "hidden" : ""}>${esc(t)}</li>`).join("")}</ol>
        <p id="exans" hidden><b>Answer:</b> ${esc(s.example.a)}</p>
        <div class="row"><button class="small" id="nextstep">Show next step ▶</button><button class="small ghost" id="allsteps">Show all</button></div></div>`
        : `<div class="card example o5"><b>✋ Try this question</b><p>${esc(blank(s.example.q))}</p>${s.example.steps.length ? `<p class="muted small-print">${esc(s.example.steps[0])}</p>` : ""}
        <p id="exans" hidden><b>Answer:</b> ${esc(s.example.a)}</p><div class="row"><button class="small" id="showex">Show the answer</button></div></div>`) : ""}
      ${s.glossary && s.glossary.length ? `<div class="card o4"><b>📖 Key words</b><div class="gloss">${s.glossary.map((g, gi) => `<div class="gcard"><b>${termOf(p, s, gi)}</b><span>${esc(g.definition)}</span><button class="ghost small" data-say="${esc(g.term + ". " + g.definition)}" aria-label="Hear ${esc(g.term)}">🔊</button></div>`).join("")}</div></div>` : ""}
      ${window.VidyaSims && window.VidyaSims.has(s.id) ? '<div class="card sim o7" id="sim"></div>' : ""}
      <div class="o11"><h3>🧑‍🏫 Ask the AI teacher</h3>
      <div class="card"><div class="row"><input id="tq" class="grow" placeholder="Ask about this lesson, or type a sum like 37 × 45" aria-label="Question for the AI teacher"><button id="ask">Ask</button></div>
      <div class="row" style="margin-top:6px"><button class="small ghost" id="aieasy">🙂 Explain in easy words</button><button class="small ghost" id="aideep">🔎 Explain in depth</button></div>
      <div id="ta" aria-live="polite"></div>
      <p class="muted"><span>Answers come only from checked lesson text; sums are worked out by exact calculation.</span> ${S.llm ? "🤖 An AI model on this device writes the wording, and every sentence is checked before you see it." : "No AI model is switched on: answers are taken directly from the lessons."}</p></div></div>
      </div>
      <div class="lesson-main">
      ${(s.objectives || []).length ? `<div class="card goals o1"><b>🎯 What you will learn</b><ul>${s.objectives.map((t) => `<li>${esc(t)}</li>`).join("")}</ul></div>` : ""}
      <div class="card o3" id="bodytext" tabindex="-1" role="region" aria-label="${esc(T("Lesson, standard"))}">${s.body.map((t) => `<p>${esc(t)}</p>`).join("")}</div>
      ${(s.mistakes || []).length ? `<div class="card mistakes o6"><b>⚠️ Common mistakes</b>${s.mistakes.map((m) => `<p class="mis"><span class="mis-x">✗ ${esc(m.mistake)}</span><br><span class="mis-ok">✓ ${esc(m.fix)}</span></p>`).join("")}</div>` : ""}
      ${factsDiffer(s) ? `<div class="card o6">${verified(p, s) ? `<b>✅ Checked facts</b>` : `<b>⏳ <span>Facts to check</span></b>`}<ul class="facts">${s.facts.map((t) => `<li>${esc(t)}</li>`).join("")}</ul></div>` : ""}
      ${s.summary && !repeats(s.summary, [...(s.objectives || []), ...s.body]) ? `<div class="card remember o6"><b>💡 Remember</b><p>${esc(s.summary)}</p></div>` : ""}
      ${s.activity ? `<div class="card activity o8"><b>🏠 Try it at home</b><p>${esc(s.activity)}</p><p class="muted">Ask a grown-up to help with anything hot, sharp or electrical.</p></div>` : ""}
      ${trustPanel(p, s)}
      ${s.parent_tip ? `<div class="card o9"><b>👪 For grown-ups</b><p>${esc(s.parent_tip)}</p></div>` : ""}
      ${finishCard(p, s)}
      <div class="o7" id="lessonacts">${s.items.length ? `<div class="row"><button id="practice" class="grow">✏️ Practise (${s.items.length} questions)</button><button id="quiz" class="ghost grow">📝 Lesson quiz (5)</button></div>${testsFor()[`${p.id}:quiz:${s.id}`] ? `<p class="muted">Best quiz score: ${Math.round(100 * testsFor()[`${p.id}:quiz:${s.id}`].best)}%</p>` : ""}` : ""}</div>
      </div>
      ${s.source ? `<p class="muted small-print credit">Lesson text and quiz from <a href="${esc(s.source.url)}" target="_blank" rel="noopener noreferrer">Oak National Academy</a>, licensed under the <a href="https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/" target="_blank" rel="noopener noreferrer">Open Government Licence v3.0</a>. Adapted for Vidya Open.</p>` : ""}
      ${pagerHtml(p, s)}</div>`, s.title);
    wirePager(p, s); wireFinish(p, s); wireWarm(p, s, WARM);
    $("#read").onclick = () => speak(lessonText, langTag(p, s));
    // D54 levels. Standard = the lesson text as it is. Easy = gate-passed simpler sentences (others unchanged).
    // Deep = built only from text this lesson already has, using the pointer map in s.levels.deep (no new text).
    const LV = s.levels || {}, EZ = LV.easy || {}, DP = LV.deep || null, TIER = LV.tier || "middle";
    const lessonById = (id) => p.skills.find((x) => x.id === id);
    const linkList = (ids, label) => (ids || []).map(lessonById).filter(Boolean).length ? `<p class="lv-nav"><b>${label}</b> ${(ids || []).map(lessonById).filter(Boolean).map((x) => `<button class="linkish" data-go="${esc(x.id)}">${esc(x.title)}</button>`).join(" · ")}</p>` : "";
    const gl = (k) => { const g = (s.glossary || [])[k]; return g ? `<li class="lv-g"><b data-notr>${esc(g.term)}</b>: ${esc(g.definition)}</li>` : ""; };
    const mi = (k) => { const m = (s.mistakes || [])[k]; return m ? `<li class="lv-m"><span class="mis-x">✗ ${esc(m.mistake)}</span><br><span class="mis-ok">✓ ${esc(m.fix)}</span></li>` : ""; };
    // D59 Go deeper: a study block per key point — key words, common mistake, and 1–2 DIFFERENT questions to answer right there
    // (pictures shown, marked like practice). Everything comes from this lesson's own checked text and questions.
    const youngest = parseInt(String(s.ages || "").match(/\d+/) || (TIER === "young" ? 6 : TIER === "middle" ? 11 : 15), 10);
    const showMis = youngest >= 8, showNav = youngest >= 8;
    const qkey = (q) => normTxt(blank(q.prompt)) + "|" + (q.svg ? "pic:" + normTxt(q.answer) : "");
    const pickQs = () => {                    // up to 2 distinct questions per key point; sparse points borrow from the lesson's other questions
      const used = new Set(), seen = new Set(), items = s.items || [];
      const take = (cands, n) => { const out = []; for (const k of cands) { const q = items[k]; if (!q || !q.prompt || used.has(k)) continue;
        const key = qkey(q); if (seen.has(key)) continue; seen.add(key); used.add(k); out.push(k); if (out.length >= n) break; } return out; };
      const per = DP.points.map((pt) => take(pt.q, 2));
      const spare = items.map((_, k) => k).filter((k) => !used.has(k));
      per.forEach((ks, i) => { if (ks.length < 1) per[i] = ks.concat(take(spare, 1)); });
      return { per, shown: used.size, distinct: new Set(items.filter((q) => q && q.prompt).map(qkey)).size };
    };
    const tryQ = (k, ptIndex) => { const q = (s.items || [])[k]; if (!q) return "";
      const ch = q.type === "choice" && (q.choices || []).length ? q.choices : null;
      return `<div class="lv-try" data-k="${k}" data-pt="${ptIndex}"><p class="lv-tq">✋ ${qText(q.prompt)}</p>${q.svg ? `<div class="pic">${safeSvg(q.svg)}</div>` : ""}
        ${ch ? `<div class="choices">${ch.map((c) => `<button type="button" class="ghost small" data-tc="${esc(c)}">${qText(c)}</button>`).join("")}</div>`
             : `<div class="row"><input class="grow lv-ti" aria-label="Your answer" autocomplete="off"><button type="button" class="small lv-tcheck">Check</button></div>`}
        <div class="lv-tfb" aria-live="polite"></div></div>`; };
    const deepHtml = () => {
      if (!DP) return s.body.map((t) => `<p>${esc(t)}</p>`).join("") + (s.deep ? `<p>${esc(s.deep)}</p>` : "");
      const N = DP.points.length, EB = !!S.explainBack, Q = pickQs();
      const cue = (pt) => { const terms = pt.g.map((k) => ((s.glossary || [])[k] || {}).term).filter(Boolean); return terms.length ? `About: <b data-notr>${terms.map(esc).join(", ")}</b>` : ""; };
      const pts = DP.points.map((pt, i) => {
        const sub = [...pt.g.map(gl), ...(showMis ? pt.m.map(mi) : [])].join("");
        const tries = Q.per[i].map((k) => tryQ(k, i)).join("");
        const body = `<p class="lv-kp">${esc(s.body[pt.b])}</p>${sub ? `<ul class="lv-sub">${sub}</ul>` : ""}${tries ? `<div class="lv-tries">${tries}</div>` : ""}`;
        const head = `<div class="lv-cp" aria-hidden="true">${i + 1} / ${N}</div>`;
        if (!EB) return `<div class="lv-pt" data-pt="${i}">${head}${body}</div>`;
        return `<div class="lv-pt eb" data-pt="${i}">${head}<p class="muted">${N === 1 ? "Key point" : `Key point ${i + 1} of ${N}`}. ${cue(pt)}</p>
          <label class="small-print">In your own words, what do you think it says? (Only you see this; it is not saved.)<textarea rows="2" class="ebt"></textarea></label>
          <button type="button" class="small ghost ebshow">Show the lesson's sentence</button>
          <div class="ebans" hidden>${body}<div class="row ebrate" role="group" aria-label="How close were you?"><span class="muted small-print">How close were you?</span>
            <button type="button" class="small ghost" data-rate="good">😀 Close</button><button type="button" class="small ghost" data-rate="ok">😐 Partly</button><button type="button" class="small ghost" data-rate="unsure">😕 Not yet</button></div></div></div>`; }).join("");
      const prog = N > 1 ? `<div class="lv-prog" role="progressbar" aria-label="Key points" aria-valuemin="1" aria-valuemax="${N}" aria-valuenow="1"><i style="width:${100 / N}%"></i><span>Key point 1 of ${N}</span></div>` : "";
      const ebToggle = youngest < 9 ? "" : `<label class="row small-print ebtog"><input type="checkbox" id="ebon" style="width:auto"${EB ? " checked" : ""}> 🗣️ Explain it back: try each point in your own words first</label>`;
      const more = [...DP.more.g.map(gl), ...(showMis ? DP.more.m.map(mi) : [])].join("");
      const rest = (s.items || []).length - Q.shown;
      return ebToggle + prog + (s.deep ? `<p class="lv-sum">${esc(s.deep)}</p>` : "") + pts
        + (more ? `<h4 class="lv-h">More from this lesson</h4><ul class="lv-sub">${more}</ul>` : "")
        + (rest > 0 ? `<div class="row lv-more"><button type="button" class="ghost" id="lvprac">${rest === 1 ? "✏️ Practise 1 more question →" : `✏️ Practise ${rest} more questions →`}</button><button type="button" class="ghost" id="lvquick">📝 Quick check (3 questions)</button></div>` : "")
        + (showNav ? linkList(DP.prev, "Before this:") + linkList(DP.next, "Next:") : "")
        + `<p class="muted small-print">${showMis ? "🔎 Go deeper uses only this lesson's own checked text: key words, common mistakes, questions and where it fits in the course." : "🔎 Go deeper uses only this lesson's own checked text: key words and questions."}</p>`;
    };
    const easyHtml = () => {
      const st = LV.easy_stats || {}, n = st.rewritten || 0, tot = (st.rewritten || 0) + (st.already_easy || 0) + (st.kept_original || 0) + (st.not_yet_processed || 0);
      // D58: a simpler paragraph is a reading help, never a replacement: the lesson's exact checked words are always shown under it
      const changed = s.body.filter((_, j) => EZ[j] !== undefined).length, only = !!S.easyOnly && changed > 0, hidden = s.body.length - changed;
      const paras = s.body.map((t, j) => EZ[j] !== undefined ? `<div class="lv-ez"><p class="lv-easy">${esc(EZ[j])}</p><p class="lv-exact"><span>Exact words:</span> ${esc(t)}</p></div>` : (only ? "" : `<p>${esc(t)}</p>`)).join("")
        + (only && hidden ? `<p class="muted small-print">${hidden === 1 ? "1 unchanged paragraph is hidden." : `${hidden} unchanged paragraphs are hidden.`}</p>` : "");
      const bar = changed ? `<div class="row lv-ezbar"><span class="badge ok">${n === 1 ? "1 sentence simpler" : `${n} sentences simpler`}</span><button type="button" class="small ghost" id="ezonly" aria-pressed="${only}">${only ? "Show the whole lesson" : "Show only the changes"}</button></div>` : "";
      const note = s.levels ? (n ? `<span>${n === 1 ? `1 sentence of ${tot} is in simpler words.` : `${n} sentences of ${tot} are in simpler words.`}</span> <span>Simpler wording is a reading help: three AI checkers compared it with the lesson, but they can miss a small change, so the exact checked words are always shown underneath.</span> <span>${st.already_easy ? "The other sentences were already easy, or stay as written." : "The other sentences stay as written."}</span>`
        : st.already_easy && st.already_easy === tot ? "This lesson is already easy to read." : "These sentences stay as written: no simpler version has passed the meaning check yet.") : "";
      return bar + (s.easy && !only ? `<p class="lv-sum">${esc(s.easy)}</p>` : "") + paras + (note ? `<p class="muted small-print">🙂 ${note}</p>` : "");
    };
    const wireDeep = () => {
      const bt = $("#bodytext");
      if ($("#ebon")) $("#ebon").onchange = (e) => { S.explainBack = e.target.checked; setMode("deep", true); };
      bt.querySelectorAll(".ebshow").forEach((b) => (b.onclick = () => { const box = b.closest(".lv-pt"); box.querySelector(".ebans").hidden = false; b.hidden = true; box.querySelector(".ebans p").focus?.(); }));
      bt.querySelectorAll("[data-rate]").forEach((b) => (b.onclick = () => {
        const r = skillState(p.id, s.id); r.selfcheck = r.selfcheck || { good: 0, ok: 0, unsure: 0 }; r.selfcheck[b.dataset.rate]++; Store.save();
        b.closest(".ebrate").innerHTML = `<span class="muted small-print">${b.dataset.rate === "unsure" ? "That is fine: this point will help most in practice." : "Nice. Keep going."}</span>`; }));
      // D59 try-it questions: marked exactly like practice (M.gradeAnswer), counted in progress and the mistakes schedule
      const mark = (box, given) => {
        const k = +box.dataset.k, q = s.items[k], i = +box.dataset.pt, kp = s.body[(DP.points[i] || {}).b] || "";
        const res = M.gradeAnswer(q, given, gradeOpts(p, q)), ok = res.ok, rec = skillState(p.id, s.id);
        rec.hist.push(ok ? 1 : 0); rec.hist = rec.hist.slice(-20); noteAnswer(p.id, s.id, q, ok);
        if (ok) { rec.pts = rec.pts || []; if (!rec.pts.includes(i)) rec.pts.push(i); }   // the key point this right answer was given under (map tick)
        Store.save();
        if (ok && main.querySelector(".lmap")) { const was = main.querySelector(".lmap").open; main.querySelector(".lmap").outerHTML = lessonMap(p, s); main.querySelector(".lmap").open = was; wireMap(); }
        box.querySelectorAll("button, input").forEach((x) => (x.disabled = true));
        box.querySelectorAll("[data-tc]").forEach((x) => { if (x.dataset.tc === String(q.answer)) x.classList.add("right"); else if (x.dataset.tc === String(given) && !ok) x.classList.add("wrong"); });
        box.querySelector(".lv-tfb").innerHTML = `<p class="${ok ? "ok" : "bad"}"><b>${ok ? "✓ Right!" : "✗ Not yet."}</b>${ok ? "" : ` The answer is <b>${esc(String(q.answer))}</b>.`}</p>`
          + (!ok && q.hint ? `<p class="muted small-print">💡 ${esc(q.hint)}</p>` : "") + (q.explain ? `<p class="small-print">${esc(q.explain)}</p>` : "")
          + whyHtml(s, q);                                         // D59c: the same "only when it really matches" rule as everywhere else
      };
      bt.querySelectorAll(".lv-try [data-tc]").forEach((b) => (b.onclick = () => mark(b.closest(".lv-try"), b.dataset.tc)));
      bt.querySelectorAll(".lv-try .lv-tcheck").forEach((b) => (b.onclick = () => { const box = b.closest(".lv-try"), v = box.querySelector(".lv-ti").value.trim(); if (v) mark(box, v); }));
      bt.querySelectorAll(".lv-try .lv-ti").forEach((inp) => (inp.onkeydown = (e) => { if (e.key === "Enter") { e.preventDefault(); inp.closest(".lv-try").querySelector(".lv-tcheck").click(); } }));
      if ($("#lvprac")) $("#lvprac").onclick = () => viewPractice(p.id, s.id);
      if ($("#lvquick")) $("#lvquick").onclick = () => runTest({ p, skills: [s], n: Math.min(3, s.items.length), title: "Quick check", key: `${p.id}:quick:${s.id}`, passMark: 0.67, back: () => viewLesson(p.id, s.id) });
      const bar = bt.querySelector(".lv-prog");
      if (bar && "IntersectionObserver" in window) {
        const N = bt.querySelectorAll(".lv-pt").length;
        const io = new IntersectionObserver((es) => es.forEach((e) => { if (!e.isIntersecting) return; const i = +e.target.dataset.pt + 1;
          bar.setAttribute("aria-valuenow", i); bar.querySelector("i").style.width = `${(100 * i) / N}%`; bar.querySelector("span").textContent = `Key point ${i} of ${N}`; }), { rootMargin: "-40% 0px -50% 0px" });
        bt.querySelectorAll(".lv-pt").forEach((x) => io.observe(x));
      }
    };
    const plainOf = (m) => m === "easy" ? s.body.map((t, j) => EZ[j] ?? t).join(" ") : m === "deep" ? $("#bodytext").innerText : s.body.join(" ");
    const setMode = (m, quiet) => {
      main.querySelectorAll("[data-mode]").forEach((b) => { const on = b.dataset.mode === m; b.classList.toggle("ghost", !on); b.setAttribute("aria-selected", on); });
      $("#bodytext").innerHTML = m === "easy" ? easyHtml() : m === "deep" ? deepHtml() : s.body.map((t) => `<p>${esc(t)}</p>`).join("");
      $("#bodytext").querySelectorAll("[data-go]").forEach((b) => (b.onclick = () => viewLesson(p.id, b.dataset.go)));
      if (m === "deep") wireDeep();
      if ($("#ezonly")) $("#ezonly").onclick = () => { S.easyOnly = !S.easyOnly; setMode("easy", true); $("#ezonly").focus(); };
      if (!quiet) { S.sessionLevel = m; if (m !== "std") speak(plainOf(m), langTag(p, s));
        const bt = $("#bodytext"); bt.setAttribute("aria-label", T(m === "easy" ? "Lesson in easy words" : m === "deep" ? "Lesson, go deeper" : "Lesson, standard"));
        bt.focus({ preventScroll: false }); say(bt.getAttribute("aria-label")); }   // D59: keyboard and screen-reader users land on the new text   // this study session only; the lasting default is in Settings
    };
    const wireMap = () => main.querySelectorAll(".lm-go").forEach((b) => (b.onclick = () => {
      setMode("deep", true); const el = $("#bodytext").querySelector(`.lv-pt[data-pt="${b.dataset.pt}"]`);
      if (el) { el.setAttribute("tabindex", "-1"); el.scrollIntoView({ block: "start" }); window.scrollBy(0, -70); el.focus({ preventScroll: true }); }
    }));
    wireMap();
    const AGE_Y = { "0–5": 3, "6–10": 6, "11–14": 11, "15–18": 15, "Adult": 18 };
    const autoLevel = () => { const ly = parseInt(String(s.ages || "").match(/\d+/) || (TIER === "young" ? 5 : TIER === "middle" ? 11 : 15), 10);
      const my = S.profile ? AGE_Y[S.profile.age] ?? 18 : 18; return my < ly - 1 ? "easy" : "std"; };
    if (s.easy || s.deep || s.levels) { const pick = S.sessionLevel || S.prefs.readLevel; const start = pick && pick !== "auto" ? pick : autoLevel(); if (start !== "std") setMode(start, true); }
    main.querySelectorAll("[data-mode]").forEach((b) => (b.onclick = () => setMode(b.dataset.mode)));
    main.querySelectorAll("[data-say]").forEach((b) => (b.onclick = () => speak(b.dataset.say, langTag(p, s))));
    if ($("#sim")) window.VidyaSims.mount($("#sim"), s.id);
    if ($("#toEng")) $("#toEng").onclick = () => viewLesson(p.translation.source_pack, s.id);
    if ($("#quiz")) $("#quiz").onclick = () => runTest({ p, skills: [s], n: 5, title: `Lesson quiz: ${s.title}`, key: `${p.id}:quiz:${s.id}` });
    const explain = async (mode) => {
      if (aiAllowed()) {
        $("#ta").innerHTML = '<p class="muted">Thinking…</p>';
        const t = tutorFor(p); t.llm = S.llm;
        $("#ta").innerHTML = renderAnswer(await t.ask(mode === "easy" ? `Explain ${s.title} in very simple words for a child` : `Explain ${s.title} in depth`, s.id));
      } else { setMode(mode); $("#ta").innerHTML = `<p class="muted">Shown above in ${mode === "easy" ? "easy words" : "more depth"}. Switch on the on-device AI in Settings for a personal explanation.</p>`; }
    };
    $("#aieasy").onclick = () => explain("easy"); $("#aideep").onclick = () => explain("deep");
    const revealStep = (all) => {
      const hid = [...main.querySelectorAll("#steps li[hidden]")];
      (all ? hid : hid.slice(0, 1)).forEach((li) => { li.hidden = false; speak(li.textContent, langTag(p, s)); });
      if (!main.querySelector("#steps li[hidden]")) { $("#exans").hidden = false; ["#nextstep", "#allsteps"].forEach((id) => $(id) && ($(id).hidden = true)); }
    };
    if ($("#nextstep")) { $("#nextstep").onclick = () => revealStep(false); $("#allsteps").onclick = () => revealStep(true); }
    if ($("#showex")) $("#showex").onclick = () => { $("#exans").hidden = false; $("#showex").hidden = true; };
    if (isYoung() && S.prefs.autoRead !== false) speak(lessonText, langTag(p, s));
    if ($("#practice")) $("#practice").onclick = () => viewPractice(p.id, s.id);
    const ask = async () => {
      const q = $("#tq").value.trim(); if (!q) return;
      $("#ta").innerHTML = '<p class="muted">Thinking…</p>';
      const t = tutorFor(p); t.llm = aiAllowed() ? S.llm : null;
      const res = await t.ask(q, s.id);
      $("#ta").innerHTML = renderAnswer(res);
    };
    $("#ask").onclick = ask; $("#tq").onkeydown = (e) => { if (e.key === "Enter") ask(); };
  }
  function renderAnswer(res) {
    return res.lines.map((l) => {
      if (l.type === "calc") return `<blockquote>${esc(l.say)}</blockquote><div class="verified">✓ worked out by exact calculation</div>`;
      if (l.ok && l.type === "chat") return `<p>${esc(l.say)}</p>`;
      if (l.ok) return `<blockquote>${esc(l.say)}</blockquote><div class="verified">✓ verified from lesson (${esc(l.source)})</div>`;
      return `<div class="blocked">⛔ A sentence was blocked (${esc(l.rule)}: ${esc(l.why)}).</div>` +
        (l.replacement ? `<blockquote>${esc(l.replacement.text)}</blockquote><div class="verified">✓ shown from lesson instead (${esc(l.replacement.source)})</div>` : "");
    }).join("");
  }

  // ------------------------------------------------------------------ practice
  function explainWrong(it, given) {
    if (it.why && it.why[given]) return " Why: " + it.why[given];
    const d = M.diagnose(it, given) || M.closeness(it, given).note; return d ? " Tip: " + d : "";
  }
  // Mistake doctor (decision D30): what went wrong, the common mistakes for this lesson, and the worked example, in a sheet.
  function doctorSheet(p, s, it, given) {
    document.querySelectorAll(".sheet-wrap").forEach((x) => x.remove());
    const tip = explainWrong(it, given).replace(/^ (Why|Tip): /, ""), ex = s.example;
    const d = document.createElement("div"); d.className = "sheet-wrap"; d.setAttribute("role", "dialog"); d.setAttribute("aria-modal", "true"); d.setAttribute("aria-labelledby", "doctitle");
    d.innerHTML = `<div class="sheet" dir="${enFallback(s) ? "ltr" : p.direction || "ltr"}" lang="${langTag(p, s)}"><h2 id="doctitle">🩺 <span>Let's see what happened</span></h2>
      <p><span class="muted">Your answer:</span> <b>${esc(given || "(blank)")}</b> · <span class="muted">Correct answer:</span> <b>${qText(it.answer)}</b></p>
      ${tip ? `<div class="notice">${esc(tip)}</div>` : ""}
      ${(s.mistakes || []).length ? `<p><b>Mistakes many learners make here</b></p>${s.mistakes.map((m) => `<p class="mis"><span class="mis-x">✗ ${esc(m.mistake)}</span><br><span class="mis-ok">✓ ${esc(m.fix)}</span></p>`).join("")}` : ""}
      ${ex ? `<p><b>Worked example</b></p><div class="worked">${Array.isArray(ex) ? ex.map((x) => `<p>${esc(x)}</p>`).join("") : typeof ex === "string" ? `<p>${esc(ex)}</p>` : `<p><b>${esc(ex.problem || ex.q || "")}</b></p>${(ex.steps || []).map((x) => `<p>${esc(x)}</p>`).join("")}${ex.a ? `<p>✓ ${esc(ex.a)}</p>` : ""}`}</div>` : ""}
      <div class="row"><button id="docok">Got it</button><button class="ghost" id="doclesson">📖 Open the lesson</button></div></div>`;
    document.body.appendChild(d); d.querySelector("#docok").focus();
    d.querySelector("#docok").onclick = () => d.remove(); d.querySelector("#doclesson").onclick = () => { d.remove(); viewLesson(p.id, s.id); };
    d.addEventListener("keydown", (e) => { if (e.key === "Escape") d.remove(); });
  }
  // "How close was it?" bar (decision D25): four small blocks, 1-3 filled. Decoration only; the words say the same thing.
  const closeBar = (level) => `<span class="close-bar" aria-hidden="true">${[1, 2, 3, 4].map((i) => `<i class="${i <= level ? "on" : ""}"></i>`).join("")}</span>`;
  // ---- giving an answer (fix F5): a word bank for words that are hard to type, and fair marking of typed answers
  const isTranslated = (p) => !!p.translation || (p.language && p.language !== "eng" && p.language !== "en");
  const packAnswers = (p) => p._answers || (Object.defineProperty(p, "_answers", { enumerable: false, value: new Set(p.skills.flatMap((s) => (s.items || []).filter((x) => x.type === "text").flatMap((x) => [x.answer, ...(x.alts || [])].map(M.normText)))) }), p._answers);
  const gradeOpts = (p, it) => { const others = new Set(packAnswers(p)); [it.answer, ...(it.alts || [])].forEach((a) => others.delete(M.normText(a))); return { others, strictSpelling: /^literacy/.test(p.id) }; };
  // Word bank: the right word plus up to three other answers from the same lesson (then the same subject). Same order every time for one question.
  function wordBank(p, s, it) {
    const own = new Set([it.answer, ...(it.alts || [])].map(M.normText)), seen = new Set(own), out = [];
    const take = (items) => { for (const x of items) { if (out.length >= 3) break; if (x.type !== "text") continue; const n = M.normText(x.answer); if (!n || seen.has(n)) continue; seen.add(n); out.push(x.answer); } };
    take(s.items); if (out.length < 3) take(p.skills.filter((k) => k !== s && k.level === s.level).flatMap((k) => k.items || [])); if (out.length < 3) take(p.skills.flatMap((k) => k.items || []));
    if (!out.length) return null;
    const all = [it.answer, ...out]; let h = 0; for (const c of it.id || it.prompt) h = (h * 31 + c.codePointAt(0)) >>> 0;
    return all.map((w, i) => [((h >>> (i * 5)) + i * 7919) % 9973, w]).sort((a, b) => a[0] - b[0]).map((x) => x[1]);
  }
  function youngChoices(it) {
    const a = parseInt(it.answer, 10), set = new Set([a]);
    let k = 1; while (set.size < 4) { if (a + k <= 20) set.add(a + k); if (set.size < 4 && a - k >= 0) set.add(a - k); k++; }
    return [...set].sort((x, y) => x - y).map(String);
  }
  function pickItem(s, recIds) {
    const fresh = s.items.filter((it) => !S.session.has(it.id));
    const pool = fresh.length ? fresh : s.items;
    return pool[Math.floor(Math.random() * pool.length)];
  }
  function viewPractice(packId, skillId, review = false) {
    const p = S.packs[packId], s = p.skills.find((x) => x.id === skillId), rec = skillState(p.id, s.id);
    const it = S.keepItem && s.items.includes(S.keepItem) ? S.keepItem : pickItem(s); S.keepItem = null; S.lastItem = it;                       // exposed for automated tests
    const young = isYoung() || s.level === 0;
    const bank = it.type === "text" ? wordBank(p, s, it) : null;
    const useBank = bank && (isTranslated(p) || young || S.bankFor === it.id);      // translated words and young learners: tap, do not type
    const choices = it.type === "choice" ? it.choices : useBank ? bank : young && it.type === "int" && /^\d+$/.test(it.answer) && +it.answer <= 20 ? youngChoices(it) : null;
    show(`<div class="${young ? "young" : ""}" dir="${enFallback(s) ? "ltr" : p.direction || "ltr"}" lang="${langTag(p, s)}"${enFallback(s) ? " data-nonum" : ""}>
      <div class="row"><b class="grow">${esc(s.title)}${review ? " · review" : ""}</b><span class="badge">${rec.hist.filter(Boolean).length} correct</span></div>
      <div class="card"><p style="font-size:1.25rem" id="prompt">${qText(it.prompt)}</p>${it.code ? `<pre class="code" dir="ltr" data-notr data-nonum>${esc(it.code)}</pre>` : ""}
      ${it.svg ? `<div class="pic">${safeSvg(it.svg)}</div>` : ""}
      <div class="row"><button class="ghost small" id="hear" aria-label="Read the question aloud">🔊</button>${it.svg && /class="obj"/.test(it.svg) ? '<span class="muted">Tip: tap each picture to count it!</span>' : ""}</div>
      ${choices ? `<div class="choices">${choices.map((c) => `<button class="ghost" data-c="${esc(c)}">${qText(c)}</button>`).join("")}</div>`
        : `<div class="row answer-row"><input id="ans" class="grow" inputmode="${it.type === "int" ? "numeric" : "text"}" autocomplete="off" aria-label="Your answer" placeholder="${it.type === "frac" ? "e.g. 3/4" : it.type === "dec" ? "e.g. 2.5" : it.type === "text" ? "Type the word" : "Your answer"}" ${it.type === "text" ? 'autocapitalize="none" spellcheck="false"' : ""}><button id="check">Check</button></div>`}
      <div id="fb" class="feedback" role="status"></div><div id="mood" class="mascot-row"></div>
      <div class="row" style="margin-top:10px"><button class="ghost small" id="hint">💡 Hint</button><button class="ghost small" id="lesson">📖 Lesson</button>${bank && !useBank ? '<button class="ghost small" id="bank">🔤 Show choices</button>' : ""}<button class="small" id="next" hidden>Next ➜</button></div></div></div>`, s.title);
    if ($("#bank")) $("#bank").onclick = () => { S.bankFor = it.id; S.keepItem = it; viewPractice(p.id, s.id, review); };
    const lt = langTag(p, s);
    enableTapToCount(main, lt);
    $("#hear").onclick = () => speak(String(it.prompt).replace(/\*\*/g, "").replace(/\{\{\s*\}\}/g, " blank "), lt);
    if (young && S.prefs.autoRead !== false) speak(String(it.prompt).replace(/\*\*/g, "").replace(/\{\{\s*\}\}/g, " blank "), lt);
    $("#lesson").onclick = () => viewLesson(p.id, s.id);
    $("#hint").onclick = () => { $("#fb").className = "feedback"; $("#fb").textContent = it.hint || "Look back at the worked example in the lesson."; };
    let answered = false;
    let secondTry = false;
    const submit = async (given) => {
      if (answered) return; answered = true; S.session.add(it.id);
      const res = useBank ? { ok: String(given) === it.answer, near: false } : M.gradeAnswer(it, given, gradeOpts(p, it)), ok = res.ok;
      const wasMastered = rec.mastered;
      // Second go after a near miss (D25): the first answer was already recorded as "not yet correct"; this one changes no record.
      if (secondTry) {
        const fb2 = $("#fb"); fb2.className = "feedback " + (ok ? "ok second" : "bad");
        fb2.textContent = ok ? "✓ Correct on the second try! Well spotted." : `Not quite. The answer is ${it.answer}.` + explainWrong(it, given);
        $("#mood").innerHTML = vidi(ok ? "cheer" : "think", young ? 88 : 56) + `<span class="muted">${ok ? "You fixed it yourself. To master the lesson, get it right first time next time." : "Mistakes help us learn. Look at the hint and try the next one."}</span>`;
        if (!$("#whybox")) fb2.insertAdjacentHTML("afterend", `<div id="whybox">${whyHtml(s, it)}</div>`);
        say(fb2.textContent); $("#ans").disabled = true; $("#check").disabled = true; $("#next").hidden = false; $("#next").focus(); return;
      }
      rec.hist.push(ok ? 1 : 0); rec.hist = rec.hist.slice(-20); noteAnswer(p.id, s.id, it, ok);
      rec.g = (rec.g || []).concat(choices ? 1 / choices.length : 0.01).slice(-20);      // how much luck this way of answering allows
      if (review) {
        rec.box = ok ? Math.min(rec.box + 1, REVIEW_DAYS.length - 1) : 0; rec.due = Date.now() + REVIEW_DAYS[rec.box] * 864e5;
        if (!ok) { rec.mastered = false; rec.hist = [0]; }  // a failed review withdraws mastery until it is shown again
      }
      if (!rec.mastered && isMastered(rec, s, young)) { rec.mastered = true; rec.masteredAt = Date.now(); rec.box = 0; rec.due = Date.now() + REVIEW_DAYS[0] * 864e5; }
      S.profile.last = Date.now();
      if (ok) { S.profile.stars = (S.profile.stars || 0) + 1; countForGoal(); }
      noteActivity();
      await Store.save();
      const fb = $("#fb");
      const near = !ok && !choices && !review ? M.closeness(it, given, gradeOpts(p, it)) : { level: 0 };
      if (near.level >= 2) {                                         // near miss: say what slipped, do not show the answer, offer one more go
        secondTry = true; answered = false;
        fb.className = "feedback near"; fb.innerHTML = `${closeBar(near.level)} <span>${esc(T(near.note))} ${esc(T("Try once more."))}</span>`;
        $("#mood").innerHTML = vidi("think", young ? 88 : 56) + `<span class="muted">So close! Have one more go.</span>`;
        $("#check").textContent = T("Try again"); say(near.note); $("#ans").focus(); $("#ans").select();
        return;
      }
      fb.className = "feedback " + (ok ? "ok" : "bad");
      fb.textContent = ok ? (rec.mastered && !wasMastered ? "🎉 Correct, and you have mastered this lesson!" : "✓ Correct! Well done. ⭐ +1") + (res.near ? ` Check the spelling: ${it.answer}.` : "") : `Not quite. The answer is ${it.answer}.` + explainWrong(it, given);
      $("#mood").innerHTML = vidi(ok ? "cheer" : "think", young ? 88 : 56) + `<span class="muted">${ok ? "Great job!" : "Mistakes help us learn. Look at the hint and try the next one."}</span>` ;
      if (!ok) { const row = main.querySelector("#next").parentElement, bt = document.createElement("button"); bt.className = "small ghost"; bt.id = "doctor"; bt.textContent = T("🩺 Show me why"); row.insertBefore(bt, $("#next")); }
      if ($("#doctor")) $("#doctor").onclick = () => doctorSheet(p, s, it, given);
      if (ok) confetti();
      if (rec.mastered && !wasMastered) setTimeout(() => badgeModal("Lesson mastered!", `You mastered “${s.title}”. Vidi is proud of you!`), 400);
      say(fb.textContent); if (young) speak(fb.textContent, lt);
      main.querySelectorAll("[data-c]").forEach((b) => { b.disabled = true; if (b.dataset.c === it.answer) b.style.borderColor = "var(--ok)"; });
      fb.insertAdjacentHTML("afterend", `<div id="whybox">${whyHtml(s, it)}</div>`);
      $("#next").hidden = false; $("#next").focus();
    };
    main.querySelectorAll("[data-c]").forEach((b) => (b.onclick = () => submit(b.dataset.c)));
    if ($("#check")) { $("#check").onclick = () => submit($("#ans").value); $("#ans").onkeydown = (e) => { if (e.key === "Enter") submit($("#ans").value); }; $("#ans").focus(); }
    $("#next").onclick = () => viewPractice(p.id, s.id, review);
  }


  // ------------------------------------------------------------------ quizzes, unit tests, level tests
  function shuffle(a) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
  // ------------------------------------------------------------------ D55: Find lessons (filters, sort, saved filters) and the test builder
  async function lessonIndex() {
    if (!S.lindex) { const d = await getJSON("data/lesson_index.json"); const F = d.fields;
      S.lindex = { packs: d.packs, rows: d.rows.map((r) => Object.fromEntries(F.map((k, i) => [k, r[i]]))) }; }
    return S.lindex;
  }
  const AGE_BANDS = [["3–5", 3, 5], ["5–7", 5, 7], ["7–9", 7, 9], ["9–11", 9, 11], ["11–14", 11, 14], ["14–16", 14, 16], ["16–18", 16, 18], ["Adults", 18, 99]];
  const READ_BANDS = [["Easy to read", -99, 4], ["Medium", 4, 8], ["Harder", 8, 99]];
  const LEN_BANDS = [["Up to 5 min", 0, 5], ["6–15 min", 6, 15], ["Over 15 min", 16, 9999]];
  const PROG = ["New", "Started", "Mastered", "Due for review"];
  const SORTS = [["best", "Best next for me"], ["az", "A to Z"], ["short", "Shortest first"], ["easy", "Easiest to read first"], ["level", "By level"], ["due", "Due for review first"]];
  const emptyFilter = () => ({ q: "", subj: [], age: [], cur: [], ks: [], yr: [], board: [], len: [], read: [], has: [], by: [], prog: [], sort: "best" });
  function progressOf(packId, id) {
    const r = (progressFor(packId) || {})[id];
    if (!r || (!r.hist.length && !r.seen)) return "New";
    if (r.mastered && r.due && r.due <= Date.now()) return "Due for review";
    return r.mastered ? "Mastered" : "Started";
  }
  function inMyLanguage(L, row) {
    if (S.prefs.lang === "eng") return true;
    const pk = Object.values(S.packs).find((p) => p.language === S.prefs.lang && p.translation && p.translation.source_pack === L.packs[row.pack].id);
    const s = pk && pk.skills.find((x) => x.id === row.id);
    return !!(s && !enFallback(s) && !mtLow(s));
  }
  function groupTests(L, F) {
    // one test per filter group; a lesson must pass every group (AND), and any chosen value within a group (OR)
    const inBand = (bands, names, lo, hi) => !names.length || names.some((n) => { const b = bands.find((x) => x[0] === n); return b && lo <= b[2] && hi >= b[1]; });
    const words = F.q.trim().toLowerCase().split(/\s+/).filter(Boolean);
    return {
      q: (r) => !words.length || words.every((w) => (r.title + " " + r.unit + " " + L.packs[r.pack].title).toLowerCase().includes(w)),
      subj: (r) => !F.subj.length || F.subj.includes(String(r.field).slice(0, 2)),
      age: (r) => inBand(AGE_BANDS, F.age, r.age_lo, r.age_hi),
      cur: (r) => !F.cur.length || F.cur.includes(r.key_stage ? "England" : "Vidya"),
      ks: (r) => !F.ks.length || F.ks.includes(String(r.key_stage)),
      yr: (r) => !F.yr.length || F.yr.includes(String(r.year)),
      board: (r) => !F.board.length || F.board.some((b) => b === r.exam_board || (b === "Foundation tier" && r.tier === "Foundation") || (b === "Higher tier" && r.tier === "Higher")),
      len: (r) => inBand(LEN_BANDS, F.len, r.minutes, r.minutes),
      read: (r) => inBand(READ_BANDS, F.read, r.reading_grade, r.reading_grade),
      has: (r) => F.has.every((h) => h === "questions" ? r.n_questions : h === "pictures" ? r.has_picture : h === "easier" ? r.easy_sentences : h === "mylang" ? inMyLanguage(L, r) : true),
      by: (r) => !F.by.length || F.by.includes(r.checked_by),
      prog: (r) => !F.prog.length || F.prog.includes(progressOf(L.packs[r.pack].id, r.id)),
    };
  }
  const visibleRows = (L) => L.rows.filter((r) => r.checked_by !== "p" || S.prefs.reviewer);
  function facetCounts(L, F, groups) {
    // how many lessons each choice would give, with every OTHER group's choices applied (standard faceted search)
    const out = {}, rows = visibleRows(L);
    for (const g of groups) {
      const T = groupTests(L, F), others = Object.entries(T).filter(([k]) => k !== g).map(([, f]) => f);
      const base = rows.filter((r) => others.every((f) => f(r)));
      out[g] = (v) => { const T1 = groupTests(L, { ...F, [g]: [v] })[g]; return base.reduce((n, r) => n + (T1(r) ? 1 : 0), 0); };
    }
    return out;
  }
  function filterRows(L, F) {
    const T = Object.values(groupTests(L, F));
    const out = visibleRows(L).filter((r) => T.every((f) => f(r)));
    const pr = (r) => ({ "Due for review": 0, Started: 1, New: 2, Mastered: 3 })[progressOf(L.packs[r.pack].id, r.id)];
    const my = S.profile ? ({ "0–5": 3, "6–10": 6, "11–14": 11, "15–18": 15, Adult: 18 })[S.profile.age] ?? 18 : 18;
    const fit = (r) => (my >= r.age_lo && my <= r.age_hi ? 0 : Math.min(Math.abs(my - r.age_lo), Math.abs(my - r.age_hi)));
    const by = { az: (a, b) => a.title.localeCompare(b.title), short: (a, b) => a.minutes - b.minutes, easy: (a, b) => a.reading_grade - b.reading_grade,
      level: (a, b) => a.level - b.level || a.age_lo - b.age_lo, due: (a, b) => pr(a) - pr(b),
      best: (a, b) => pr(a) - pr(b) || fit(a) - fit(b) || a.level - b.level || a.age_lo - b.age_lo }[F.sort] || (() => 0);
    return out.sort(by);
  }
  async function openRow(L, r) {
    const pid = L.packs[r.pack].id;
    if (!S.packs[pid]) { await openLazy(pid); if (!S.packs[pid]) return; }
    viewLesson(pid, r.id);
  }
  async function viewFinder(start) {
    let L;
    try { L = await lessonIndex(); } catch (e) { toast("The lesson list could not be loaded. Connect to the internet once and it stays on this device."); return viewHome(); }
    const F = Object.assign(emptyFilter(), start || S.prefs.lastFilter || {});
    const saved = () => S.prefs.savedFilters || [];
    const SHORT = { "00": "General skills", "01": "Education", "02": "Arts & humanities", "03": "Social sciences", "04": "Business & law", "05": "Science & maths",
      "06": "Computing", "07": "Engineering & making", "08": "Farming & environment", "09": "Health & care", "10": "Services" };
    const official = (c) => (S.isced.find((f) => f.broad === c) || {}).broad_name || c;
    const subjects = [...new Set(L.rows.map((r) => String(r.field).slice(0, 2)))].sort().map((c) => [c, SHORT[c] || official(c)]);
    const boards = [...new Set(L.rows.map((r) => r.exam_board).filter(Boolean))].sort();
    const chip = (group, val, label) => `<button type="button" class="chip${F[group].includes(val) ? " on" : ""}" aria-pressed="${F[group].includes(val)}" data-g="${group}" data-v="${esc(val)}"${group === "subj" ? ` title="${esc(official(val))}"` : ""}>${esc(label)} <span class="cnt" aria-hidden="true"></span></button>`;
    const grp = (title, group, items, open) => `<details class="fgroup"${open || F[group].length ? " open" : ""}><summary>${esc(title)}${F[group].length ? ` <span class="badge">${F[group].length}</span>` : ""}</summary><div class="chips" role="group" aria-label="${esc(title)}">${items.map(([v, l]) => chip(group, v, l)).join("")}</div></details>`;
    let shown = 30;
    const draw = () => {
      const res = filterRows(L, F), n = res.length, active = Object.entries(F).filter(([k, v]) => Array.isArray(v) && v.length).length + (F.q ? 1 : 0);
      S.prefs.lastFilter = F; Store.savePrefs(S.prefs);
      const FC = facetCounts(L, F, ["subj", "age", "cur", "ks", "yr", "board", "len", "read", "has", "by", "prog"]);
      main.querySelectorAll(".chip[data-g]").forEach((b) => { const c = FC[b.dataset.g](b.dataset.v), on = F[b.dataset.g].includes(b.dataset.v);
        b.querySelector(".cnt").textContent = `(${c.toLocaleString()})`; b.classList.toggle("zero", !c && !on);
        b.setAttribute("aria-label", `${b.firstChild.textContent.trim()}, ${c === 1 ? "1 lesson" : c.toLocaleString() + " lessons"}`); });
      const sub = (r) => (subjects.find((x) => x[0] === String(r.field).slice(0, 2)) || ["", ""])[1].split(",")[0];
      const readLabel = (g) => g <= 4 ? "easy to read" : g <= 8 ? "medium" : "harder";
      $("#fresults").innerHTML = `<div class="row"><b class="grow" aria-live="polite">${n === 1 ? "1 lesson" : `${n.toLocaleString()} lessons`}</b>
          <label class="small">Sort <select id="fsort">${SORTS.map(([v, l]) => `<option value="${v}"${F.sort === v ? " selected" : ""}>${l}</option>`).join("")}</select></label></div>
        <div class="row">${n ? `<button id="ftest">📝 Make a test from ${n === 1 ? "this lesson" : "these lessons"}</button><button class="ghost" id="fstart">▶ Start the first one</button>` : ""}${active ? '<button class="ghost small" id="fsave">⭐ Save this filter</button><button class="ghost small" id="fclear">✕ Clear all</button>' : ""}</div>
        <ol class="flist">${res.slice(0, shown).map((r, i) => `<li><button class="frow" data-i="${i}"><b>${esc(r.title)}</b><span class="muted small-print">${esc(sub(r))} · ages ${r.age_lo}${r.age_hi < 99 ? "–" + r.age_hi : "+"}${r.key_stage ? ` · KS${r.key_stage}${r.year ? " · Year " + r.year : ""}${r.exam_board ? " · " + esc(r.exam_board) : ""}` : ""} · about ${r.minutes} min · ${readLabel(r.reading_grade)}${r.n_questions ? ` · ${r.n_questions} questions` : ""} · ${({ "Due for review": "🔁 due for review", Started: "▶ started", Mastered: "⭐ mastered", New: "new" })[progressOf(L.packs[r.pack].id, r.id)]}</span></button></li>`).join("")}</ol>
        ${n > shown ? `<button class="ghost" id="fmore">Show more (${(n - shown).toLocaleString()} left)</button>` : ""}
        ${!n ? '<p class="muted">No lesson matches all of these. Remove a filter to see more.</p>' : ""}`;
      $("#fsort").onchange = (e) => { F.sort = e.target.value; shown = 30; draw(); };
      main.querySelectorAll(".frow").forEach((b) => (b.onclick = () => openRow(L, res[+b.dataset.i])));
      if ($("#fmore")) $("#fmore").onclick = () => { shown += 60; draw(); };
      if ($("#fstart")) $("#fstart").onclick = () => openRow(L, res[0]);
      if ($("#ftest")) $("#ftest").onclick = () => viewTestBuilder(L, res, F);
      if ($("#fsave")) $("#fsave").onclick = () => { const name = (window.prompt(T("Name this filter"), "") || "").trim(); if (!name) return;
        S.prefs.savedFilters = [{ name, f: JSON.parse(JSON.stringify(F)) }, ...saved().filter((x) => x.name !== name)].slice(0, 12); Store.savePrefs(S.prefs); toast("Filter saved."); viewFinder(F); };
      if ($("#fclear")) $("#fclear").onclick = () => viewFinder(emptyFilter());
    };
    show(`<h2>🎛️ Find lessons</h2>
      <p class="muted">Choose what you want to learn or test. Everything works offline once the lessons are on this device.</p>
      ${saved().length ? `<div class="chips" role="group" aria-label="Saved filters">${saved().map((x, i) => `<span class="chip saved"><button type="button" class="linkish" data-sf="${i}">⭐ ${esc(x.name)}</button><button type="button" class="linkish" data-sfx="${i}" aria-label="${esc(T("Delete saved filter"))} ${esc(x.name)}">✕</button></span>`).join("")}</div>` : ""}
      <form class="card searchbar" id="fq" role="search"><input id="fqi" type="search" class="grow" value="${esc(F.q)}" placeholder="Words in the title or unit" aria-label="Words in the title or unit" autocomplete="off"></form>
      <div class="card filters">
        ${grp("Subject", "subj", subjects, true)}
        ${grp("Age", "age", AGE_BANDS.map((b) => [b[0], b[0]]), true)}
        ${grp("Curriculum", "cur", [["Vidya", "Vidya Open lessons"], ["England", "England national curriculum"]])}
        ${grp("Key stage (England)", "ks", [1, 2, 3, 4].map((k) => [String(k), `Key Stage ${k}`]))}
        ${grp("School year (England)", "yr", Array.from({ length: 11 }, (_, i) => [String(i + 1), `Year ${i + 1}`]))}
        ${grp("Exam board and tier (GCSE)", "board", [...boards.map((b) => [b, b]), ["Foundation tier", "Foundation tier"], ["Higher tier", "Higher tier"]])}
        ${grp("Lesson length", "len", LEN_BANDS.map((b) => [b[0], b[0]]))}
        ${grp("Reading level", "read", READ_BANDS.map((b) => [b[0], b[0]]))}
        ${grp("Must have", "has", [["questions", "Practice questions"], ["pictures", "Pictures"], ["easier", "An easier-words version"], ...(S.prefs.lang !== "eng" ? [["mylang", `Fully in ${langName(S.prefs.lang)}`]] : [])])}
        ${grp("Checked by", "by", [["o", "Oak National Academy (England)"], ["3", "3 independent publishers"]])}
        ${grp("My progress", "prog", PROG.map((x) => [x, x]))}
      </div>
      <div id="fresults"></div>`, "Find lessons");
    main.querySelectorAll(".chip[data-g]").forEach((b) => (b.onclick = () => {
      const g = b.dataset.g, v = b.dataset.v, a = F[g]; const k = a.indexOf(v); k < 0 ? a.push(v) : a.splice(k, 1);
      const on = a.includes(v); b.classList.toggle("on", on); b.setAttribute("aria-pressed", on); shown = 30; draw(); }));
    main.querySelectorAll("[data-sf]").forEach((b) => (b.onclick = () => viewFinder(saved()[+b.dataset.sf].f)));
    main.querySelectorAll("[data-sfx]").forEach((b) => (b.onclick = () => { S.prefs.savedFilters = saved().filter((_, i) => i !== +b.dataset.sfx); Store.savePrefs(S.prefs); viewFinder(F); }));
    let tm; $("#fqi").oninput = (e) => { clearTimeout(tm); tm = setTimeout(() => { F.q = e.target.value; shown = 30; draw(); }, 200); };
    $("#fq").onsubmit = (e) => { e.preventDefault(); F.q = $("#fqi").value; draw(); };
    draw();
  }
  async function viewTestBuilder(L, rows, F) {
    const withQ = rows.filter((r) => r.n_questions);
    const wrongs = (S.profile.wrong || []).filter((w) => withQ.some((r) => L.packs[r.pack].id === w.p && r.id === w.s));
    show(`<h2>📝 Make a test</h2>
      <p class="muted">${withQ.length === 1 ? "1 lesson with questions matches your filter." : `${withQ.length.toLocaleString()} lessons with questions match your filter.`} Questions come only from these lessons' own checked questions.</p>
      <div class="card"><label>Number of questions <select id="tn">${[5, 10, 20, 40].map((n) => `<option${n === 10 ? " selected" : ""}>${n}</option>`).join("")}</select></label>
        <label>Time limit <select id="tt"><option value="0">No time limit</option>${[10, 20, 30, 45, 60].map((m) => `<option value="${m}">${m} minutes</option>`).join("")}</select></label>
        <label>Pass mark <select id="tp">${[50, 60, 70, 80, 90].map((x) => `<option value="${x}"${x === 80 ? " selected" : ""}>${x}%</option>`).join("")}</select></label>
        <label class="row"><input type="checkbox" id="tw"${wrongs.length ? "" : " disabled"}> Only questions I got wrong before ${wrongs.length ? `(${wrongs.length})` : "(none yet)"}</label>
        <p class="muted small-print">Questions are spread across the lessons. Courses not yet on this device are downloaded once (internet needed the first time).</p>
        <div class="row"><button id="tgo">Start the test</button><button class="ghost" id="tback">Back to filters</button></div></div>`, "Make a test");
    $("#tback").onclick = () => viewFinder(F);
    $("#tgo").onclick = async () => {
      const n = +$("#tn").value, mins = +$("#tt").value, pass = +$("#tp").value / 100, onlyWrong = $("#tw").checked;
      let pick = withQ;
      if (onlyWrong) pick = withQ.filter((r) => wrongs.some((w) => w.p === L.packs[r.pack].id && w.s === r.id));
      if (pick.length > n) { const step = pick.length / n; pick = Array.from({ length: n }, (_, i) => pick[Math.floor(i * step)]); }   // spread evenly
      $("#tgo").disabled = true; $("#tgo").textContent = T("Getting questions ready…");
      const skills = []; let missing = 0;
      for (const r of pick) {
        const pid = L.packs[r.pack].id;
        if (!S.packs[pid]) { try { const p = await getJSON(`packs/${pid}.json`); p._integrity = await verifyPack(p); if (p._integrity === "tampered" || p._integrity === "invalid") { missing++; continue; } S.packs[pid] = p; } catch (e) { missing++; continue; } }
        const p = S.packs[pid], s = p.skills.find((x) => x.id === r.id);
        if (!s || !s.items.length || (!verified(p, s) && !S.prefs.reviewer)) { missing++; continue; }
        const sk = onlyWrong ? Object.assign(Object.create(s), { items: s.items.filter((it) => wrongs.some((w) => w.p === pid && w.s === s.id && w.q === it.id)) }) : s;
        Object.defineProperty(sk, "_pk", { value: p, enumerable: false }); skills.push(sk);
      }
      if (missing) toast(missing === 1 ? "1 lesson could not be loaded (offline?), so it was left out." : `${missing} lessons could not be loaded (offline?), so they were left out.`);
      if (!skills.length) { $("#tgo").disabled = false; $("#tgo").textContent = T("Start the test"); return; }
      runTest({ p: skills[0]._pk, skills, n, title: onlyWrong ? "My mistakes test" : "My test", key: `custom:${Date.now()}`, passMark: pass, minutes: mins, back: () => viewFinder(F) });
    };
  }

  // D57: mistakes come back on a schedule (1, 3, then 7 days); two right answers in a row take a question off the list
  const MISTAKE_DAYS = [1, 3, 7], RETRY_MAX = 10;     // at most 10 at a time, oldest first, so a few missed days never become a scary pile
  function noteAnswer(pid, sid, it, ok) {
    if (!S.profile || !it || !it.id) return;
    if (ok) { const r = skillState(pid, sid); r.right = r.right || []; if (!r.right.includes(it.id)) { r.right.push(it.id); if (r.right.length > 200) r.right.shift(); } }   // D59c: map ticks
    const W = (S.profile.wrong = S.profile.wrong || []), k = W.findIndex((w) => w.p === pid && w.s === sid && w.q === it.id);
    if (!ok) { const e = { p: pid, s: sid, q: it.id, step: 0, streak: 0, due: Date.now() + MISTAKE_DAYS[0] * 864e5 }; k < 0 ? W.push(e) : Object.assign(W[k], e); }
    else if (k >= 0) { const w = W[k]; w.streak = (w.streak || 0) + 1;
      if (w.streak >= 2) W.splice(k, 1); else { w.step = Math.min((w.step || 0) + 1, MISTAKE_DAYS.length - 1); w.due = Date.now() + MISTAKE_DAYS[w.step] * 864e5; } }
    if (W.length > 500) W.splice(0, W.length - 500);
  }
  const mistakesDue = () => ((S.profile && S.profile.wrong) || []).filter((w) => (w.due || 0) <= Date.now());
  async function retryMistakes() {
    const due = mistakesDue().sort((a, b) => (a.due || 0) - (b.due || 0)).slice(0, RETRY_MAX), skills = []; let missing = 0;
    for (const pid of [...new Set(due.map((w) => w.p))]) {
      if (!S.packs[pid]) { try { const p = await getJSON(`packs/${pid}.json`); p._integrity = await verifyPack(p); if (p._integrity === "tampered" || p._integrity === "invalid") { missing++; continue; } S.packs[pid] = p; } catch (e) { missing++; continue; } }
      const p = S.packs[pid];
      for (const sid of [...new Set(due.filter((w) => w.p === pid).map((w) => w.s))]) {
        const s = p.skills.find((x) => x.id === sid); if (!s) continue;
        const items = s.items.filter((it) => due.some((w) => w.p === pid && w.s === sid && w.q === it.id)); if (!items.length) continue;
        const sk = Object.assign(Object.create(s), { items }); Object.defineProperty(sk, "_pk", { value: p, enumerable: false }); skills.push(sk);
      }
    }
    if (missing) toast("Some mistakes could not be loaded (offline?), so they were left out.");
    if (!skills.length) return viewHome();
    runTest({ p: skills[0]._pk, skills, n: due.length, title: "Mistakes to retry", key: "mistakes", passMark: 0.8, back: viewHome });
  }
  function drawItems(skills, n) {
    const per = skills.map((s) => shuffle(s.items.slice()).map((it) => ({ s, it })));
    const out = []; let k = 0;
    while (out.length < n && per.some((x) => x.length)) { const q = per[k % per.length]; if (q.length) out.push(q.pop()); k++; }
    return shuffle(out);
  }
  function runTest({ p, skills, n, title, key, level, passMark = 0.8, minutes = 0, back = null }) {
    const qs = drawItems(skills, n), answers = [];
    let i = 0, ended = false;
    const young = isYoung();
    const PK = (s) => s._pk || p;                                    // a built test (D55) mixes lessons from several courses
    const t0 = Date.now(), deadline = minutes ? t0 + minutes * 60000 : 0;
    const left = () => { const ms = Math.max(0, deadline - Date.now()), m = Math.floor(ms / 60000), sec = Math.floor((ms % 60000) / 1000); return `${m}:${String(sec).padStart(2, "0")}`; };
    let ticker = null;
    if (deadline) ticker = setInterval(() => { if (S.locked) { clearInterval(ticker); ended = true; return; }   // disguised: the test is dropped, nothing saved or drawn
      const el = $("#tleft"); if (Date.now() >= deadline) { clearInterval(ticker); if (!ended) { toast("Time is up."); finish(); } } else if (el) el.textContent = left(); }, 1000);
    const ask = () => {
      const { s, it } = qs[i]; S.lastItem = it; const p = PK(s);
      const bank = it.type === "text" && (isTranslated(p) || young) ? wordBank(p, s, it) : null;
      const choices = it.type === "choice" ? it.choices : bank ? bank : young && it.type === "int" && /^\d+$/.test(it.answer) && +it.answer <= 20 ? youngChoices(it) : null;
      show(`<div class="${young ? "young" : ""}"><div class="row"><b class="grow">${esc(title)}</b><span class="badge">Question ${i + 1} of ${qs.length}</span></div>
        ${deadline ? `<p class="muted" role="timer" aria-live="off">⏱ <span id="tleft">${left()}</span> left</p>` : ""}<div class="bar"><i style="width:${(100 * i) / qs.length}%"></i></div>
        <div class="card"><p class="muted">${esc(s.title)}</p><p style="font-size:1.2rem" id="prompt">${qText(it.prompt)}</p>${it.code ? `<pre class="code" dir="ltr" data-notr data-nonum>${esc(it.code)}</pre>` : ""}${it.svg ? `<div class="pic">${safeSvg(it.svg)}</div>` : ""}
        ${choices ? `<div class="choices" role="radiogroup" aria-label="Choose your answer">${choices.map((c) => `<button class="ghost" role="radio" aria-checked="false" data-c="${esc(c)}">${qText(c)}</button>`).join("")}</div>
            <div class="row"><span class="muted grow" id="pickhint">Tap an answer. You can change it before you go on.</span><button id="confirm" disabled>Next ➜</button></div>`
          : `<div class="row answer-row"><input id="ans" class="grow" autocomplete="off" aria-label="Your answer" ${it.type === "text" ? 'autocapitalize="none"' : 'inputmode="text"'}><button id="check">Next ➜</button></div>`}
        <p class="muted">No hints in a test. You will see your results at the end.</p></div></div>`, title);
      const go = (given) => { answers.push({ s, it, given, ok: choices ? String(given) === it.answer : M.gradeAnswer(it, given, gradeOpts(p, it)).ok }); i++; i < qs.length ? ask() : finish(); };
      // in a test a tap only SELECTS (so a slip of the finger can be corrected); "Next" confirms
      let picked = null;
      main.querySelectorAll("[data-c]").forEach((b) => (b.onclick = () => {
        picked = b.dataset.c; main.querySelectorAll("[data-c]").forEach((x) => { const on = x === b; x.classList.toggle("picked", on); x.setAttribute("aria-checked", on ? "true" : "false"); });
        $("#confirm").disabled = false; }));
      if ($("#confirm")) $("#confirm").onclick = () => { if (picked !== null) go(picked); };
      if ($("#check")) { $("#check").onclick = () => go($("#ans").value); $("#ans").onkeydown = (e) => { if (e.key === "Enter") go($("#ans").value); }; $("#ans").focus(); }
    };
    const finish = async () => {
      if (ended || S.locked) return; ended = true; if (ticker) clearInterval(ticker);
      if (!answers.length) { toast("No answers were given."); return back ? back() : viewSubject(p.id); }
      const score = answers.filter((a) => a.ok).length / answers.length, passed = score >= passMark;
      const T = testsFor(), prev = T[key] || { attempts: 0, best: 0, passed: false };
      T[key] = { attempts: prev.attempts + 1, best: Math.max(prev.best, score), last: score, passed: prev.passed || passed, date: Date.now(), title };
      S.profile.stars = (S.profile.stars || 0) + answers.filter((a) => a.ok).length;
      answers.forEach((a) => { skillState(PK(a.s).id, a.s.id).seen = true; });
      answers.forEach((a) => noteAnswer(PK(a.s).id, a.s.id, a.it, a.ok));   // D57 mistakes schedule
      await Store.save();
      const bySkill = {};
      answers.forEach((a) => { const b = (bySkill[a.s.id] = bySkill[a.s.id] || { s: a.s, ok: 0, n: 0 }); b.n++; b.ok += a.ok; });
      const weak = Object.values(bySkill).filter((b) => b.ok < b.n);
      show(`<h2>${passed ? "🎉 Passed!" : "Keep going!"} ${Math.round(100 * score)}%</h2>
        <div class="mascot-row">${vidi(passed ? "cheer" : "think", 80)}<div class="bubble">${passed ? `Brilliant! You scored ${answers.filter((a) => a.ok).length} out of ${answers.length}.` : `You scored ${answers.filter((a) => a.ok).length} out of ${answers.length}. The pass mark is ${Math.round(passMark * 100)}%. Revise the lessons below and try again.`}</div></div>
        <div class="card"><b>Results by lesson</b><table><tr><th>Lesson</th><th>Score</th></tr>${Object.values(bySkill).map((b) => `<tr><td>${esc(b.s.title)}</td><td>${b.ok}/${b.n}</td></tr>`).join("")}</table></div>
        <div class="card"><b>Your answers</b><ol>${answers.map((a) => `<li>${a.ok ? "✅" : "❌"} ${qText(a.it.prompt)}<br><span class="muted">You: ${esc(a.given || "(blank)")}${a.ok ? "" : ` · Correct: ${qText(a.it.answer)}${esc(explainWrong(a.it, a.given))}`}</span>${a.ok ? "" : whyHtml(a.s, a.it)}</li>`).join("")}</ol></div>
        ${weak.length ? `<div class="card"><b>📚 Revise these</b><div class="row">${weak.map((b) => `<button class="small ghost" data-s="${b.s.id}">${esc(b.s.title)}</button>`).join("")}</div></div>` : ""}
        ${minutes ? `<p class="muted">Time used: ${Math.max(1, Math.round((Date.now() - t0) / 60000))} of ${minutes} minutes.${answers.length < qs.length ? (qs.length - answers.length === 1 ? " 1 question was not reached." : ` ${qs.length - answers.length} questions were not reached.`) : ""}</p>` : ""}
        <div class="row"><button id="retake">🔁 Retake</button>${passed && level !== undefined ? '<button id="cert">🎓 Get my certificate</button>' : ""}<button class="ghost" id="back">${back ? "Back to filters" : "Back to subject"}</button></div>`, title);
      if (passed) { confetti(); if (level !== undefined) setTimeout(() => badgeModal("Level passed!", `You passed the ${LEVELS[level].split(" (")[0]} test. Your certificate is ready.`), 500); }
      main.querySelectorAll("[data-s]").forEach((b) => (b.onclick = () => { const a = answers.find((x) => x.s.id === b.dataset.s); viewLesson(PK(a.s).id, b.dataset.s); }));
      $("#retake").onclick = () => runTest({ p, skills, n, title, key, level, passMark, minutes, back });
      $("#back").onclick = () => (back ? back() : viewSubject(p.id));
      if ($("#cert")) $("#cert").onclick = () => viewCertificate(p.id, level);
    };
    if (!qs.length) { tAlert("No questions available yet."); return; }
    ask();
  }

  // ------------------------------------------------------------------ certificates (fingerprinted, checkable offline)
  const certFields = (name, packTitle, levelName, date, score) => [name, packTitle, levelName, date, String(score)].join("|");
  async function viewCertificate(packId, level) {
    const p = S.packs[packId], t = testsFor()[`${packId}:level${level}`];
    if (!t || !t.passed) return;
    const date = new Date(t.date).toISOString().slice(0, 10), score = Math.round(100 * t.best), lvl = LEVELS[level].split(" (")[0];
    const fp = (await sha256Hex(certFields(S.profile.name, p.title, lvl, date, score) + "|" + p.content_sha256)) || "unavailable";
    show(`<div class="certificate" id="certbox">${vidi("cheer", 90)}<h2>Certificate of Achievement</h2><p>This certifies that</p><p class="cert-name">${esc(S.profile.name)}</p>
      <p>passed the <b>${esc(lvl)}</b> level test in <b>${esc(p.title)}</b><br>with a score of <b>${score}%</b> on ${date}.</p>
      <p class="muted">Vidya Open · free education for every human</p><p class="fp">Fingerprint: ${fp.slice(0, 16)}…${fp.slice(-8)}</p>
      <p class="muted small-print">A learning record created on this device. It is not an official qualification. The fingerprint shows the details were not changed: check it in Vidya Open → My certificates → Check a certificate.</p></div>
      <div class="row"><button id="print">🖨️ Print or save as PDF</button><button class="ghost" id="back">Back</button></div>`, "Certificate");
    $("#print").onclick = () => window.print(); $("#back").onclick = () => viewSubject(packId);
  }
  function viewCertificates() {
    const T = testsFor(), got = Object.entries(T).filter(([k, v]) => /:level\d+$/.test(k) && v.passed);
    show(`<h2>🎓 My certificates</h2>${got.length ? `<div class="grid">${got.map(([k, v]) => { const [pid, l] = k.split(":level"); return `<button class="tile done" data-k="${pid}|${l}"><b>${esc(v.title)}</b><div class="muted">${Math.round(100 * v.best)}% · ${new Date(v.date).toLocaleDateString()}</div></button>`; }).join("")}</div>` : '<p class="muted">Pass a level test in any subject to earn a certificate.</p>'}
      <h3>Check a certificate</h3><div class="card"><label>Name<input id="cn"></label><label>Subject title<input id="cp"></label><label>Level<input id="cl"></label><label>Date (YYYY-MM-DD)<input id="cd"></label><label>Score (%)<input id="cs" inputmode="numeric"></label><label>Fingerprint start (first 16 characters)<input id="cf"></label><button id="check">Check</button><p id="cr" aria-live="polite"></p></div>`, "Certificates");
    main.querySelectorAll("[data-k]").forEach((b) => (b.onclick = () => { const [pid, l] = b.dataset.k.split("|"); viewCertificate(pid, +l); }));
    $("#check").onclick = async () => {
      const pk = Object.values(S.packs).find((x) => x.title === $("#cp").value.trim());
      if (!pk) { $("#cr").textContent = "That subject is not installed on this device."; return; }
      const fp = await sha256Hex(certFields($("#cn").value.trim(), pk.title, $("#cl").value.trim(), $("#cd").value.trim(), $("#cs").value.trim()) + "|" + pk.content_sha256);
      $("#cr").textContent = fp && fp.startsWith($("#cf").value.trim().toLowerCase()) && $("#cf").value.trim().length >= 8 ? "✅ The details match the fingerprint." : "❌ The details do not match this fingerprint.";
    };
  }

  // ------------------------------------------------------------------ placement quiz (adaptive, binary search over the lesson order)
  function placement(packId) {
    const p = S.packs[packId], order = vis(p).filter((s) => s.items.length);
    let lo = 0, hi = order.length - 1, asked = 0, confirmFor = null, lastIt = null;
    const maxQ = Math.ceil(Math.log2(order.length + 1)) + 2;
    const step = () => {
      if (lo > hi || asked >= maxQ) return done();
      const mid = Math.floor((lo + hi) / 2), s = order[mid];
      let it = s.items[Math.floor(Math.random() * s.items.length)];
      if (confirmFor === s.id && s.items.length > 1) while (it === lastIt) it = s.items[Math.floor(Math.random() * s.items.length)];
      lastIt = it; asked++;
      const choices = it.type === "choice" ? it.choices : null;
      show(`<h2>🎯 Placement quiz</h2><p class="muted">A few questions to find the right starting lesson. Question ${asked} of up to ${maxQ}.</p>
        <div class="card"><p style="font-size:1.2rem">${qText(it.prompt)}</p>${it.svg ? `<div class="pic">${safeSvg(it.svg)}</div>` : ""}
        ${choices ? `<div class="choices">${choices.map((c) => `<button class="ghost" data-c="${esc(c)}">${qText(c)}</button>`).join("")}</div><div class="row"><button class="ghost" id="dk">I don't know</button></div>` : `<div class="row"><input id="ans" class="grow" aria-label="Your answer" autocomplete="off"><button id="ok">OK</button><button class="ghost" id="dk">I don't know</button></div>`}
        <p class="muted">It is fine not to know. Guessing would start you too high.</p></div>`, "Placement");
      // one lucky answer must not skip lessons: after a right answer a second question from the same lesson must also be right
      const right = (g) => g !== null && (choices ? String(g) === it.answer : M.checkAnswer(it, g));
      const go = (g) => { if (!right(g)) { hi = mid - 1; confirmFor = null; return step(); } if (confirmFor === s.id) { lo = mid + 1; confirmFor = null; } else { confirmFor = s.id; asked--; } step(); };
      main.querySelectorAll("[data-c]").forEach((b) => (b.onclick = () => go(b.dataset.c)));
      $("#dk").onclick = () => go(null);
      if ($("#ok")) { $("#ok").onclick = () => go($("#ans").value); $("#ans").onkeydown = (e) => { if (e.key === "Enter") go($("#ans").value); }; $("#ans").focus(); }
    };
    const done = async () => {
      order.slice(0, lo).forEach((s) => { const r = skillState(p.id, s.id); if (!r.mastered) { r.placed = true; r.due = Date.now() + 864e5; } });
      await Store.save();
      show(`<h2>🎯 Your starting point</h2><div class="mascot-row">${vidi("happy", 72)}<div class="bubble">${lo >= order.length ? "Wow, you already know a lot! Try the level tests." : `Start with “${esc(order[lo].title)}”. Earlier lessons are marked 🎯 and will come back as quick reviews.`}</div></div>
        <button id="go">${lo >= order.length ? "See subject" : "Start this lesson"}</button>`, "Placement");
      $("#go").onclick = () => (lo >= order.length ? viewSubject(p.id) : viewLesson(p.id, order[lo].id));
    };
    step();
  }

  // ------------------------------------------------------------------ flashcards (spaced repetition) and mixed practice
  function viewFlashcards() {
    const P = Store.data.progress; P[S.profile.id] = P[S.profile.id] || {}; const F = (P[S.profile.id].__flash = P[S.profile.id].__flash || {});
    const cards = [];
    Object.values(S.packs).forEach((p) => vis(p).forEach((s) => {
      const r = skillState(p.id, s.id); if (!r.hist.length && !r.mastered && !r.placed && !r.seen) return;
      (s.glossary || []).forEach((g) => cards.push({ id: `${p.id}|${s.id}|${g.term}`, front: g.term, back: g.definition, from: s.title }));
      s.facts.forEach((f, k) => cards.push({ id: `${p.id}|${s.id}|f${k}`, front: `Fact from “${s.title}”`, back: f, from: s.title }));
    }));
    const due = cards.filter((c) => !F[c.id] || F[c.id].due <= Date.now());
    if (!cards.length) { show('<h2>🧠 Flashcards</h2><p class="muted">Start a lesson first. Its words and facts will appear here as flashcards.</p>', "Flashcards"); return; }
    let i = 0;
    const draw = () => {
      if (i >= due.length) { show(`<h2>🧠 All done for today!</h2>${vidi("cheer", 90)}<p>${cards.length} cards in your deck. Come back tomorrow for the next review.</p>`, "Flashcards"); confetti(); return; }
      const c = due[i];
      show(`<h2>🧠 Flashcards</h2><p class="muted">${due.length - i} due today · from “${esc(c.from)}”</p>
        <div class="flash" id="card" tabindex="0" role="button" aria-label="Flip the card"><div class="flash-front">${esc(c.front)}</div><div class="flash-back" hidden>${esc(c.back)}</div></div>
        <div class="row"><button id="flip">Flip</button><button class="ghost" id="again" hidden>😕 Again</button><button id="good" hidden>🙂 I knew it</button></div>`, "Flashcards");
      const flip = () => { $(".flash-back").hidden = false; $("#again").hidden = $("#good").hidden = false; $("#flip").hidden = true; speak(c.back); };
      $("#flip").onclick = flip; $("#card").onclick = flip;
      const rate = async (ok) => { const box = ok ? Math.min(((F[c.id] || {}).box || 0) + 1, 4) : 0; F[c.id] = { box, due: Date.now() + [0.01, 1, 3, 7, 21][box] * 864e5 }; await Store.save(); i++; draw(); };
      $("#again").onclick = () => rate(false); $("#good").onclick = () => rate(true);
    };
    draw();
  }
  function mixedPractice() {
    const pool = Object.values(S.packs).flatMap((p) => vis(p).filter((s) => { const r = skillState(p.id, s.id); return s.items.length && (r.hist.length || r.mastered || r.placed || r.seen); }).map((s) => ({ p, s })));
    if (!pool.length) { show('<h2>🔀 Mixed practice</h2><p class="muted">Practise a few lessons first. Mixed practice then mixes questions from all of them, which helps memory.</p>', "Mixed practice"); return; }
    const byPack = {}; pool.forEach(({ p, s }) => (byPack[p.id] = byPack[p.id] || { p, skills: [] }).skills.push(s));
    const pick = Object.values(byPack)[Math.floor(Math.random() * Object.keys(byPack).length)];
    runTest({ p: pick.p, skills: pick.skills, n: 10, title: `Mixed practice: ${pick.p.title.split(":")[0]}`, key: `${pick.p.id}:mixed`, passMark: 0.7 });
  }

  // ------------------------------------------------------------------ parent / teacher view
  async function viewTeacher() {
    await needPacks(true);                                           // one progress bar per subject: every pack is needed
    // One card per learner (readable on a phone); inside it, one progress bar per subject the learner has started.
    const packs = Object.values(S.packs), ps = Store.data.profiles;
    const card = (pr) => {
      const prog = Store.data.progress[pr.id] || {}, T = prog.__tests || {};
      let mastered = 0, total = 0, tests = 0;
      const rows = packs.map((p) => {
        const P = prog[p.id] || {};
        const m = p.skills.filter((s) => P[s.id]?.mastered).length;
        const tried = p.skills.filter((s) => P[s.id]?.hist?.length).length;
        const passed = Object.entries(T).filter(([k, v]) => k.startsWith(p.id + ":") && v.passed && !k.includes(":quiz:")).length;
        mastered += m; total += p.skills.length; tests += passed;
        if (!tried && !m) return "";
        const pct = Math.round((100 * m) / p.skills.length);
        return `<li class="tv-row"><div class="tv-top"><b>${esc(p.title.split(":")[0])}</b><span class="muted">${m}/${p.skills.length} mastered</span></div>
          <div class="tv-bar" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${pct}" aria-label="${esc(p.title.split(":")[0])}: ${pct}%"><i style="inline-size:${pct}%"></i></div>
          <div class="muted small-print">${tried} started · ${passed} tests passed</div></li>`;
      }).filter(Boolean);
      const notStarted = packs.length - rows.length;
      return `<article class="card tv-card"><div class="tv-head"><span class="tv-emoji" aria-hidden="true">${pr.emoji}</span><div><h3>${esc(pr.name)}</h3>
          <div class="muted small-print">${esc(pr.age || "")} · Last active: ${pr.last ? new Date(pr.last).toLocaleDateString() : "–"}</div></div></div>
        <div class="tv-stats"><div><b>${mastered}</b><span>skills mastered</span></div><div><b>${rows.length}</b><span>subjects started</span></div><div><b>${tests}</b><span>tests passed</span></div></div>
        ${rows.length ? `<ul class="tv-list">${rows.join("")}</ul>` : `<p class="muted">No lessons started yet.</p>`}
        ${notStarted && rows.length ? `<p class="muted small-print">Not started yet: ${notStarted} subjects.</p>` : ""}</article>`;
    };
    show(`<h2>Parent / teacher view</h2><p class="muted">One device can hold a whole class. Nothing leaves the device unless you export it.</p>
      <div class="tv-grid">${ps.map(card).join("") || `<div class="card"><p class="muted">No learners yet.</p></div>`}</div>
      ${S.profile && S.profile.age === "Adult" ? `<div class="card"><h3>Review lessons</h3><p class="muted">For teachers and subject experts: check the facts of lessons that are still waiting for three independent publishers, and approve them by name.</p><button id="reviewgo">🧑‍🏫 Open the review list</button></div>` : ""}
            <div class="row"><button id="exp">⬇️ Export progress file</button><label class="btn ghost">⬆️ Import progress file<input type="file" id="impp" accept=".json" hidden></label></div>
      <p class="muted">The export file contains learners' names and progress. Share it only with people you trust.</p>`, "Teacher view");
    if ($("#reviewgo")) $("#reviewgo").onclick = () => viewReviewList();
    $("#exp").onclick = () => {
      const blob = new Blob([JSON.stringify({ format: "vidya-progress/1", exported: new Date().toISOString(), ...Store.data }, null, 1)], { type: "application/json" });
      const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "vidya-progress.json"; a.click(); URL.revokeObjectURL(a.href);
    };
    $("#impp").onchange = async (e) => {
      try {
        const d = JSON.parse(await e.target.files[0].text()); if (d.format !== "vidya-progress/1") throw 0;
        const have = new Set(Store.data.profiles.map((p) => p.id));
        d.profiles.forEach((p) => { if (!have.has(p.id)) { Store.data.profiles.push(p); Store.data.progress[p.id] = d.progress[p.id] || {}; } });
        await Store.save(); viewTeacher();
      } catch (err) { tAlert("That is not a Vidya Open progress file."); }
    };
  }

  // ------------------------------------------------------------------ settings
  function viewSettings() {
    if (S.prefs.breaks === undefined) S.prefs.breaks = true;
    const pr = S.prefs, chk = (k, label) => `<label class="row"><input type="checkbox" data-k="${k}" ${pr[k] ? "checked" : ""} style="width:auto"> ${label}</label>`;
    const im = I18N && I18N.meta;
    show(`<h2>Settings</h2>
      ${(S.numChoices || []).length ? `<div class="card" id="numcard"><h3>Numbers</h3>
        <label><span>How numbers are written</span><select id="numstyle">${S.numChoices.map((c) => `<option value="${c.id}" data-notr>${esc(c.sample)}</option>`).join("")}</select></label>
        <p class="muted">Lessons, questions and scores use the style you choose. You can type answers in either style; both are marked correct.</p>
        <p class="muted">Choose what your school uses.</p></div>` : ""}
      ${S.profile && S.profile.age === "Adult" ? `<div class="card"><h3>Review lessons</h3><p class="muted">For teachers and subject experts: check the facts of lessons still waiting for three independent publishers, and approve them by name.</p><button id="reviewgo">🧑‍🏫 Open the review list</button></div>` : ""}
      <div class="card"><h3>Goals and breaks</h3>
        <label><span>Daily goal (correct answers)</span><select id="goal"><option value="5">5 a day</option><option value="10">10 a day</option><option value="20">20 a day</option><option value="0">No goal</option></select></label>
        ${chk("breaks", "Remind me to take a break after 25 minutes")}
        <p class="muted">There are no streaks to lose and no adverts. Missing a day is fine.</p></div>
            <div class="card" id="updcard"><h3>Updates</h3>
        <label><span>Look for updates</span><select id="updates"><option value="on">On: ask me when there is one (checked about once a month)</option><option value="off">Off: never look</option></select></label>
        <p class="muted" id="updver" data-notr></p>
        <div class="row"><button class="small" id="updcheck">Check now</button><span class="muted grow" id="updmsg" role="status"></span></div>
        <p class="muted">Nothing updates by itself. Checking only asks the website this app came from; nothing about you is sent. Your progress stays on this device.</p></div>
            <div class="card"><h3>Colours</h3><label><span>Light or dark</span><select id="theme"><option value="auto">Follow this device</option><option value="light">Light</option><option value="dark">Dark</option><option value="saver">Battery saver (black)</option></select></label><p class="muted">Battery saver uses a black screen and no moving effects. It saves the most power on phones with OLED screens.</p></div>
      ${im ? `<div class="card notice"><b>Buttons and menus</b><p class="muted"><span>Machine translation, not yet checked by a native speaker. Anything not translated safely stays in English.</span> <span dir="ltr">${im.translated}/${im.total}</span></p></div>` : ""}
      <div class="card"><h3>Easier to see and hear</h3>${chk("big", "Large text")}${chk("contrast", "High contrast")}${chk("calm", "Reduce movement")}
      <label class="row"><input type="checkbox" id="autoread" ${pr.autoRead !== false ? "checked" : ""} style="width:auto"> Read aloud automatically for young learners</label>
      <label>How lessons open <select id="readlevel">${[["auto", "Automatic (by my age)"], ["std", "Standard"], ["easy", "🙂 Easy words"], ["deep", "🔎 Go deeper"]].map(([v, l]) => `<option value="${v}"${(pr.readLevel || "auto") === v ? " selected" : ""}>${l}</option>`).join("")}</select></label></div>
      <div class="card"><h3>🛡️ Safety mode</h3><p class="muted">When on, Vidya Open opens as a working calculator. Type your PIN and press “=” to open it. Progress is locked with your PIN. Press 🙈 or Esc twice to hide instantly.</p>
      ${pr.safety?.on ? `<button id="safeoff" class="ghost">Turn safety mode off</button>` : `<div class="row"><input id="pin" inputmode="numeric" maxlength="8" placeholder="New PIN (4–8 digits)" class="grow" aria-label="New PIN"><button id="safeon">Turn on</button></div>`}
      <p class="muted">Note: the name on the phone's home screen stays “Vidya Open” once installed; browsers do not let apps rename themselves.</p>
      <p class="muted">Safety mode makes it less likely that someone notices the app at a glance. It cannot guarantee safety. Please think about your own situation.</p></div>
      <div class="card"><h3>🤖 On-device AI tutor (optional)</h3><p class="muted">When it is on, answers are written by an AI model running on this device and are clearly marked. Every sentence is checked against lesson text before you see it. The AI never marks tests: tests are marked by code. Needs a phone or computer with WebGPU and a one-time download of about 1 GB. After that it works offline. Without it, the tutor still answers from your lessons and does exact sums.</p>
      <button id="llm" ${S.llm ? "disabled" : ""}>${S.llm ? "AI tutor is on" : "Turn on AI tutor"}</button><div id="llms" class="muted"></div></div>
      <div class="card"><h3>👩‍🏫 Reviewer mode</h3><label class="row"><input type="checkbox" data-k="reviewer" ${pr.reviewer ? "checked" : ""} style="width:auto"> Show lessons that are still waiting for the 3-source check (for teachers and reviewers)</label></div>
      <div class="card"><h3>Data</h3><button id="wipe" class="ghost" style="border-color:var(--bad);color:var(--bad)">Delete all learners and progress</button></div>`, "Settings", "settings");
    main.querySelectorAll("[data-k]").forEach((c) => (c.onchange = () => { pr[c.dataset.k] = c.checked; Store.savePrefs(pr); applyPrefs();
      if (c.dataset.k === "reviewer" && c.checked) { S.waitingTold = false; loadWaitingPacks().then(tellWaitingMissing); } }));   // D71
    if ($("#numstyle")) { $("#numstyle").value = (pr.numStyles || {})[pr.lang] || S.numChoices[0].id; $("#numstyle").onchange = async (e) => { pr.numStyles = { ...(pr.numStyles || {}), [pr.lang]: e.target.value }; Store.savePrefs(pr); await applyLanguage(); viewSettings(); }; }
    if ($("#reviewgo")) $("#reviewgo").onclick = () => viewReviewList();
    if ($("#goal")) { $("#goal").value = String(S.profile ? goalSize() : 5); $("#goal").onchange = async (e) => { if (S.profile) { S.profile.goal = +e.target.value; await Store.save(); } }; }
    $("#updates").value = pr.updates === "off" ? "off" : "on"; $("#updates").onchange = (e) => { pr.updates = e.target.value; Store.savePrefs(pr); };
    const U = window.VidyaUpdate;
    U.installed().then((m) => { if ($("#updver")) $("#updver").textContent = m ? `${T("This version")}: ${m.version}${m.built ? " · " + m.built : ""}` : T("Updates work when the app is opened from a website and saved for offline use."); });
    $("#updcheck").onclick = async () => { $("#updmsg").textContent = T("Checking…"); const r = await checkForUpdate(true); if ($("#updmsg")) $("#updmsg").textContent = T(r); };
    $("#theme").value = pr.theme || "auto"; $("#theme").onchange = (e) => { pr.theme = e.target.value; Store.savePrefs(pr); applyPrefs(); };
    $("#autoread").onchange = (e) => { pr.autoRead = e.target.checked; Store.savePrefs(pr); };
    $("#readlevel").onchange = (e) => { pr.readLevel = e.target.value; Store.savePrefs(pr); toast("Saved."); };
    if ($("#safeon")) $("#safeon").onclick = async () => {
      const pin = $("#pin").value.trim(); if (!/^\d{4,8}$/.test(pin)) { tAlert("PIN must be 4 to 8 digits."); return; }
      await Store.rekey(pin); pr.safety = { on: true }; Store.savePrefs(pr); say("Safety mode on"); viewSettings();
    };
    if ($("#safeoff")) $("#safeoff").onclick = async () => { await Store.rekey(null); pr.safety = { on: false }; Store.savePrefs(pr); viewSettings(); };
    $("#llm").onclick = async () => {
      if (mayBeUnder13() && !pr.aiGrownUpOk) {
        if (!tConfirm("For children: a parent, guardian or teacher should switch this on. The AI tutor writes answers by computer; every sentence is checked against the lesson, but it can still be unclear. Are you a grown-up, and do you want to switch it on?")) return;
        pr.aiGrownUpOk = true; Store.savePrefs(pr);
      }
      $("#llm").disabled = true;
      try { S.llm = await window.VidyaTutor.loadLLM((t) => ($("#llms").textContent = t)); $("#llms").textContent = "Ready. Works offline from now on."; }
      catch (e) { $("#llms").textContent = e.message || "Could not load the AI tutor on this device."; $("#llm").disabled = false; }
    };
    $("#wipe").onclick = () => { if (tConfirm("Delete everything on this device? This cannot be undone.")) { Store.wipe(); S.prefs = {}; location.reload(); } };
  }

  // ------------------------------------------------------------------ about
  async function viewAbout() {
    let ver = ""; try { ver = (await getJSON("version.json")).version || ""; } catch (e) { /* offline first start: no version shown */ }
    await ensureLanguages();
    let nUi = 0; try { const ix = await getJSON("data/ui/index.json"); nUi = 1 + (Array.isArray(ix) ? ix.length : Object.keys(ix.languages || ix).length); } catch (e) { /* number left out */ }
    // D61: what the app contains, counted from its own data files (never typed by hand, so it cannot go out of date)
    await needPacks(true); await fingerprintLessons();
    const mine = Object.values(S.packs).filter((p) => p.language === S.prefs.lang && !/^oak-/.test(p.id));
    const ready = mine.reduce((a, p) => a + vis(p).filter((x) => S.prefs.reviewer ? verified(p, x) : true).filter((x) => !(S.prefs.lang !== "eng" && enFallback(x))).length, 0);
    const waiting = mine.reduce((a, p) => a + pendingCount(p), 0) + waitingLeft("").reduce((a, x) => a + x.lessons - x.lessons_shown, 0);
    const live = `<p id="livecount">✅ <bdi>${ready}</bdi> <span>lessons are ready to learn on this device</span> · ⏳ <bdi>${waiting}</bdi> <span>are waiting for the fact check</span></p>`;
    let inside = "";
    try {
      const PI = S.packIndex || [], built = PI.filter((x) => x.language === "eng" && !/^oak-/.test(x.id) && !x.topics), oak = PI.filter((x) => /^oak-/.test(x.id));
      const tpi = PI.filter((x) => x.topics), tAll = tpi.reduce((a, x) => a + x.lessons, 0), tOk = tpi.reduce((a, x) => a + x.lessons_shown, 0);
      const [li, mods] = await Promise.all([getJSON("data/lesson_index.json").catch(() => null), getJSON("data/langcourse/modules.json").catch(() => null)]);
      const nl = li && li.rows ? li.rows.length : 0, full = (mods || []).filter((m) => m.tier === 1).length, word = (mods || []).filter((m) => m.tier === 2 || m.tier === 3).length;
      inside = `<ul>${built.length ? `<li><bdi>${built.length}</bdi> <span>subjects written for Vidya Open, from first numbers to university level</span></li>` : ""}
        ${oak.length ? `<li><bdi>${oak.length}</bdi> <span>England national curriculum courses (Oak National Academy), downloaded when first opened</span></li>` : ""}
        ${tAll && S.prefs.lang === "eng" ? `<li id="topicline"><bdi>${tAll.toLocaleString()}</bdi> <span>lessons for more topics, drafted by an AI model and downloaded when first opened.</span> <bdi>${tOk.toLocaleString()}</bdi> <span>can be opened by learners so far (every fact confirmed by 3 publishers, or approved by a named expert); the others wait and stay hidden</span></li>` : ""}
        ${nl ? `<li><bdi>${(nl + (S.prefs.lang === "eng" ? tAll - tOk : 0)).toLocaleString()}</bdi> <span>lessons in all, each with questions</span></li>` : ""}
        ${mods ? `<li><span>Learn a language:</span> <bdi>${full}</bdi> <span>full courses and</span> <bdi>${word}</bdi> <span>word and basics courses</span></li>` : ""}
        <li>Practice with hints, a mistakes list and reviews spaced over days</li><li>Level tests with certificates, flashcards and offline search</li>
        <li>Several learners on one device, bigger text and a battery-saving dark look</li><li>A review mode for teachers</li></ul>`;
    } catch (e) { inside = ""; }
    const nLessons = new Set((S.packIndex || []).filter((x) => x.machine).map((x) => x.language)).size;
    show(`<h2>About Vidya Open</h2>
      <div class="card"><p><b>Free education for every human.</b> Any age, any subject, any language. Works with no internet, costs nothing, keeps your data on your device.</p></div>
      <div class="card" id="inside"><b>What is inside</b>${live}${inside}</div>
      <div class="card" id="charter"><b>Our promise (Ethical Charter)</b>
        <p>Vidya Open is made for learning, and must never be used against learners.</p>
        <ul><li>Nothing about you leaves this device. No server receives it.</li><li>No account. You never sign up or log in to learn.</li><li>No adverts.</li>
          <li>No tracking: no analytics, no fingerprinting, no profiling.</li><li>No fact without its source. You can always see who states it.</li><li>You never pay to learn: not in money, not in data, not in attention.</li></ul>
        <p><b>It must never be used for:</b></p>
        <ul><li>watching, profiling or identifying learners, above all children;</li><li>weapons, military targeting, policing or persecution;</li><li>deceiving learners, or calling something checked when it was not;</li>
          <li>keeping anyone from learning because of payment, identity, gender, religion, caste, nationality, language or politics.</li></ul>
        <p><b>Honesty first.</b> A fact that was not checked is never shown as checked. A machine translation always says so.</p>
        <p class="muted"><span>Welcome: printing lessons (charging only for paper and delivery), paid help for schools, devices with Vidya Open installed, translating and extending it.</span> <span>In every case the learner pays nothing, sees no adverts and gives up no data.</span> <span>Anyone may build on it, but only work that keeps this promise may use the name Vidya Open.</span> <span>Every release has a SHA-256 fingerprint for every file, so a changed copy can be told apart.</span> <span>Full text:</span> <code>ETHICAL_CHARTER.md</code> <span>in the project files.</span></p></div>
      <div class="card"><b>How it stays accurate</b>
        <ul><li>Exercise answers are computed by code and checked a second time by a separate program.</li>
          <li>A lesson fact is shown only after three independent publishers confirm it, or after a named teacher approves it. Lessons from Oak National Academy are shown on the authority of England's national curriculum body, and say so.</li>
          <li>The tutor may only repeat what is written in checked lessons. Any sentence it cannot prove is blocked.</li></ul></div>
      <div class="card"><b>Languages and translation labels</b>
        <p><span>${nUi ? `The app's buttons and menus work in ${nUi} languages, and lessons are translated into ${nLessons} languages.` : "The app's buttons, menus and lessons are translated into many languages."}</span> <span>A lesson is shown in your language only when every one of its sentences has passed our checks. You never see a half-translated lesson.</span></p>
        <ul><li>🟢 <b>Built by code</b>: made from checked words and sentence patterns written for your language; numbers and formulas are copied exactly.</li>
          <li>🔵 <b>Checked</b>: checked by a native speaker, or passed a recorded audit for your language.</li>
          <li>🟡 <b>AI-translated · checked</b>: made by an open translation model and passed every automatic check, but not yet audited. It can still contain mistakes.</li>
          <li>🛠️ <b>Being checked</b>: not ready yet. You can read the lesson in English meanwhile.</li></ul>
        <p class="muted">Word lists use Wikidata (CC0) only after each word passes the same checks and agrees with the translation model.</p></div>
      <div class="card" id="tech"><b>Technology inside</b>
        <ul><li><b>Works with no internet.</b> The whole app runs on the device (an offline web app). Every course file is checked with a SHA-256 fingerprint before it opens.</li>
          <li><b>Private by design.</b> Profiles and progress are encrypted on the device (AES-GCM, 256-bit). Nothing is sent to any server.</li>
          <li><b>Safe updates.</b> Every release has a SHA-256 fingerprint for every file and one Merkle root. The app never updates by itself; it asks first, and checks the release signature (ECDSA P-256) when the release is signed.</li>
          <li><b>Three-source fact check.</b> A fact counts only when three independent publisher families state it, searched across 20 publisher groups. In tests with planted false facts, 0 of 259 and 0 of 654 got through, and 1 of 484 in a fresh trap set. We report that one honestly and keep improving.</li>
          <li><b>Maths checked twice.</b> Every answer is computed by code, then checked again by a second, separate program.</li>
          <li><b>A tutor that cannot make things up.</b> Each sentence it says must be proven from a checked lesson, or it is blocked.</li>
          <li><b>Our own translation engine.</b> An open translation model (NLLB-200) runs on an ordinary processor. Every sentence must keep its numbers and signs, survive a round trip back to English, and pass meaning checks calibrated for each language (LaBSE, WordNet). Sentence patterns written for each language are built by code, with formulas copied exactly. Words from Wikidata are used only after the same checks.</li>
          <li><b>Every language counted.</b> <span>${(S.languages || []).length > 100 ? `${(S.languages || []).length} languages are listed (ISO 639-3), with their own plural rules, local digits and right-to-left scripts.` : "Languages come with their own plural rules, local digits and right-to-left scripts."}</span></li>
          <li><b>Smart offline search</b> that forgives spelling mistakes and understands everyday words.</li>
          <li><b>Learning science.</b> Reviews come back after 1, 3, 7, 21 and 60 days, and mastery allows for lucky guesses.</li>
          <li><b>For everyone.</b> Keyboard and screen-reader friendly, checked for colour contrast, with bigger text and a dark battery-saving look.</li>
          <li><b>Open science.</b> The study is preregistered on OSF, and every run is saved with its fingerprints so anyone can repeat it.</li></ul></div>
      <div class="card"><b>Teachers and reviewers</b><p class="muted">An adult profile can open Settings → Review lessons, check every fact of a waiting lesson and approve it by name. An approval counts only for the exact text that was read. Approvals can be exported and imported, for example to share them across a school. Approving never overrides a source that disagrees.</p></div>
      <div class="card"><b>Made by</b><p>KEYUR SHAILESHKUMAR PATEL (ORCID <span data-nonum data-notr dir="ltr">0009-0008-5261-043X</span>)<br>MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.<br>
      <span class="muted">Conducted independently; not an official Brunel University London project.</span></p></div>
      <div class="card"><b>Licences</b><p class="muted">App code: GNU AGPL-3.0. Lesson content written for Vidya Open: CC BY-SA 4.0. Lessons from others keep their own licence (for example Oak National Academy: Open Government Licence v3.0; machine translations made with NLLB-200: CC BY-NC 4.0). Word data: Wikidata (CC0). Subject map: UNESCO ISCED-F 2013. Language list: ISO 639-3.</p>
      ${ver ? `<p class="muted small-print"><span>Version</span> <bdi dir="ltr" data-nonum data-notr>${esc(ver)}</bdi></p>` : ""}</div>`, "About");
  }

  // ------------------------------------------------------------------ service worker (offline)
  if ("serviceWorker" in navigator && location.protocol !== "file:") navigator.serviceWorker.register("sw.js").catch(() => {});
  // Once a month at most, and only if the learner has left updates On: look for a newer version and ASK (never update silently).
  setTimeout(() => { try { if (window.VidyaUpdate.dueForCheck(Store.prefs())) checkForUpdate(false).catch(() => {}); } catch (e) { /* optional */ } }, 8000);
  boot();
  // ------------------------------------------------------------------ teacher review (decision D34)
  // A named adult reviewer checks each fact of a held lesson and approves it. The approval is stored on this device (encrypted),
  // shows the lesson to learners on this device, and is exported as a file in the format of reviews/approvals.json so the
  // project can add it to the shared record. It is tied to the SHA-256 of the exact text read; if the lesson changes, it lapses.
  // Approving never overrides a contradiction found by the fact check.
  const conflicted = (s) => !!(s.verification && (s.verification.facts || []).some((f) => f.status === "conflict"));
  async function viewReviewList() {
    await needPacks(true); await loadWaitingPacks(); tellWaitingMissing(); await fingerprintLessons();   // the reviewer's list covers every subject (D71: also the packs left out at start)
    const rows = [];
    const reviewable = (p) => p.requires_verification && (p.id.endsWith("-en") || /^topics-/.test(p.id));   // a topic pack (D69) is listed once it was opened on this device
    Object.values(S.packs).filter(reviewable).forEach((p) => p.skills.forEach((s) => {
      const auto = s.verification && s.verification.status === "verified";
      if (!auto) rows.push({ p, s, done: !!localReview(s), conflict: conflicted(s), got: (s.verification && s.verification.n_verified) || 0, of: s.facts.length });
    }));
    rows.sort((a, b) => a.done - b.done || a.conflict - b.conflict || a.s.level - b.s.level || b.got - a.got);
    const done = rows.filter((r) => r.done).length;
    // The list used to show its first 120 rows only, so with more lessons waiting an approved lesson (sorted last) was not on it.
    // Now: the waiting lessons in pages of 120, a choice of subject, and under them every lesson approved on this device.
    const V = (S.revList = S.revList || { pack: "", shown: 120 });
    const open = rows.filter((r) => !r.done), mine = rows.filter((r) => r.done), subjects = [...new Set(open.map((r) => r.p))];
    if (!subjects.some((p) => p.id === V.pack)) V.pack = "";
    const list = V.pack ? open.filter((r) => r.p.id === V.pack) : open;
    const subjName = (p) => (p.topics ? `${p.topics.field_name} · ${LEVELS[p.topics.level].split(" (")[0]}` : p.title.split(":")[0]);
    const tile = (r) => `<button class="tile" data-rv="${r.p.id}|${r.s.id}"><b>${enTag(r.p, esc(r.s.title))}</b><div class="muted">${enTag(r.p, esc(r.p.title.split(":")[0]))} <span>· ${esc(LEVELS[r.s.level].split(" (")[0])}</span></div>
        <div class="muted small-print">${r.done ? "✓ Approved by you" : r.conflict ? "⚠️ A source disagrees: cannot be approved yet" : `${r.got} of ${r.of} facts confirmed automatically`}</div></button>`;
    show(`<h2>Review lessons</h2>
      <div class="card"><p>${rows.length} lessons are waiting. Approved on this device: <b dir="ltr">${done}</b>.</p>
        <p class="muted">Easiest levels first. Check each fact against a source you trust (a textbook, a syllabus, an official website). Approve only what you would teach.</p>
        <div class="row"><button class="ghost small" id="revexp" ${done ? "" : "disabled"}>⬇️ Export my approvals</button>
          <label class="btn ghost small-btn" for="revimp" role="button" tabindex="0">⬆️ Import approvals</label><input type="file" id="revimp" accept="application/json,.json" hidden></div>
        <p class="muted small-print">Import a file exported by a named teacher on another device (for example, for a school). Each approval counts only for the exact lesson text that teacher read.</p></div>
      ${S.prefs.lang === "eng" && topicsIn("").length ? `<p class="muted" id="revtopics">Lessons for more topics are listed here after you open their set once: turn on Reviewer mode in Settings, then choose a subject area on the home screen.</p>
        <p class="muted" id="revai">The lessons for more topics were drafted by an AI model. In our own sample check about 1 lesson in 8 still had a small fault, so please read the whole lesson before you approve it.</p>` : ""}
      ${subjects.length > 1 ? `<label><span>Subject</span><select id="revpack"><option value="">Show all</option>${subjects.map((p) => `<option value="${p.id}"${V.pack === p.id ? " selected" : ""} data-notr>${esc(subjName(p))} (${open.filter((r) => r.p === p).length})</option>`).join("")}</select></label>` : ""}
      <div class="grid" id="revopen">${list.slice(0, V.shown).map(tile).join("")}</div>
      ${list.length > V.shown ? `<button class="ghost" id="revmore">Show more (${(list.length - V.shown).toLocaleString()} left)</button>` : ""}
      ${mine.length ? `<div class="grid" id="revmine" style="margin-top:12px">${mine.map(tile).join("")}</div>` : ""}`, "Review", "home");
    if ($("#revpack")) $("#revpack").onchange = (e) => { V.pack = e.target.value; V.shown = 120; viewReviewList(); };
    if ($("#revmore")) $("#revmore").onclick = () => { V.shown += 120; viewReviewList(); };
    main.querySelectorAll("[data-rv]").forEach((b) => (b.onclick = () => { const [pp, ss] = b.dataset.rv.split("|"); viewReviewLesson(pp, ss); }));
    if ($("#revexp")) $("#revexp").onclick = exportReviews;
    const imp = main.querySelector("label[for=revimp]"); if (imp) imp.onkeydown = (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); $("#revimp").click(); } };
    if ($("#revimp")) $("#revimp").onchange = async (e) => { const f = e.target.files && e.target.files[0]; if (!f) return; const r = await importReviews(await f.text()); toast(r.msg); viewReviewList(); };
  }
  // Import approvals exported by a named reviewer (same format as reviews/approvals.json). Kept only if: kind "facts", a name and
  // role of 3+ characters, a date, the lesson exists, no source contradicts it, and the SHA-256 equals the lesson text here.
  async function importReviews(text) {
    let list; try { list = JSON.parse(text); } catch (e) { return { added: 0, lapsed: 0, bad: 1, msg: "That file is not a Vidya Open approvals file." }; }
    if (!Array.isArray(list)) return { added: 0, lapsed: 0, bad: 1, msg: "That file is not a Vidya Open approvals file." };
    await needPacks(true);
    await Promise.all([...new Set(list.map((a) => a && a.pack))].map(fetchTopicPack));     // approvals of topic lessons (D69): their packs are fetched first
    await loadWaitingPacks([...new Set(list.map((a) => a && a.pack))]);                    // D71: and the added packs left out at start
    await fingerprintLessons();
    let added = 0, lapsed = 0, bad = 0;
    Store.data.reviews = Store.data.reviews || {};
    for (const a of list) {
      const p = a && S.packs[a.pack], s = p && p.skills.find((x) => x.id === a.lesson);
      if (!s || a.kind !== "facts" || !(String(a.reviewer || "").trim().length >= 3) || !(String(a.role || "").trim().length >= 3) || !/^\d{4}-\d{2}-\d{2}$/.test(a.date || "") || conflicted(s)) { bad++; continue; }
      if (a.lesson_sha256 !== s._fp) { lapsed++; continue; }
      Store.data.reviews[revKey(s)] = { pack: a.pack, lesson: a.lesson, kind: "facts", reviewer: String(a.reviewer).trim(), role: String(a.role).trim(), date: a.date, lesson_sha256: a.lesson_sha256, notes: String(a.notes || ""), imported: true };
      added++;
    }
    await Store.save(); revBump();
    return { added, lapsed, bad, msg: (added === 1 ? "Imported 1 approval." : `Imported ${added} approvals.`) + (lapsed ? ` ${lapsed} skipped: the lesson text has changed since it was approved.` : "") + (bad ? ` ${bad} skipped: not a valid approval.` : "") };
  }
  async function viewReviewLesson(packId, skillId) {
    const p = S.packs[packId], s = p.skills.find((x) => x.id === skillId); await fingerprintLessons();
    const me = S.prefs.reviewerId || {}, prior = localReview(s), conflict = conflicted(s);
    show(`<h2>${enTag(p, esc(s.title))}</h2><p class="muted">${enTag(p, esc(p.title))} <span>· ${esc(LEVELS[s.level])}</span></p>
      <div class="card"><b>The lesson</b>${(s.body || []).map((x) => `<p>${esc(x)}</p>`).join("")}</div>
      <div class="card"><b>Facts to check</b><p class="muted">Tick a fact only after checking it yourself.</p>
        ${s.facts.map((f, i) => `<label class="check"><input type="checkbox" class="rvf" ${prior ? "checked" : ""} ${conflict ? "disabled" : ""}> <span>${esc(f)}</span></label>${trustHtml(p, s, i)}`).join("")}</div>
      ${conflict ? `<div class="notice">A published source disagrees with one of these facts, so this lesson cannot be approved until the disagreement is resolved.</div>` : `
      <div class="card"><b>Who is approving</b>
        <label><span>Your full name</span><input id="rvname" autocomplete="name" value="${esc(me.name || "")}"></label>
        <label><span>Your role (for example: secondary science teacher, 10 years)</span><input id="rvrole" value="${esc(me.role || "")}"></label>
        <label><span>Notes (optional)</span><input id="rvnote" value="${esc((prior && prior.notes) || "")}"></label>
        <p class="muted">Your name is shown to learners next to this lesson and is included if you export your approvals. Nothing is sent anywhere by the app.</p>
        <div class="row"><button id="rvok" disabled>✓ Approve the facts</button>${prior ? `<button class="ghost" id="rvundo">Withdraw my approval</button>` : ""}</div></div>`}
      <div class="row"><button class="ghost" id="rvfull">📖 Open the lesson</button><button class="ghost" id="rvback">Back to the list</button></div>`, "Review");
    const ready = () => { if (!$("#rvok")) return; $("#rvok").disabled = !([...main.querySelectorAll(".rvf")].every((c) => c.checked) && $("#rvname").value.trim().length >= 3 && $("#rvrole").value.trim().length >= 3); };
    main.querySelectorAll(".rvf").forEach((c) => (c.onchange = ready)); if ($("#rvname")) { $("#rvname").oninput = ready; $("#rvrole").oninput = ready; ready(); }
    if ($("#rvok")) $("#rvok").onclick = async () => {
      const name = $("#rvname").value.trim(), role = $("#rvrole").value.trim();
      S.prefs.reviewerId = { name, role }; Store.savePrefs(S.prefs);   // not 'reviewer': that is the preview switch that shows all lessons
      Store.data.reviews = Store.data.reviews || {};
      delete Store.data.reviews[s.id];
      Store.data.reviews[revKey(s)] = { pack: p.id, lesson: s.id, kind: "facts", reviewer: name, role, date: new Date().toISOString().slice(0, 10), lesson_sha256: s._fp, notes: $("#rvnote").value.trim() };
      await Store.save(); revBump(); toast("Approved. Learners on this device can now see this lesson."); viewReviewList();
    };
    if ($("#rvundo")) $("#rvundo").onclick = async () => { delete Store.data.reviews[revKey(s)]; delete Store.data.reviews[s.id]; await Store.save(); revBump(); viewReviewList(); };
    $("#rvback").onclick = viewReviewList;
    $("#rvfull").onclick = () => viewLesson(packId, skillId);          // the whole lesson (key words, example, questions); Back returns here
  }
  function exportReviews() {
    const list = Object.values((Store.data && Store.data.reviews) || {});
    const blob = new Blob([JSON.stringify(list, null, 1)], { type: "application/json" }), a = document.createElement("a");
    a.href = URL.createObjectURL(blob); a.download = `vidya-approvals-${new Date().toISOString().slice(0, 10)}.json`; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  }

  // ------------------------------------------------------------------ going back (fix N1)
  // Every screen is remembered, so the phone's Back button, the browser's Back and the ← button in the top bar all go exactly
  // one step back instead of leaving the app. Asking the same screen again (the next practice question) adds no step.
  const NAV = { stack: [], at: -1, busy: false };
  const ROOTS = /^(home|profiles)\|/;                               // top-level screens show no ← button
  // Floating "Continue" button (decision D30): on browsing screens, one tap returns to the lesson the learner was in.
  const FAB_ON = /^(subject|search|certificates|flashcards|field|languages)\|/;
  function updateFab() {
    const cur = NAV.stack[NAV.at], r = S.profile && S.profile.resume, sk = r && S.packs[r.p] && S.packs[r.p].skills.find((x) => x.id === r.s);
    let f = $("#fab");
    if (!sk || !cur || !FAB_ON.test(cur.key) || $("#topbar").hidden) { if (f) f.remove(); return; }
    if (!f) { f = document.createElement("button"); f.id = "fab"; f.className = "fab"; document.body.appendChild(f); }
    f.innerHTML = `<span aria-hidden="true">▶</span> <span class="fab-t">${esc(T("Continue"))}</span>`; f.setAttribute("aria-label", T("Continue") + ": " + sk.title);
    f.onclick = () => viewLesson(r.p, r.s);
  }
  const updateBack = () => { const b = $("#btn-back"), cur = NAV.stack[NAV.at]; if (b) b.hidden = NAV.at <= 0 || !S.profile || !cur || ROOTS.test(cur.key); updateFab(); };
  const langLeak = () => !!(I18N && I18N.language && S.prefs && I18N.language !== S.prefs.lang);
  const track = (name, fn, keyOf) => function (...args) {
    if (!NAV.busy) {
      const key = name + "|" + JSON.stringify(keyOf ? keyOf(...args) : args), cur = NAV.stack[NAV.at];
      if (!cur || cur.key !== key) {
        NAV.stack.length = NAV.at + 1; NAV.stack.push({ key, fn, args }); NAV.at++;
        if (NAV.stack.length > 60) { NAV.stack.shift(); NAV.at--; }
        try { NAV.at === 0 && !history.state ? history.replaceState({ v: 0 }, "") : history.pushState({ v: NAV.at }, ""); } catch (e) { /* history is optional */ }
      }
    }
    // D61: the 'I speak' language of Learn a language holds only inside that course; any other screen is drawn in the app language
    const run = () => { const out = fn.apply(this, args); updateBack(); return out; };
    if (name !== "course" && langLeak()) return applyLanguage().then(run);
    return run();
  };
  viewProfiles = track("profiles", viewProfiles); viewHome = track("home", viewHome);
  viewFieldInfo = track("field", viewFieldInfo); viewLanguages = track("languages", viewLanguages); openCourse = track("course", openCourse);
  viewSearch = track("search", viewSearch, () => []); viewSubject = track("subject", viewSubject); viewLesson = track("lesson", viewLesson);
  viewPractice = track("practice", viewPractice, (a, b) => [a, b]); viewCertificate = track("certificate", viewCertificate); viewCertificates = track("certificates", viewCertificates);
  viewFlashcards = track("flashcards", viewFlashcards); viewTeacher = track("teacher", viewTeacher); viewReviewList = track("review", viewReviewList, () => []); viewReviewLesson = track("reviewlesson", viewReviewLesson); viewSettings = track("settings", viewSettings); viewAbout = track("about", viewAbout);
  window.addEventListener("popstate", (e) => {
    if ($("#topbar").hidden) return;                                  // locked to the calculator: Back must not reveal anything
    let i = e.state && typeof e.state.v === "number" ? e.state.v : 0;
    i = Math.max(0, Math.min(i, NAV.stack.length - 1)); let r = NAV.stack[i]; if (!r) return;
    if (!S.profile && !/^(profiles|teacher|about)\|/.test(r.key)) r = { key: "profiles|[]", fn: viewProfiles, args: [] };   // nobody is chosen: ask who is learning
    try { speechSynthesis.cancel(); } catch (err) { /* ignore */ }
    NAV.at = i; NAV.busy = true;
    if (!/^course\|/.test(r.key) && langLeak()) { applyLanguage().then(() => { try { const out = r.fn.apply(null, r.args); if (out && out.finally) out.finally(() => { NAV.busy = false; updateBack(); }); else { NAV.busy = false; updateBack(); } } catch (err) { NAV.busy = false; } }); return; }
    try { const out = r.fn.apply(null, r.args); if (out && out.finally) out.finally(() => { NAV.busy = false; updateBack(); }); else NAV.busy = false; } catch (err) { NAV.busy = false; }
    updateBack();
  });
  $("#btn-back").onclick = () => history.back();
  document.addEventListener("keydown", (e) => { if (S.lessonKeys) S.lessonKeys(e); });
  S._test = { viewPractice, viewLesson, viewSubject, viewSearch, runTest, vis, nav: NAV, lessonFingerprint, importReviews, tierOf, viewAbout, viewReviewList, finderFor, loadWaitingPacks };                          // entry points for automated tests only
  window.__vidya = S; // for automated tests
  S.openLesson = (pid, sid) => viewLesson(pid, sid); S._nextStep = nextStep; S._vis = vis; S._whyOf = whyOf; S._fitNav = fitNav; S._fitPics = fitPics; S._warmUp = warmUp;   // D59 test hook; draws through show(), so the disguise guard still applies
})();
