# Vidya Open: navigation end-to-end test (headless Chrome)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Going back and forward must be obvious and must never leave the app: the phone's Back button, the ← button, the
Previous / Next bar in a lesson, a sideways swipe, and the arrow keys. Checked left-to-right and right-to-left."""
import functools
import http.server
import json
import socketserver
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
APP, RUN, SHOTS = ROOT / "app", ROOT / "runs" / "nav_e2e", ROOT / "docs" / "screenshots"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main(chrome="/usr/bin/google-chrome"):
    RUN.mkdir(parents=True, exist_ok=True)
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(APP)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    r, errors = {}, []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])

        def session(lang, size=(390, 844)):
            pg = b.new_context(viewport={"width": size[0], "height": size[1]}, has_touch=True).new_page()
            pg.on("pageerror", lambda e: errors.append(str(e)))
            pg.goto(url); pg.wait_for_selector("#add")
            pg.evaluate(f"() => {{ const S = window.VidyaStore, pr = S.prefs(); pr.lang = {json.dumps(lang)}; S.savePrefs(pr); }}")
            pg.reload(); pg.wait_for_selector("#add")
            pg.click("#add"); pg.fill("#nm", "Nav"); pg.select_option("#age", index=4); pg.click("#save"); pg.wait_for_selector("#switch")
            pg.wait_for_function("() => window.__vidya && window.__vidya.packsDone === true", timeout=120000)   # also the packs of this language
            pg.wait_for_timeout(500)
            return pg

        def swipe(pg, dx):
            pg.evaluate("""(dx) => { const el = document.querySelector('.lesson h2'), r = el.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + 5;
                const mk = (type, cx) => { const t = new Touch({identifier: 1, target: el, clientX: cx, clientY: y});
                  el.dispatchEvent(new TouchEvent(type, {bubbles: true, touches: type === 'touchend' ? [] : [t], changedTouches: [t]})); };
                mk('touchstart', x); mk('touchend', x + dx); }""", dx)

        pg = session("eng")
        title = lambda: pg.inner_text("#title")
        pack = pg.evaluate("() => Object.keys(window.__vidya.packs).find(k => k.startsWith('maths'))")
        ids = pg.evaluate("(k) => window.__vidya.packs[k].skills.map(s => s.id)", pack)
        r["no_back_button_on_first_screen"] = pg.is_hidden("#btn-back")
        pg.evaluate("([a, b]) => window.__vidya._test.viewLesson(a, b)", [pack, ids[2]]); pg.wait_for_selector(".pager")
        t2 = title()
        r["back_button_shown_inside"] = pg.is_visible("#btn-back")
        r["pager_shows_position"] = pg.inner_text(".pg-count").replace(" ", "") == f"3/{len(ids)}"
        pg.screenshot(path=str(SHOTS / "40_lesson_pager.png"))
        pg.click("#pg-next"); pg.wait_for_timeout(150); t3 = title()
        r["next_button_goes_forward"] = t3 != t2 and pg.inner_text(".pg-count").startswith("4")
        pg.click("#pg-prev"); pg.wait_for_timeout(150)
        r["previous_button_goes_back"] = title() == t2
        swipe(pg, -120); pg.wait_for_timeout(150)
        r["swipe_left_goes_to_next"] = title() == t3
        swipe(pg, 120); pg.wait_for_timeout(150)
        r["swipe_right_goes_to_previous"] = title() == t2
        pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(150)
        r["arrow_key_goes_to_next"] = title() == t3
        pg.click("#practice"); pg.wait_for_selector("#fb", state="attached")
        for _ in range(3):                                            # several practice questions = still one step
            a = pg.evaluate("() => window.__vidya.lastItem.answer")
            if pg.locator("main [data-c]").count(): pg.locator(f"main [data-c={json.dumps(a)}]").click()
            else: pg.fill("#ans", a); pg.click("#check")
            pg.click("#next"); pg.wait_for_selector("#fb", state="attached")
        pg.go_back(); pg.wait_for_timeout(200)
        r["phone_back_from_practice_returns_to_lesson"] = title() == t3 and pg.locator(".pager").count() == 1
        pg.click("#btn-back"); pg.wait_for_timeout(200)
        r["arrow_button_goes_one_step_back"] = title() == t2
        pg.evaluate("(k) => window.__vidya._test.viewSubject(k)", pack); pg.wait_for_selector("#fab")
        r["continue_button_floats_on_subject_screen"] = pg.is_visible("#fab")
        pg.click("#fab"); pg.wait_for_selector(".pager")
        r["continue_button_returns_to_the_lesson"] = pg.locator("#fab").count() == 0 and pg.locator(".lesson").count() == 1
        for _ in range(6): pg.go_back(); pg.wait_for_timeout(120)
        r["back_never_leaves_the_app"] = pg.url.startswith(url.rsplit("/", 1)[0]) and pg.locator("#topbar").count() == 1 and pg.locator("main").inner_text() != ""
        pg.go_forward(); pg.wait_for_timeout(200)
        r["forward_works_too"] = pg.locator("main").inner_text() != ""
        r["forward_without_a_learner_is_safe"] = not errors
        if pg.locator("main [data-p]").count(): pg.locator("main [data-p]").first.click(); pg.wait_for_selector("#switch")
        first = pg.evaluate("([a, b]) => { window.__vidya._test.viewLesson(a, b); return true; }", [pack, ids[0]])
        r["first_lesson_has_no_previous"] = pg.is_disabled("#pg-prev") and pg.is_enabled("#pg-next")
        # right-to-left: swipe and arrows are mirrored
        pg = session("arb")
        pk = pg.evaluate("() => { const P = window.__vidya.packs; return Object.keys(P).find(k => P[k].direction === 'rtl' && window.__vidya._test && P[k].skills.length > 3); }")
        if pk:
            sk = pg.evaluate("""(k) => { const S = window.__vidya, pr = S.prefs; pr.reviewer = true; return S.packs[k].skills.map(s => s.id); }""", pk)
            pg.evaluate("([a, b]) => window.__vidya._test.viewLesson(a, b)", [pk, sk[1]]); pg.wait_for_selector(".pager")
            a1 = pg.inner_text(".pg-count")
            swipe(pg, 120); pg.wait_for_timeout(150)
            r["rtl_swipe_right_goes_to_next"] = pg.inner_text(".pg-count") != a1 and int(pg.inner_text(".pg-count").split("/")[0]) == int(a1.split("/")[0]) + 1
            pg.screenshot(path=str(SHOTS / "41_lesson_pager_rtl.png"))
        else:
            r["rtl_swipe_right_goes_to_next"] = False                 # an Arabic session without a right-to-left pack is a fault, not a reason to skip
        b.close()
    srv.shutdown()
    r["no_page_errors"] = not errors
    out = {"checks": r, "passed": all(r.values()), "errors": errors[:5]}
    (RUN / "results.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    sys.exit(0 if main()["passed"] else 1)
