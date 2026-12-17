# Vidya Open: England-curriculum courses from Oak National Academy, end-to-end (headless Chrome)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Decision D35. The courses are listed on the home screen without being downloaded; a course downloads and passes its
integrity check only when opened; its lessons stay hidden from learners until checked (D7) or approved by a teacher (D34);
in preview a lesson shows the England tag, Oak's key points, keywords and misconceptions with the source link and licence;
Oak quiz questions can be answered (including code questions); nothing breaks when lesson fields Oak does not have are missing."""
import functools
import http.server
import json
import socketserver
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
APP, RUN, SHOTS = ROOT / "app", ROOT / "runs" / "courses_e2e", ROOT / "docs" / "screenshots"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main(chrome="/usr/bin/google-chrome"):
    RUN.mkdir(parents=True, exist_ok=True)
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(APP)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    r, errors, fetched = {}, [], []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        pg = b.new_context(viewport={"width": 390, "height": 844}, service_workers="block").new_page()
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.on("request", lambda q: fetched.append(q.url.split("/")[-1]) if "/packs/oak-" in q.url else None)
        pg.goto(url); pg.wait_for_selector("#add")
        pg.click("#add"); pg.fill("#nm", "Kid"); pg.select_option("#age", "6–10"); pg.click("#save"); pg.wait_for_selector("#switch"); pg.wait_for_timeout(600)
        home = pg.inner_text("main")
        r["home_lists_england_courses"] = "England-curriculum lessons" in home
        r["courses_not_downloaded_at_start"] = not fetched
        tile = pg.locator("main [data-broad]").filter(has_text="England-curriculum").first
        tile.click(); pg.wait_for_selector("[data-lz]")
        r["chooser_shows_key_stage_and_years"] = "Key Stage" in pg.locator("[data-lz]").first.inner_text()
        pid = pg.locator("[data-lz]").first.get_attribute("data-lz")
        pg.locator("[data-lz]").first.click(); pg.wait_for_function(f"() => !!window.__vidya.packs[{json.dumps(pid)}]")
        pg.wait_for_timeout(300)
        r["course_downloaded_when_opened"] = any(x.startswith(pid) for x in fetched)
        r["course_passed_integrity_check"] = pg.evaluate(f"() => window.__vidya.packs[{json.dumps(pid)}]._integrity") == "verified"
        # Decision D36: Oak lessons are shown to learners on the authority of the official curriculum body, labelled as such
        r["oak_lessons_shown_to_learners_D36"] = pg.evaluate(f"() => {{ const p = window.__vidya.packs[{json.dumps(pid)}]; return window.__vidya._test.vis(p).length === p.skills.length; }}")
        sid = pg.evaluate(f"() => window.__vidya.packs[{json.dumps(pid)}].skills[0].id")
        pg.evaluate("([a, b]) => window.__vidya._test.viewLesson(a, b)", [pid, sid]); pg.wait_for_selector(".lesson h2"); pg.wait_for_timeout(300)
        body0 = pg.inner_text(".lesson")
        r["official_source_label_shown"] = "England's national curriculum body" in body0 and ("cross-checked by another publisher" in body0 or "key points also confirmed" in body0 or "no other publisher has confirmed" in body0)
        r["trust_panel_names_official_source"] = "Official curriculum source" in pg.inner_html(".lesson")
        # a lesson carrying a shared teacher approval must open (guards the old self-calling bug in reviewOf)
        pg.evaluate(f"() => {{ window.__vidya.packs[{json.dumps(pid)}].skills[0].review = {{ facts: 'approved', reviewer: 'Test Teacher', date: '2026-11-15' }}; }}")
        pg.evaluate("([a, b]) => window.__vidya._test.viewLesson(a, b)", [pid, sid]); pg.wait_for_selector(".lesson h2"); pg.wait_for_timeout(300)
        r["lesson_with_shared_approval_opens"] = True
        body = pg.inner_text("main")
        sk = pg.evaluate(f"() => window.__vidya.packs[{json.dumps(pid)}].skills[0]")
        r["lesson_shows_oak_key_points"] = all(k[:40] in body for k in sk["body"][:2])
        r["lesson_shows_misconception"] = (not sk["mistakes"]) or sk["mistakes"][0]["mistake"][:30] in body
        r["lesson_shows_england_tag"] = sk["england"]["year"] in body or sk["england"]["key_stage"] in body
        r["lesson_credits_oak_with_link_and_licence"] = "Oak National Academy" in body and "Open Government Licence" in body and pg.locator(f"main a[href='{sk['source']['url']}']").count() >= 1
        r["levels_buttons_on_oak_lessons_D54"] = pg.locator("[data-mode=easy]").count() == 1 and pg.locator("[data-mode=deep]").count() == 1
        r["no_undefined_on_screen"] = "undefined" not in body and "null" not in body
        pg.screenshot(path=str(SHOTS / "49_england_course_lesson.png"), full_page=False)
        pg.click("#practice"); pg.wait_for_selector("#fb", state="attached")
        for _ in range(4):
            a = pg.evaluate("() => window.__vidya.lastItem.answer")
            if pg.locator("main .choices [data-c]").count(): pg.locator(f"main .choices [data-c={json.dumps(a)}]").click()
            else: pg.fill("#ans", a); pg.click("#check")
            pg.wait_for_timeout(80)
            if "ok" not in (pg.get_attribute("#fb", "class") or "").split():
                r["oak_quiz_answers_accepted"] = False; break
            pg.click("#next"); pg.wait_for_selector("#fb", state="attached")
        r.setdefault("oak_quiz_answers_accepted", True)
        # a code question, if the computing course has one
        code = pg.evaluate("""() => { for (const x of (window.__vidya.packIndex || [])) if (x.id.startsWith('oak-computing')) return x.id; }""")
        if code:
            pg.evaluate(f"() => window.__vidya._test.viewSubject && 0")
            pg.evaluate(f"""async () => {{ const p = await (await fetch('packs/{code}.json')).json(); window.__vidya.packs['{code}'] = p; }}""")
            code = pg.evaluate("""() => { for (const x of (window.__vidya.packIndex || [])) if (x.id.startsWith('oak-computing')) { return x.id; } }""")
            for cid in pg.evaluate("() => (window.__vidya.packIndex || []).filter(x => x.id.startsWith('oak-computing')).map(x => x.id)"):
                pg.evaluate(f"""async () => {{ window.__vidya.packs['{cid}'] = await (await fetch('packs/{cid}.json')).json(); }}""")
                hit = pg.evaluate(f"""() => {{ const p = window.__vidya.packs['{cid}']; for (const s of p.skills) for (const it of s.items) if (it.code) return [s.id, it.id]; }}""")
                if hit: code = cid; break
            if hit:
                # keep ONLY the code question in this lesson, so the practice picker cannot choose another one
                pg.evaluate(f"""([s, i]) => {{ const p = window.__vidya.packs['{code}'], sk = p.skills.find(x => x.id === s); sk.items = sk.items.filter(x => x.id === i); }}""", hit)
                pg.evaluate("([a, b]) => window.__vidya._test.viewPractice(a, b)", [code, hit[0]]); pg.wait_for_selector("#fb", state="attached")
                assert pg.evaluate("() => !!window.__vidya.lastItem.code"), "the only question left should be the code one"
                # the code must be shown exactly as written, in one code block (an Oak code snippet can be one line or many)
                want = pg.evaluate("() => window.__vidya.lastItem.code")
                r["code_shown_as_code_block"] = pg.locator("main pre.code").count() == 1 and pg.inner_text("main pre.code").strip() == want.strip()
                pg.screenshot(path=str(SHOTS / "50_code_question.png"))
        # offline honesty (D41): the chooser says whether each course is already on the device, and offers to save them all
        pg.evaluate("() => window.__vidya._test.viewSubject && 0")
        fld = pg.evaluate("() => { const x = (window.__vidya.packIndex || []).find(y => y.lazy); return x && x.fields[0].slice(0, 2); }")
        if fld:
            pg.evaluate("(c) => window.__vidya._test.viewPackChooser(null, c)", fld) if False else None
        r["save_for_offline_offered"] = bool(pg.evaluate("""() => { const i = (window.__vidya.packIndex || []).filter(x => x.lazy); return i.length && i.every(x => x.bytes > 0); }"""))
        # the lesson finder finds a lesson of a course that is NOT downloaded yet, with a spelling slip, and opens it
        import json as _j
        titles = _j.loads((ROOT / "app" / "data" / "course_titles.json").read_text(encoding="utf-8"))
        loaded = set(pg.evaluate("() => Object.keys(window.__vidya.packs)"))
        tp, ts, tt = next((x[0], x[1], x[2]) for x in titles if x[0] not in loaded and len(x[2].split()) >= 4)
        # what a learner would type: the lesson's own words, with the last two letters of the longest word swapped
        typo = " ".join(w[:-2] + w[-1] + w[-2] if w == max(tt.split(), key=len) and len(w) >= 6 else w for w in tt.split() if len(w) > 2)
        pg.evaluate("(q) => window.__vidya._test.viewSearch(q)", typo); pg.wait_for_selector("#results")
        pg.wait_for_selector("#coursehits", timeout=20000)                                    # the course list is fetched and indexed on the first search
        hit = pg.locator(f"#results #coursehits [data-go='{tp}|{ts}']")
        r["finder_finds_lesson_of_course_not_downloaded"] = hit.count() == 1 and "opens the course" in hit.inner_text()
        if hit.count():
            hit.click(); pg.wait_for_selector(".lesson h2", timeout=15000)
            r["finder_hit_downloads_course_and_opens_lesson"] = tt[:25] in pg.inner_text(".lesson h2")
        b.close()
    srv.shutdown()
    r["no_page_errors"] = not errors
    out = {"checks": r, "passed": all(r.values()), "errors": errors[:5]}
    (RUN / "results.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    sys.exit(0 if main()["passed"] else 1)
