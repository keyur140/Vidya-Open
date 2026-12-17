# Vidya Open: "the learner controls updates" end-to-end test (headless Chrome, real service worker)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Publishes a pretend new version on a local test website and checks decision D28: nothing updates by itself; "Later" changes
nothing; a tampered or unsigned update is refused and the old version keeps working; a good update is applied, keeps the
learner's progress and works offline; with updates Off the app never looks."""
import functools
import http.server
import json
import shutil
import socketserver
import sys
import tempfile
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from vidya import build_app, release_sign  # noqa: E402

RUN = ROOT / "runs" / "update_e2e"
MARK = "/* test marker: version two */"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store"); super().end_headers()


def site(tmp):
    app = Path(tmp) / "app"
    shutil.copytree(ROOT / "app", app, ignore=shutil.ignore_patterns("langcourse", "*.ttf"))
    (app / "data" / "langcourse").mkdir()
    for n in ("modules.json", "index.json", "eng.json"):
        shutil.copy2(ROOT / "app" / "data" / "langcourse" / n, app / "data" / "langcourse" / n)
    build_app.write_version(app, notes=["First version"])
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(app)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return app, srv, f"http://127.0.0.1:{srv.server_address[1]}/index.html"


def open_app(b, url):
    ctx = b.new_context(viewport={"width": 390, "height": 844}); pg = ctx.new_page()
    pg.goto(url); pg.wait_for_selector("#add")
    for _ in range(300):                                              # wait until the app is saved for offline use
        if pg.evaluate("() => window.VidyaUpdate.installed().then(m => !!(m && m.files))"): break
        pg.wait_for_timeout(200)
    pg.click("#add"); pg.fill("#nm", "Upd"); pg.select_option("#age", index=4); pg.click("#save"); pg.wait_for_selector("#switch")
    return ctx, pg


def publish(app, tamper=False):
    css = app / "styles.css"
    if MARK not in css.read_text(encoding="utf-8"):
        css.write_text(css.read_text(encoding="utf-8") + "\n" + MARK + "\n", encoding="utf-8")
    m = build_app.write_version(app, notes=["Test note: version two"])
    if tamper:                                                        # a file changed after the list was made
        (app / "js" / "calc.js").write_text((app / "js" / "calc.js").read_text(encoding="utf-8") + "\n// tampered\n", encoding="utf-8")
    return m


