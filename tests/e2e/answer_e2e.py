# Vidya Open: "can every correct answer really be given?" end-to-end test (headless Chrome)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""A robot opens practice questions on small phone screens, in several languages, and gives the CORRECT answer the way a
learner would: a real tap in the middle of the button, or typing and pressing Check. It records every case where the right
answer cannot be tapped (button hidden behind something) or is marked wrong. Written after a tester reported that he
"could not select the correct answer"."""
import functools
import http.server
import json
import socketserver
import sys
import threading
import unicodedata
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
APP, RUN = ROOT / "app", ROOT / "runs" / "answer_e2e"
CASES = [("eng", 320, 568, "6–10"), ("eng", 360, 640, "0–5"), ("guj", 360, 640, "11–14"), ("arb", 390, 844, "6–10"), ("hin", 320, 568, "0–5"), ("eng", 844, 390, "6–10")]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main(chrome="/usr/bin/google-chrome", per_pack=6):
    RUN.mkdir(parents=True, exist_ok=True)
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(APP)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    problems, tried, errors = [], 0, []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        for lang, w, h, age in CASES:
            pg = b.new_context(viewport={"width": w, "height": h}, has_touch=True, is_mobile=True).new_page()
            pg.on("pageerror", lambda e: errors.append(str(e)))
            pg.goto(url); pg.wait_for_selector("#add")
            pg.evaluate(f"() => {{ const S = window.VidyaStore, pr = S.prefs(); pr.lang = {json.dumps(lang)}; S.savePrefs(pr); }}")
            pg.reload(); pg.wait_for_selector("#add")
            pg.click("#add"); pg.fill("#nm", "Test"); pg.select_option("#age", age); pg.click("#save"); pg.wait_for_selector("#switch")
            pg.wait_for_timeout(600)
            skills = pg.evaluate(f"""() => {{ const P = window.__vidya.packs, out = [];
                for (const k of Object.keys(P)) {{ const sk = P[k].skills.filter(s => s.items && s.items.length); const step = Math.max(1, Math.floor(sk.length / {per_pack}));
                  for (let i = 0; i < sk.length; i += step) out.push([k, sk[i].id]); }} return out; }}""")
            for pack, skill in skills:
                pg.evaluate("([a, b]) => window.__vidya._test.viewPractice(a, b)", [pack, skill])
                pg.wait_for_selector("#fb", state="attached")
                it = pg.evaluate("() => { const i = window.__vidya.lastItem; return {id: i.id, type: i.type, answer: i.answer, prompt: i.prompt}; }")
                tried += 1
                case = {"lang": lang, "screen": f"{w}x{h}", "age": age, "pack": pack, "skill": skill, "item": it["id"], "type": it["type"], "answer": it["answer"]}
                btns = pg.locator("main [data-c]")
                if btns.count():
                    hit = pg.evaluate("""(ans) => { const b = [...document.querySelectorAll('main [data-c]')].find(x => x.dataset.c === ans);
                        if (!b) return {found: false};
                        b.scrollIntoView({block: 'center'}); const r = b.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
                        const top = document.elementFromPoint(x, y);
                        return {found: true, x, y, covered: !(top === b || b.contains(top)), by: top ? (top.id || top.className || top.tagName) : null,
                                inView: r.top >= 0 && r.bottom <= innerHeight, small: r.width < 44 || r.height < 44,
                                clipped: b.scrollWidth > b.clientWidth + 1}; }""", it["answer"])
                    if not hit["found"]:
                        problems.append({**case, "problem": "correct answer has no button"}); continue
                    if hit["covered"] or not hit["inView"]:
                        problems.append({**case, "problem": f"button covered by {hit['by']}" if hit["covered"] else "button off screen"}); continue
                    if hit["small"]:
                        problems.append({**case, "problem": "button smaller than 44 px"})
                    if hit["clipped"]:
                        problems.append({**case, "problem": "answer text cut off inside the button"})
                    pg.touchscreen.tap(hit["x"], hit["y"])
                else:
                    pg.fill("#ans", it["answer"])
                    hit = pg.evaluate("""() => { const b = document.querySelector('#check'); b.scrollIntoView({block: 'center'}); const r = b.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
                        const top = document.elementFromPoint(x, y); return {x, y, covered: !(top === b || b.contains(top)), by: top ? (top.id || top.className || top.tagName) : null}; }""")
                    if hit["covered"]:
                        problems.append({**case, "problem": f"Check button covered by {hit['by']}"}); continue
                    pg.touchscreen.tap(hit["x"], hit["y"])
                pg.wait_for_timeout(60)
                cls = pg.get_attribute("#fb", "class") or ""
                if "ok" not in cls.split():
                    problems.append({**case, "problem": "correct answer not accepted", "feedback": pg.inner_text("#fb")[:120]})
            # ---- extra checks for this language and screen
            extra = pg.evaluate("""() => { const P = window.__vidya.packs, out = {};
                for (const k of Object.keys(P)) for (const s of P[k].skills) for (const it of (s.items || [])) {
                  if (!out.int && s.level > 0 && s.items.every(x => x.type === 'int' && +x.answer > 20)) out.int = [k, s.id];
                  if (!out.text && it.type === 'text') out.text = [k, s.id];
                  if (!out.choice && s.items.every(x => x.type === 'choice') && s.items.length >= 3) out.choice = [k, s.id]; }
                return out; }""")
            label = f"{lang} {w}x{h}"
            if extra.get("int") and age != "0–5":                      # type the number in Gujarati, Hindi and Arabic digits, and with a unit
                for name, zero in (("Gujarati digits", 0x0AE6), ("Hindi digits", 0x0966), ("Arabic digits", 0x0660), ("with a unit", None)):
                    for _ in range(12):
                        pg.evaluate("([a, b]) => window.__vidya._test.viewPractice(a, b)", extra["int"]); pg.wait_for_selector("#fb", state="attached")
                        it = pg.evaluate("() => { const i = window.__vidya.lastItem; return {type: i.type, answer: i.answer}; }")
                        if it["type"] == "int" and pg.locator("#ans").count():
                            break
                    else:
                        continue
                    typed = "".join(chr(zero + int(c)) if c.isdigit() else c for c in it["answer"]) if zero else it["answer"] + " cm"
                    pg.fill("#ans", typed); pg.click("#check"); pg.wait_for_timeout(60); tried += 1
                    if "ok" not in (pg.get_attribute("#fb", "class") or "").split():
                        problems.append({"case": label, "problem": f"correct number typed in {name} not accepted", "typed": typed, "answer": it["answer"]})
            if extra.get("int") and age != "0–5":                      # near miss (D25): off by one -> "almost", no answer shown, one more go
                def near_question():
                    for _ in range(12):
                        pg.evaluate("([a, b]) => window.__vidya._test.viewPractice(a, b)", extra["int"]); pg.wait_for_selector("#fb", state="attached")
                        it = pg.evaluate("() => { const i = window.__vidya.lastItem; return {type: i.type, answer: i.answer}; }")
                        if it["type"] == "int" and pg.locator("#ans").count():
                            return it
                hist = lambda: pg.evaluate("([a, b]) => { const S = window.__vidya, r = ((window.VidyaStore.data.progress[S.profile.id] || {})[a] || {})[b]; return r ? r.hist.slice() : []; }", extra["int"])
                it = near_question()
                if it:
                    h0 = hist(); pg.fill("#ans", str(int(it["answer"]) + 1)); pg.click("#check"); pg.wait_for_timeout(80); tried += 1
                    cls = (pg.get_attribute("#fb", "class") or "").split(); shown = pg.inner_text("#fb")
                    first_ok = "near" in cls and it["answer"] not in shown and pg.locator(".close-bar i.on").count() == 3 and pg.is_hidden("#next") and hist() == h0 + [0]
                    pg.fill("#ans", it["answer"]); pg.click("#check"); pg.wait_for_timeout(80)
                    cls = (pg.get_attribute("#fb", "class") or "").split()
                    if not (first_ok and "second" in cls and pg.is_visible("#next") and hist() == h0 + [0]):
                        problems.append({"case": label, "problem": "near miss: second try flow wrong", "first_ok": first_ok, "class": cls, "hist": hist()[-3:]})
                it = near_question()
                if it:                                                 # far-off answer: no "almost", the answer is shown as before
                    pg.fill("#ans", str(int(it["answer"]) * 7 + 50)); pg.click("#check"); pg.wait_for_timeout(80); tried += 1
                    if "bad" not in (pg.get_attribute("#fb", "class") or "").split() or pg.is_hidden("#next"):
                        problems.append({"case": label, "problem": "far-off answer was treated as a near miss"})
            if extra.get("text"):                                     # a word answer: tap-to-choose in translated lessons, optional in English
                for _ in range(12):
                    pg.evaluate("([a, b]) => window.__vidya._test.viewPractice(a, b)", extra["text"]); pg.wait_for_selector("#fb", state="attached")
                    if pg.evaluate("() => window.__vidya.lastItem.type") == "text":
                        break
                has_bank, has_input, has_btn = pg.locator("main .choices [data-c]").count() >= 2, pg.locator("#ans").count() == 1, pg.locator("#bank").count() == 1
                tried += 1
                if lang != "eng" and not has_bank:
                    problems.append({"case": label, "problem": "translated word answer must be typed (no word bank)"})
                if lang == "eng" and age != "0–5":
                    if has_bank:
                        pass                                          # first-level lessons already show the word bank
                    elif not (has_input and has_btn):
                        problems.append({"case": label, "problem": "English word answer: no 'Show choices' button"})
                    else:
                        ans = pg.evaluate("() => window.__vidya.lastItem.answer")
                        pg.click("#bank"); pg.wait_for_selector("main .choices [data-c]")
                        same = pg.evaluate("() => window.__vidya.lastItem.answer") == ans
                        pg.locator(f"main [data-c={json.dumps(ans)}]").click(); pg.wait_for_timeout(60)
                        if not same or "ok" not in (pg.get_attribute("#fb", "class") or "").split():
                            problems.append({"case": label, "problem": "'Show choices' did not keep the question or accept the right word"})
            if extra.get("choice"):                                   # a test: tap the wrong answer, change your mind, confirm
                pg.evaluate("""([a, b]) => { const p = window.__vidya.packs[a], s = p.skills.find(x => x.id === b);
                    window.__vidya._test.runTest({p, skills: [s], n: 3, title: 'Robot test', key: a + ':robot'}); }""", extra["choice"])
                ok_flow = True
                for q in range(3):
                    pg.wait_for_selector("#confirm")
                    ans = pg.evaluate("() => window.__vidya.lastItem.answer")
                    ok_flow &= pg.is_disabled("#confirm")
                    wrong = pg.locator("main [data-c]").evaluate_all("(els, a) => els.map(e => e.dataset.c).filter(c => c !== a)[0]", ans)
                    pg.locator(f"main [data-c={json.dumps(wrong)}]").click()
                    pg.locator(f"main [data-c={json.dumps(ans)}]").click()
                    ok_flow &= pg.locator("main [data-c].picked").count() == 1 and pg.locator("main [data-c].picked").get_attribute("data-c") == ans
                    pg.click("#confirm")
                pg.wait_for_selector("#retake"); tried += 3
                score = "".join(str(unicodedata.digit(c)) if c.isdigit() else c for c in pg.inner_text("h2"))    # the score may be in the language's own digits
                if not ok_flow or "100%" not in score.replace("٪", "%"):
                    problems.append({"case": label, "problem": "test: could not change the chosen answer before confirming", "result": pg.inner_text("h2")})
            pg.context.close()
        b.close()
    srv.shutdown()
    out = {"questions_tried": tried, "problems": len(problems), "page_errors": errors[:5], "passed": not problems and not errors, "examples": problems[:40]}
    (RUN / "results.json").write_text(json.dumps({**out, "all_problems": problems}, indent=1, ensure_ascii=False))
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


if __name__ == "__main__":
    sys.exit(0 if main()["passed"] else 1)
