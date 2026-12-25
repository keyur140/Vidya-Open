# Vidya Open: teacher review mode, end-to-end (headless Chrome)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Decision D34. The app computes each lesson's fingerprint exactly as the Python pipeline does (every lesson compared); only an
adult profile sees the review list; approval needs every fact ticked plus a name and role; an approved lesson becomes visible
to learners on that device and shows the reviewer's name; withdrawing hides it again; a lesson with a contradicting source
cannot be approved; the export file has the shared-record format and is accepted by the Python pipeline.
D61 additions: the approval survives a reload, also unlocks the same lesson in its translations (unless that translation is still
being checked), and can be imported on another device (only for the exact same text, only with a named reviewer)."""
import functools
import http.server
import json
import socketserver
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from vidya.apply_verification import _review_for, lesson_fingerprint  # noqa: E402

APP, RUN, SHOTS = ROOT / "app", ROOT / "runs" / "review_e2e", ROOT / "docs" / "screenshots"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main(chrome="/usr/bin/google-chrome"):
    RUN.mkdir(parents=True, exist_ok=True)
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(APP)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    r, errors = {}, []
    py = {}
    for f in sorted((APP / "packs").glob("*-en.json")):
        p = json.loads(f.read_text(encoding="utf-8"))
        if p.get("requires_verification"):
            for s in p["skills"]:
                py[p["id"] + "|" + s["id"]] = lesson_fingerprint(s)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        ctx = b.new_context(viewport={"width": 390, "height": 844}, service_workers="block", accept_downloads=True); pg = ctx.new_page()
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(url); pg.wait_for_selector("#add")
        pg.click("#add"); pg.fill("#nm", "Child"); pg.select_option("#age", "6–10"); pg.click("#save"); pg.wait_for_selector("#switch"); pg.wait_for_timeout(500)
        r["a_learner_device_leaves_out_the_packs_that_only_wait"] = pg.evaluate("() => Object.keys(window.__vidya.packs).filter((k) => /^plus/.test(k)).length") == 0 \
            and pg.evaluate("() => (window.__vidya.waitingPacks || []).length") == len(list((APP / "packs").glob("plus*-en.json"))) > 0     # D71
        js = pg.evaluate("""async () => { await window.__vidya._test.loadWaitingPacks(); const out = {}; for (const p of Object.values(window.__vidya.packs)) if (p.requires_verification && p.id.endsWith('-en'))
            for (const s of p.skills) out[p.id + '|' + s.id] = await window.__vidya._test.lessonFingerprint(s); return out; }""")
        r["fingerprints_match_python_for_every_lesson"] = js == py and len(py) > 50
        pg.click("#nav [data-nav=settings]"); pg.wait_for_selector("#updcheck")
        r["child_profile_has_no_review_button"] = pg.locator("#reviewgo").count() == 0
        pg.click("#btn-home"); pg.wait_for_selector("#switch"); pg.click("#switch"); pg.wait_for_selector("#add")
        pg.click("#add"); pg.fill("#nm", "Teacher"); pg.select_option("#age", "Adult"); pg.click("#save"); pg.wait_for_selector("#switch")
        def open_list():
            pg.click("#nav [data-nav=settings]"); pg.wait_for_selector("#reviewgo"); pg.click("#reviewgo"); pg.wait_for_selector("[data-rv]")
        open_list()
        r["review_list_lists_held_lessons"] = pg.locator("[data-rv]").count() > 10
        # pick a held lesson with no contradiction, from a subject that has translations (the last check below needs them;
        # the lessons added after the registration freeze are English only)
        key = pg.evaluate("""() => { const tr = new Set(window.__vidya.packIndex.filter((x) => x.language !== 'eng').map((x) => x.id.replace(/-[a-z]+$/, '-en')));
            const ok = [...document.querySelectorAll('[data-rv]')].filter((b) => !b.innerText.includes('disagrees') && !b.innerText.includes('Approved'));
            return (ok.find((b) => tr.has(b.dataset.rv.split('|')[0])) || ok[0]).dataset.rv; }""")
        pack, sid = key.split("|")
        visible_before = pg.evaluate("([a, b]) => window.__vidya._test.vis(window.__vidya.packs[a]).some(s => s.id === b)", [pack, sid])
        pg.click(f"[data-rv='{key}']"); pg.wait_for_selector(".rvf")
        pg.fill("#rvname", "Test Reviewer"); pg.fill("#rvrole", "Science teacher")
        boxes = pg.locator(".rvf"); n = boxes.count()
        for i in range(n - 1): boxes.nth(i).check()
        r["approve_needs_every_fact_ticked"] = pg.is_disabled("#rvok")
        boxes.nth(n - 1).check()
        r["approve_enabled_when_all_checked_with_name_and_role"] = pg.is_enabled("#rvok")
        pg.screenshot(path=str(SHOTS / "48_teacher_review.png"))
        pg.click("#rvok"); pg.wait_for_selector("[data-rv]")
        visible_after = pg.evaluate("([a, b]) => window.__vidya._test.vis(window.__vidya.packs[a]).some(s => s.id === b)", [pack, sid])
        r["approved_lesson_becomes_visible_to_learners"] = (not visible_before) and visible_after
        r["approving_one_lesson_does_not_unlock_others"] = pg.evaluate("""([a, b]) => { const p = window.__vidya.packs[a]; const vis = window.__vidya._test.vis(p).map(s => s.id);
            return !window.__vidya.prefs.reviewer && vis.length < p.skills.length; }""", [pack, sid])
        pg.evaluate("([a, b]) => window.__vidya._test.viewLesson(a, b)", [pack, sid]); pg.wait_for_selector(".lesson")
        r["lesson_names_the_reviewer"] = "Test Reviewer" in pg.inner_text("main")
        # export, then check the Python pipeline accepts the record for the same text
        open_list()
        with pg.expect_download() as dl:
            pg.click("#revexp")
        recs = json.loads(Path(dl.value.path()).read_text(encoding="utf-8"))
        skill = next(s for s in json.loads((APP / "packs" / f"{pack}.json").read_text(encoding="utf-8"))["skills"] if s["id"] == sid)
        pk = json.loads((APP / "packs" / f"{pack}.json").read_text(encoding="utf-8"))
        rv = _review_for(pk, skill, recs, set())
        r["export_accepted_by_python_pipeline"] = len(recs) == 1 and bool(rv) and rv.get("reviewer") == "Test Reviewer"
        changed = dict(skill, facts=skill["facts"] + ["An extra sentence."])
        r["approval_lapses_if_lesson_text_changes"] = _review_for(pk, changed, recs, set()) is None
        r["approval_never_overrides_a_contradiction"] = _review_for(pk, skill, recs, {sid}) is None
        # D61: the approval survives closing and reopening the app
        pg.reload(); pg.wait_for_selector("#switch, #add"); pg.wait_for_timeout(800)
        if pg.locator("#add").count() and not pg.locator("#switch").count():
            pg.click("text=Teacher"); pg.wait_for_selector("#switch")
        pg.evaluate("async () => { await window.__vidya._test.importReviews('[]'); }")       # loads every pack + fingerprints
        r["approval_survives_reload"] = pg.evaluate("([a, b]) => window.__vidya._test.vis(window.__vidya.packs[a]).some(s => s.id === b)", [pack, sid])
        # D61: the approval also unlocks the same lesson in its translations (same facts), unless that translation is still being checked
        pg.evaluate("""async (a) => { for (const l of ['guj', 'hin', 'fra', 'spa']) { const id = a.replace(/-en$/, '-' + l);
            try { const r = await fetch('packs/' + id + '.json'); if (r.ok) window.__vidya.packs[id] = await r.json(); } catch (e) {} }
            await window.__vidya._test.importReviews('[]'); }""", pack)
        tr = pg.evaluate("""([a, b]) => Object.values(window.__vidya.packs).filter(p => p.translation && p.translation.source_pack === a)
            .map(p => { const s = p.skills.find(x => x.id === b); return s ? [p.id, window.__vidya._test.vis(p).some(x => x.id === b), !!(s.translation && !['machine-ok','reviewed','english-fallback'].includes(s.translation.status))] : null; }).filter(Boolean)""", [pack, sid])
        r["approval_unlocks_translations_except_ones_still_being_checked"] = bool(tr) and all(v or low for _, v, low in tr)
        (RUN / "translations_after_approval.json").write_text(json.dumps({"lesson": key, "rows": tr}, indent=1))
        # D61: import on a second device (fresh browser): valid file adds it, a changed lesson lapses, garbage is refused
        exp = Path(dl.value.path()).read_text(encoding="utf-8")
        ctx2 = b.new_context(viewport={"width": 390, "height": 844}, service_workers="block"); p2 = ctx2.new_page()
        p2.on("pageerror", lambda e: errors.append(str(e)))
        p2.goto(url); p2.wait_for_selector("#add"); p2.click("#add"); p2.fill("#nm", "School"); p2.select_option("#age", "Adult"); p2.click("#save"); p2.wait_for_selector("#switch")
        before2 = p2.evaluate("async ([a, b]) => { await window.__vidya._test.importReviews('[]'); return window.__vidya._test.vis(window.__vidya.packs[a]).some(s => s.id === b); }", [pack, sid])
        res = p2.evaluate("async (t) => window.__vidya._test.importReviews(t)", exp)
        after2 = p2.evaluate("([a, b]) => window.__vidya._test.vis(window.__vidya.packs[a]).some(s => s.id === b)", [pack, sid])
        r["import_on_another_device_unlocks_lesson"] = (not before2) and after2 and res["added"] == 1
        bad_sha = json.dumps([dict(json.loads(exp)[0], lesson_sha256="0" * 64, lesson=json.loads(exp)[0]["lesson"])])
        r["import_skips_approval_for_changed_text"] = p2.evaluate("async (t) => window.__vidya._test.importReviews(t)", bad_sha)["lapsed"] == 1
        r["import_refuses_non_approval_files"] = p2.evaluate("async () => (await window.__vidya._test.importReviews('not json')).added === 0 && (await window.__vidya._test.importReviews('[{\"pack\":\"x\"}]')).bad === 1")
        nameless = json.dumps([dict(json.loads(exp)[0], reviewer="")])
        r["import_needs_a_named_reviewer"] = p2.evaluate("async (t) => (await window.__vidya._test.importReviews(t)).bad === 1", nameless)
        p2.click("#nav [data-nav=settings]"); p2.wait_for_selector("#reviewgo"); p2.click("#reviewgo"); p2.wait_for_selector("[data-rv]")
        r["imported_approval_listed_as_approved"] = "Approved" in p2.inner_text(f"[data-rv='{key}']")
        r["import_button_present_and_keyboard_reachable"] = p2.locator("label[for=revimp][tabindex='0']").count() == 1
        ctx2.close()
        # withdraw
        open_list()
        pg.click(f"[data-rv='{key}']"); pg.wait_for_selector("#rvundo"); pg.click("#rvundo"); pg.wait_for_selector("[data-rv]")
        r["withdrawing_hides_it_again"] = not pg.evaluate("([a, b]) => window.__vidya._test.vis(window.__vidya.packs[a]).some(s => s.id === b)", [pack, sid])
        b.close()
    srv.shutdown()
    r["no_page_errors"] = not errors
    out = {"checks": r, "passed": all(r.values()), "errors": errors[:5]}
    (RUN / "results.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    sys.exit(0 if main()["passed"] else 1)