def main(chrome="/usr/bin/google-chrome"):
    RUN.mkdir(parents=True, exist_ok=True)
    r = {}
    served = "() => fetch('styles.css').then(x => x.text())"
    ver = "() => window.VidyaUpdate.installed().then(m => m.version)"
    with sync_playwright() as p, tempfile.TemporaryDirectory() as t1, tempfile.TemporaryDirectory() as t2, tempfile.TemporaryDirectory() as keydir:
        b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        # ---------------- unsigned build: fingerprints only
        app, srv, url = site(t1); ctx, pg = open_app(b, url)
        v1 = pg.evaluate(ver)
        pg.click("#nav [data-nav=settings]"); pg.wait_for_selector("#updcheck")
        r["settings_show_installed_version"] = v1 in pg.inner_text("#updver")
        pg.click("#updcheck"); pg.wait_for_function("() => document.querySelector('#updmsg').textContent.includes('newest')")
        r["no_update_no_prompt"] = pg.locator(".sheet").count() == 0
        publish(app, tamper=True)
        pg.reload(); pg.wait_for_selector("main"); pg.wait_for_timeout(1500)
        r["nothing_updates_by_itself"] = MARK not in pg.evaluate(served) and pg.evaluate(ver) == v1
        if pg.locator("main [data-p]").count(): pg.locator("main [data-p]").first.click(); pg.wait_for_selector("#switch")
        pg.click("#nav [data-nav=settings]"); pg.wait_for_selector("#updcheck")
        pg.click("#updcheck"); pg.wait_for_selector(".sheet")
        r["prompt_shows_what_is_new"] = "Test note: version two" in pg.inner_text(".sheet")
        pg.click("#updlater"); pg.wait_for_timeout(200)
        r["later_changes_nothing"] = pg.locator(".sheet").count() == 0 and MARK not in pg.evaluate(served) and pg.evaluate(ver) == v1
        pg.click("#updcheck"); pg.wait_for_selector(".sheet"); pg.click("#updyes")
        pg.wait_for_function("() => document.querySelector('#updstat').textContent.includes('nothing was changed')", timeout=120000)
        r["tampered_update_is_refused"] = "fingerprint" in pg.inner_text("#updstat") and pg.evaluate(ver) == v1 and MARK not in pg.evaluate(served)
        pg.click("#updlater")
        publish(app)                                                  # the honest version two
        pg.click("#updcheck"); pg.wait_for_selector(".sheet"); pg.click("#updyes")
        for _ in range(600):
            try:
                if pg.evaluate(ver) != v1 and not pg.locator(".sheet").count(): break
            except Exception:
                pass                                                  # the page is reloading into the new version
            pg.wait_for_timeout(300)
        pg.wait_for_selector("main"); pg.wait_for_timeout(800)
        r["good_update_is_applied"] = MARK in pg.evaluate(served)
        r["progress_kept_after_update"] = pg.evaluate("() => window.VidyaStore.data.profiles.some(p => p.name === 'Upd')")
        r["old_version_removed"] = pg.evaluate("() => caches.keys().then(k => k.filter(x => x.startsWith('vidya-v-')).length)") == 1
        ctx.set_offline(True); pg.reload(); pg.wait_for_selector("main [data-p], #switch, #add", timeout=30000)
        r["works_offline_after_update"] = MARK in pg.evaluate(served)
        r["offline_check_is_calm"] = pg.evaluate("() => window.VidyaUpdate.check().then(x => x.state)") == "offline"
        ctx.set_offline(False)
        r["off_means_never_look"] = pg.evaluate("() => !window.VidyaUpdate.dueForCheck({updates: 'off', updateChecked: 0})")
        r["on_means_about_once_a_month"] = pg.evaluate("() => window.VidyaUpdate.dueForCheck({updateChecked: Date.now() - 31 * 864e5}) && !window.VidyaUpdate.dueForCheck({updateChecked: Date.now() - 5 * 864e5})")
        ctx.close(); srv.shutdown()
        # ---------------- signed build: an unsigned or wrongly signed update is refused
        app, srv, url = site(t2); key = Path(keydir) / "release.pem"
        release_sign.keygen(key, app); build_app.write_version(app, notes=["First version"]); release_sign.sign(key, app)
        ctx, pg = open_app(b, url); v1 = pg.evaluate(ver)
        publish(app)                                                  # version two, NOT signed
        r["unsigned_update_refused_when_app_has_a_key"] = pg.evaluate("() => window.VidyaUpdate.check().then(x => x.state + '|' + (x.why || ''))").startswith("refused|This update is not signed")
        other = Path(keydir) / "attacker.pem"; release_sign.keygen(other, Path(keydir)) if (Path(keydir) / "js").mkdir() is None else None
        release_sign.sign(other, app)
        r["update_signed_by_someone_else_refused"] = pg.evaluate("() => window.VidyaUpdate.check().then(x => x.state)") == "refused"
        release_sign.sign(key, app)
        st = pg.evaluate("() => window.VidyaUpdate.check().then(x => x.state + '|' + x.signed)")
        ok = pg.evaluate("() => window.VidyaUpdate.check().then(x => window.VidyaUpdate.apply(x.manifest)).then(x => x.ok && x.signed)")
        r["properly_signed_update_accepted"] = st == "available|true" and ok is True and pg.evaluate(ver) != v1
        ctx.close(); srv.shutdown(); b.close()
    out = {"checks": r, "passed": all(r.values())}
    (RUN / "results.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    sys.exit(0 if main()["passed"] else 1)
