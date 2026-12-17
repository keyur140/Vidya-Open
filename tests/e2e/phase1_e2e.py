# Vidya Open: Phase 1 learning features, end-to-end (headless Chrome)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Checks decisions D29 and D30: "Why trust this?" under every key fact; the mistake doctor after a wrong answer; the daily
goal; and a placement quiz that one lucky answer cannot fool and that always offers "I don't know"."""
import functools
import http.server
import json
import socketserver
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
APP, RUN, SHOTS = ROOT / "app", ROOT / "runs" / "phase1_e2e", ROOT / "docs" / "screenshots"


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
        pg = b.new_context(viewport={"width": 390, "height": 844}, service_workers="block").new_page()
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(url); pg.wait_for_selector("#add")
        pg.click("#add"); pg.fill("#nm", "Ph"); pg.select_option("#age", index=4); pg.click("#save"); pg.wait_for_selector("#switch"); pg.wait_for_timeout(500)
        pg.evaluate("() => { window.__vidya.prefs.reviewer = true; }")
        maths = pg.evaluate("() => Object.keys(window.__vidya.packs).find(k => k.startsWith('maths'))")
        sci = pg.evaluate("() => Object.keys(window.__vidya.packs).find(k => k.startsWith('science'))")
        # ---- why trust this?
        pg.evaluate("([a, b]) => window.__vidya._test.viewLesson(a, b)", [sci, "plants"]); pg.wait_for_selector(".facts")
        # D59 replaced the link under every fact with one "Why trust this lesson?" panel holding one entry per fact
        pg.wait_for_selector("details.trust-all")
        r["every_fact_has_why_trust_this"] = pg.locator(".facts > li").count() == pg.locator("details.trust-all .trust-item").count() >= 2
        pg.locator("details.trust-all summary").first.click()
        body = pg.locator("details.trust-all .trust-body").first.inner_text()
        r["trust_shows_publishers_and_date"] = ("publisher group" in body) and ("Last checked" in body) and pg.locator("details.trust-all .trust-item").first.locator("li").count() >= 1
        r["trust_is_honest_when_not_confirmed"] = ("Still being checked" in body) or ("Confirmed" in body)
        pg.screenshot(path=str(SHOTS / "43_why_trust_this.png"))
        pg.evaluate("([a, b]) => window.__vidya._test.viewLesson(a, b)", [maths, "sub_100"]); pg.wait_for_selector(".facts")
        pg.wait_for_selector("details.trust-all"); pg.locator("details.trust-all summary").first.click()
        r["maths_says_checked_by_code"] = "by code" in pg.locator("details.trust-all .trust-body").first.inner_text()
        # ---- daily goal + mistake doctor
        sid = pg.evaluate("(k) => window.__vidya.packs[k].skills.find(s => s.level > 0 && s.items.every(x => x.type === 'int' && +x.answer > 20)).id", maths)
        def ask():
            pg.evaluate("([a, b]) => window.__vidya._test.viewPractice(a, b)", [maths, sid]); pg.wait_for_selector("#ans")
            return pg.evaluate("() => window.__vidya.lastItem.answer")
        for _ in range(2):
            a = ask(); pg.fill("#ans", a); pg.click("#check"); pg.wait_for_timeout(80)
        r["goal_counts_correct_answers"] = pg.evaluate("() => window.__vidya.profile.day.n") == 2
        a = ask(); pg.fill("#ans", str(int(a) * 7 + 50)); pg.click("#check"); pg.wait_for_selector("#doctor")
        r["wrong_answer_does_not_count_for_goal"] = pg.evaluate("() => window.__vidya.profile.day.n") == 2
        pg.click("#doctor"); pg.wait_for_selector(".sheet")
        sheet = pg.inner_text(".sheet")
        r["doctor_shows_answers_mistakes_and_example"] = a in sheet and "Mistakes many learners make" in sheet and "Worked example" in sheet
        pg.wait_for_timeout(2200); pg.screenshot(path=str(SHOTS / "44_mistake_doctor.png"))
        pg.keyboard.press("Escape"); pg.wait_for_timeout(100)
        r["doctor_closes_back_to_the_question"] = pg.locator(".sheet").count() == 0 and pg.locator("#next").is_visible()
        pg.click("#btn-home"); pg.wait_for_selector(".goal")
        r["home_shows_todays_goal"] = "2 / 5" in pg.inner_text(".goal")
        pg.screenshot(path=str(SHOTS / "45_daily_goal.png"))
        # ---- placement: all "I don't know" -> start at the first lesson; one lucky answer is not enough
        def placement(answer_fn):
            pg.evaluate("(k) => { const S = window.__vidya; for (const s of S.packs[k].skills) { const r = (window.VidyaStore.data.progress[S.profile.id] || {})[k]; if (r && r[s.id]) delete r[s.id].placed; } }", maths)
            pg.evaluate("(k) => window.__vidya._test.viewSubject(k)", maths)
            pg.wait_for_selector("#place"); pg.click("#place")
            n = 0
            while not pg.locator("text=Your starting point").count() and n < 40:
                pg.wait_for_selector("#dk"); answer_fn(n); n += 1; pg.wait_for_timeout(60)
            return n, pg.evaluate("(k) => { const S = window.__vidya, pr = window.VidyaStore.data.progress[S.profile.id][k] || {}; return S.packs[k].skills.filter(s => pr[s.id] && pr[s.id].placed).length; }", maths)
        n, placed = placement(lambda i: pg.click("#dk"))
        r["dont_know_starts_at_the_beginning"] = placed == 0 and n <= 12
        def lucky_once(i):
            if i == 0:                                                # first question right, then honest "I don't know"
                prompt = pg.locator("main .card p").first.inner_text()
                a = pg.evaluate("([k, pr]) => { for (const s of window.__vidya.packs[k].skills) for (const it of s.items) if (it.prompt === pr) return it.answer; return null; }", [maths, prompt])
                if pg.locator("main [data-c]").count(): pg.locator(f"main [data-c={json.dumps(a)}]").click()
                else: pg.fill("#ans", a); pg.click("#ok")
            else:
                pg.click("#dk")
        n, placed = placement(lucky_once)
        r["one_lucky_answer_does_not_skip_lessons"] = placed == 0
        b.close()
    srv.shutdown()
    r["no_page_errors"] = not errors
    out = {"checks": r, "passed": all(r.values()), "errors": errors[:5]}
    (RUN / "results.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    sys.exit(0 if main()["passed"] else 1)
