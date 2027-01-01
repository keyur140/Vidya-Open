# Vidya Open: "Learn a language" end-to-end test (headless Chrome)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Checks: the box lists every language module; a full course opens; word cards show the target word with the target
direction while the menus keep the "I speak" direction (English->Arabic and Arabic->English); practice works; a
basics-course and an information-only module open honestly; no page errors. Full courses (D90): a lesson opens with its examples and
their meaning, its practice can be solved to the end and is remembered; a conversation shows its meaning on request; a sentence can be
put in order with the keyboard; progress in words, letters and sentences of the first version of the courses is kept; the note "written by AI"
stands on every course; words are spoken slowly and in their own language, and the reading stops when the learner leaves; an answered
question does not come back over another screen; a course that cannot be downloaded says so and opens on the second try."""
import functools
import http.server
import json
import re
import socketserver
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
APP, RUN, SHOTS = ROOT / "app", ROOT / "runs" / "langcourse_e2e", ROOT / "docs" / "screenshots"


# a stand-in for the voices of a device: it writes down what would be spoken, and a text takes 300 ms
VOICES = """(() => { const said = window.said = []; let now = null;
  window.SpeechSynthesisUtterance = function (t) { this.text = t; this.lang = ''; this.rate = 1; };
  Object.defineProperty(window, 'speechSynthesis', { value: { getVoices: () => ['hi-IN', 'de-DE', 'fr_FR', 'en-GB'].map((lang) => ({ lang, name: lang })),
    speak(u) { said.push({ text: u.text, lang: u.lang, rate: u.rate }); now = u; setTimeout(() => { if (now === u) { now = null; u.onend && u.onend(); } }, 300); }, cancel() { now = null; } } }); })()"""

NO_FILE = "(name) => { window.fetch0 = window.fetch; window.fetch = (u, ...a) => String(u).includes(name) ? Promise.reject(new TypeError('no internet')) : window.fetch0(u, ...a); }"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main(chrome="/usr/bin/google-chrome"):
    RUN.mkdir(parents=True, exist_ok=True)
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(APP)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    all_idx = json.loads((APP / "data" / "langcourse" / "modules.json").read_text(encoding="utf-8"))
    tier2 = next((x["code"] for x in all_idx if x["tier"] == 2), None)
    tier4 = next((x["code"] for x in all_idx if x["tier"] == 4 and not x["words"]), None)
    data = lambda iso: json.loads((APP / "data" / "langcourse" / f"{iso}.json").read_text(encoding="utf-8"))
    bare = lambda t: re.sub(r"[\s_\[\]\u00a0\u2068\u2069]", "", t.replace("[?]", ""))   # a gap is drawn as a line, the reading help without its brackets
    bank = lambda iso: json.loads(p.read_text(encoding="utf-8")) if (p := APP / "data" / "langcourse" / f"bank_{iso}.json").exists() else {}
    fill = lambda a, tr: re.sub(r"\{(\d)\}", lambda m: a["f"][int(m[1])], tr.get(a["k"], a["t"]))
    r, errors = {}, []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome if Path(chrome).exists() else "/opt/pw-browsers/chromium", args=["--no-sandbox"])

        def session(speak, learn, size=(390, 844), voices=False):
            pg = b.new_context(viewport={"width": size[0], "height": size[1]}).new_page()
            if voices:
                pg.add_init_script(VOICES)
            pg.on("pageerror", lambda e: errors.append(str(e)))
            pg.goto(url); pg.wait_for_selector("#add")
            pg.evaluate(f"() => {{ const S = window.VidyaStore, pr = S.prefs(); pr.speak = {json.dumps(speak)}; pr.learn = {json.dumps(learn)}; pr.lang = {json.dumps(speak)}; S.savePrefs(pr); }}")
            pg.reload(); pg.wait_for_selector("#add")
            pg.click("#add"); pg.fill("#nm", "Amina"); pg.select_option("#age", "11–14"); pg.click("#save"); pg.wait_for_selector("#switch")
            pg.click("#nav [data-nav=langs]"); pg.wait_for_selector("#lcGo")
            return pg

        # English speaker learning Arabic
        pg = session("eng", "arb")
        r["box_lists_every_module"] = pg.evaluate("document.querySelector('.lc-tiers').innerText.replace(/[^0-9]/g,'').length > 0")
        pg.screenshot(path=str(SHOTS / "30_learn_language_choose.png"))
        pg.click("#lcGo"); pg.wait_for_selector("[data-u]"); pg.screenshot(path=str(SHOTS / "31_learn_language_course.png"))
        r["full_course_has_units"] = pg.locator("[data-u]").count() >= 8
        pg.click("[data-u='animals']"); pg.wait_for_selector(".lc-word")
        r["en_to_ar_menu_ltr"] = pg.evaluate("document.documentElement.dir") in ("ltr", "")
        r["en_to_ar_word_rtl"] = pg.get_attribute(".lc-word", "dir") == "rtl"
        r["meaning_in_english"] = pg.inner_text(".lc-mean b").strip() in [i["word"] for i in data("eng")["items"] if i["unit"] == "animals"]
        pg.screenshot(path=str(SHOTS / "32_learn_language_card.png"))
        pg.click("#lcpractice"); pg.wait_for_timeout(300)
        r["practice_opens"] = pg.locator(".lc-opt, .lc-m").count() >= 4
        pg.screenshot(path=str(SHOTS / "33_learn_language_practice.png"))
        # the word for a woman stands on the card, and its label is in the language of the speaker
        pg = session("guj", "fra")
        pg.click("#lcGo"); pg.wait_for_selector("[data-u]"); pg.click("[data-u='people']"); pg.wait_for_selector(".lc-word")
        woman, seen = next(i["word"] for i in data("guj")["items"] if i["id"] == "people:woman"), []
        for _ in range(sum(i["unit"] == "people" for i in data("fra")["items"])):
            seen += [x for x in pg.locator(".lc-alt").all_inner_texts() if x.startswith(woman + ":")]
            if not pg.locator("#lcnext").count() or pg.locator("#lcnext").is_disabled():
                break
            pg.click("#lcnext")
        r["word_for_a_woman_shown"] = f"{woman}: l'amie" in [x.strip() for x in seen]
        # what a card says about a noun: Danish "en søster" and not "søsteren", one thing with its measure word in Chinese, the gender in Hindi
        for learn, word, want in (("dan", "people:sister", {".lc-word": "en søster", ".lc-marked": "søsteren"}), ("dan", "food:milk", {".lc-word": "mælk", ".lc-marked": "mælken"}),
                                  ("cmn", "people:sister", {"[data-one] .lc-b": "一个姐姐", "[data-one] .lc-roman": "yī gè jiějie"}), ("hin", "people:sister", {"[data-gender]": "Feminine"}),
                                  ("ind", "animals:cat", {"[data-one] .lc-b": "seekor kucing"})):
            pg = session("eng", learn); unit = word.split(":")[0]
            pg.click("#lcGo"); pg.wait_for_selector("[data-u]"); pg.click(f"[data-u='{unit}']"); pg.wait_for_selector(".lc-word")
            for _ in range([i["id"] for i in data(learn)["items"] if i["unit"] == unit].index(word)):
                pg.click("#lcnext")
            r[f"card_{learn}_{word.replace(':', '_')}"] = {q: pg.inner_text(q).strip() for q in want if pg.locator(q).count()} == want
        # Arabic speaker learning English: menus RTL, English words LTR
        pg = session("arb", "eng")
        pg.wait_for_timeout(400)
        r["ar_to_en_menu_rtl"] = pg.evaluate("document.documentElement.dir") == "rtl"
        r["ar_to_en_menu_translated"] = pg.inner_text("#nav [data-nav=home] span").strip() != "Home"
        pg.click("#lcGo"); pg.wait_for_selector("[data-u]"); pg.click("[data-u='food']"); pg.wait_for_selector(".lc-word")
        r["ar_to_en_word_ltr"] = pg.get_attribute(".lc-word", "dir") == "ltr"
        r["ar_to_en_meaning_in_arabic"] = any("؀" <= ch <= "ۿ" for ch in pg.inner_text(".lc-mean b"))
        pg.screenshot(path=str(SHOTS / "34_learn_language_rtl.png"))
        # full courses with lessons: every language that has them teaches an English speaker; English teaches a Hindi speaker
        full = [x["code"] for x in all_idx if x["tier"] == 1 and x["code"] != "eng" and (data(x["code"]).get("lessons") or {}).get("list")]
        for speak, learn in [("hin", "eng")] + [("eng", iso) for iso in full]:
            d, src, name, tr = data(learn), data(speak), f"{speak}_to_{learn}_", bank(speak)
            pg = session(speak, learn)
            pg.click("#lcGo"); pg.wait_for_selector("[data-l]")
            r[name + "says_written_by_ai"] = src["ui"]["sourceai"] in pg.inner_text("#lcai")
            r[name + "lists_every_lesson"] = pg.locator("[data-l]").count() == len(d["lessons"]["list"])
            r[name + "lists_every_text"] = pg.locator("[data-t]").count() == len(d["texts"])
            l = next(x for x in d["lessons"]["list"] if x["stage"] == "first")
            pg.evaluate(f"document.querySelector('[data-l=\"{l['id']}\"]').click()"); pg.wait_for_selector(".lc-lesson")
            r[name + "examples_shown"] = pg.locator(".lc-lesson .lc-ex").count() == len(l["examples"])
            ref = next((e["ref"] for e in l["examples"] if "ref" in e), None)
            meaning = next((s["text"] for s in src["sentences"] if s["id"] == ref), None) if ref else None
            r[name + "example_has_meaning"] = not meaning or meaning in pg.inner_text(".lc-lesson")
            r[name + "no_open_places"] = "{0}" not in pg.inner_text(".lc-lesson") and "undefined" not in pg.inner_text(".lc-lesson")
            pg.screenshot(path=str(RUN / f"lesson_{speak}_{learn}.png"), full_page=True)
            pg.click("#lcpractice")
            for _ in range(len(l["practice"])):
                pg.wait_for_selector(".lc-opt:not([disabled])")
                opts = pg.evaluate("[...document.querySelectorAll('.lc-opt')].map(b => b.dataset.o)")
                shown = bare(pg.inner_text(".lc-q")) if pg.locator(".lc-q").count() else ""
                asked = bare(pg.inner_text(".lc-quiz .card b"))
                q = next(q for q in l["practice"] if set(q["options"]) == set(opts) and bare(q.get("q") or "") == shown and ("ask" not in q or bare(fill(q["ask"], tr)) == asked))
                pg.evaluate("a => [...document.querySelectorAll('.lc-opt')].find(b => b.dataset.o === a).click()", q["answer"])
                pg.wait_for_timeout(850)
            pg.wait_for_selector("#lcagain")
            pg.click("#lcmap"); pg.wait_for_selector("[data-l]")
            r[name + "lesson_is_remembered"] = "✅" in pg.text_content(f"[data-l='{l['id']}'] .lc-tick")
            t = d["texts"][0]
            pg.evaluate(f"document.querySelector('[data-t=\"{t['id']}\"]').click()"); pg.wait_for_selector("#lcshow")
            first = next(x for x in src["texts"] if x["id"] == t["id"])["lines"][0]["text"] if src.get("texts") else None
            before = first and first in pg.inner_text(".lc-text")
            pg.click("#lcshow")
            r[name + "meaning_on_request"] = not first or (not before and first in pg.inner_text(".lc-text"))
        course = lambda speak, learn, **k: (pg := session(speak, learn, **k), pg.click("#lcGo"), pg.wait_for_selector("[data-u]"))[0]
        # words are spoken slowly and in their own language; "Play all" stops when the learner leaves
        pg = course("eng", "hin", voices=True)
        pg.click("[data-u='animals']"); pg.wait_for_selector("#lcsay"); pg.click("#lcsay")
        said = pg.evaluate("window.said")[-1]
        r["spoken_in_its_language_and_slowly"] = said["lang"] == "hi-IN" and said["rate"] == 0.85
        pg.click("#lcmap"); pg.wait_for_selector("[data-t]", state="attached"); t = data("hin")["texts"][0]
        pg.evaluate(f"document.querySelector('[data-t=\"{t['id']}\"]').click()"); pg.wait_for_selector("#lcall")
        n = len(pg.evaluate("window.said")); pg.click("#lcall"); pg.wait_for_timeout(450)
        r["play_all_reads_line_by_line"] = [x["text"] for x in pg.evaluate("window.said")[n:]] == [x["text"] for x in t["lines"][:2]]
        pg.click("#nav [data-nav=home]"); pg.wait_for_timeout(700)
        r["play_all_stops_when_leaving"] = len(pg.evaluate("window.said")) == n + 2
        # after an answer the next question does not come over another screen
        pg = course("eng", "hin"); pg.click("[data-u='animals']"); pg.wait_for_selector(".lc-word"); pg.evaluate("Math.random = () => 0.3"); pg.click("#lcpractice")
        pg.wait_for_selector(".lc-opt"); pg.click(".lc-opt >> nth=0"); pg.click("#nav [data-nav=home]"); pg.wait_for_timeout(2300)
        r["no_question_over_another_screen"] = pg.locator(".lc-quiz").count() == 0 and pg.get_attribute("#nav [data-nav=home]", "aria-current") == "page"
        # a sentence is put in order with the keyboard; the place on the screen stays
        pg = course("eng", "hin"); pg.click("[data-u='home']"); pg.wait_for_selector(".lc-word"); pg.evaluate("Math.random = () => 0.999"); pg.click("#lcpractice")
        pg.wait_for_selector("[data-in]"); words = pg.locator("[data-in]").count(); pg.focus("[data-in]")
        for _ in range(words):
            pg.keyboard.press("Enter")
        r["order_keeps_the_focus"] = pg.evaluate("document.activeElement.id") == "lccheck"
        pg.keyboard.press("Enter")
        r["sentence_put_in_order"] = pg.locator("#lcfb .feedback.ok").count() == 1
        # learners of the first version keep their progress
        old = {"hin": {"sentences:0": 3, "food:water": 2, "letters:5": 2}, "cmn": {"sentences:4": 2}}
        for iso, was in old.items():
            pg = session("eng", iso)
            pg.evaluate(f"() => {{ window.VidyaStore.data.profiles.find((p) => p.name === 'Amina').langs = {{ {iso}: {json.dumps(was)} }}; }}")
            pg.click("#lcGo"); pg.wait_for_selector("[data-u]")
            have = pg.evaluate("() => window.VidyaStore.data.profiles.find((p) => p.name === 'Amina').langs")
            got = (have or {}).get(iso, {})
            want = {"hin": {"s:greetings:1": 3, "food:water": 2}, "cmn": {"s:animals:1": 2}}[iso]
            r[f"old_progress_kept_{iso}"] = all(got.get(k) == v for k, v in want.items()) and not any(re.fullmatch(r"sentences:\d+", k) for k in got)
        # a course that cannot be downloaded says so; the second try opens it
        pg = session("eng", "fra"); pg.evaluate(NO_FILE, "fra.json"); pg.click("#lcGo"); pg.wait_for_selector("#lclost")
        r["failed_download_is_honest"] = "not yet available" not in pg.inner_text("#main").lower()
        pg.evaluate("window.fetch = window.fetch0"); pg.click("#lcretry"); pg.wait_for_selector("[data-l]"); r["second_try_opens"] = True
        pg = session("hin", "eng"); pg.evaluate(NO_FILE, "bank_hin.json"); pg.click("#lcGo"); pg.wait_for_selector("[data-l]")
        r["missing_explanations_are_not_called_untranslated"] = data("hin")["ui"]["englishnote"] not in pg.inner_text("#main")
        # a module with a few words but not enough for one topic
        few = next((x["code"] for x in all_idx if x["tier"] == 4 and 0 < x["words"] < 3), None)
        if few:
            pg = session("eng", few); pg.click("#lcGo"); pg.wait_for_selector(".notice")
            r["module_without_a_topic_is_honest"] = "not yet available" in pg.inner_text(".notice").lower()
        # a basics course and an information-only module
        if tier2:
            pg = session("eng", tier2); pg.click("#lcGo"); pg.wait_for_selector("[data-u], .notice")
            r["basics_course_opens"] = pg.locator("[data-u='calendar']").count() == 1 or pg.locator("[data-u='letters']").count() == 1
        if tier4:
            pg = session("eng", tier4); pg.click("#lcGo"); pg.wait_for_selector(".notice")
            r["info_module_is_honest"] = "not yet available" in pg.inner_text(".notice").lower()
        b.close()
    srv.shutdown()
    r["no_page_errors"] = not errors
    out = {"checks": r, "passed": all(r.values()), "errors": errors[:5]}
    (RUN / "results.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    sys.exit(0 if main()["passed"] else 1)
