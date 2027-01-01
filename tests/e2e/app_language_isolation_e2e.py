# Vidya Open: the app language never changes by itself (D61, headless Chrome)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""The 'I speak' choice in Learn a language applies only inside the language course. Leaving the course by any route
(bottom menu, the app's back button, the phone's back button) shows the next screen fully in the APP language at once
(no flash of the course language), and the saved app language never changes. Tested both ways:
app English + 'I speak Gujarati', and app Gujarati + 'I speak English'."""
import functools
import http.server
import json
import re
import socketserver
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
APP, RUN = ROOT / "app", ROOT / "runs" / "app_language_isolation_e2e"
GUJ = re.compile(r"[઀-૿]")


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def visible_text(pg):
    return pg.evaluate("() => (document.querySelector('#topbar') ? document.querySelector('#topbar').innerText : '') + ' ' + document.querySelector('main').innerText + ' ' + (document.querySelector('#nav') ? document.querySelector('#nav').innerText : '')")


def main(chrome="/usr/bin/google-chrome"):
    RUN.mkdir(parents=True, exist_ok=True)
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(APP)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    r, errors, notes = {}, [], {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])

        def start(app_lang):
            pg = b.new_context(viewport={"width": 390, "height": 844}, service_workers="block").new_page()
            pg.on("pageerror", lambda e: errors.append(str(e)))
            pg.goto(url); pg.wait_for_selector("#add")
            pg.evaluate(f"() => {{ const S = window.VidyaStore, pr = S.prefs(); pr.lang = {json.dumps(app_lang)}; delete pr.speak; S.savePrefs(pr); }}")
            pg.reload(); pg.wait_for_selector("#add")
            pg.click("#add"); pg.fill("#nm", "Ravi"); pg.select_option("#age", "11–14"); pg.click("#save"); pg.wait_for_selector("#switch")
            return pg

        def course_speak(pg, code):
            pg.click("#nav [data-nav=langs]"); pg.wait_for_selector("#lcS")
            pg.select_option("#lcS", code); pg.wait_for_timeout(700); pg.wait_for_selector("#lcS")

        # ---- app English, course "I speak Gujarati"
        pg = start("eng")
        course_speak(pg, "guj")
        r["eng_app__course_screen_in_gujarati"] = bool(GUJ.search(pg.inner_text("main")))
        for route in ("home", "settings", "back"):
            if route == "back":
                pg.click("#nav [data-nav=langs]"); pg.wait_for_selector("#lcS")
                pg.go_back()
            else:
                pg.click(f"#nav [data-nav={route}]")
            pg.wait_for_timeout(60)                                         # the FIRST paint must already be in the app language
            first = visible_text(pg)
            pg.wait_for_timeout(900)
            later = visible_text(pg)
            r[f"eng_app__leave_by_{route}__no_gujarati_first_paint"] = not GUJ.search(first)
            r[f"eng_app__leave_by_{route}__no_gujarati_after"] = not GUJ.search(later)
            if GUJ.search(first) or GUJ.search(later):
                notes[f"eng_{route}"] = (first[:200], later[:200])
        r["eng_app__saved_app_language_unchanged"] = pg.evaluate("() => window.VidyaStore.prefs().lang") == "eng"
        r["eng_app__html_lang_is_english"] = pg.evaluate("() => document.documentElement.lang").startswith("en")
        r["page_language_is_a_code_that_screen_readers_know"] = pg.evaluate("""async () => { const out = [];
            for (const c of ["spa", "urd", "pbt", "cmn", "eng"]) { await window.VidyaI18n.setLanguage(c); out.push(document.documentElement.lang); }
            return out.join(" "); }""") == "es ur ps zh en"                    # LC3
        # ---- app Gujarati, course "I speak English"
        pg = start("guj")
        course_speak(pg, "eng")
        pg.click("#nav [data-nav=home]"); pg.wait_for_timeout(60)
        first = visible_text(pg); pg.wait_for_timeout(900); later = visible_text(pg)
        r["guj_app__home_back_in_gujarati_first_paint"] = bool(GUJ.search(first))
        r["guj_app__home_back_in_gujarati_after"] = bool(GUJ.search(later))
        r["guj_app__saved_app_language_unchanged"] = pg.evaluate("() => window.VidyaStore.prefs().lang") == "guj"
        b.close()
    srv.shutdown()
    r["no_page_errors"] = not errors
    out = {"checks": r, "passed": all(r.values()), "errors": errors[:5], "notes": notes}
    (RUN / "results.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


if __name__ == "__main__":
    sys.exit(0 if main()["passed"] else 1)
