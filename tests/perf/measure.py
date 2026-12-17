# Vidya Open: speed measurement on a simulated low-cost phone (headless Chrome)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Measures what a learner on a cheap phone feels: how long until the first screen can be used, how long to open a subject and
a lesson, and how many bytes the first visit downloads. The phone is simulated: processor slowed 6 times, network limited to
slow 3G-like speed (400 kbit/s, 400 ms delay) for the first visit. Each number is the median of 5 runs."""
import functools
import gzip
import http.server
import json
import socketserver
import statistics
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
APP, RUN = ROOT / "app", ROOT / "runs" / "perf"


class Quiet(http.server.SimpleHTTPRequestHandler):
    """Serves files gzip-compressed, as real static hosts (Netlify, GitHub Pages) do, so the byte counts are realistic."""
    def log_message(self, *a):
        pass

    def do_GET(self):
        path = Path(self.translate_path(self.path.split("?")[0]))
        if path.is_dir():
            path = path / "index.html"
        if not path.is_file():
            return self.send_error(404)
        raw = path.read_bytes()
        zipped = path.suffix in (".js", ".json", ".css", ".html", ".svg", ".webmanifest", ".txt")
        body = gzip.compress(raw, 6) if zipped else raw
        self.send_response(200); self.send_header("Content-Type", self.guess_type(str(path)))
        if zipped:
            self.send_header("Content-Encoding", "gzip")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)


def one(b, url, slow_net):
    ctx = b.new_context(viewport={"width": 360, "height": 640}, service_workers="block")
    pg = ctx.new_page(); cdp = ctx.new_cdp_session(pg)
    cdp.send("Emulation.setCPUThrottlingRate", {"rate": 6})
    if slow_net:
        cdp.send("Network.enable"); cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 400, "downloadThroughput": 50_000, "uploadThroughput": 20_000})
    size = {"bytes": 0, "requests": 0}
    def on_resp(resp):
        try:
            size["bytes"] += int(resp.headers.get("content-length", 0)); size["requests"] += 1
        except Exception:
            pass
    pg.on("response", on_resp)
    t0 = pg.evaluate("() => performance.now()")
    pg.goto(url, wait_until="commit"); pg.wait_for_selector("#add", timeout=120000)
    first = pg.evaluate("() => performance.now()")
    pg.click("#add"); pg.fill("#nm", "Perf"); pg.select_option("#age", index=4)
    a = pg.evaluate("() => performance.now()"); pg.click("#save"); pg.wait_for_selector("#switch", timeout=120000); home = pg.evaluate("() => performance.now()") - a
    lesson = practice = 0
    if pg.evaluate("() => !!(window.__vidya && window.__vidya._test)"):
        pack = pg.evaluate("() => Object.keys(window.__vidya.packs).find(k => k.startsWith('maths'))")
        sid = pg.evaluate("(k) => window.__vidya.packs[k].skills[10].id", pack)
        a = pg.evaluate("() => performance.now()"); pg.evaluate("([p, s]) => window.__vidya._test.viewLesson(p, s)", [pack, sid]); pg.wait_for_selector(".lesson h2"); lesson = pg.evaluate("() => performance.now()") - a
        a = pg.evaluate("() => performance.now()"); pg.evaluate("([p, s]) => window.__vidya._test.viewPractice(p, s)", [pack, sid]); pg.wait_for_selector("#fb", state="attached"); practice = pg.evaluate("() => performance.now()") - a
    heap = pg.evaluate("() => performance.memory ? performance.memory.usedJSHeapSize : 0")
    ctx.close()
    return {"first_screen_ms": first, "home_ms": home, "lesson_ms": lesson, "practice_ms": practice, "first_visit_bytes": size["bytes"], "requests": size["requests"], "js_heap_bytes": heap}


def main(label="current", app_dir=None, chrome="/usr/bin/google-chrome", runs=5):
    RUN.mkdir(parents=True, exist_ok=True)
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(app_dir or APP)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox", "--enable-precise-memory-info"])
        slow = [one(b, url, True) for _ in range(runs)]
        fast = [one(b, url, False) for _ in range(runs)]
        b.close()
    srv.shutdown()
    med = lambda rows, k: round(statistics.median(r[k] for r in rows))
    out = {"label": label, "device": "simulated: CPU 6x slower, 360x640", "runs": runs,
           "slow_network_first_visit": {k: med(slow, k) for k in slow[0]},
           "no_network_limit": {k: med(fast, k) for k in fast[0]}}
    (RUN / f"{label}.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "current", sys.argv[2] if len(sys.argv) > 2 else None)
