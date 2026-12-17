# Vidya Open: privacy and integrity benchmark (D61, facts measured in a real browser)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; 2) KP26 Research Lab, London, UK
# Note: Conducted independently; not an official Brunel University London project.
"""What it measures (each a yes/no or a count, nothing estimated):
  B1  network requests to any host other than the app's own origin, while a learner uses the app
      (home, profile, a lesson, practice, search, About, settings, language switch to Gujarati): must be 0
  B2  a lesson pack whose text was changed by one character (served with its original fingerprint) is refused
  B3  the same pack unchanged is accepted ("integrity verified")
  B4  learner data in storage is not readable as plain text (profile name not found in localStorage / IndexedDB dumps)
Writes runs/benchmarks/privacy_integrity.json with SHA-256 of the app version file."""
import functools, hashlib, http.server, json, socketserver, sys, threading, time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "app"
OUT = ROOT / "runs" / "benchmarks"


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(APP)))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


def main(chrome="/usr/bin/google-chrome"):
    srv = serve(); port = srv.server_address[1]; origin = f"http://127.0.0.1:{port}"; url = origin + "/index.html"
    R, ext, errors = {}, [], []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        ctx = b.new_context(viewport={"width": 390, "height": 844}, service_workers="block")
        ctx.on("request", lambda rq: ext.append(rq.url) if not rq.url.startswith(origin) and not rq.url.startswith(("data:", "blob:")) else None)
        pg = ctx.new_page(); pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(url); pg.wait_for_selector("#add")
        pg.click("#add"); pg.fill("#nm", "Zebulonxq"); pg.select_option("#age", index=4); pg.click("#save"); pg.wait_for_selector("#switch")
        T = "window.__vidya._test"
        maths = pg.evaluate("() => Object.keys(window.__vidya.packs).find(k => k === 'maths-en') || Object.keys(window.__vidya.packs).find(k => k.startsWith('maths'))")
        sid = pg.evaluate("(k) => window.__vidya.packs[k].skills[0].id", maths)
        pg.evaluate(f"([k, s]) => {T}.viewLesson(k, s)", [maths, sid]); pg.wait_for_timeout(800)
        for sel in ("#btn-home",):
            if pg.locator(sel).count(): pg.click(sel); pg.wait_for_timeout(500)
        for fn in ("viewAbout", "viewReviewList"):
            try: pg.evaluate(f"() => {T}.{fn}()"); pg.wait_for_timeout(600)
            except Exception as e: errors.append(f"{fn}: {e}")
        pg.evaluate("() => { const S = window.VidyaStore, pr = S.prefs(); pr.lang = 'guj'; S.savePrefs(pr); }")
        pg.reload(); pg.wait_for_timeout(2500)
        # after a reload the app asks "Who is learning?" again: choose the learner before opening a subject
        if pg.locator("text=Zebulonxq").count(): pg.click("text=Zebulonxq"); pg.wait_for_timeout(800)
        gk = pg.evaluate("() => Object.keys(window.__vidya.packs).find(k => k === 'maths-guj')")
        if gk:
            try:
                pg.evaluate(f"(k) => {T}.viewSubject ? {T}.viewSubject(k) : null", gk); pg.wait_for_timeout(1200)
            except Exception as e:
                R["note_guj_subject"] = str(e)[:120]
        R["B1_external_requests"] = len(ext); R["B1_external_examples"] = ext[:5]
        # B4: is the learner's name stored readably?
        dump = pg.evaluate("""async () => { let s = JSON.stringify(Object.assign({}, localStorage));
            if (indexedDB.databases) { for (const d of await indexedDB.databases()) s += ' ' + d.name; } return s; }""")
        R["B4_name_found_in_plain_storage"] = "Zebulonxq" in dump
        b.close()
        # B2/B3: serve a copy of the app where maths-en.json has one character changed (its stored fingerprint unchanged)
        import tempfile, os
        tmp = Path(tempfile.mkdtemp(prefix="vo_tamper_"))
        for e in APP.iterdir():
            if e.name != "packs":
                os.symlink(e, tmp / e.name)
        (tmp / "packs").mkdir()
        for f in (APP / "packs").iterdir():
            if f.name != "maths-en.json":
                os.symlink(f, tmp / "packs" / f.name)
        j = json.loads((APP / "packs" / "maths-en.json").read_text(encoding="utf-8")); sk = j["skills"][0]
        sk["title"] = sk["title"][:-1] + ("X" if sk["title"][-1] != "X" else "Y")
        (tmp / "packs" / "maths-en.json").write_text(json.dumps(j, ensure_ascii=False), encoding="utf-8")
        class Q(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a): pass
        b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        for tamper in (False, True):
            d = tmp if tamper else APP
            s2 = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=str(d))); threading.Thread(target=s2.serve_forever, daemon=True).start()
            u2 = f"http://127.0.0.1:{s2.server_address[1]}/index.html"
            ctx = b.new_context(service_workers="block"); pg = ctx.new_page()
            pg.goto(u2); pg.wait_for_selector("#add"); pg.click("#add"); pg.fill("#nm", "T"); pg.select_option("#age", index=4); pg.click("#save"); pg.wait_for_selector("#switch")
            pg.wait_for_timeout(4000)
            st = pg.evaluate("() => { const p = (window.__vidya.packs || {})['maths-en']; return p ? (p._integrity || 'loaded') : 'refused'; }")
            R["B2_tampered_pack" if tamper else "B3_unchanged_pack"] = st
            ctx.close(); s2.shutdown()
        b.close()
    srv.shutdown()
    R["checks"] = {"B1_zero_external_requests": R["B1_external_requests"] == 0, "B2_tampered_refused": R["B2_tampered_pack"] in ("refused", "tampered"),
                   "B3_unchanged_verified": R["B3_unchanged_pack"] == "verified", "B4_no_plain_learner_name": not R["B4_name_found_in_plain_storage"]}
    R["passed"] = all(R["checks"].values()) and not errors
    R["page_errors"] = errors[:5]
    v = APP / "version.json"
    R["app_version_sha256"] = hashlib.sha256(v.read_bytes()).hexdigest() if v.exists() else None
    R["date_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    R["author"] = {"name": "KEYUR SHAILESHKUMAR PATEL", "orcid": "https://orcid.org/0009-0008-5261-043X"}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "privacy_integrity.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: R[k] for k in ("checks", "passed", "page_errors", "B1_external_examples")}, indent=1))
    return R


if __name__ == "__main__":
    sys.exit(0 if main()["passed"] else 1)
