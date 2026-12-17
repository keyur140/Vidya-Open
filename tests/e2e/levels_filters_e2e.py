import re
# Vidya Open: browser test for lesson levels (D54) and Find lessons + test builder (D55), incl. the disguise guard.
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Conducted independently; not an official Brunel University London project. Licence: AGPL-3.0-only.
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).parent))
from app_e2e import SHOTS, serve  # noqa: E402


def count(pg):
    return int(pg.inner_text("#fresults b").split()[0].replace(",", ""))


def chip(pg, g, v):
    el = pg.locator(f".chip[data-g='{g}'][data-v='{v}']")
    if not el.is_visible():
        el.locator("xpath=ancestor::details/summary").click()
    el.click()


def answer_all(pg, n):
    for _ in range(n):
        pg.wait_for_selector("#prompt")
        if pg.locator("[data-c]").count():
            pg.locator("[data-c]").first.click(); pg.click("#confirm")
        else:
            pg.fill("#ans", "x"); pg.click("#check")
        pg.wait_for_timeout(120)


def main(chrome="/usr/bin/google-chrome"):
    srv = serve(); url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    R, errors = {}, []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        pg = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2).new_page()
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.on("console", lambda m: errors.append(m.text) if m.type == "error" and "404" not in m.text else None)
        index_requests = []
        pg.on("request", lambda r: index_requests.append(r.url) if "lesson_index" in r.url else None)
        pg.goto(url); pg.wait_for_selector("#add")
        pg.click("#add"); pg.fill("#nm", "Ravi"); pg.select_option("#age", "11–14"); pg.click("#save")
        pg.wait_for_selector("text=Hello Ravi"); pg.wait_for_timeout(500)
        R["index_not_loaded_before_tap"] = not index_requests
        pg.screenshot(path=str(SHOTS / "39_home_pill.png"))
        # ---- Find lessons
        pg.click("#filters"); pg.wait_for_selector("#fresults .frow")
        total = count(pg)
        R["finder_lists_lessons"] = total > 5000
        chip(pg, "cur", "England"); chip(pg, "ks", "3"); chip(pg, "has", "questions")
        n2 = count(pg)
        R["filters_narrow_results"] = 0 < n2 < total
        cnt = pg.inner_text(".chip[data-g='ks'][data-v='3'] .cnt").strip("()").replace(",", "")
        R["chip_count_matches_result_count"] = int(cnt) == n2
        ms = pg.evaluate("""async () => { const b=document.querySelector(".chip[data-g='age'][data-v='11–14']"); const t=performance.now(); b.click(); await new Promise(r=>setTimeout(r,0)); const d=performance.now()-t; b.click(); return d; }""")
        R["filter_click_under_300ms"] = ms < 300
        R["_filter_click_ms"] = round(ms)
        R["every_row_matches_KS3"] = all("KS3" in r for r in pg.locator(".frow").all_inner_texts()[:15])
        pg.screenshot(path=str(SHOTS / "40_find_lessons.png"), full_page=True)
        pg.once("dialog", lambda d: d.accept("KS3 practice"))
        pg.click("#fsave"); pg.wait_for_selector("[data-sf]")
        R["saved_filter_appears"] = "KS3 practice" in pg.inner_text("main")
        pg.select_option("#fsort", "short")
        mins = [int(r.split("· about ")[-1].split(" min")[0]) for r in pg.locator(".frow").all_inner_texts()[:20]]
        R["sort_shortest_first"] = mins == sorted(mins)
        # ---- built test: 5 questions, 10-minute timer, questions from several courses
        pg.click("#ftest"); pg.wait_for_selector("#tgo")
        pg.select_option("#tn", "5"); pg.select_option("#tt", "10"); pg.click("#tgo")
        pg.wait_for_selector("#tleft", timeout=90000)
        R["timer_shown"] = ":" in pg.inner_text("#tleft")
        pg.screenshot(path=str(SHOTS / "41_built_test.png"))
        answer_all(pg, 5)
        pg.wait_for_selector("text=Results by lesson")
        R["test_finishes_with_results"] = True
        R["wrong_answers_remembered"] = pg.evaluate("(window.VidyaStore.data.profiles[0].wrong||[]).length") >= 1
        pg.screenshot(path=str(SHOTS / "42_test_results.png"), full_page=True)
        # ---- home shows the saved filter chip
        pg.goto(url); pg.wait_for_selector("text=Ravi"); pg.locator("text=Ravi").first.click()
        pg.wait_for_selector("#filters")
        R["home_saved_filter_chip"] = pg.locator("[data-hsf]").count() == 1
        # ---- levels on an England lesson
        pg.locator("[data-hsf]").first.click(); pg.wait_for_selector("#fresults .frow"); pg.locator(".frow").first.click()
        pg.wait_for_selector("[data-mode='deep']", timeout=90000)
        pg.click("[data-mode='deep']"); pg.wait_for_selector(".lv-pt")
        R["deep_shows_key_points"] = pg.locator(".lv-pt").count() >= 2
        R["deep_links_key_words_or_questions"] = pg.locator(".lv-sub li").count() >= 1
        pg.screenshot(path=str(SHOTS / "43_deep.png"), full_page=True)
        # the bar follows reading position; the full-page screenshot above scrolls, so any "Key point k of N" is correct
        R["checkpoint_bar_D57"] = pg.locator(".lv-prog").count() == 1 and re.search(r"Key point \d+ of \d+", pg.inner_text(".lv-prog")) is not None
        pg.check("#ebon"); pg.wait_for_selector(".ebt")
        hidden_before = pg.locator(".lv-pt.eb .ebans[hidden]").count()
        pg.locator(".ebt").first.fill("my own words"); pg.locator(".ebshow").first.click()
        pg.locator("[data-rate='good']").first.click()
        R["_eb_parts"] = [hidden_before, pg.locator(".lv-pt.eb .ebans[hidden]").count(), pg.evaluate("JSON.stringify(window.VidyaStore.data.progress).includes('\"selfcheck\":{\"good\":1')")]
        R["explain_it_back_D57"] = hidden_before >= 2 and R["_eb_parts"][1] == hidden_before - 1 and R["_eb_parts"][2]
        pg.screenshot(path=str(SHOTS / "45_explain_back.png"), full_page=True)
        pg.uncheck("#ebon")
        pg.click("[data-mode='easy']")
        R["easy_note_present"] = "🙂" in pg.inner_text("#bodytext")
        pg.click("[data-mode='std']")
        R["standard_is_original_text"] = pg.evaluate("""() => { const t=[...document.querySelectorAll('#bodytext p')].map(p=>p.textContent);
            return Object.values(window.__vidya.packs).flatMap(p=>p.skills).some(s=>s.body.length===t.length && s.body.every((x,i)=>x===t[i])); }""")
        # ---- D58: every simpler sentence shows the exact checked words under it
        pg.goto(url); pg.wait_for_selector("text=Ravi"); pg.locator("text=Ravi").first.click(); pg.wait_for_selector("#filters")
        pg.click("#filters"); pg.wait_for_selector("#fresults .frow"); pg.click("#fclear") if pg.locator("#fclear").count() else None
        pg.wait_for_selector("#fresults .frow"); chip(pg, "has", "easier"); pg.wait_for_timeout(200)
        pg.locator(".frow").first.click(); pg.wait_for_selector("[data-mode='easy']", timeout=90000); pg.click("[data-mode='easy']")
        R["exact_words_under_every_simpler_sentence_D58"] = pg.locator(".lv-ez").count() >= 1 and pg.locator(".lv-ez").count() == pg.locator(".lv-ez .lv-exact").count() and \
            pg.evaluate("""() => { const body=Object.values(window.__vidya.packs).flatMap(p=>p.skills).flatMap(s=>s.body);
                return [...document.querySelectorAll('.lv-exact')].every(e => body.includes(e.textContent.replace(/^Exact words:\\s*/,''))); }""")
        pg.screenshot(path=str(SHOTS / "47_exact_words.png"), full_page=True)
        # ---- mistakes on a schedule (D57): make the remembered mistakes due now, then retry from home
        pg.evaluate("() => { (window.VidyaStore.data.profiles[0].wrong||[]).forEach(w => w.due = Date.now() - 1000); return window.VidyaStore.save(); }")
        pg.goto(url); pg.wait_for_selector("text=Ravi"); pg.locator("text=Ravi").first.click(); pg.wait_for_selector("#filters")
        R["mistakes_chip_on_home_D57"] = pg.locator("#retrym").count() == 1
        pg.screenshot(path=str(SHOTS / "46_mistakes_chip.png"))
        pg.click("#retrym"); pg.wait_for_selector("#prompt", timeout=90000)
        R["mistakes_retry_test_starts_D57"] = "Mistakes to retry" in pg.inner_text("main")
        # ---- disguise during a timed test: nothing may be drawn afterwards
        pg.locator("[data-hsf]").count()
        pg.goto(url); pg.wait_for_selector("text=Ravi"); pg.locator("text=Ravi").first.click(); pg.wait_for_selector("#filters")
        pg.locator("[data-hsf]").first.click(); pg.wait_for_selector("#ftest"); pg.click("#ftest"); pg.wait_for_selector("#tgo")
        pg.select_option("#tn", "5"); pg.select_option("#tt", "10"); pg.click("#tgo"); pg.wait_for_selector("#tleft", timeout=90000)
        pg.keyboard.press("Escape"); pg.wait_for_timeout(100); pg.keyboard.press("Escape"); pg.wait_for_timeout(300)
        hidden_html = pg.inner_html("main")
        pg.evaluate("() => { try { window.__vidya && window.__vidya.show && window.__vidya.show('<p id=leak>LEAK</p>','x'); } catch(e) {} }")
        pg.wait_for_timeout(2500)
        R["disguise_hides_test_and_nothing_draws"] = "tleft" not in hidden_html and pg.locator("#leak").count() == 0 and pg.locator("#tleft").count() == 0
        pg.screenshot(path=str(SHOTS / "44_disguised.png"))
        b.close()
    srv.shutdown()
    out = {"results": R, "errors": errors, "all_pass": all(v for k, v in R.items() if not k.startswith("_")) and not errors}
    print(json.dumps(out, indent=1)); return out


if __name__ == "__main__":
    main()
