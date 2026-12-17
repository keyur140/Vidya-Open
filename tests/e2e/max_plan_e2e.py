# Vidya Open: browser regression test for the D59 "max plan" lesson page.
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
# Conducted independently; not an official Brunel University London project. Licence: AGPL-3.0-only.
"""Checks, on a phone-sized screen (390x844):
  - no question removed at build time (runs/levels/hidden_questions.json) is reachable in any pack
  - "Next" on every lesson resolves: next lesson, course page, or certificate/test; never disabled
  - Explain it back is absent when the youngest age of a lesson is under 9; mistakes shown from age 8
  - Go deeper try-it questions are marked, with feedback and "Why?"
  - the finish card, Easy "Show only the changes", focus moves to the lesson text on a mode switch
  - bold markers (**word**) are drawn as bold, never shown as asterisks
  - the floating bar never covers the last lesson card
"""
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).parent))
from app_e2e import SHOTS, serve  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def youngest(ages):
    m = re.search(r"\d+", str(ages or "")); return int(m.group()) if m else None


def main(chrome="/usr/bin/google-chrome"):
    srv = serve(); url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    R, errors = {}, []
    DOCS = ROOT / "docs" / "screenshots"

    def shot(name):
        pg.screenshot(path=str(SHOTS / f"{name}.png")); pg.screenshot(path=str(DOCS / f"{name}.png"))
    removed = json.loads((ROOT / "runs/levels/hidden_questions.json").read_text())["removed"]
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        pg = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2).new_page()
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.on("console", lambda m: errors.append(m.text) if m.type == "error" and "404" not in m.text else None)
        pg.goto(url); pg.wait_for_selector("#add")
        pg.click("#add"); pg.fill("#nm", "Asha"); pg.select_option("#age", "Adult"); pg.click("#save")
        pg.wait_for_selector("text=Hello Asha")
        pg.wait_for_function("() => window.__vidya.loading && window.__vidya.loading.done >= window.__vidya.loading.total", timeout=120000)
        en = sorted(x.stem for x in (ROOT / "app/packs").glob("*.json") if x.stem.startswith("oak-") or x.stem.endswith("-en"))
        pg.evaluate("""async (ids) => { for (const id of ids) if (!window.__vidya.packs[id]) window.__vidya.packs[id] = await (await fetch('packs/' + id + '.json')).json(); }""", en)
        R["_english_packs_loaded"] = len(en)
        # 1. no removed question is reachable from any pool (all pools draw from pack items)
        R["no_broken_question_in_any_pack"] = pg.evaluate("""(rm) => { const all = Object.values(window.__vidya.packs).flatMap(p => p.skills).flatMap(s => s.items || []);
            const ids = new Set(all.map(i => i.id)), prompts = new Set(all.map(i => i.prompt)); return rm.every(r => !ids.has(r.item) && !prompts.has(r.prompt)); }""", removed)
        R["removed_list_is_small_and_logged"] = 0 < len(removed) < 100
        # 2. Next always resolves (checked on data for every lesson, then clicked on real last lessons)
        nx = pg.evaluate("""() => { const S = window.__vidya, bad = []; let n = 0;
            for (const p of Object.values(S.packs)) { const v = S._vis(p);
              for (const s of v) { n++; const r = S._nextStep(p, s);
                if (r.next ? (r.next === s || !v.includes(r.next)) : !r.levelEnds) bad.push(p.id + ':' + s.id); } }
            return { n, bad: bad.slice(0, 5), nbad: bad.length }; }""")
        R["_next_checked_lessons"] = nx["n"]
        R["next_resolves_for_every_lesson"] = nx["nbad"] == 0 and nx["n"] > 5000
        last = pg.evaluate("""() => { const p = window.__vidya.packs['maths-en']; return [p.id, p.skills[p.skills.length-1].id]; }""")
        pg.evaluate("([a,b]) => window.__vidya.openLesson(a,b)", last); pg.wait_for_selector(".pager")
        nb = pg.locator(".pager button").last
        R["next_never_disabled_on_last_lesson"] = not nb.is_disabled()
        pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)"); pg.wait_for_timeout(500); shot("64_next_on_last_lesson")
        nb.click(); pg.wait_for_timeout(400); shot("65_course_page_after_last_lesson")
        R["next_on_last_lesson_opens_course_page"] = pg.locator("[data-mode]").count() == 0 and pg.locator("h2").count() >= 1
        # 3. age rules: pick a lesson for under-9s and one starting at 8
        young = pg.evaluate("""() => { for (const p of Object.values(window.__vidya.packs)) for (const s of p.skills) { const m = String(s.ages||'').match(/\\d+/); if (m && +m[0] < 8 && s.levels) return [p.id, s.id]; } }""")
        eight = pg.evaluate("""() => { for (const p of Object.values(window.__vidya.packs)) for (const s of p.skills) { const m = String(s.ages||'').match(/\\d+/); if (m && +m[0] === 8 && s.levels && (s.mistakes||[]).length) return [p.id, s.id]; } }""")
        if young:
            pg.evaluate("([a,b]) => window.__vidya.openLesson(a,b)", young); pg.wait_for_selector("[data-mode='deep']")
            pg.click("[data-mode='deep']"); pg.wait_for_timeout(300)
            R["explain_it_back_hidden_under_9"] = "Explain it back" not in pg.inner_text("#bodytext")
        if eight:
            pg.evaluate("([a,b]) => window.__vidya.openLesson(a,b)", eight); pg.wait_for_selector("#bodytext")
            R["mistakes_shown_from_age_8"] = pg.locator(".o6").count() >= 1 and "mistake" in pg.inner_text(".lesson").lower()
        # 4. Go deeper try-it, Why?, focus
        mid = pg.evaluate("""() => { for (const p of Object.values(window.__vidya.packs)) for (const s of p.skills) { const m = String(s.ages||'').match(/\\d+/); if (m && +m[0] >= 11 && s.levels && s.levels.deep && (s.items||[]).length >= 4 && p.id.startsWith('oak-science')) return [p.id, s.id]; } }""")
        pg.evaluate("([a,b]) => window.__vidya.openLesson(a,b)", mid); pg.wait_for_selector("[data-mode='deep']")
        pg.click("[data-mode='deep']"); pg.wait_for_timeout(300)
        R["focus_moves_to_lesson_text_on_mode_switch"] = pg.evaluate("document.activeElement && document.activeElement.id") == "bodytext"
        R["deep_has_try_it_questions"] = pg.locator(".lv-try").count() >= 1
        box = pg.locator(".lv-try").first
        if box.locator("[data-tc]").count(): box.locator("[data-tc]").first.click()
        else: box.locator(".lv-ti").fill("x"); box.locator(".lv-tcheck").click()
        pg.wait_for_timeout(200)
        R["try_it_is_marked_with_feedback"] = box.locator(".lv-tfb").inner_text().strip() != ""
        R["why_at_most_once_per_answer"] = box.locator(".why").count() <= 1
        wc = pg.evaluate("""() => { const S = window.__vidya; let n = 0, w = 0;
            for (const p of Object.values(S.packs)) for (const s of S._vis(p)) for (const it of (s.items || [])) { n++; if (S._whyOf(s, it)) w++; }
            return { questions: n, with_why: w }; }""")
        R["_why_coverage"] = wc
        R["why_found_for_most_questions"] = wc["with_why"] / max(1, wc["questions"]) >= 0.5
        shot("60_deep_try_it")
        # 5. finish card + floating bar does not cover it
        pg.click("[data-mode='std']"); pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(300); shot("63_clean_lesson_page")
        fin = pg.locator("text=Finish this lesson")
        fin.evaluate("e => e.scrollIntoView({block: 'start'})"); pg.evaluate("window.scrollBy(0, -90)"); pg.wait_for_timeout(400); shot("61_finish_card")
        R["finish_card_present"] = fin.count() == 1
        pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)"); pg.wait_for_timeout(600)
        R["finish_card_has_next_step_button"] = pg.locator("#fin-next, #fin-course, #fin-test, #fin-cert").count() >= 1
        R["last_card_not_under_floating_bar"] = pg.evaluate("""() => { const cards=[...document.querySelectorAll('.lesson .card')].filter(e=>e.offsetParent); const c=cards.sort((a,b)=>b.getBoundingClientRect().bottom-a.getBoundingClientRect().bottom)[0];
            const bar=document.querySelector('.pager'); if(!bar||bar.classList.contains('away')) return true; return c.getBoundingClientRect().bottom <= bar.getBoundingClientRect().top + 2; }""")
        # 6. Easy "only the changes"
        ez = pg.evaluate("""() => { for (const p of Object.values(window.__vidya.packs)) for (const s of p.skills) if (s.levels && s.levels.easy && Object.keys(s.levels.easy).length && s.body.length > Object.keys(s.levels.easy).length) return [p.id, s.id]; }""")
        if ez:
            pg.evaluate("([a,b]) => window.__vidya.openLesson(a,b)", ez); pg.wait_for_selector("[data-mode='easy']"); pg.click("[data-mode='easy']"); pg.wait_for_selector("#ezonly")
            before = pg.locator("#bodytext > p:not(.lv-sum):not(.small-print)").count(); pg.click("#ezonly"); pg.wait_for_timeout(200)
            R["easy_only_changes_hides_unchanged"] = pg.locator("#bodytext > p:not(.lv-sum):not(.small-print)").count() < before and "hidden" in pg.inner_text("#bodytext")
            R["easy_only_keeps_exact_words"] = pg.locator(".lv-ez").count() == pg.locator(".lv-exact").count() >= 1
            R["easy_toggle_pressed_state"] = pg.get_attribute("#ezonly", "aria-pressed") == "true"
            shot("62_easy_only_changes"); pg.click("#ezonly")
        # 8. D59b: Retry missed questions on the finish card (answer one try-it wrong, then the button appears and starts a test)
        pg.evaluate("([a,b]) => window.__vidya.openLesson(a,b)", mid); pg.wait_for_selector("[data-mode='deep']"); pg.click("[data-mode='deep']"); pg.wait_for_timeout(200)
        bx = pg.locator(".lv-try").nth(1) if pg.locator(".lv-try").count() > 1 else pg.locator(".lv-try").first
        if bx.locator("[data-tc]").count():
            ans = pg.evaluate("([a,b]) => { const s = window.__vidya.packs[a].skills.find(x => x.id === b); return s.items.map(i => i.answer); }", mid)
            wrong = [e for e in bx.locator("[data-tc]").all() if e.get_attribute("data-tc") not in ans]
            (wrong[0] if wrong else bx.locator("[data-tc]").first).click()
        else: bx.locator(".lv-ti").fill("zzzz"); bx.locator(".lv-tcheck").click()
        pg.wait_for_timeout(200); pg.evaluate("([a,b]) => window.__vidya.openLesson(a,b)", mid); pg.wait_for_selector("#finish")
        R["retry_missed_button_after_a_miss"] = pg.locator("#fin-retry").count() == 1
        pg.locator("#fin-retry").evaluate("e => e.scrollIntoView({block: 'center'})"); pg.wait_for_timeout(300); shot("66_retry_missed")
        pg.click("#fin-retry"); pg.wait_for_selector("#prompt")
        R["retry_missed_starts_a_test_of_those_questions"] = "Retry missed" in pg.inner_text("main")
        # 9. D59b: arrow keys step lessons, but never while typing
        two = pg.evaluate("() => { const p = window.__vidya.packs['maths-en'], v = window.__vidya._vis(p); return ['maths-en', v[1].id, v[2].id]; }")
        pg.evaluate("([a,b]) => window.__vidya.openLesson(a,b)", two[:2]); pg.wait_for_selector(".pager"); pg.evaluate("document.activeElement.blur()")
        pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(300)
        R["arrow_right_opens_next_lesson"] = pg.evaluate("window.__vidya.profile.resume.s") == two[2]
        pg.keyboard.press("ArrowLeft"); pg.wait_for_timeout(300)
        R["arrow_left_opens_previous_lesson"] = pg.evaluate("window.__vidya.profile.resume.s") == two[1]
        if pg.locator("input").count():
            pg.locator("input").first.focus(); pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(200)
            R["arrow_keys_ignored_while_typing"] = pg.evaluate("window.__vidya.profile.resume.s") == two[1]
        # 10. D59b: earned certificate is the next step at the end of a level
        lv = pg.evaluate("""() => { const S = window.__vidya, p = S.packs['maths-en'], v = S._vis(p);
            const s = v.find((x, i) => S._nextStep(p, x).levelEnds && S._nextStep(p, x).hasTest); return s ? [p.id, s.id, s.level] : null; }""")
        if lv:
            pg.evaluate("([a,b,L]) => window.__vidya.openLesson(a,b)", lv); pg.wait_for_selector("#finish")
            R["level_end_offers_level_test"] = pg.locator("#fin-test").count() == 1
            pg.evaluate("""([a,b,L]) => { const P = window.VidyaStore.data.progress, id = window.__vidya.profile.id; P[id] = P[id] || {}; P[id].__tests = P[id].__tests || {};
                P[id].__tests[a + ':level' + L] = { passed: true, score: 1, at: Date.now() }; return window.VidyaStore.save(); }""", lv)
            pg.evaluate("([a,b,L]) => window.__vidya.openLesson(a,b)", lv); pg.wait_for_selector("#finish")
            R["level_end_offers_earned_certificate"] = pg.locator("#fin-cert").count() == 1
            pg.locator("#fin-cert").evaluate("e => e.scrollIntoView({block: 'center'})"); pg.wait_for_timeout(300); shot("67_finish_certificate")
        # 11. D59b: full tab labels and a readable title on a narrow phone (360 px)
        pg.set_viewport_size({"width": 360, "height": 780}); pg.evaluate("window.__vidya._fitNav()"); pg.wait_for_timeout(300)
        R["tab_labels_never_cut"] = pg.evaluate("() => [...document.querySelectorAll('#nav button span')].filter(s => s.offsetParent).every(s => s.scrollWidth <= s.clientWidth + 1 && s.scrollHeight <= s.clientHeight + 1)")
        R["title_not_cut_to_one_line"] = pg.evaluate("() => { const h = document.querySelector('#title'); return getComputedStyle(h).whiteSpace !== 'nowrap'; }")
        pg.evaluate("window.scrollTo(0,0)"); shot("68_narrow_phone_tabs_title")
        pg.set_viewport_size({"width": 390, "height": 844})
        # 12. D59c lesson map: on lessons without a picture; tap goes to that key point in Go deeper; a right answer ticks it
        pg.evaluate("([a,b]) => window.__vidya.openLesson(a,b)", mid); pg.wait_for_selector(".lesson")
        R["lesson_map_on_lesson_without_picture"] = pg.locator(".lmap .lm-step").count() >= 2
        R["lesson_map_text_is_the_lessons_own"] = pg.evaluate("""([a,b]) => { const s = window.__vidya.packs[a].skills.find(x => x.id === b);
            return [...document.querySelectorAll('.lm-t')].every(e => s.body.includes(e.textContent)); }""", mid)
        if not pg.evaluate("document.querySelector('.lmap').open"): pg.click(".lmap summary")
        pg.locator(".lmap").evaluate("e => e.scrollIntoView({block: 'start'})"); pg.evaluate("window.scrollBy(0,-80)"); pg.wait_for_timeout(200); shot("69_lesson_map")
        pg.locator(".lm-go").nth(1).click(); pg.wait_for_timeout(300)
        R["lesson_map_tap_opens_that_key_point"] = pg.evaluate("document.activeElement && document.activeElement.dataset.pt") == "1"
        ok_box = pg.evaluate("""([a,b]) => { const s = window.__vidya.packs[a].skills.find(x => x.id === b); const box = document.querySelector('.lv-try[data-pt="0"]') || document.querySelector('.lv-try');
            return box ? [box.dataset.k, String(s.items[+box.dataset.k].answer), box.dataset.pt] : null; }""", mid)
        if ok_box:
            box = pg.locator(f".lv-try[data-k='{ok_box[0]}']").first
            if box.locator("[data-tc]").count(): box.locator(f"[data-tc='{ok_box[1]}']").first.click() if box.locator(f"[data-tc='{ok_box[1]}']").count() else box.locator("[data-tc]").first.click()
            else: box.locator(".lv-ti").fill(ok_box[1]); box.locator(".lv-tcheck").click()
            pg.wait_for_timeout(200)
            R["lesson_map_ticks_after_right_answer"] = pg.locator(f".lm-step.done").count() >= 1
        # 13. D59c warm-up: shown on a lesson whose previous lesson was opened; skippable; once a day; never on a first lesson
        mv = pg.evaluate("() => { const v = window.__vidya._vis(window.__vidya.packs['maths-en']); return [v[30].id, v[31].id, v[32].id]; }")
        pg.evaluate("([a]) => window.__vidya.openLesson('maths-en', a)", mv); pg.wait_for_selector(".lesson")
        R["_no_warm_up_on_unvisited_start"] = pg.locator("#warm").count() == 0
        pg.evaluate("([a,b,c]) => window.__vidya.openLesson('maths-en', c)", mv); pg.wait_for_selector(".lesson")
        R["no_warm_up_if_previous_lesson_never_opened"] = pg.locator("#warm").count() == 0
        pg.evaluate("([a,b]) => window.__vidya.openLesson('maths-en', b)", mv); pg.wait_for_selector(".lesson")
        R["warm_up_after_previous_lesson_opened"] = pg.locator("#warm").count() == 1
        if pg.locator("#warm").count(): pg.locator("#warm").evaluate("e => e.scrollIntoView({block: 'start'})"); pg.evaluate("window.scrollBy(0,-80)")
        if not pg.locator("#warm").count(): pass
        elif pg.locator("#warm [data-wc]").count():
            ans = pg.evaluate("([a]) => window.__vidya.packs['maths-en'].skills.find(x => x.id === a).items.map(i => String(i.answer))", mv)
            w = [e for e in pg.locator("#warm [data-wc]").all() if e.get_attribute("data-wc") not in ans]
            (w[0] if w else pg.locator("#warm [data-wc]").first).click()
        else: pg.fill("#warmin", "zzzz"); pg.click("#warmcheck")
        if pg.locator("#warm").count(): pg.wait_for_timeout(200); shot("70_warm_up")
        R["warm_up_wrong_goes_to_mistakes_list"] = pg.evaluate("([a]) => (window.__vidya.profile.wrong || []).some(w => w.s === a)", mv)
        R["warm_up_can_be_closed"] = pg.locator("#warmskip").count() == 1
        pg.click("#warmskip") if pg.locator("#warmskip").count() else None; pg.wait_for_timeout(100); R["warm_up_closes"] = pg.locator("#warm").count() == 0
        pg.evaluate("([a,b]) => window.__vidya.openLesson('maths-en', b)", mv); pg.wait_for_selector(".lesson")
        R["warm_up_at_most_once_a_day"] = pg.locator("#warm").count() == 0
        # 14. D59c pictures: theme background, and no label wider than its picture after fitting
        lp = pg.evaluate("() => { const p = window.__vidya.packs['care-en']; const s = p && p.skills.find(x => x.visual); return s ? ['care-en', s.id] : null; }")
        if lp:
            pg.evaluate("([a,b]) => window.__vidya.openLesson(a,b)", lp); pg.wait_for_selector(".pic svg"); pg.wait_for_timeout(300)
            R["pictures_use_theme_background"] = pg.evaluate("() => { const d = document.createElement('div'); d.style.background = 'var(--card)'; document.body.appendChild(d); const c = getComputedStyle(d).backgroundColor; d.remove(); return getComputedStyle(document.querySelector('.pic')).backgroundColor === c; }")
            R["no_picture_label_outside_picture"] = pg.evaluate("""() => [...document.querySelectorAll('.pic svg')].every(svg => { const vb = svg.getAttribute('viewBox').split(/[ ,]+/).map(Number);
                return [...svg.querySelectorAll('text')].every(t => { const b = t.getBBox(); return b.x >= vb[0] - 1.5 && b.x + b.width <= vb[0] + vb[2] + 1.5; }); })""")
        # 15. D59c: a picture in dark mode (theme colours), for the documents
        if lp:
            pg.emulate_media(color_scheme="dark"); pg.evaluate("([a,b]) => window.__vidya.openLesson(a,b)", lp); pg.wait_for_selector(".pic svg"); pg.wait_for_timeout(300)
            pg.locator(".visual").evaluate("e => e.scrollIntoView({block: 'center'})"); pg.wait_for_timeout(200); shot("71_picture_dark_mode")
            R["dark_mode_picture_has_dark_background"] = pg.evaluate("() => { const m = getComputedStyle(document.querySelector('.pic')).backgroundColor.match(/\\d+/g).map(Number); return m[0] + m[1] + m[2] < 200; }")
            pg.emulate_media(color_scheme="light")
        # 7. bold markers drawn as bold
        bl = pg.evaluate("""() => { for (const p of Object.values(window.__vidya.packs)) for (const s of p.skills) if ((s.items||[]).some(i => /\\*\\*/.test(i.prompt))) return [p.id, s.id]; }""")
        if bl:
            pg.evaluate("([a,b]) => window.__vidya.openLesson(a,b)", bl); pg.wait_for_selector("[data-mode='deep']"); pg.click("[data-mode='deep']"); pg.wait_for_timeout(300)
            txt = pg.inner_text("#bodytext")
            R["no_raw_asterisks_shown"] = "**" not in txt
        b.close()
    srv.shutdown()
    R["no_console_errors"] = not errors
    out = {"checks": R, "errors": errors[:5], "passed": all(v for k, v in R.items() if not k.startswith("_"))}
    (ROOT / "runs" / "tests").mkdir(parents=True, exist_ok=True)
    (ROOT / "runs/tests/max_plan_e2e.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1)); return out["passed"]


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
