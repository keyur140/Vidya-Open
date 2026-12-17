# Vidya Open: "the browser refuses to store anything" end-to-end test (headless Chrome)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Reproduces fix F6. A tester's screenshot showed the app stuck on question 10 of 10 of a unit test, opened inside an
embedded page. Some browsers and embedded pages refuse to store data. This test breaks storage in three ways and checks that a
learner can still add a profile, answer practice questions, finish a 10-question test and SEE the result."""
import functools
import http.server
import json
import socketserver
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
APP, RUN = ROOT / "app", ROOT / "runs" / "storage_e2e"
BREAK = {
    "writing is refused": "Storage.prototype.setItem = function () { throw new DOMException('The operation is insecure.', 'SecurityError'); };",
    "storage is full": "Storage.prototype.setItem = function () { throw new DOMException('Quota exceeded', 'QuotaExceededError'); };",
    "storage starts failing during use": "(() => { const real = Storage.prototype.setItem; let n = 0; Storage.prototype.setItem = function (k, v) { if (k === 'vo.data' && ++n > 1) throw new DOMException('Quota exceeded', 'QuotaExceededError'); return real.call(this, k, v); }; })();",
    "no storage at all": "Object.defineProperty(window, 'localStorage', { get() { throw new DOMException('denied', 'SecurityError'); } });",
    "storage works (control)": "",
}


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main(app_dir=None, chrome="/usr/bin/google-chrome"):
    RUN.mkdir(parents=True, exist_ok=True)
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(app_dir or APP)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    r = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        for name, script in BREAK.items():
            errors, step = [], "open the app"
            pg = b.new_context(viewport={"width": 390, "height": 844}).new_page()
            pg.on("pageerror", lambda e: errors.append(str(e)))
            if script:
                pg.add_init_script(script)
            try:
                pg.goto(url); pg.wait_for_selector("#add", timeout=15000)
                step = "add a learner"; pg.click("#add"); pg.fill("#nm", "Stor"); pg.select_option("#age", index=4); pg.click("#save"); pg.wait_for_selector("#switch", timeout=15000)
                step = "open a subject"
                found = False
                for k in range(pg.locator("main [data-broad]").count()):
                    pg.locator("#btn-home").click(); pg.wait_for_selector("#switch")
                    tile = pg.locator("main [data-broad]").nth(k)
                    if "locked" in (tile.get_attribute("class") or ""): continue
                    tile.click(); pg.wait_for_timeout(250)
                    if not pg.locator("main [data-unit]").count() and pg.locator("main [data-p]").count(): pg.locator("main [data-p]").first.click(); pg.wait_for_timeout(250)
                    if pg.locator("main [data-unit]").count(): found = True; break
                assert found, "no subject with a unit test could be opened"
                step = "answer the unit test"; pg.locator("[data-unit]").first.click()
                n = 0
                while n < 12:
                    pg.wait_for_selector("#prompt, #retake", timeout=8000)
                    if pg.locator("#retake").count(): break
                    prompt = pg.inner_text("#prompt")
                    ans = pg.evaluate("""(pr) => { const P = window.__vidya.packs; for (const k of Object.keys(P)) for (const s of P[k].skills) for (const it of (s.items || [])) if (it.prompt === pr) return it.answer; return null; }""", prompt)
                    step = f"answer question {n + 1}"
                    if pg.locator(".choices [data-c]").count():
                        pg.locator(f".choices [data-c={json.dumps(ans)}]").click()
                        if pg.locator("#confirm").count(): pg.click("#confirm")
                    else:
                        pg.fill("#ans", ans); pg.click("#check")
                    n += 1; pg.wait_for_timeout(120)
                step = "see the result after the last question"; pg.wait_for_selector("#retake", timeout=8000)
                r[name] = {"ok": True, "questions": n, "result": pg.inner_text("h2"), "told_learner": pg.locator(".toast").count() == 1 if script else None}
            except Exception as e:
                r[name] = {"ok": False, "stuck_at": step, "page_errors": errors[:2], "error": str(e).split("\\n")[0][:160]}
            pg.context.close()
        b.close()
    srv.shutdown()
    out = {"app": str(app_dir or APP), "cases": r, "passed": all(v["ok"] for v in r.values())}
    (RUN / ("results.json" if not app_dir else "results_old_build.json")).write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1] if len(sys.argv) > 1 else None)["passed"] else 1)
