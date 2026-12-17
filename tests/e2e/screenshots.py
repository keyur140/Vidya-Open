# Vidya Open: capture app screenshots for the docs (headless Chrome, phone size)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
import functools
import http.server
import socketserver
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
APP, OUT = ROOT / "app", ROOT / "docs" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass



def open_pack(pg, pack="maths-en", broad="05"):
    """Open a subject pack from Home (the area may show a pack chooser when it has several packs)."""
    try:
        pg.click(f"[data-broad='{broad}']", timeout=5000)
    except Exception:
        pg.screenshot(path="/tmp/debug_open_pack.png"); print("HTML:", pg.inner_text("main")[:600]); raise
    pg.wait_for_timeout(150)
    if pg.locator(f"[data-p='{pack}']").count():
        pg.click(f"[data-p='{pack}']")

def main(chrome="/usr/bin/google-chrome"):
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(APP)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    shots = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        pg = b.new_context(viewport={"width": 390, "height": 780}, device_scale_factor=2).new_page()

        def snap(name, el=None):
            path = OUT / f"{name}.png"
            (pg.locator(el).screenshot(path=str(path)) if el else pg.screenshot(path=str(path)))
            shots.append(path.name)

        pg.goto(url); pg.wait_for_selector("#add")
        for nm, age, emo in (("Amina", "11–14", 1), ("Zara", "0–5", 7), ("Omar", "Adult", 5)):
            pg.click("#add"); pg.fill("#nm", nm); pg.select_option("#age", age); pg.click(f".em >> nth={emo}"); pg.click("#save")
            pg.wait_for_selector("text=Hello"); pg.click("#switch")
        # seed some progress for Amina so the map looks realistic
        pg.evaluate("""async () => {
          const S = window.VidyaStore, p = S.data.profiles[0], pack = window.__vidya.packs['maths-en'];
          S.data.progress[p.id] = {'maths-en': {}};
          pack.skills.slice(0, 22).forEach(s => S.data.progress[p.id]['maths-en'][s.id] = {hist:[1,1,1,1,1], mastered:true, box:0, due: Date.now()-1});
          S.data.progress[p.id]['maths-en'][pack.skills[22].id] = {hist:[1,0,1], mastered:false, box:0, due:null};
          p.last = Date.now(); p.stars = 137; await S.save(); }""")
        pg.wait_for_selector("text=Who is learning?"); pg.click("text=Omar"); pg.click("#switch"); snap("01_learners")
        pg.click("text=Amina"); pg.wait_for_selector("text=Hello Amina"); snap("02_home")
        open_pack(pg); pg.wait_for_selector("text=integrity verified"); snap("03_subject_map")
        pg.click("[data-s='pythagoras']"); pg.wait_for_selector("#practice"); snap("04_lesson")
        pg.fill("#tq", "what is the hypotenuse"); pg.click("#ask"); pg.wait_for_selector("#ta .verified")
        snap("05_tutor_verified", "#ta >> xpath=..")
        pg.fill("#tq", "3/4 + 2/5"); pg.click("#ask"); pg.wait_for_selector("text=exact calculation")
        snap("06_tutor_exact_sum", "#ta >> xpath=..")
        pg.click("#btn-home"); open_pack(pg); pg.click("[data-s='fractions_intro']"); pg.click("#practice")
        pg.wait_for_selector(".pic svg"); prompt = pg.inner_text("#prompt")
        it = pg.evaluate("p => window.__vidya.packs['maths-en'].skills.find(s=>s.id==='fractions_intro').items.find(i=>i.prompt===p && document.querySelector('.pic').innerHTML.length>0)", prompt)
        snap("07_practice_picture")
        svgnow = pg.inner_html(".pic")
        key = pg.evaluate("h => { const s = window.__vidya.packs['maths-en'].skills.find(s=>s.id==='fractions_intro'); const d = document.createElement('div'); return s.items.map(i => i.answer)[0]; }", svgnow)
        # answer using the key of the item actually shown (match by sanitised svg)
        ans = pg.evaluate("""() => { const s = window.__vidya.packs['maths-en'].skills.find(s=>s.id==='fractions_intro');
              const shown = document.querySelector('.pic svg').querySelectorAll('rect'); const den = shown.length;
              const num = [...shown].filter(r => r.getAttribute('fill') !== '#fff').length; return num + '/' + den; }""")
        pg.fill("#ans", ans); pg.click("#check"); pg.wait_for_selector(".feedback.ok"); snap("08_practice_correct")
        pg.click("#btn-home"); pg.click("#switch"); pg.click("text=Zara"); open_pack(pg); pg.click("[data-s='count_10']")
        snap("16_young_lesson_mascot")
        pg.evaluate("""async () => { const S = window.VidyaStore, z = S.data.profiles.find(p => p.name === 'Zara');
          S.data.progress[z.id] = {'maths-en': {count_10: {hist: [1,1,1,1,1], mastered: false, box: 0, due: null}}}; await S.save(); }""")
        pg.wait_for_timeout(2000); pg.click("#practice"); pg.wait_for_selector(".choices"); snap("09_young_counting")
        objs = pg.locator(".pic svg .obj")
        for i in range(min(4, objs.count())):
            objs.nth(i).click()
        snap("17_tap_to_count")
        n = pg.locator(".pic svg .obj").count()
        pg.click(f".choices [data-c='{n}']"); pg.wait_for_selector(".modal")
        pg.wait_for_timeout(1900); snap("19_mastered_badge")
        pg.click("#mclose"); snap("18_correct_celebration")
        pg.click("#btn-home"); open_pack(pg); pg.click("[data-s='time']"); pg.click("#practice"); pg.wait_for_selector(".pic svg")
        snap("10_young_clock")
        pg.click("#btn-home"); pg.click("#switch"); pg.click("text=Amina"); open_pack(pg); pg.click("[data-s='bayes']"); pg.wait_for_selector(".visual svg"); snap("20_masters_lesson")
        pg.click("#btn-home"); pg.click("#lang"); pg.fill("#q", "Pashto"); pg.wait_for_selector("[data-c='pbt']"); snap("11_languages")
        # a little progress in two more subjects for Amina and Omar, so the class view shows real bars
        pg.evaluate("""async () => { const S = window.VidyaStore, P = window.__vidya.packs;
          const others = Object.keys(P).filter(k => k !== 'maths-en').slice(0, 3);
          const a = S.data.profiles.find(p => p.name === 'Amina'), o = S.data.profiles.find(p => p.name === 'Omar');
          others.forEach((k, i) => { const sk = P[k].skills; S.data.progress[a.id][k] = {};
            sk.slice(0, Math.max(1, Math.ceil(sk.length * (0.8 - i * 0.3)))).forEach(s => S.data.progress[a.id][k][s.id] = {hist:[1,1,1,1,1], mastered:true, box:0, due:null}); });
          S.data.progress[o.id] = {'maths-en': {}}; P['maths-en'].skills.slice(30, 38).forEach(s => S.data.progress[o.id]['maths-en'][s.id] = {hist:[1,1,0,1,1], mastered:true, box:0, due:null});
          o.last = Date.now(); await S.save(); }""")
        pg.click("#btn-home"); pg.click("#switch"); pg.click("#teacher"); pg.wait_for_selector(".tv-grid"); snap("12_teacher_view")
        pg.click("#btn-settings"); pg.wait_for_selector("#safeon"); snap("13_settings")
        pg.fill("#pin", "2468"); pg.click("#safeon"); pg.wait_for_selector("#safeoff"); pg.click("#btn-hide"); pg.wait_for_selector(".calc")
        for k in "12×7=":
            pg.click(f".calc [data-k='{k}']")
        snap("14_safety_calculator")
        for k in "C2468=":
            pg.click(f".calc [data-k='{k}']")
        pg.wait_for_selector("text=Who is learning?")
        pg.click("#about"); snap("15_about")

        # ---------- new learning features (reviewer mode on, so lessons awaiting the 3-source check can be shown)
        import json as _j
        def key_for(pack, prompt):
            return pg.evaluate("([pk, pr]) => { for (const s of window.__vidya.packs[pk].skills) for (const i of s.items) if (i.prompt === pr) return i.answer; return null; }", [pack, prompt])
        def answer_test(pack, n, wrong=()):
            for q in range(n):
                pg.wait_for_selector("#prompt")
                ans = key_for(pack, pg.inner_text("#prompt"))
                if q in wrong:
                    ans = "zzz" if not pg.locator(".choices button").count() else next(b for b in pg.locator(".choices button").all_inner_texts() if b != ans)
                if pg.locator(".choices button").count():
                    pg.click(f".choices [data-c={_j.dumps(ans)}]")
                else:
                    pg.fill("#ans", ans); pg.click("#check")
        pg.click("#btn-home")
        if pg.locator("text=Who is learning?").count():
            pg.click("text=Amina")
        pg.click("#btn-settings"); pg.check("[data-k='reviewer']"); pg.click("#btn-home")
        open_pack(pg, "science-en"); pg.click("[data-s='plants']"); pg.wait_for_selector("[data-mode='easy']"); snap("21_subject_lesson")
        pg.click("[data-mode='easy']"); pg.locator("#bodytext").scroll_into_view_if_needed(); snap("22_easy_words")
        pg.click("#btn-home"); open_pack(pg); pg.click("[data-s='fractions_intro']"); pg.wait_for_selector("#sim")
        pg.fill("#sn", "5"); pg.dispatch_event("#sn", "input"); pg.fill("#sd", "8"); pg.dispatch_event("#sd", "input"); snap("23_simulation", "#sim")
        pg.click("#btn-home"); open_pack(pg); pg.click("[data-s='linear_eq']"); pg.click("#quiz"); answer_test("maths-en", 5, wrong=(1, 3))
        pg.wait_for_selector("text=Keep going!"); snap("24_test_results")
        pg.click("#back"); pg.click("[data-level='7']"); answer_test("maths-en", 15); pg.wait_for_selector("#cert")
        pg.wait_for_timeout(700); pg.click("#mclose"); pg.click("#cert"); pg.wait_for_selector(".certificate"); pg.wait_for_timeout(2200); snap("25_certificate")
        pg.click("#btn-home"); pg.click("#flash"); pg.wait_for_selector("#flip"); pg.click("#flip"); pg.wait_for_timeout(2000); snap("26_flashcards")
        # gallery of every lesson picture + the mascot, for the docs
        sys.path.insert(0, str(ROOT))
        from vidya.maths import svg as S
        allp = [__import__("json").loads(f.read_text(encoding="utf-8")) for f in sorted((ROOT / "packs").glob("*-en.json"))]
        allp.sort(key=lambda x: x["id"] != "maths-en")
        cells = "".join(f'<div class="c"><div class="t">{s["title"]} <span style="color:#888;font-weight:normal">· {pk["title"].split(":")[0]}</span></div><div class="v">{s["visual"]}</div></div>'
                        for pk in allp for s in pk["skills"])
        css = ("body{margin:0;font-family:sans-serif;background:#fff}.g{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;padding:8px}"
               ".c{border:1px solid #dde2ea;border-radius:10px;padding:6px;height:150px;overflow:hidden}.t{font-size:11px;font-weight:bold;color:#14306b}"
               ".v svg{max-width:100%;max-height:120px;display:block;margin:auto}")
        gp = b.new_page(viewport={"width": 1100, "height": 800}, device_scale_factor=2)
        gp.set_content(f"<style>{css}</style><div class='g'>{cells}</div>")
        figs = ROOT / "docs" / "figures"
        gp.screenshot(path=str(figs / "lesson_gallery.png"), full_page=True)
        gp.set_content("<div style='display:flex;gap:16px;padding:10px;background:#fff'>" + "".join(
            f"<div style='text-align:center;font:13px sans-serif'>{S.mascot(m, 130)}<br>{m}</div>" for m in ("happy", "cheer", "wink", "think")) + "</div>")
        gp.locator("div").first.screenshot(path=str(figs / "mascot.png"))
        b.close()
    srv.shutdown()
    print("\n".join(shots))
    return 0


if __name__ == "__main__":
    sys.exit(main())
