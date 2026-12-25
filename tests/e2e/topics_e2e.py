# Vidya Open: end-to-end checks for the topic packs (headless Chrome) — lessons for open-curriculum topics, decision D69
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Every expected number is worked out from app/data/packs_index.json and the pack files, none is typed in.
1. Start: no topic pack is downloaded when the app starts; the home tiles count the fact-checked topic lessons as lessons
   and the others as waiting.
2. Learner: the chooser of an area lists only topic packs that hold a fact-checked lesson, and says how many lessons wait;
   an opened pack shows only its fact-checked lessons; the pack passes its integrity check.
3. Search: a fact-checked topic lesson whose pack is not on the device is found in a group of its own and opens.
4. Reviewer mode: the chooser lists every topic pack of the area; an opened pack shows every lesson.
5. Review by a named expert: the review list offers the opened pack as a subject; an approved topic lesson is listed as
   approved, is visible to learners at once and after a restart, and the pack is offered to learners; the approval can be
   imported on another device (the pack is fetched for it) and is refused for another lesson text.
6. About page: the line with the number of topic lessons and how many passed the fact check.
When no topic lesson has passed the fact check, the learner checks that need one are reported as not applicable."""
import functools
import http.server
import json
import os
import socketserver
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from vidya.apply_verification import lesson_fingerprint  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
APP, RUN = ROOT / "app", ROOT / "runs" / "topics_e2e"


def open_to_learners(s):
    """Fact-checked, or approved by a named expert in the shipped pack (the rule of vidya/subjects/topics.py)."""
    rv = s.get("review") or {}
    return (s.get("verification") or {}).get("status") == "verified" or bool(rv.get("facts") == "approved" and rv.get("reviewer"))


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main(chrome="/usr/bin/google-chrome"):
    RUN.mkdir(parents=True, exist_ok=True)
    index = json.loads((APP / "data" / "packs_index.json").read_text(encoding="utf-8"))
    tp = [x for x in index if x.get("topics")]
    if not tp:
        out = {"checks": {}, "passed": True, "notes": {"topic_packs": 0}}
        print(json.dumps(out, indent=1))
        return out
    with_ok = sorted((x for x in tp if x["lessons_shown"]), key=lambda x: (x["bytes"], x["id"]))
    r, errors, fetched, notes = {}, [], [], {"topic_packs": len(tp), "lessons": sum(x["lessons"] for x in tp),
                                             "lessons_open_to_learners": sum(x["lessons_shown"] for x in tp)}
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(APP)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    launch = {"executable_path": chrome, "args": ["--no-sandbox"]} if chrome and os.path.exists(chrome) else {"args": ["--no-sandbox"]}

    def fresh(b, name):
        pg = b.new_context(viewport={"width": 390, "height": 844}, service_workers="block").new_page()
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.on("request", lambda q: fetched.append(q.url.split("/")[-1]) if "/packs/topics-" in q.url else None)
        pg.goto(url); pg.wait_for_selector("#add")
        pg.click("#add"); pg.fill("#nm", name); pg.select_option("#age", "Adult"); pg.click("#save"); pg.wait_for_selector("#switch")
        pg.evaluate("async () => { await window.__vidya._test.importReviews('[]'); }")            # every starter pack is loaded
        pg.click("#btn-home"); pg.wait_for_selector("main [data-broad]")
        return pg

    def tile_numbers(pg, broad):
        """(lessons shown, lessons waiting) as the app would count them for this area: loaded packs + from the index the
        topic packs and the added packs that a learner's device leaves out at start (D71)."""
        return pg.evaluate("""(b) => { const S = window.__vidya, vis = S._test.vis;
            const ps = Object.values(S.packs).filter((p) => p.language === 'eng' && p.isced_fields.some((f) => f.startsWith(b)));
            const tp = S.packIndex.filter((x) => (x.topics || x.added) && x.language === 'eng' && x.fields.some((f) => f.startsWith(b)) && !S.packs[x.id]);
            const shown = ps.reduce((a, p) => a + vis(p).length, 0) + tp.reduce((a, x) => a + x.lessons_shown, 0);
            const wait = ps.reduce((a, p) => a + (p.skills.length - vis(p).length), 0) + tp.reduce((a, x) => a + x.lessons - x.lessons_shown, 0);
            return [shown, wait]; }""", broad)

    with sync_playwright() as p:
        b = p.chromium.launch(**launch)
        # ---- 1. start
        pg = fresh(b, "Learner")
        r["start__no_topic_pack_downloaded"] = not fetched
        broad = (with_ok[0] if with_ok else sorted(tp, key=lambda x: x["id"])[0])["fields"][0][:2]
        shown, wait = tile_numbers(pg, broad)
        tile = pg.inner_text(f"main [data-broad='{broad}']")
        r["home__tile_counts_fact_checked_topic_lessons"] = f"{shown} lessons" in tile
        r["home__tile_counts_waiting_topic_lessons"] = (f"{wait} awaiting check" in tile) if wait else ("awaiting check" not in tile)
        notes["home_tile"] = {"area": broad, "lessons": shown, "waiting": wait, "text": " ".join(tile.split())[:200]}
        # ---- 2. learner: chooser, pack, lesson
        mine = [x for x in tp if x["fields"][0].startswith(broad)]
        offered = sorted(x["id"] for x in mine if x["lessons_shown"])
        pg.click(f"main [data-broad='{broad}']"); pg.wait_for_selector("#map")
        listed = sorted(pg.eval_on_selector_all("[data-lz^='topics-']", "els => els.map(e => e.dataset.lz)"))
        r["learner__chooser_lists_only_packs_with_a_fact_checked_lesson"] = listed == offered
        waiting_here = sum(x["lessons"] - x["lessons_shown"] for x in mine)
        waiting_here += sum(x["lessons"] for x in index if x.get("added") and not x.get("lessons_shown") and x["language"] == "eng"
                            and any(f.startswith(broad) for f in x["fields"]))   # D71: the added packs a learner's device leaves out are counted on the same line
        note = pg.inner_text("#topicwait") if pg.locator("#topicwait").count() else ""
        r["learner__chooser_says_how_many_wait"] = (str(waiting_here) in note) if waiting_here else not note
        if with_ok:
            pid = with_ok[0]["id"]
            pack = json.loads((APP / "packs" / f"{pid}.json").read_text(encoding="utf-8"))
            ok_ids = sorted(s["id"] for s in pack["skills"] if open_to_learners(s))
            pg.click(f"[data-lz='{pid}']"); pg.wait_for_function(f"() => !!window.__vidya.packs[{json.dumps(pid)}]"); pg.wait_for_selector("main [data-s]")
            r["learner__pack_downloaded_when_opened"] = fetched == [f"{pid}.json"]
            r["learner__pack_passed_integrity_check"] = pg.evaluate(f"() => window.__vidya.packs[{json.dumps(pid)}]._integrity") == "verified"
            seen = sorted(set(pg.eval_on_selector_all("main [data-s]", "els => els.map(e => e.dataset.s)")))
            r["learner__sees_only_fact_checked_lessons"] = seen == ok_ids and len(ok_ids) == with_ok[0]["lessons_shown"]
            r["learner__vis_equals_fact_checked"] = pg.evaluate(f"() => window.__vidya._test.vis(window.__vidya.packs[{json.dumps(pid)}]).map((s) => s.id).sort()") == ok_ids
            pg.click(f"main [data-s='{ok_ids[0]}']"); pg.wait_for_selector(".lesson h2")
            body = pg.inner_text("main")
            first = next(s for s in pack["skills"] if s["id"] == ok_ids[0])
            r["learner__lesson_opens_with_its_text"] = first["title"] in body and first["body"][0][:40] in body
            r["learner__no_undefined_on_screen"] = "undefined" not in body
            # ---- 3. search, on a device that has not opened the pack
            fetched.clear()
            p2 = fresh(b, "Searcher")
            p2.evaluate("(q) => window.__vidya._test.viewSearch(q)", first["title"]); p2.wait_for_selector("#found")
            hit = p2.locator(f"#topichits [data-go='{pid}|{first['id']}']")
            r["search__finds_fact_checked_topic_lesson_in_its_own_group"] = hit.count() == 1 and "opens these lessons" in hit.inner_text()
            r["search__does_not_download_the_pack"] = not fetched
            if hit.count():
                hit.click(); p2.wait_for_selector(".lesson h2")
                r["search__hit_opens_the_lesson"] = first["title"] in p2.inner_text("main") and fetched == [f"{pid}.json"]
            held_title = next((s["title"] for x in mine for s in json.loads((APP / "packs" / f"{x['id']}.json").read_text(encoding="utf-8"))["skills"]
                               if not open_to_learners(s)), None)
            if held_title:
                p2.evaluate("(q) => window.__vidya._test.viewSearch(q)", held_title); p2.wait_for_selector("#found")
                r["search__never_lists_a_waiting_topic_lesson"] = held_title not in p2.eval_on_selector_all("#topichits b", "els => els.map(e => e.textContent)")
            p2.context.close()
        else:
            notes["learner_pack_checks"] = "not applicable: no topic lesson has passed the fact check"
        # ---- 4. reviewer mode
        pg.click("#btn-settings"); pg.check("[data-k='reviewer']"); pg.click("#btn-home"); pg.wait_for_selector("main [data-broad]")
        pg.click(f"main [data-broad='{broad}']"); pg.wait_for_selector("#map")
        listed = sorted(pg.eval_on_selector_all("[data-lz^='topics-']", "els => els.map(e => e.dataset.lz)"))
        r["reviewer__chooser_lists_every_topic_pack_of_the_area"] = listed == sorted(x["id"] for x in mine)
        r["reviewer__no_waiting_note"] = pg.locator("#topicwait").count() == 0
        held = sorted((x for x in mine if x["lessons"] > x["lessons_shown"] and x["id"] not in fetched), key=lambda x: (x["bytes"], x["id"]))[0]
        pg.click(f"[data-lz='{held['id']}']"); pg.wait_for_function(f"() => !!window.__vidya.packs[{json.dumps(held['id'])}]"); pg.wait_for_selector("main [data-s]")
        r["reviewer__sees_every_lesson_of_the_pack"] = pg.evaluate(f"() => window.__vidya._test.vis(window.__vidya.packs[{json.dumps(held['id'])}]).length") == held["lessons"]
        r["reviewer__pack_hides_waiting_lessons_again_for_learners"] = pg.evaluate(
            f"""() => {{ const S = window.__vidya, p = S.packs[{json.dumps(held['id'])}]; S.prefs.reviewer = false; const n = S._test.vis(p).length; S.prefs.reviewer = true; return n; }}""") == held["lessons_shown"]
        # ---- 5. a named expert approves a waiting topic lesson (the review list, a restart, another device)
        hid = held["id"]
        pg.click("#btn-settings"); pg.wait_for_selector("#reviewgo"); pg.click("#reviewgo"); pg.wait_for_selector("[data-rv]")
        r["review__list_has_a_subject_choice_with_the_opened_pack"] = pg.locator(f"#revpack option[value='{hid}']").count() == 1
        pg.select_option("#revpack", hid); pg.wait_for_selector(f"#revopen [data-rv^='{hid}|']")
        shown_here = pg.eval_on_selector_all("#revopen [data-rv]", "els => els.map(e => e.dataset.rv)")
        r["review__subject_choice_lists_only_that_pack"] = bool(shown_here) and all(x.startswith(hid + "|") for x in shown_here)
        key = pg.evaluate("""() => { for (const b of document.querySelectorAll('#revopen [data-rv]')) if (!b.innerText.includes('disagrees')) return b.dataset.rv; }""")
        sid = key.split("|")[1]
        pg.click(f"[data-rv='{key}']"); pg.wait_for_selector("#rvok")
        pg.click("#rvfull"); pg.wait_for_selector(".lesson h2")                                      # the whole lesson, from the review screen
        whole = pg.inner_text("main")
        r["review__whole_lesson_opens_as_a_preview"] = "reviewer preview" in whole and "Checked facts" not in whole
        pg.go_back(); pg.wait_for_selector("#rvok")
        r["review__back_returns_to_the_review_screen"] = pg.locator(".rvf").count() >= 1
        for c in pg.locator(".rvf").all():
            c.check()
        pg.fill("#rvname", "Test Reviewer"); pg.fill("#rvrole", "science teacher, 10 years")
        pg.click("#rvok"); pg.wait_for_selector(f"#revmine [data-rv='{key}']")
        r["review__approved_topic_lesson_is_listed_as_approved"] = "Approved by you" in pg.inner_text(f"#revmine [data-rv='{key}']")
        as_learner = """([a, b]) => { const S = window.__vidya, was = S.prefs.reviewer; S.prefs.reviewer = false;
            const ok = !!S.packs[a] && S._test.vis(S.packs[a]).some((s) => s.id === b); S.prefs.reviewer = was; return ok; }"""
        r["review__approved_topic_lesson_is_visible_to_learners"] = pg.evaluate(as_learner, [hid, sid])
        approvals = pg.evaluate("() => JSON.stringify(Object.values(window.VidyaStore.data.reviews))")
        sent, src = json.loads(approvals)[0], next(s for s in json.loads((ROOT / "packs" / f"{hid}.json").read_text(encoding="utf-8"))["skills"] if s["id"] == sid)
        r["review__exported_fingerprint_is_the_one_the_build_checks"] = sent["lesson_sha256"] == lesson_fingerprint(src) and sent["pack"] == hid and sent["lesson"] == sid and sent["kind"] == "facts"
        pg.click("#btn-settings"); pg.uncheck("[data-k='reviewer']")
        pg.reload(); pg.wait_for_selector("#switch, #add"); pg.wait_for_timeout(500)
        if pg.locator("#add").count() and not pg.locator("#switch").count():
            pg.click("text=Learner"); pg.wait_for_selector("#switch")
        pg.evaluate("async () => { await window.__vidya._test.importReviews('[]'); }")
        pg.wait_for_function(f"() => !!window.__vidya.packs[{json.dumps(hid)}]", timeout=15000)
        r["review__approved_topic_lesson_is_there_after_a_restart"] = pg.evaluate(as_learner, [hid, sid])
        pg.click("#btn-home"); pg.wait_for_selector("main [data-broad]"); pg.click(f"main [data-broad='{broad}']"); pg.wait_for_selector("#map")
        r["review__learner_is_offered_the_pack_with_the_approved_lesson"] = pg.locator(f"[data-lz='{hid}']").count() == 1
        p3 = fresh(b, "School")                                                                       # another device: import the teacher's file
        res = p3.evaluate("async (t) => await window.__vidya._test.importReviews(t)", approvals)
        r["review__import_on_another_device_fetches_the_pack_and_shows_the_lesson"] = res["added"] == 1 and res["bad"] == 0 and p3.evaluate(as_learner, [hid, sid])
        changed = json.dumps([dict(json.loads(approvals)[0], lesson_sha256="0" * 64)])
        p4 = fresh(b, "Other")
        res = p4.evaluate("async (t) => await window.__vidya._test.importReviews(t)", changed)
        r["review__import_refuses_an_approval_of_another_text"] = res["added"] == 0 and res["lapsed"] == 1 and not p4.evaluate(as_learner, [hid, sid])
        p3.context.close(); p4.context.close()
        # ---- 6. About page
        pg.evaluate("() => window.__vidya._test.viewAbout()"); pg.wait_for_selector("#topicline")
        line = pg.inner_text("#topicline")
        r["about__names_topic_lessons_and_how_many_learners_can_open"] = f"{notes['lessons']:,}" in line and f"{notes['lessons_open_to_learners']:,}" in line
        notes["about_line"] = " ".join(line.split())
        b.close()
    srv.shutdown()
    r["no_page_errors"] = not errors
    out = {"checks": r, "passed": all(r.values()), "errors": errors[:5], "notes": notes}
    (RUN / "results.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


if __name__ == "__main__":
    sys.exit(0 if main()["passed"] else 1)
