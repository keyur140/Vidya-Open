# Vidya Open: automated accessibility audit (axe-core, WCAG 2.1 A/AA rules) of every main screen
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Usage: npm install axe-core (anywhere), then: python tests/e2e/a11y_audit.py [path/to/axe.min.js]
Automated tools find only part of accessibility problems; this complements, not replaces, testing with disabled users."""
import functools
import http.server
import json
import os
import socketserver
import sys
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
APP, OUT = ROOT / "app", ROOT / "runs" / "a11y_audit"
CANDIDATES = [os.environ.get("AXE_PATH", ""), "/home/claude/tools/node_modules/axe-core/axe.min.js", str(Path.home() / "tools/node_modules/axe-core/axe.min.js"),
              str(ROOT / "node_modules/axe-core/axe.min.js")]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass



def open_pack(pg, pack="maths-en", broad="05"):
    """Open a subject pack from Home (the area may show a pack chooser when it has several packs)."""
    pg.click(f"[data-broad='{broad}']")
    pg.wait_for_timeout(150)
    if pg.locator(f"[data-p='{pack}']").count():
        pg.click(f"[data-p='{pack}']")

def topic_screens(b, url, audit, tag, theme, size):
    """0.2.0 (D69): the screens of the lessons for more topics, the review list and About, in English (the texts of these
    screens are English only until the translation step). Does nothing when the app holds no topic packs."""
    index = json.loads((APP / "data" / "packs_index.json").read_text(encoding="utf-8"))
    tp = sorted((x for x in index if x.get("topics")), key=lambda x: (x["bytes"], x["id"]))
    if not tp:
        return None
    pg = b.new_context(viewport={"width": size[0], "height": size[1]}, color_scheme=("dark" if theme == "saver" else theme), service_workers="block").new_page()
    pg.goto(url); pg.wait_for_selector("#add")
    pg.evaluate(f"() => {{ const S = window.VidyaStore, pr = S.prefs(); pr.lang = 'eng'; pr.theme = {json.dumps(theme)}; S.savePrefs(pr); }}")
    pg.reload(); pg.wait_for_selector("#add")
    pg.click("#add"); pg.fill("#nm", "Test"); pg.select_option("#age", "Adult"); pg.click("#save"); pg.wait_for_selector("#switch"); pg.wait_for_timeout(500)
    pg.click("#btn-home"); pg.wait_for_selector("main [data-broad]")
    shown = [x for x in tp if x["lessons_shown"]]
    first = (shown or tp)[0]
    broad = first["fields"][0][:2]
    # a learner: the chooser of the area (the section and the note about waiting lessons), a pack and a lesson when one is open
    pg.click(f"main [data-broad='{broad}']"); pg.wait_for_selector("#map"); audit(f"topics_chooser_learner_{tag}", pg)
    if shown:
        pg.click(f"[data-lz='{first['id']}']"); pg.wait_for_selector("main [data-s]"); audit(f"topics_pack_learner_{tag}", pg)
        pg.locator("main [data-s]").first.click(); pg.wait_for_selector(".lesson h2"); audit(f"topics_lesson_learner_{tag}", pg)
        titles = json.loads((APP / "data" / "topic_titles.json").read_text(encoding="utf-8"))
        rows = titles.get("rows", titles) if isinstance(titles, dict) else titles
        if rows:
            pg.evaluate("(q) => window.__vidya._test.viewSearch(q)", rows[0][2]); pg.wait_for_selector("#found"); audit(f"topics_search_{tag}", pg)
    # reviewer mode: every pack of the area, a pack with waiting lessons, a waiting lesson, the review list and one subject of it
    pg.click("#btn-settings"); pg.check("[data-k='reviewer']"); pg.click("#btn-home"); pg.wait_for_selector("main [data-broad]")
    pg.click(f"main [data-broad='{broad}']"); pg.wait_for_selector("#topich"); audit(f"topics_chooser_reviewer_{tag}", pg)
    held = next((x for x in tp if x["fields"][0].startswith(broad) and x["lessons"] > x["lessons_shown"]), None)
    if held:
        pg.click(f"[data-lz='{held['id']}']"); pg.wait_for_selector("main [data-s]"); audit(f"topics_pack_reviewer_{tag}", pg)
        pg.locator("main [data-s]").first.click(); pg.wait_for_selector(".lesson h2"); audit(f"topics_lesson_waiting_{tag}", pg)
    pg.click("#btn-settings"); pg.wait_for_selector("#reviewgo"); pg.click("#reviewgo"); pg.wait_for_selector("[data-rv]"); audit(f"review_list_{tag}", pg)
    if held:
        pg.select_option("#revpack", held["id"]); pg.wait_for_selector(f"#revopen [data-rv^='{held['id']}|']"); audit(f"review_list_one_subject_{tag}", pg)
    pg.evaluate("() => window.__vidya._test.viewAbout()"); pg.wait_for_selector("#tech"); audit(f"about_{tag}", pg)
    pg.context.close()
    return len(tp)


def course_screens(b, url, audit, tag, theme, size, speak, learn):
    """D90: the screens of "Learn a language": the chooser, a course, word cards, a lesson with its questions (right and wrong answers), a conversation."""
    pg = b.new_context(viewport={"width": size[0], "height": size[1]}, color_scheme=("dark" if theme == "saver" else theme), service_workers="block").new_page()
    pg.goto(url); pg.wait_for_selector("#add")
    pg.evaluate("([s, l, t]) => { const S = window.VidyaStore, pr = S.prefs(); pr.lang = pr.speak = s; pr.learn = l; pr.theme = t; S.savePrefs(pr); }", [speak, learn, theme])
    pg.reload(); pg.wait_for_selector("#add")
    pg.click("#add"); pg.fill("#nm", "Test"); pg.select_option("#age", "11–14"); pg.click("#save"); pg.wait_for_selector("#switch")
    pg.click("#nav [data-nav=langs]"); pg.wait_for_selector("#lcGo"); audit(f"courses_choose_{tag}", pg)
    pg.click("#lcGo"); pg.wait_for_selector("[data-l]"); audit(f"course_{tag}", pg)
    pg.locator("[data-l]").nth(9).click(); pg.wait_for_selector(".lc-lesson"); audit(f"course_lesson_{tag}", pg)
    pg.click("#lcpractice"); pg.wait_for_selector(".lc-opt"); audit(f"course_question_{tag}", pg)
    pg.evaluate("() => { const later = window.later = window.setTimeout; window.setTimeout = (f, ms, ...a) => (ms > 400 && ms < 5000 ? 0 : later(f, ms, ...a)); }"); pg.locator(".lc-opt").first.click(); audit(f"course_answer_{tag}", pg)        # the coloured answer stays on the screen
    pg.evaluate("window.setTimeout = window.later"); pg.click("#nav [data-nav=langs]"); pg.wait_for_selector("#lcGo"); pg.click("#lcGo")
    pg.wait_for_selector("[data-t]", state="attached"); pg.evaluate("document.querySelector('[data-t]').click()"); pg.wait_for_selector("#lcshow"); pg.click("#lcshow"); audit(f"course_conversation_{tag}", pg)
    pg.click("#nav [data-nav=langs]"); pg.wait_for_selector("#lcGo"); pg.click("#lcGo"); pg.wait_for_selector("[data-u]", state="attached")
    pg.evaluate("document.querySelector('[data-u=people]').click()"); pg.wait_for_selector(".lc-word"); audit(f"course_words_{tag}", pg)
    pg.evaluate("Math.random = () => 0.3"); pg.click("#lcpractice"); pg.wait_for_selector(".lc-opt, .lc-m"); audit(f"course_practice_{tag}", pg)
    pg.context.close()


def main(axe_path=None, chrome="/usr/bin/google-chrome"):
    axe_path = axe_path or next((c for c in CANDIDATES if c and Path(c).exists()), None)
    if not axe_path:
        print("axe-core not found: run `npm install axe-core` and pass the path to axe.min.js")
        return 2
    axe = Path(axe_path).read_text()
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(APP)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    report = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        pg = b.new_context(viewport={"width": 390, "height": 844}).new_page()

        def audit(name, page=None):
            page = page or pg                                     # the page in use here, or the page a helper passes
            page.wait_for_timeout(400)  # let fades and slides finish, so axe reads settled colours
            page.add_script_tag(content=axe)
            r = page.evaluate("""async () => { const r = await axe.run(document, {runOnly: {type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa']}});
                return r.violations.map(v => ({id: v.id, impact: v.impact, help: v.help, nodes: v.nodes.length, sample: v.nodes[0] && v.nodes[0].html.slice(0, 160), detail: v.nodes.slice(0, 3).map(n => n.failureSummary.slice(0, 200))})); }""")
            report[name] = r

        pg.goto(url); pg.wait_for_selector("#add"); audit("learners")
        pg.click("#add"); pg.wait_for_selector("#nm"); audit("add_learner")
        pg.fill("#nm", "Test"); pg.select_option("#age", "0–5"); pg.click("#save"); pg.wait_for_selector("text=Hello"); audit("home")
        open_pack(pg); pg.wait_for_selector("text=integrity verified"); audit("subject_map")
        pg.click("[data-s='count_10']"); pg.wait_for_selector("#practice"); audit("lesson_young")
        pg.click("#practice"); pg.wait_for_selector(".choices"); audit("practice_young")
        pg.click("#btn-home"); open_pack(pg); pg.click("[data-s='frac_ops']"); pg.wait_for_selector("#practice")
        pg.fill("#tq", "common denominator"); pg.click("#ask"); pg.wait_for_selector("#ta .verified"); audit("lesson_and_tutor")
        pg.click("#practice"); pg.wait_for_selector("#ans"); audit("practice_typed")
        pg.click("#btn-home"); pg.click("#lang"); pg.wait_for_selector("#ll button"); audit("languages")
        pg.click("#btn-settings"); pg.wait_for_selector("#safeon"); audit("settings")
        pg.click("#btn-home"); pg.wait_for_selector("#filters"); pg.click("#filters"); pg.wait_for_selector("#fresults .frow"); audit("find_lessons_D55")
        pg.click("#ftest"); pg.wait_for_selector("#tgo"); audit("make_a_test_D55")
        pg.click("#tback"); pg.wait_for_selector("#fresults .frow")
        pg.click(".chip[data-g='age'][data-v='14–16']"); pg.wait_for_timeout(200)
        pg.locator(".frow").first.click(); pg.wait_for_selector("[data-mode='deep']", timeout=90000)
        pg.click("[data-mode='deep']"); pg.wait_for_selector("#bodytext"); audit("lesson_go_deeper_D54")
        if pg.locator("#ebon").count():
            pg.check("#ebon"); pg.wait_for_selector(".ebt"); pg.locator(".ebshow").first.click(); audit("explain_it_back_D57")
        # D59 screens: a marked try-it with Why?, the finish card, Easy "only the changes"
        if pg.locator(".lv-try [data-tc]").count(): pg.locator(".lv-try [data-tc]").first.click()
        elif pg.locator(".lv-try .lv-ti").count(): pg.locator(".lv-try .lv-ti").first.fill("x"); pg.locator(".lv-try .lv-tcheck").first.click()
        pg.wait_for_timeout(150); audit("deep_try_it_marked_D59")
        pg.click("[data-mode='std']"); pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)"); pg.wait_for_timeout(400); audit("finish_card_D59")
        if pg.locator("[data-mode='easy']").count():
            pg.click("[data-mode='easy']"); pg.wait_for_timeout(150)
            if pg.locator("#ezonly").count(): pg.click("#ezonly"); pg.wait_for_timeout(150)
            audit("easy_only_changes_D59")
        # D59c: a lesson with a map (no picture), then its next lesson, which opens with the warm-up
        pg.evaluate("async () => { if (!window.__vidya.packs['oak-science-ks3']) window.__vidya.packs['oak-science-ks3'] = await (await fetch('packs/oak-science-ks3.json')).json(); }")
        pair = pg.evaluate("""() => { const S = window.__vidya; for (const p of Object.values(S.packs)) { const v = S._vis(p);
            for (let i = 0; i + 1 < v.length; i++) { const s = v[i], d = s.levels && s.levels.deep;
              if (!s.visual && d && d.points && d.points.length >= 2 && (s.items || []).length) return [p.id, s.id, v[i + 1].id]; } } return null; }""")
        if pair:
            pg.evaluate("([a,b]) => window.__vidya.openLesson(a,b)", pair); pg.wait_for_selector(".lmap"); audit("lesson_map_D59c")
            pg.evaluate("([a,b,c]) => window.__vidya.openLesson(a,c)", pair); pg.wait_for_selector(".lesson")
            if pg.locator("#warm").count(): audit("warm_up_D59c")
        pg.click("#btn-home"); pg.click("#switch"); pg.click("#teacher"); pg.wait_for_selector(".tv-grid"); audit("teacher_view")
        # dark colours (laptop size) and a right-to-left language (phone size): the same rules must hold
        import json as _json
        ui = (APP / "data" / "ui" / "index.json")
        langs = _json.loads(ui.read_text()) if ui.exists() else []
        rtl = next((c for c in ("arb", "urd", "prs", "pbt") if c in langs), None)
        for tag, lang, theme, size in (("dark_laptop", "eng", "dark", (1366, 768)), ("battery_saver_phone", "eng", "saver", (390, 844))) + ((("rtl_phone", rtl, "light", (390, 844)), ("rtl_dark_tablet", rtl, "dark", (820, 1180))) if rtl else ()):
            pg = b.new_context(viewport={"width": size[0], "height": size[1]}, color_scheme=("dark" if theme == "saver" else theme)).new_page()
            pg.goto(url); pg.wait_for_selector("#add")
            pg.evaluate(f"() => {{ const S = window.VidyaStore, pr = S.prefs(); pr.lang = {_json.dumps(lang)}; pr.theme = {_json.dumps(theme)}; pr.reviewer = true; S.savePrefs(pr); }}")
            pg.reload(); pg.wait_for_selector("#add")
            pg.click("#add"); pg.fill("#nm", "Test"); pg.select_option("#age", "11–14"); pg.click("#save"); pg.wait_for_selector("#switch"); pg.wait_for_timeout(500)
            audit(f"home_{tag}")
            pg.click("[data-broad='05']"); pg.wait_for_timeout(250)
            cand = pg.locator(f"[data-p='maths-{'en' if lang == 'eng' else lang}']")
            for _ in range(40):                                   # language packs arrive after the home screen (D40): wait for this one
                if cand.count() or pg.locator("[data-s]").count():
                    break
                pg.wait_for_timeout(250); pg.click("#btn-home"); pg.click("[data-broad='05']"); pg.wait_for_timeout(250)
            if cand.count():
                cand.click()
            pg.wait_for_selector("[data-s]"); pg.locator("[data-s]").first.click(); pg.wait_for_selector(".lesson"); audit(f"lesson_{tag}")
            if pg.locator("[data-mode='deep']").count():               # D59b: the new lesson parts in every theme and direction
                pg.click("[data-mode='deep']"); pg.wait_for_timeout(200)
                if pg.locator(".lv-try [data-tc]").count(): pg.locator(".lv-try [data-tc]").first.click()
                elif pg.locator(".lv-try .lv-ti").count(): pg.locator(".lv-try .lv-ti").first.fill("x"); pg.locator(".lv-try .lv-tcheck").first.click()
                audit(f"deep_try_it_{tag}")
                pg.click("[data-mode='std']"); pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)"); audit(f"finish_card_{tag}")
                if pg.locator("[data-mode='easy']").count():
                    pg.click("[data-mode='easy']"); pg.wait_for_timeout(150)
                    if pg.locator("#ezonly").count(): pg.click("#ezonly")
                    audit(f"easy_{tag}")
            pg.click("#nav [data-nav=settings]"); pg.wait_for_selector("#theme"); audit(f"settings_{tag}")
        for tag, theme, size in (("light_phone", "light", (390, 844)), ("dark_laptop", "dark", (1366, 768)), ("battery_saver_phone", "saver", (390, 844))):
            topic_screens(b, url, audit, tag, theme, size)
        for tag, theme, size, speak, learn in (("light_phone", "light", (390, 844), "eng", "hin"), ("dark_laptop", "dark", (1366, 768), "spa", "eng"), ("battery_saver_phone", "saver", (390, 844), "eng", "arb"),
                                               ("rtl_phone", "light", (390, 844), "arb", "eng"), ("rtl_dark_tablet", "dark", (820, 1180), "urd", "eng")):
            course_screens(b, url, audit, tag, theme, size, speak, learn)
        b.close()
    srv.shutdown()
    sys.path.insert(0, str(ROOT))
    from vidya import AUTHOR
    total = sum(v["nodes"] for r in report.values() for v in r)
    out = {"run": "a11y_audit", "utc_time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "author": AUTHOR,
           "tool": "axe-core " + json.loads((Path(axe_path).parent / "package.json").read_text())["version"],
           "rules": "WCAG 2.0/2.1 A and AA", "screens": len(report), "violations_total_nodes": total, "by_screen": report}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "results.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("tool", "screens", "violations_total_nodes")}))
    for s, r in report.items():
        for v in r:
            print(f"  {s}: {v['id']} ({v['impact']}) x{v['nodes']} :: {v['help']} :: {v['sample']}")
    return 0 if total == 0 else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:2]))
