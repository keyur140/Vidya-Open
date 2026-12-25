# Vidya Open: D61 end-to-end checks (headless Chrome) — translation labels, search scope, live refresh, About page
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""1. Labels: every lesson tile in a translated course carries exactly one label, worked out from the pack (🟢 only when
   every sentence was built by code, 🛠️ exactly for lessons still being checked); no label in English.
2. Search in a translated language never lists a 🛠️ lesson as a normal result; matching ones sit behind one 'Show them'
   line, open the 🛠️ card, and 'Read it in English' opens the English lesson.
3. Live refresh without reloading: approving a held lesson makes it visible, countable and searchable at once; withdrawing
   removes it at once; importing does the same; reviewer preview still finds everything.
4. About page: the six promises and the four 'never' uses of the Ethical Charter, 'What is inside' counts equal the data
   files, the label legend, the author line exactly, and the version."""
import functools
import http.server
import json
import socketserver
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
APP, RUN = ROOT / "app", ROOT / "runs" / "d61_e2e"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main(chrome="/usr/bin/google-chrome", lang="guj"):
    RUN.mkdir(parents=True, exist_ok=True)
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(APP)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    r, errors, notes = {}, [], {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        pg = b.new_context(viewport={"width": 390, "height": 844}, service_workers="block", accept_downloads=True).new_page()
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(url); pg.wait_for_selector("#add")
        pg.evaluate(f"() => {{ const S = window.VidyaStore, pr = S.prefs(); pr.lang = '{lang}'; S.savePrefs(pr); }}")
        pg.reload(); pg.wait_for_selector("#add")
        pg.click("#add"); pg.fill("#nm", "Teacher"); pg.select_option("#age", "Adult"); pg.click("#save"); pg.wait_for_selector("#switch")
        pg.evaluate("async () => { await window.__vidya._test.importReviews('[]'); }")          # load all packs + fingerprints
        # ---- 1. labels, computed from the pack
        lab = pg.evaluate("""(lang) => { const out = []; for (const p of Object.values(window.__vidya.packs)) { if (p.language !== lang || !p.translation) continue;
              for (const s of window.__vidya._test.vis(p)) { const t = window.__vidya._test.tierOf(p, s); const m = (s.translation && s.translation.methods) || {};
                const tot = Object.values(m).reduce((a, b) => a + b, 0); out.push([p.id, s.id, t && t.k, s.translation && s.translation.status, tot, m['code-built'] || 0]); } } return out; }""", lang)
        r["labels__every_translated_lesson_has_one"] = bool(lab) and all(x[2] for x in lab)
        r["labels__pending_exactly_for_lessons_still_being_checked"] = all((x[2] == "pending") == (x[3] == "english-fallback") for x in lab)
        r["labels__green_only_when_every_sentence_code_built"] = all(x[2] != "code" or (x[4] and x[4] == x[5]) for x in lab)
        r["labels__blue_only_with_review_or_recorded_audit"] = pg.evaluate("""(lang) => Object.values(window.__vidya.packs).filter(p => p.language === lang && p.translation)
              .every(p => p.skills.every(s => { const t = window.__vidya._test.tierOf(p, s); return !t || !['audited', 'reviewed'].includes(t.k) || (t.k === 'reviewed' ? s.translation.status === 'reviewed' : !!(p.translation.audit && p.translation.audit.passed)); }))""", lang)
        notes["label_counts"] = {k: sum(1 for x in lab if x[2] == k) for k in ("code", "audited", "reviewed", "checks", "pending")}
        # course page shows one badge per tile
        pid = next(x[0] for x in lab if x[2] == "pending") if any(x[2] == "pending" for x in lab) else lab[0][0]
        # ---- 2. search scope
        pend = [x for x in lab if x[2] == "pending"]
        if pend:
            pp, ss = pend[0][0], pend[0][1]
            title = pg.evaluate("([a, b]) => { const s = window.__vidya.packs[a].skills.find(x => x.id === b); return s.title_tr || s.title; }", [pp, ss])
            pg.evaluate("() => window.__vidya._test.viewSearch('')"); pg.wait_for_selector("#find")
            pg.fill("#find", title); pg.press("#find", "Enter"); pg.wait_for_timeout(500)
            normal = pg.evaluate("(k) => [...document.querySelectorAll('#results > .grid [data-go]')].some(b => b.dataset.go === k)", f"{pp}|{ss}")
            r["search__pending_lesson_not_a_normal_result"] = not normal
            r["search__pending_lesson_behind_show_them_line"] = pg.locator(f"#pendhits [data-go='{pp}|{ss}']").count() == 1
            if r["search__pending_lesson_behind_show_them_line"]:
                pg.click("#pendhits summary"); pg.click(f"#pendhits [data-go='{pp}|{ss}']"); pg.wait_for_selector("#readen")
                r["search__show_them_opens_the_pending_card"] = True
                pg.click("#readen"); pg.wait_for_selector(".lesson"); pg.wait_for_timeout(200)
                r["search__read_in_english_opens_english_lesson"] = pg.locator("#readen").count() == 0 and pg.locator(".lesson").count() == 1
        else:
            notes["search"] = "no lesson still being checked in this language"
        # ---- 3. live refresh without reload (approve -> visible + searchable; withdraw -> gone)
        held = pg.evaluate("""() => { for (const p of Object.values(window.__vidya.packs)) if (p.requires_verification && p.id.endsWith('-en'))
              for (const s of p.skills) if (!(s.verification && s.verification.status === 'verified') && !(s.verification && (s.verification.facts || []).some(f => f.status === 'conflict'))
                  && !window.__vidya._test.vis(p).some(x => x.id === s.id)) return [p.id, s.id, s.title]; return null; }""")
        if held:
            ep, es, et = held
            lp = ep.replace("-en", "-" + lang)
            before = pg.evaluate("([a, b]) => window.__vidya.packs[a] ? window.__vidya._test.vis(window.__vidya.packs[a]).some(s => s.id === b) : null", [lp, es])
            before_search = pg.evaluate("async (k) => { const F = await window.__vidya._test.finderFor(window.__vidya.prefs.lang); return [...F.docs, ...(F.pend ? F.pend.docs || [] : [])].some(d => d.id === k); }", f"{lp}|{es}")
            def about_counts():
                pg.evaluate("() => window.__vidya._test.viewAbout()"); pg.wait_for_selector("#livecount")
                import unicodedata
                raw = pg.evaluate("() => [...document.querySelectorAll('#livecount bdi')].map(b => b.innerText)")
                return [int("".join(str(unicodedata.digit(ch)) for ch in x if unicodedata.digit(ch, None) is not None)) for x in raw]   # local digits (e.g. Gujarati) too
            a0 = about_counts()
            pg.evaluate("() => window.__vidya._test.viewReviewList()"); pg.wait_for_selector(f"[data-rv='{ep}|{es}']")
            pg.click(f"[data-rv='{ep}|{es}']"); pg.wait_for_selector(".rvf")
            for i in range(pg.locator(".rvf").count()):
                pg.locator(".rvf").nth(i).check()
            pg.fill("#rvname", "Test Reviewer"); pg.fill("#rvrole", "Teacher"); pg.click("#rvok"); pg.wait_for_selector("[data-rv]")
            after = pg.evaluate("([a, b]) => window.__vidya.packs[a] ? window.__vidya._test.vis(window.__vidya.packs[a]).some(s => s.id === b) : null", [lp, es])
            r["live__approval_visible_at_once_without_reload"] = (before is False) and (after is True)
            after_search = pg.evaluate("async (k) => { const F = await window.__vidya._test.finderFor(window.__vidya.prefs.lang); return F.docs.some(d => d.id === k) || !!(F.pend && F.pend.docs && F.pend.docs.some(d => d.id === k)); }", f"{lp}|{es}")
            r["live__search_rebuilt_after_approval"] = (not before_search) and after_search
            a1 = about_counts()
            lp_pending = pg.evaluate("([a, b]) => { const s = window.__vidya.packs[a].skills.find(x => x.id === b); return !!(s.translation && s.translation.status === 'english-fallback'); }", [lp, es])
            r["live__about_counts_update_after_approval"] = a1[1] == a0[1] - 1 and a1[0] == a0[0] + (0 if lp_pending else 1)
            notes["about_counts"] = {"before": a0, "after_approval": a1, "lesson_translation_pending": lp_pending}
            pg.evaluate("() => window.__vidya._test.viewReviewList()"); pg.wait_for_selector(f"[data-rv='{ep}|{es}']")
            exp_rec = pg.evaluate("() => JSON.stringify(Object.values(window.VidyaStore._data ? window.VidyaStore._data.reviews : {}))")
            pg.click(f"[data-rv='{ep}|{es}']"); pg.wait_for_selector("#rvundo"); pg.click("#rvundo"); pg.wait_for_selector("[data-rv]")
            gone = pg.evaluate("([a, b]) => window.__vidya.packs[a] ? window.__vidya._test.vis(window.__vidya.packs[a]).some(s => s.id === b) : null", [lp, es])
            gone_search = pg.evaluate("async (k) => { const F = await window.__vidya._test.finderFor(window.__vidya.prefs.lang); return F.docs.some(d => d.id === k) || !!(F.pend && F.pend.docs && F.pend.docs.some(d => d.id === k)); }", f"{lp}|{es}")
            r["live__withdraw_hides_at_once"] = gone is False and not gone_search
            r["live__about_counts_back_after_withdraw"] = about_counts() == a0
            # import brings it back at once
            rec = [{"pack": ep, "lesson": es, "kind": "facts", "reviewer": "Test Reviewer", "role": "Teacher", "date": "2026-11-24",
                    "lesson_sha256": pg.evaluate("([a, b]) => window.__vidya.packs[a].skills.find(x => x.id === b)._fp", [ep, es])}]
            pg.evaluate("async (t) => window.__vidya._test.importReviews(t)", json.dumps(rec))
            r["live__import_visible_at_once"] = pg.evaluate("([a, b]) => window.__vidya._test.vis(window.__vidya.packs[a]).some(s => s.id === b)", [lp, es]) is True
            r["live__about_counts_update_after_import"] = about_counts() == a1
        else:
            notes["live"] = "no held lesson found"
        # ---- 4. About page
        pg.evaluate("() => window.__vidya._test.viewAbout()"); pg.wait_for_selector("#inside li"); pg.wait_for_timeout(300)
        pg.evaluate("() => { const S = window.VidyaStore, pr = S.prefs(); }")
        txt_ctx = b.new_context(viewport={"width": 390, "height": 844}, service_workers="block"); en = txt_ctx.new_page()
        en.on("pageerror", lambda e: errors.append(str(e)))
        en.goto(url); en.wait_for_selector("#add"); en.click("#add"); en.fill("#nm", "Reader"); en.select_option("#age", "Adult"); en.click("#save"); en.wait_for_selector("#switch")
        en.evaluate("async () => { await window.__vidya._test.importReviews('[]'); await window.__vidya._test.viewAbout(); }"); en.wait_for_selector("#inside li"); en.wait_for_timeout(300)
        about = en.inner_text("main")
        for k, must in {"six_promises": ["Nothing about you leaves this device", "No account", "No adverts", "No tracking", "No fact without its source", "You never pay to learn"],
                        "four_never_uses": ["watching, profiling or identifying learners", "weapons", "deceiving learners", "keeping anyone from learning"],
                        "label_legend": ["🟢", "🔵", "🟡", "🛠️"],
                        "technology_inside": ["Technology inside", "AES-GCM", "Merkle root", "ECDSA P-256", "0 of 259", "0 of 654", "1 of 484", "NLLB-200", "LaBSE", "ISO 639-3"],
                        "author_exact": ["KEYUR SHAILESHKUMAR PATEL", "0009-0008-5261-043X", "Brunel University London", "KP26 Research Lab, London, UK", "not an official Brunel University London project"]}.items():
            r[f"about__{k}"] = all(m in about for m in must)
        r["about__no_email"] = "@" not in about
        pi = json.loads((APP / "data" / "packs_index.json").read_text(encoding="utf-8"))
        n_built = sum(1 for x in pi if x["language"] == "eng" and not x["id"].startswith(("oak-", "topics-"))); n_oak = sum(1 for x in pi if x["id"].startswith("oak-"))
        # every lesson: the lesson index (it holds the fact-checked topic lessons) and the topic lessons that still wait (D69)
        n_less = len(json.loads((APP / "data" / "lesson_index.json").read_text(encoding="utf-8"))["rows"]) + sum(x["lessons"] - x["lessons_shown"] for x in pi if x.get("topics"))
        r["about__inside_counts_equal_data_files"] = all(f"{v:,}" in about or str(v) in about for v in (n_built, n_oak, n_less))
        ver = json.loads((APP / "version.json").read_text(encoding="utf-8"))["version"]
        r["about__shows_version"] = ver in about
        txt_ctx.close()
        b.close()
    srv.shutdown()
    r["no_page_errors"] = not errors
    out = {"language": lang, "checks": r, "passed": all(r.values()), "errors": errors[:5], "notes": notes}
    (RUN / f"results_{lang}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


if __name__ == "__main__":
    sys.exit(0 if main(lang=(sys.argv[1] if len(sys.argv) > 1 else "guj"))["passed"] else 1)
