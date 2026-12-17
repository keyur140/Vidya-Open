# Vidya Open: phone-size screenshots of the features added on 22-23 Nov 2026 (D54-D58), for the documents.
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Conducted independently; not an official Brunel University London project. Licence: AGPL-3.0-only.
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).parent))
from app_e2e import serve  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "docs" / "screenshots"


def chip(pg, g, v):
    el = pg.locator(f".chip[data-g='{g}'][data-v='{v}']")
    if not el.is_visible():
        el.locator("xpath=ancestor::details/summary").click()
    el.click()


def main(chrome="/usr/bin/google-chrome"):
    srv = serve(); url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    made = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        pg = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2).new_page()
        def snap(name, sel=None):
            pg.mouse.move(2, 2); pg.wait_for_timeout(150)                  # no hover highlight in the picture
            (pg.locator(sel).first.screenshot(path=str(OUT / name)) if sel else pg.screenshot(path=str(OUT / name))); made.append(name)
        pg.goto(url); pg.wait_for_selector("#add")
        pg.click("#add"); pg.fill("#nm", "Maya"); pg.select_option("#age", "11–14"); pg.click("#save"); pg.wait_for_selector("text=Hello Maya")
        # a few wrong answers, so "mistakes to retry" can be shown
        pg.click("#filters"); pg.wait_for_selector("#fresults .frow")
        chip(pg, "cur", "England"); chip(pg, "ks", "3"); chip(pg, "has", "questions"); chip(pg, "subj", "05")
        pg.wait_for_timeout(300); pg.evaluate("window.scrollTo(0, 0)"); snap("51_find_lessons.png")
        pg.locator("#fresults").scroll_into_view_if_needed(); pg.wait_for_timeout(200); snap("52_find_results.png")
        pg.click("#ftest"); pg.wait_for_selector("#tgo"); snap("53_make_a_test.png")
        pg.select_option("#tn", "5"); pg.select_option("#tt", "10"); pg.click("#tgo"); pg.wait_for_selector("#tleft", timeout=90000)
        snap("54_timed_test.png")
        for _ in range(5):
            pg.wait_for_selector("#prompt")
            if pg.locator("[data-c]").count():
                pg.locator("[data-c]").last.click(); pg.click("#confirm")
            else:
                pg.fill("#ans", "x"); pg.click("#check")
            pg.wait_for_timeout(120)
        pg.wait_for_selector("text=Results by lesson")
        pg.evaluate("() => { (window.VidyaStore.data.profiles[0].wrong||[]).forEach(w => w.due = Date.now() - 1000); return window.VidyaStore.save(); }")
        pg.goto(url); pg.wait_for_selector("text=Maya"); pg.locator("text=Maya").first.click(); pg.wait_for_selector("#filters")
        pg.locator("#retrym").scroll_into_view_if_needed(); snap("55_mistakes_to_retry.png")
        # Go deeper with checkpoints, Explain it back, Easy words with exact words
        pg.click("#filters"); pg.wait_for_selector("#fresults .frow")
        if pg.locator("#fclear").count():
            pg.click("#fclear"); pg.wait_for_selector("#fresults .frow")
        chip(pg, "has", "easier"); chip(pg, "age", "14–16"); pg.wait_for_timeout(200)
        pg.locator(".frow").first.click(); pg.wait_for_selector("[data-mode='deep']", timeout=90000)
        pg.click("[data-mode='deep']"); pg.wait_for_selector(".lv-pt")
        pg.locator(".lv-prog").scroll_into_view_if_needed(); pg.evaluate("window.scrollBy(0, -120)"); pg.wait_for_timeout(300); snap("56_go_deeper.png")
        pg.check("#ebon"); pg.wait_for_selector(".ebt"); pg.locator(".ebt").first.fill("I think it says...")
        pg.locator(".ebshow").first.click(); pg.locator(".lv-pt.eb").first.scroll_into_view_if_needed(); pg.evaluate("window.scrollBy(0, -80)"); pg.wait_for_timeout(200)
        snap("57_explain_it_back.png")
        pg.uncheck("#ebon"); pg.click("[data-mode='easy']"); pg.wait_for_selector(".lv-ez")
        pg.locator(".lv-ez").first.scroll_into_view_if_needed(); pg.evaluate("window.scrollBy(0, -160)"); pg.wait_for_timeout(200)
        snap("58_easy_exact_words.png")
        pg.click("#btn-settings"); pg.wait_for_selector("#readlevel"); pg.locator("#readlevel").scroll_into_view_if_needed(); pg.evaluate("window.scrollBy(0, -200)")
        snap("59_settings_reading_level.png")
        b.close()
    srv.shutdown()
    print({"made": made}); return made


if __name__ == "__main__":
    main()
