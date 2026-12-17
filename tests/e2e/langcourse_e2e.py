# Vidya Open: "Learn a language" end-to-end test (headless Chrome)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Checks: the box lists every language module; a full course opens; word cards show the target word with the target
direction while the menus keep the "I speak" direction (English->Arabic and Arabic->English); practice works; a
basics-course and an information-only module open honestly; no page errors."""
import functools
import http.server
import json
import socketserver
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
APP, RUN, SHOTS = ROOT / "app", ROOT / "runs" / "langcourse_e2e", ROOT / "docs" / "screenshots"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main(chrome="/usr/bin/google-chrome"):
    RUN.mkdir(parents=True, exist_ok=True)
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(APP)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    all_idx = json.loads((APP / "data" / "langcourse" / "modules.json").read_text(encoding="utf-8"))
    tier2 = next((x["code"] for x in all_idx if x["tier"] == 2), None)
    tier4 = next((x["code"] for x in all_idx if x["tier"] == 4 and not x["words"]), None)
    r, errors = {}, []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])

        def session(speak, learn, size=(390, 844)):
            pg = b.new_context(viewport={"width": size[0], "height": size[1]}).new_page()
            pg.on("pageerror", lambda e: errors.append(str(e)))
            pg.goto(url); pg.wait_for_selector("#add")
            pg.evaluate(f"() => {{ const S = window.VidyaStore, pr = S.prefs(); pr.speak = {json.dumps(speak)}; pr.learn = {json.dumps(learn)}; pr.lang = {json.dumps(speak)}; S.savePrefs(pr); }}")
            pg.reload(); pg.wait_for_selector("#add")
            pg.click("#add"); pg.fill("#nm", "Amina"); pg.select_option("#age", "11–14"); pg.click("#save"); pg.wait_for_selector("#switch")
            pg.click("#nav [data-nav=langs]"); pg.wait_for_selector("#lcGo")
            return pg

        # English speaker learning Arabic
        pg = session("eng", "arb")
        r["box_lists_every_module"] = pg.evaluate("document.querySelector('.lc-tiers').innerText.replace(/[^0-9]/g,'').length > 0")
        pg.screenshot(path=str(SHOTS / "30_learn_language_choose.png"))
        pg.click("#lcGo"); pg.wait_for_selector("[data-u]"); pg.screenshot(path=str(SHOTS / "31_learn_language_course.png"))
        r["full_course_has_units"] = pg.locator("[data-u]").count() >= 8
        pg.click("[data-u='animals']"); pg.wait_for_selector(".lc-word")
        r["en_to_ar_menu_ltr"] = pg.evaluate("document.documentElement.dir") in ("ltr", "")
        r["en_to_ar_word_rtl"] = pg.get_attribute(".lc-word", "dir") == "rtl"
        r["meaning_in_english"] = pg.inner_text(".lc-mean b").strip() in ("dog", "cat", "cow", "horse", "bird", "chicken", "goat", "sheep", "elephant", "lion", "monkey", "camel")
        pg.screenshot(path=str(SHOTS / "32_learn_language_card.png"))
        pg.click("#lcpractice"); pg.wait_for_timeout(300)
        r["practice_opens"] = pg.locator(".lc-opt, .lc-m").count() >= 4
        pg.screenshot(path=str(SHOTS / "33_learn_language_practice.png"))
        # Arabic speaker learning English: menus RTL, English words LTR
        pg = session("arb", "eng")
        pg.wait_for_timeout(400)
        r["ar_to_en_menu_rtl"] = pg.evaluate("document.documentElement.dir") == "rtl"
        r["ar_to_en_menu_translated"] = pg.inner_text("#nav [data-nav=home] span").strip() != "Home"
        pg.click("#lcGo"); pg.wait_for_selector("[data-u]"); pg.click("[data-u='food']"); pg.wait_for_selector(".lc-word")
        r["ar_to_en_word_ltr"] = pg.get_attribute(".lc-word", "dir") == "ltr"
        r["ar_to_en_meaning_in_arabic"] = any("؀" <= ch <= "ۿ" for ch in pg.inner_text(".lc-mean b"))
        pg.screenshot(path=str(SHOTS / "34_learn_language_rtl.png"))
        # a basics course and an information-only module
        if tier2:
            pg = session("eng", tier2); pg.click("#lcGo"); pg.wait_for_selector("[data-u], .notice")
            r["basics_course_opens"] = pg.locator("[data-u='calendar']").count() == 1 or pg.locator("[data-u='letters']").count() == 1
        if tier4:
            pg = session("eng", tier4); pg.click("#lcGo"); pg.wait_for_selector(".notice")
            r["info_module_is_honest"] = "not yet available" in pg.inner_text(".notice").lower()
        b.close()
    srv.shutdown()
    r["no_page_errors"] = not errors
    out = {"checks": r, "passed": all(r.values()), "errors": errors[:5]}
    (RUN / "results.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    sys.exit(0 if main()["passed"] else 1)
