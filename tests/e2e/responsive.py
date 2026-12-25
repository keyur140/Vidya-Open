# Vidya Open: does the app fit every screen, in every direction, in light and dark? (headless Chrome)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Opens the main screens at five screen sizes and checks, on every one:
  - nothing is wider than the screen (no sideways scrolling);
  - the menu is where it should be (bottom on phones and tablets, at the side on laptops and desktops);
  - buttons are big enough to tap (at least 40 px high) on touch sizes;
  - in a translated language the menu is translated, and right-to-left languages mirror the page.
Since 0.2.0 the English runs also open the lessons for more topics (chooser, a set, a lesson) and the review list.
It also saves screenshots for the documents. Screen sizes are emulated; real devices should still be tried by hand."""
import functools
import http.server
import json
import socketserver
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
APP, OUT, RUN = ROOT / "app", ROOT / "docs" / "screenshots" / "responsive", ROOT / "runs" / "responsive"
SIZES = {"phone-small": (320, 568), "phone": (390, 844), "tablet": (820, 1180), "laptop": (1366, 768), "desktop": (1920, 1080)}


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


OVERFLOW = "() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth })"
NAV = "() => { const n = document.querySelector('#nav'); if (!n || n.hidden) return null; const r = n.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height, vw: innerWidth, vh: innerHeight }; }"
SMALL = """() => [...document.querySelectorAll('main button, #nav button, header button')].filter(b => b.offsetParent && !b.closest('.calc'))
            .map(b => Math.round(b.getBoundingClientRect().height)).filter(h => h < 40).length"""


def main(chrome="/usr/bin/google-chrome"):
    OUT.mkdir(parents=True, exist_ok=True)
    RUN.mkdir(parents=True, exist_ok=True)
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(APP)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    ui_langs = json.loads((APP / "data" / "ui" / "index.json").read_text()) if (APP / "data" / "ui" / "index.json").exists() else []
    rtl = next((c for c in ("arb", "urd", "prs", "pbt") if c in ui_langs), None)
    ltr = next((c for c in ("hin", "spa", "fra", "ben", "amh") if c in ui_langs), None)
    index = json.loads((APP / "data" / "packs_index.json").read_text(encoding="utf-8")) if (APP / "data" / "packs_index.json").exists() else []
    topic_pack = next(iter(sorted((x for x in index if x.get("topics") and x["fields"][0].startswith("05")), key=lambda x: (x["bytes"], x["id"]))), {}).get("id")
    plans = [("eng", "light"), ("eng", "dark")] + ([(ltr, "light")] if ltr else []) + ([(rtl, "light"), (rtl, "dark")] if rtl else [])
    results, errors, shots = [], [], []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        for size, (w, h) in SIZES.items():
            for lang, theme in plans:
                ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, color_scheme=theme)
                pg = ctx.new_page()
                pg.on("pageerror", lambda e: errors.append(str(e)))
                pg.goto(url)
                pg.wait_for_selector("#add")
                pg.evaluate(f"""async () => {{ const S = window.VidyaStore; const pr = S.prefs(); pr.lang = {json.dumps(lang)}; pr.theme = {json.dumps(theme)}; pr.reviewer = true; S.savePrefs(pr); }}""")
                pg.reload()
                pg.wait_for_selector("#add")
                pg.click("#add"); pg.fill("#nm", "Amina"); pg.select_option("#age", "11–14"); pg.click("#save")
                pg.wait_for_selector("#switch")
                pg.wait_for_timeout(700)

                def check(screen, shot=True):
                    o, n, small = pg.evaluate(OVERFLOW), pg.evaluate(NAV), pg.evaluate(SMALL)
                    side = bool(n and n["w"] < n["vw"] / 2)
                    r = {"size": size, "width": w, "language": lang, "theme": theme, "screen": screen,
                         "no_sideways_scroll": o["sw"] <= o["cw"] + 1, "overflow_px": max(0, o["sw"] - o["cw"]),
                         "menu_shown": bool(n), "menu_place": ("side" if side else "bottom") if n else None,
                         "menu_place_ok": bool(n) and (side == (w >= 1040)), "buttons_under_40px": small,
                         "direction": pg.evaluate("document.documentElement.dir"),
                         "menu_translated": pg.evaluate("document.querySelector('#nav [data-nav=home] span').textContent.trim() !== 'Home'")}
                    results.append(r)
                    if shot and (size in ("phone", "tablet", "laptop") or (size == "desktop" and theme == "light")):
                        f = OUT / f"{size}_{lang}_{theme}_{screen}.png"
                        pg.screenshot(path=str(f))
                        shots.append(f.name)

                check("home")
                pg.click("#nav [data-nav=settings]"); pg.wait_for_selector("#theme"); check("settings")
                pg.click("#nav [data-nav=home]"); pg.wait_for_selector("#switch")
                pg.click("[data-broad='05']"); pg.wait_for_timeout(250)
                cand = pg.locator(f"[data-p='maths-{'en' if lang == 'eng' else lang}']")
                if cand.count():
                    cand.click()
                pg.wait_for_selector("[data-s]"); check("subject")
                pg.locator("[data-s]").first.click(); pg.wait_for_selector(".lesson"); pg.wait_for_timeout(200); check("lesson")
                if pg.locator("#practice").count():
                    pg.click("#practice"); pg.wait_for_timeout(350); check("practice")
                if lang == "eng" and topic_pack:                  # 0.2.0 (D69): lessons for more topics and the review list (English texts for now)
                    keep = theme == "light" and size in ("phone", "laptop")       # pictures of the new screens: two sizes are enough
                    pg.click("#nav [data-nav=home]"); pg.wait_for_selector("#switch")
                    pg.click("[data-broad='05']"); pg.wait_for_selector("#topich"); check("topics_chooser", keep)
                    pg.click(f"[data-lz='{topic_pack}']"); pg.wait_for_selector("main [data-s]"); check("topics_pack", keep)
                    pg.locator("main [data-s]").first.click(); pg.wait_for_selector(".lesson"); pg.wait_for_timeout(200); check("topics_lesson", keep)
                    pg.evaluate("() => window.__vidya._test.viewReviewList()"); pg.wait_for_selector("[data-rv]"); check("review_list", keep)
                ctx.close()
        b.close()
    srv.shutdown()
    n = len(results)
    summary = {"screens_checked": n, "sizes": SIZES, "languages": sorted({r["language"] for r in results}),
               "no_sideways_scroll": sum(r["no_sideways_scroll"] for r in results), "menu_place_ok": sum(r["menu_place_ok"] for r in results),
               "buttons_under_40px_total": sum(r["buttons_under_40px"] for r in results),
               "translated_menu_ok": sum(r["menu_translated"] for r in results if r["language"] != "eng"),
               "translated_screens": sum(1 for r in results if r["language"] != "eng"),
               "rtl_direction_ok": sum(r["direction"] == "rtl" for r in results if r["language"] == rtl), "rtl_screens": sum(1 for r in results if r["language"] == rtl),
               "page_errors": errors[:5], "screenshots": len(shots)}
    summary["passed"] = (summary["no_sideways_scroll"] == n and summary["menu_place_ok"] == n and not errors
                         and summary["translated_menu_ok"] == summary["translated_screens"] and summary["rtl_direction_ok"] == summary["rtl_screens"])
    (RUN / "results.json").write_text(json.dumps({"summary": summary, "results": results}, indent=1))
    try:                                                    # one picture for the documents: the same lesson on three screens, plus dark and right-to-left
        from PIL import Image
        want = [f"phone_eng_light_lesson.png", f"tablet_eng_light_lesson.png", f"laptop_eng_light_lesson.png", f"phone_eng_dark_home.png"] + \
               ([f"phone_{rtl}_light_home.png", f"laptop_{rtl}_dark_lesson.png"] if rtl else []) + ([f"phone_{ltr}_light_home.png"] if ltr else [])
        ims = [Image.open(OUT / f).convert("RGB") for f in want if (OUT / f).exists()]
        H = 620
        ims = [im.resize((max(1, int(im.width * H / im.height)), H)) for im in ims]
        gap = 18
        sheet = Image.new("RGB", (sum(i.width for i in ims) + gap * (len(ims) + 1), H + 2 * gap), (251, 245, 234))
        x = gap
        for im in ims:
            sheet.paste(im, (x, gap)); x += im.width + gap
        (ROOT / "docs" / "figures").mkdir(parents=True, exist_ok=True)
        sheet.save(ROOT / "docs" / "figures" / "responsive_design.png")
    except Exception as ex:                                 # the picture is a convenience; the checks above are the test
        print("  (no overview picture:", ex, ")")
    print(json.dumps(summary, indent=1))
    bad = [r for r in results if not (r["no_sideways_scroll"] and r["menu_place_ok"])]
    for r in bad[:12]:
        print("  PROBLEM", r["size"], r["language"], r["theme"], r["screen"], "overflow", r["overflow_px"], "menu", r["menu_place"])
    return summary


if __name__ == "__main__":
    sys.exit(0 if main()["passed"] else 1)
