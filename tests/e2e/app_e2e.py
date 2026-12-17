# Vidya Open: end-to-end test of the offline app in headless Chrome (Playwright)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Serves app/ on localhost, walks through the main flows, goes offline and reloads."""
import http.server, json, socketserver, sys, threading, functools
from pathlib import Path
from playwright.sync_api import sync_playwright

APP = Path(__file__).resolve().parents[2] / "app"
SHOTS = Path(__file__).resolve().parents[2] / "runs" / "app_e2e"
SHOTS.mkdir(parents=True, exist_ok=True)


def open_pack(pg, pack="maths-en", broad="05"):
    """Open a subject pack from Home (the area may show a pack chooser when it has several packs)."""
    pg.click(f"[data-broad='{broad}']")
    pg.wait_for_timeout(150)
    if pg.locator(f"[data-p='{pack}']").count():
        pg.click(f"[data-p='{pack}']")

def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Quiet, directory=str(APP))
    s = socketserver.ThreadingTCPServer(("127.0.0.1", 0), h); threading.Thread(target=s.serve_forever, daemon=True).start(); return s

def main(chrome="/usr/bin/google-chrome"):
    srv = serve(); url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    results, errors = {}, []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pg = ctx.new_page(); pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        pg.goto(url); pg.wait_for_selector("#add")
        pg.screenshot(path=str(SHOTS / "01_profiles.png"))
        pg.click("#add"); pg.fill("#nm", "Amina"); pg.select_option("#age", "11–14"); pg.click("#save")
        pg.wait_for_selector("text=Hello Amina"); pg.screenshot(path=str(SHOTS / "02_home.png"))
        open_pack(pg); pg.wait_for_selector("text=integrity verified")
        results["pack_integrity_verified"] = True
        pg.screenshot(path=str(SHOTS / "03_subject.png"), full_page=False)
        pg.click("[data-s='pythagoras']"); pg.wait_for_selector("#practice")
        results["lesson_has_picture"] = pg.locator(".visual svg").count() == 1
        n_hidden = pg.locator("#steps li[hidden]").count(); pg.click("#nextstep")
        results["step_by_step_reveal"] = pg.locator("#steps li[hidden]").count() == n_hidden - 1
        pg.fill("#tq", "37 × 45"); pg.click("#ask"); pg.wait_for_selector("text=exact calculation")
        results["tutor_calc"] = "1665" in pg.inner_text("#ta")
        pg.fill("#tq", "what is the hypotenuse"); pg.click("#ask"); pg.wait_for_selector("#ta .verified")
        results["tutor_retrieval_verified"] = "verified from lesson" in pg.inner_text("#ta")
        pg.screenshot(path=str(SHOTS / "04_lesson_tutor.png"), full_page=True)
        # practice: answer correctly using the item key visible to the test harness
        pg.click("#practice"); pg.wait_for_selector("#prompt")
        prompt = pg.inner_text("#prompt")
        item = pg.evaluate("p => window.__vidya.packs['maths-en'].skills.find(s=>s.id==='pythagoras').items.find(i=>i.prompt===p)", prompt)
        pg.fill("#ans", item["answer"]); pg.click("#check"); pg.wait_for_selector(".feedback.ok")
        results["practice_correct_marked"] = True
        results["star_awarded_and_mascot_cheers"] = pg.evaluate("window.VidyaStore.data.profiles[0].stars") == 1 and pg.locator("#mood img[src*='cheer']").count() == 1
        pg.screenshot(path=str(SHOTS / "05_practice.png"))
        pg.click("#next"); pg.wait_for_selector("#prompt")
        pg.fill("#ans", "999999"); pg.click("#check"); pg.wait_for_selector(".feedback.bad")
        results["practice_wrong_marked"] = True
        # young learner + picture item
        pg.click("#btn-home"); pg.click("#btn-home")
        pg.goto(url); pg.wait_for_selector("#add"); pg.click("#add"); pg.fill("#nm", "Zara"); pg.select_option("#age", "0–5"); pg.click("#save")
        pg.wait_for_selector("text=Hello Zara"); open_pack(pg); pg.click("[data-s='count_10']")
        results["young_lesson_mascot_bubble"] = pg.locator(".bubble").count() == 1
        pg.click("#practice")
        pg.wait_for_selector(".pic svg"); results["young_choices_shown"] = pg.locator(".choices button").count() == 4
        objs = pg.locator(".pic svg .obj")
        n_tap = min(3, objs.count())
        for i in range(n_tap):
            objs.nth(i).click()
        want = ",".join(str(i + 1) for i in range(n_tap))   # the random item may show fewer than 3 objects
        results["tap_to_count_numbers_objects"] = n_tap > 0 and pg.evaluate("[...document.querySelectorAll('.pic svg text')].map(t => t.textContent).join(',')").startswith(want)
        pg.screenshot(path=str(SHOTS / "06_young_counting.png"))
        # languages
        pg.click("#btn-home"); pg.wait_for_selector("#lang"); pg.click("#lang"); pg.fill("#q", "Dari")
        pg.wait_for_selector("[data-c='prs']"); results["dari_listed"] = True; pg.click("[data-c='prs']")
        # Dari now has machine-translated packs: a lesson must carry the clear machine-translation notice
        pg.wait_for_selector("#lang"); pg.wait_for_timeout(400)
        results["interface_translated_and_mirrored_rtl"] = (pg.evaluate("document.documentElement.dir") == "rtl"
                                                           and pg.inner_text("#nav [data-nav=home] span").strip() not in ("", "Home"))
        open_pack(pg, "maths-prs"); pg.locator("[data-s]").first.click()
        # D61 release gate: a Dari lesson is either a released translation (with the machine-translation notice) or, until its
        # review and audit, the clean English lesson with the "still being checked" card. Both are honest; nothing half-translated.
        pg.wait_for_selector(".mtnote, .card.pending"); results["translated_lesson_labelled_machine_translation"] = True
        # a language with no packs yet still gets an honest message and a way back to English
        pg.click("#btn-home"); pg.wait_for_selector("#lang"); pg.click("#lang"); pg.fill("#q", "Ghotuo")
        pg.wait_for_selector("[data-c='aaa']"); pg.click("[data-c='aaa']")
        pg.wait_for_selector("text=No lesson packs in Ghotuo"); results["no_pack_message"] = True
        pg.click("#useEng"); pg.wait_for_selector("#findform")
        results["back_to_english_restores_interface"] = pg.inner_text("#nav [data-nav=home] span").strip() == "Home" and pg.evaluate("document.documentElement.dir") == "ltr"
        # search, continue-where-you-left-off, and light/dark colours
        pg.fill("#find", "count"); pg.press("#find", "Enter"); pg.wait_for_selector("#backhome")
        results["search_finds_lessons"] = pg.locator("[data-go]").count() >= 1
        # smart finder (D27): wrong spelling, everyday words, suggestions while typing, and never a dead end
        first = lambda: pg.locator("#results [data-go]").first.inner_text().split("\n")[0] if pg.locator("#results [data-go]").count() else ""
        pg.fill("#find", "fracshuns"); pg.press("#find", "Enter"); pg.wait_for_timeout(300)
        results["search_forgives_spelling"] = "fraction" in first().lower() and pg.locator(".didyoumean").count() == 1
        pg.fill("#find", "take away"); pg.press("#find", "Enter"); pg.wait_for_timeout(300)
        results["search_understands_everyday_words"] = "taking away" in first().lower() or "subtract" in first().lower()
        pg.fill("#find", ""); pg.type("#find", "perc", delay=30); pg.wait_for_timeout(500)
        results["search_suggests_while_typing"] = "percent" in first().lower() and pg.evaluate("document.activeElement.id") == "find"
        pg.fill("#find", "zzqqxx"); pg.press("#find", "Enter"); pg.wait_for_timeout(300)
        results["search_never_a_dead_end"] = pg.locator("#results [data-go]").count() >= 3
        pg.fill("#find", "count"); pg.press("#find", "Enter"); pg.wait_for_timeout(300)
        pg.locator("[data-go]").first.click(); pg.wait_for_selector(".lesson"); pg.click("#btn-home"); pg.wait_for_selector("#findform")
        results["continue_where_you_left_off"] = pg.locator("#cont").count() == 1
        before = pg.evaluate("document.documentElement.dataset.theme"); pg.click("#btn-theme")
        results["theme_button_switches_colours"] = pg.evaluate("document.documentElement.dataset.theme") != before
        # safety mode
        pg.click("#btn-settings"); pg.fill("#pin", "2468"); pg.click("#safeon"); pg.wait_for_selector("#safeoff")
        pg.click("#btn-hide"); pg.wait_for_selector(".calc"); results["hidden_to_calculator"] = pg.title() == "Calculator" and not pg.is_visible("#topbar")
        for k in "12+30=": pg.click(f".calc [data-k='{k}']")
        results["calculator_works"] = pg.inner_text("#cscreen") == "42"
        pg.click(".calc [data-k='C']")
        for k in "1111=": pg.click(f".calc [data-k='{k}']")
        results["wrong_pin_stays_locked"] = pg.locator(".calc").count() == 1
        pg.click(".calc [data-k='C']")
        for k in "2468=": pg.click(f".calc [data-k='{k}']")
        pg.wait_for_selector("text=Who is learning?"); results["pin_unlocks"] = pg.locator("text=Amina").count() > 0
        results["data_encrypted_at_rest"] = "Amina" not in pg.evaluate("localStorage.getItem('vo.data')")
        pg.screenshot(path=str(SHOTS / "07_unlocked.png"))
        # offline: wait for service worker, go offline, reload
        pg.evaluate("navigator.serviceWorker.ready.then(()=>true)"); pg.wait_for_timeout(1500)
        ctx.set_offline(True); pg.reload(); pg.wait_for_selector(".calc", timeout=10000)
        for k in "2468=": pg.click(f".calc [data-k='{k}']")
        pg.wait_for_selector("text=Who is learning?"); pg.click("text=Amina"); open_pack(pg)
        pg.wait_for_selector("text=integrity verified"); results["works_offline_after_install"] = True

        # ---------- learning features (quiz, level test + certificate, placement, flashcards, simulations, modes, reviewer)
        def key_for(pack, prompt):
            return pg.evaluate("([pk, pr]) => { for (const s of window.__vidya.packs[pk].skills) for (const i of s.items) if (i.prompt === pr) return i.answer; return null; }", [pack, prompt])
        def answer_test(pack, n):
            for _ in range(n):
                pg.wait_for_selector("#prompt")
                ans = key_for(pack, pg.inner_text("#prompt"))
                if pg.locator(".choices button").count():
                    pg.click(f".choices [data-c={json.dumps(ans)}]")
                    if pg.locator("#confirm").count(): pg.click("#confirm")      # in a test a tap selects; "Next" confirms
                else:
                    pg.fill("#ans", ans); pg.click("#check")
        ctx.set_offline(False); pg.goto(url); pg.wait_for_selector(".calc")
        for k in "2468=": pg.click(f".calc [data-k='{k}']")
        pg.wait_for_selector("#add"); pg.click("#add"); pg.fill("#nm", "Tester"); pg.select_option("#age", "Adult"); pg.click("#save")
        pg.wait_for_selector("text=Hello Tester"); open_pack(pg)
        if pg.locator("[data-p='maths-en']").count(): pg.click("[data-p='maths-en']")
        pg.wait_for_selector("text=integrity verified"); pg.click("[data-s='fractions_intro']"); pg.wait_for_selector("#sim")
        before = pg.inner_text("#so"); pg.fill("#sn", "6"); pg.dispatch_event("#sn", "input")
        results["simulation_updates"] = pg.inner_text("#so") != before
        pg.click("#btn-home"); open_pack(pg); pg.click("[data-s='linear_eq']"); pg.wait_for_selector("#quiz")
        pg.click("#quiz"); answer_test("maths-en", 5); pg.wait_for_selector("text=Passed!")
        results["lesson_quiz_scored_and_passed"] = "100%" in pg.inner_text("h2")
        pg.click("#back"); pg.click("[data-level='7']"); answer_test("maths-en", 15); pg.wait_for_selector("#cert")
        pg.wait_for_timeout(700); pg.click("#mclose"); pg.click("#cert"); pg.wait_for_selector(".certificate")
        fp = pg.inner_text(".fp").split(": ")[1][:16]
        results["certificate_issued_with_fingerprint"] = len(fp) == 16
        pg.screenshot(path=str(SHOTS / "08_certificate.png"))
        pg.click("#btn-home"); pg.click("#certs"); pg.wait_for_selector("#cn")
        title = pg.evaluate("window.__vidya.packs['maths-en'].title")
        import datetime
        pg.fill("#cn", "Tester"); pg.fill("#cp", title); pg.fill("#cl", "Master's"); pg.fill("#cd", datetime.datetime.utcnow().strftime("%Y-%m-%d")); pg.fill("#cs", "100"); pg.fill("#cf", fp); pg.click("#check")
        results["certificate_check_matches"] = "✅" in pg.inner_text("#cr")
        pg.fill("#cs", "99"); pg.click("#check"); results["certificate_check_detects_change"] = "❌" in pg.inner_text("#cr")
        pg.click("#btn-home"); pg.click("#flash"); pg.wait_for_selector("text=Flashcards")
        results["flashcards_available"] = pg.locator("#flip").count() == 1
        pg.click("#btn-home"); open_pack(pg)
        if pg.locator("[data-p='maths-en']").count(): pg.click("[data-p='maths-en']")
        pg.click("#place"); pg.wait_for_selector("text=Placement quiz")
        for _ in range(12):
            if pg.locator("text=Your starting point").count(): break
            if pg.locator("#dk").count(): pg.click("#dk")
            else: pg.locator(".choices button").first.click()
        results["placement_quiz_finishes"] = pg.locator("text=Your starting point").count() == 1
        pg.click("#btn-settings"); pg.check("[data-k='reviewer']"); pg.click("#btn-home"); open_pack(pg, "science-en")
        if pg.locator("[data-s='plants']").count():
            pg.click("[data-s='plants']"); pg.wait_for_selector("[data-mode='easy']")
            std = pg.inner_text("#bodytext"); pg.click("[data-mode='easy']"); easy = pg.inner_text("#bodytext"); pg.click("[data-mode='deep']"); deep = pg.inner_text("#bodytext")
            # D54: Easy = the whole lesson with gate-passed simpler sentences + an honest note; Deep = longer, built from the lesson's own text
            results["easy_and_deep_modes_change_text"] = len({std, easy, deep}) == 3 and "🙂" in easy and len(std) < len(deep)
            results["picture_glossary_and_activity_shown"] = pg.locator(".gcard").count() >= 3 and pg.locator(".activity").count() == 1
        else:
            results["easy_and_deep_modes_change_text"] = False
        b.close()
    srv.shutdown()
    results["no_js_errors"] = not [e for e in errors if "WebGPU" not in e]
    sys.path.insert(0, str(APP.parent))
    from vidya import AUTHOR
    import time
    out = {"run": "app_e2e", "utc_time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "author": AUTHOR,
           "browser": "Chrome (headless, Playwright)", "viewport": "390x844 @2x",
           "passed": all(results.values()), "checks": results, "errors": errors[:10]}
    (SHOTS / "results.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0 if out["passed"] else 1

if __name__ == "__main__":
    sys.exit(main())
