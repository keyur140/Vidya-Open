# Vidya Open: numbers in the learner's own digits, end-to-end (headless Chrome)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Decision D31. In Gujarati, Hindi, Arabic and Bengali the maths lessons, questions, pictures and scores show the language's
own digits; Spanish shows a decimal comma; English is unchanged. A learner can switch to 0-9 in Settings, and answers typed in
either style are marked correct. Code, typed text and the calculator disguise are never changed."""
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
APP, RUN, SHOTS = ROOT / "app", ROOT / "runs" / "numbers_e2e", ROOT / "docs" / "screenshots"
ZERO = {"guj": 0x0AE6, "hin": 0x0966, "arb": 0x0660, "ben": 0x09E6}


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main(chrome="/usr/bin/google-chrome"):
    RUN.mkdir(parents=True, exist_ok=True)
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(APP)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    r, errors = {}, []
    ascii_digit = re.compile(r"[0-9]")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])

        def session(lang):
            pg = b.new_context(viewport={"width": 390, "height": 844}, service_workers="block").new_page()
            pg.on("pageerror", lambda e: errors.append(str(e)))
            pg.goto(url); pg.wait_for_selector("#add")
            pg.evaluate(f"() => {{ const S = window.VidyaStore, pr = S.prefs(); pr.lang = {json.dumps(lang)}; S.savePrefs(pr); }}")
            pg.reload(); pg.wait_for_selector("#add")
            pg.click("#add"); pg.fill("#nm", "Num"); pg.select_option("#age", index=4); pg.click("#save"); pg.wait_for_selector("#switch"); pg.wait_for_timeout(600)
            pack = pg.evaluate("() => { const P = window.__vidya.packs, l = window.__vidya.prefs.lang; return Object.keys(P).find(k => k.startsWith('maths') && (P[k].language === l || (l === 'eng' && k === 'maths-en'))); }")
            return pg, pack

        def practice(pg, pack):
            """Open practice on a lesson this learner can see, until a typed whole-number question with digits in it comes up."""
            sids = pg.evaluate("(k) => window.__vidya._test.vis(window.__vidya.packs[k]).filter(s => s.level > 0 && !(s.translation && s.translation.status === 'english-fallback') && s.items.some(x => x.type === 'int' && +x.answer > 20 && /[0-9]/.test(x.prompt))).map(s => s.id)", pack)
            for sid in sids:
                for _ in range(10):
                    pg.evaluate("([a, b]) => window.__vidya._test.viewPractice(a, b)", [pack, sid]); pg.wait_for_selector("#fb", state="attached")
                    it = pg.evaluate("() => { const i = window.__vidya.lastItem; return {answer: i.answer, prompt: i.prompt, type: i.type}; }")
                    if pg.locator("#ans").count() and it["type"] == "int" and re.search(r"[0-9]", it["prompt"]): return sid, it
            raise AssertionError(f"no typed number question visible in {pack} ({len(sids)} lessons tried)")

        for lang, zero in ZERO.items():
            pg, pack = session(lang)
            own = lambda s: any(zero <= ord(c) <= zero + 9 for c in s)
            sid, it = practice(pg, pack)
            shown = pg.inner_text("#prompt")
            r[f"{lang}_question_in_own_digits"] = own(shown) and not ascii_digit.search(shown) if ascii_digit.search(it["prompt"]) else True
            native = "".join(chr(zero + int(c)) if c.isdigit() else c for c in it["answer"])
            pg.fill("#ans", native); pg.click("#check"); pg.wait_for_timeout(80)
            ok1 = "ok" in (pg.get_attribute("#fb", "class") or "").split()
            sid, it = practice(pg, pack); pg.fill("#ans", it["answer"]); pg.click("#check"); pg.wait_for_timeout(80)
            r[f"{lang}_answers_accepted_in_both_styles"] = ok1 and "ok" in (pg.get_attribute("#fb", "class") or "").split()
            pg.evaluate("([a, b]) => window.__vidya._test.viewLesson(a, b)", [pack, sid]); pg.wait_for_selector(".pager"); pg.wait_for_timeout(200)
            # D61: the small English reference line under a translated title (.en-sub, lang="en") is English on purpose and keeps 0-9
            body = pg.evaluate("() => { const m = document.querySelector('main').cloneNode(true); m.querySelectorAll('.en-sub, [lang=\"en\"]').forEach(e => e.remove()); document.body.appendChild(m); m.style.position='absolute'; const t = m.innerText; m.remove(); return t; }")
            left = [m for m in re.findall(r"\S*[0-9]\S*", body) if not re.search(r"[A-Za-z]", m)]
            r[f"{lang}_lesson_has_no_leftover_0_to_9"] = own(body) and not left
            if left: r[f"{lang}_leftover_examples"] = not left[:5] or left[:5]
            r[f"{lang}_lesson_counter_in_own_digits"] = own(pg.inner_text(".pg-count"))
            if lang == "guj":
                pg.click("#btn-home"); pg.wait_for_selector(".quality"); pg.locator(".quality summary").click()
                r["guj_quality_card_is_honest"] = pg.locator(".quality .q-row").count() == 3 and pg.locator(".quality .badge.warn").count() == 1
                pg.screenshot(path=str(SHOTS / "47_language_quality_card.png"))
                pg.evaluate("([a, b]) => window.__vidya._test.viewLesson(a, b)", [pack, sid]); pg.wait_for_selector(".pager"); pg.wait_for_timeout(200)
                pg.screenshot(path=str(SHOTS / "46_gujarati_digits_lesson.png"))
                svg = pg.evaluate("() => [...document.querySelectorAll('main svg text')].map(t => t.textContent).join(' ')")
                r["guj_pictures_use_own_digits"] = (not ascii_digit.search(svg)) if svg.strip() else True
                pg.click("#nav [data-nav=settings]"); pg.wait_for_selector("#numstyle")
                r["guj_settings_offer_both_styles"] = pg.locator("#numstyle option").count() == 2 and own(pg.locator("#numstyle option").first.inner_text())
                pg.select_option("#numstyle", "intl"); pg.wait_for_timeout(500)
                sid, it = practice(pg, pack)
                r["guj_switch_to_0_to_9_works"] = not own(pg.inner_text("#prompt")) and (bool(ascii_digit.search(pg.inner_text("#prompt"))) or not ascii_digit.search(it["prompt"]))
                pg.reload(); pg.wait_for_selector("main"); pg.wait_for_timeout(400)
                r["guj_choice_is_remembered"] = pg.evaluate("() => window.__vidya.prefs.numStyles.guj") == "intl"
        # Spanish: decimal comma, same digits
        pg, pack = session("spa")
        sid = pg.evaluate("(k) => { const s = window.__vidya._test.vis(window.__vidya.packs[k]).find(s => !(s.translation && s.translation.status === 'english-fallback') && s.items.some(x => x.type === 'dec' && /\\\\./.test(x.answer))); return s && s.id; }", pack)
        if sid:
            pg.evaluate("([a, b]) => window.__vidya._test.viewLesson(a, b)", [pack, sid]); pg.wait_for_selector(".pager"); pg.wait_for_timeout(200)
            body = pg.inner_text("main")
            r["spa_decimal_comma_shown"] = bool(re.search(r"\d,\d", body)) and not re.search(r"(?<![\d.])\d+\.\d+(?![\d.])", body)
        # English: nothing changes; no Numbers card
        pg, pack = session("eng"); sid, it = practice(pg, pack)
        r["eng_unchanged"] = pg.inner_text("#prompt").strip() == it["prompt"].strip()
        pg.click("#nav [data-nav=settings]"); pg.wait_for_selector("#updcheck")
        r["eng_has_no_numbers_setting"] = pg.locator("#numcard").count() == 0
        b.close()
    srv.shutdown()
    r["no_page_errors"] = not errors
    out = {"checks": r, "passed": all(v is True for v in r.values()), "errors": errors[:5]}
    (RUN / "results.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


if __name__ == "__main__":
    sys.exit(0 if main()["passed"] else 1)
