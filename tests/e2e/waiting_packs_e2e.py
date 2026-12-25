# Vidya Open: end-to-end checks for the packs whose lessons all wait for the fact check (headless Chrome), decision D71
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""An added pack (D65) in which no lesson can be opened by a learner yet is of use only to a reviewer. Every expected
number is worked out from app/data/packs_index.json, app/version.json and the pack files, none is typed in.
1. Install list: version.json does not list such a pack among the files saved at install; it lists it among the others.
2. Learner: no such pack is fetched at start; the home tile of an area, the line on the area page and the About page
   still count its waiting lessons, from the index. An area with one subject and such a pack still opens the page that
   says how many lessons wait. The packs on the device are kept in the order of the list.
3. Reviewer: switching reviewer mode on fetches every such pack, and a screen opened while they are still arriving
   waits for them (the server is made to answer late for this); the review list then offers their lessons. The review
   list also fetches them when reviewer mode is off.
4. Approval: a lesson of such a pack that a named expert approved on this device is shown to learners at once and after
   a restart (only that pack is fetched at start).
5. Service worker: the first visit does not save such a pack. A device that holds copies from the install list of
   18 to 25 Dec 2026 (put there by the test) removes them once. Offline, a reviewer is told that the list could not be
   loaded and the app goes on; after a restart in reviewer mode, still offline, the review list says it again and the
   About page still counts the waiting lessons. Online again, the review list fetches the packs, they are saved, and they are still there
   after a restart without a connection. With reviewer mode switched off again the copies stay on the device, and they
   are read from it when reviewer mode is switched on without a connection.
When the app holds no such pack, every check is reported as not applicable and the test passes."""
import functools
import http.server
import json
import os
import re
import socketserver
import sys
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
APP, RUN = ROOT / "app", ROOT / "runs" / "waiting_packs_e2e"


class Quiet(http.server.SimpleHTTPRequestHandler):
    slow, slow_ids = 0.0, ()                                         # the test can make the server answer late for the packs named

    def log_message(self, *a):
        pass

    def do_GET(self):
        if Quiet.slow and any(self.path.split("?")[0].endswith(f"/packs/{i}.json") for i in Quiet.slow_ids):
            time.sleep(Quiet.slow)
        super().do_GET()


def shown(pack, s):
    """The app's rule without approvals made on a device: no check needed, fact-checked, official, or approved in the shipped pack."""
    v, rv = s.get("verification") or {}, s.get("review") or {}
    return (not pack.get("requires_verification") or v.get("status") == "verified" or str(v.get("status") or "").startswith("official-")
            or bool(rv.get("facts") == "approved" and rv.get("reviewer")))


def main(chrome="/usr/bin/google-chrome"):
    RUN.mkdir(parents=True, exist_ok=True)
    index = json.loads((APP / "data" / "packs_index.json").read_text(encoding="utf-8"))
    version = json.loads((APP / "version.json").read_text(encoding="utf-8"))
    wait = [x for x in index if x.get("added") and not x.get("lessons_shown")]
    notes = {"packs_that_only_wait": len(wait), "their_lessons": sum(x["lessons"] for x in wait),
             "their_bytes": sum(x["bytes"] for x in wait), "files_saved_at_install": len(version["files"])}
    if not wait:
        out = {"checks": {}, "passed": True, "notes": notes}
        (RUN / "results.json").write_text(json.dumps(out, indent=1))
        print(json.dumps(out, indent=1))
        return out
    ids = sorted(x["id"] for x in wait)
    start = json.loads((APP / "data" / "packs.json").read_text(encoding="utf-8"))
    base = {i: json.loads((APP / "packs" / f"{i}.json").read_text(encoding="utf-8")) for i in start}
    # what waits in the whole app, as the About page counts it for English: every lesson of a start pack that a learner may not open
    all_waiting = sum(1 for p in base.values() for s in p["skills"] if not shown(p, s))
    broad = wait[0]["fields"][0][:2]
    # the line on the page of an area: the waiting lessons of the packs that are not on a learner's device (these packs and the topic packs of D70)
    area_waiting = lambda code: sum(x["lessons"] - x["lessons_shown"] for x in index if (x.get("topics") or x in wait) and x["language"] == "eng"
                                    and any(f.startswith(code) for f in x["fields"]))
    area_wait = area_waiting(broad)
    tile_wait = area_wait + sum(1 for i, p in base.items() if i not in ids and any(f.startswith(broad) for f in p.get("isced_fields", []))
                                for s in p["skills"] if not shown(p, s))
    one = None                                                       # an area with exactly one subject for learners, a pack that only waits, and nothing else to choose from
    for code in sorted({f[:2] for x in index for f in x["fields"]}):
        here = lambda x: any(f.startswith(code) for f in x["fields"])
        subjects = [i for i, p in base.items() if i not in ids and any(f.startswith(code) for f in p.get("isced_fields", []))]
        if len(subjects) == 1 and any(here(x) for x in wait) and not any(
                x.get("lazy") and x["language"] == "eng" and here(x) and (not x.get("topics") or x.get("lessons_shown")) for x in index):
            one = code
            break
    r, errors = {}, []
    # ---- 1. install list
    r["install__not_among_the_files_saved_at_install"] = not any(f"packs/{i}.json" in version["files"] for i in ids)
    r["install__listed_among_the_files_fetched_later"] = all(f"packs/{i}.json" in version["extra"] for i in ids)
    r["install__still_in_the_list_of_english_packs"] = all(i in start for i in ids)
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(APP)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    launch = {"executable_path": chrome, "args": ["--no-sandbox"]} if chrome and os.path.exists(chrome) else {"args": ["--no-sandbox"]}
    is_wait = lambda u: any(u.endswith(f"/packs/{i}.json") for i in ids)

    def fresh(b, name, age, sw="block"):
        ctx = b.new_context(viewport={"width": 390, "height": 844}, service_workers=sw)
        pg = ctx.new_page(); got = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.on("request", lambda q: got.append(q.url.split("/")[-1]) if is_wait(q.url.split("?")[0]) else None)
        pg.goto(url); pg.wait_for_selector("#add")
        pg.click("#add"); pg.fill("#nm", name); pg.select_option("#age", age); pg.click("#save"); pg.wait_for_selector("#switch")
        pg.wait_for_function("() => window.__vidya.packsDone === true", timeout=120000)
        return pg, got

    def again(pg, name):
        """Restart the app and open the same profile."""
        pg.reload(); pg.wait_for_selector("#switch, #add"); pg.wait_for_timeout(500)
        if pg.locator("#add").count() and not pg.locator("#switch").count():
            pg.click(f"text={name}"); pg.wait_for_selector("#switch")
        pg.wait_for_function("() => window.__vidya.packsDone === true", timeout=120000)

    loaded = "(ids) => ids.filter((i) => !!window.__vidya.packs[i]).length"
    with sync_playwright() as p:
        b = p.chromium.launch(**launch)
        # ---- 2. learner
        pg, got = fresh(b, "Learner", "11–14")
        r["learner__no_such_pack_fetched_at_start"] = not got and pg.evaluate(loaded, ids) == 0
        r["learner__every_other_start_pack_is_loaded"] = pg.evaluate("(ids) => ids.filter((i) => !window.__vidya.packs[i])", start) == ids
        on_device = "(ids) => Object.keys(window.__vidya.packs).filter((k) => ids.includes(k))"
        r["learner__packs_are_kept_in_the_order_of_the_list"] = pg.evaluate(on_device, start) == [i for i in start if i not in ids]
        pg.click("#btn-home"); pg.wait_for_selector(f"main [data-broad='{broad}']")
        tile = " ".join(pg.inner_text(f"main [data-broad='{broad}']").split())
        m = re.search(r"⏳ ([\d,]+) awaiting check", tile)
        r["learner__home_tile_counts_their_lessons_as_waiting"] = bool(m) and int(m.group(1).replace(",", "")) == tile_wait
        notes["home_tile"] = tile
        pg.click(f"main [data-broad='{broad}']"); pg.wait_for_selector("#map")
        line = " ".join(pg.inner_text("#topicwait").split()) if pg.locator("#topicwait").count() else ""
        r["learner__area_page_says_how_many_more_wait"] = f"{area_wait} more lesson" in line
        r["learner__area_page_offers_no_tile_for_such_a_pack"] = pg.locator(",".join(f"[data-p='{i}']" for i in ids)).count() == 0
        notes["area_line"] = line
        if one:                                                       # before D71 this area had two tiles, so a tap opened this page; it still does
            n_one = area_waiting(one)
            pg.click("#btn-home"); pg.wait_for_selector(f"main [data-broad='{one}']"); pg.click(f"main [data-broad='{one}']"); pg.wait_for_timeout(600)
            line1 = " ".join(pg.inner_text("#topicwait").split()) if pg.locator("#topicwait").count() else ""
            r["learner__an_area_with_one_subject_still_says_how_many_wait"] = f"{n_one} more lesson" in line1 and pg.locator("main .tile[data-p]").count() == 1
            notes["area_with_one_subject"] = {"area": one, "line": line1}
        pg.evaluate("() => window.__vidya._test.viewAbout()"); pg.wait_for_selector("#livecount")
        nums = [int(x.replace(",", "")) for x in pg.evaluate("() => [...document.querySelectorAll('#livecount bdi')].map((b) => b.innerText)")]
        r["learner__about_counts_every_waiting_lesson"] = len(nums) == 2 and nums[1] == all_waiting
        notes["about_ready_and_waiting"] = nums
        r["learner__still_none_fetched_after_these_pages"] = not got
        pg.context.close()
        # ---- 3. reviewer
        pg, got = fresh(b, "Teacher", "Adult")
        r["reviewer__none_fetched_before_reviewer_mode"] = not got
        Quiet.slow, Quiet.slow_ids = 1.5, tuple(ids)                  # the packs arrive late, so the next screen is opened while they are on their way
        pg.click("#btn-settings"); pg.wait_for_selector("[data-k='reviewer']"); pg.check("[data-k='reviewer']")
        pg.click("#btn-home")
        waited = pg.locator(".card.loading").count() == 1 or bool(pg.wait_for_selector(".card.loading", timeout=5000))
        pg.wait_for_selector(f"main [data-broad='{broad}']", timeout=60000)
        r["reviewer__a_screen_opened_meanwhile_waits_for_them"] = waited and pg.evaluate(loaded, ids) == len(ids)
        Quiet.slow = 0.0
        r["reviewer__switching_reviewer_mode_on_fetches_them_all"] = sorted(set(got)) == [f"{i}.json" for i in ids]
        r["reviewer__packs_are_kept_in_the_order_of_the_list"] = pg.evaluate(on_device, start) == start
        pg.click(f"main [data-broad='{broad}']"); pg.wait_for_selector("#map")
        r["reviewer__area_page_offers_the_pack"] = pg.locator(f"[data-p='{wait[0]['id']}']").count() == 1
        pg.evaluate("() => window.__vidya._test.viewReviewList()"); pg.wait_for_selector("#revpack")
        opts = pg.evaluate("() => [...document.querySelectorAll('#revpack option')].map((o) => o.textContent)")
        listed = sum(int(re.search(r"\(([\d,]+)\)\s*$", o).group(1).replace(",", "")) for o in opts if re.search(r"\(([\d,]+)\)\s*$", o))
        r["reviewer__review_list_offers_every_waiting_lesson"] = listed == all_waiting
        notes["review_list_lessons"] = listed
        pg.context.close()
        pg, got = fresh(b, "Teacher two", "Adult")
        pg.click("#btn-settings"); pg.wait_for_selector("#reviewgo"); pg.click("#reviewgo"); pg.wait_for_selector("#revpack")
        r["reviewer__review_list_fetches_them_with_reviewer_mode_off"] = pg.evaluate(loaded, ids) == len(ids) and not pg.evaluate("() => !!window.__vidya.prefs.reviewer")
        # ---- 4. approval by a named expert, on this device
        key = pg.evaluate("""(ids) => { const S = window.__vidya; for (const i of ids) for (const s of S.packs[i].skills)
            if (!((s.verification || {}).facts || []).some((f) => f.status === 'conflict')) return i + '|' + s.id; return ''; }""", ids)
        pack, sid = key.split("|")
        as_learner = """([a, b]) => { const S = window.__vidya, was = S.prefs.reviewer; S.prefs.reviewer = false;
            const ok = !!S.packs[a] && S._test.vis(S.packs[a]).some((s) => s.id === b); S.prefs.reviewer = was; return ok; }"""
        before = pg.evaluate(as_learner, [pack, sid])
        pg.select_option("#revpack", pack); pg.wait_for_selector(f"[data-rv='{key}']"); pg.click(f"[data-rv='{key}']"); pg.wait_for_selector(".rvf")
        pg.fill("#rvname", "Test Reviewer"); pg.fill("#rvrole", "Teacher")
        for i in range(pg.locator(".rvf").count()):
            pg.locator(".rvf").nth(i).check()
        pg.click("#rvok"); pg.wait_for_selector("#revpack")
        r["approval__lesson_shown_to_learners_at_once"] = not before and pg.evaluate(as_learner, [pack, sid])
        got.clear()
        again(pg, "Teacher two")
        r["approval__after_a_restart_only_that_pack_is_fetched"] = sorted(set(got)) == [f"{pack}.json"] and pg.evaluate(loaded, ids) == 1
        r["approval__lesson_still_shown_after_a_restart"] = pg.evaluate(as_learner, [pack, sid])
        pg.context.close()
        # ---- 5. service worker: what the first visit saves, and what a reviewer's device saves later
        pg, got = fresh(b, "Learner two", "Adult", sw="allow")
        pg.wait_for_function("async () => (await caches.keys()).some((k) => k.startsWith('vidya-v-'))", timeout=120000)
        saved = """async (ids) => { let n = 0; for (const k of await caches.keys()) if (k.startsWith('vidya-v-')) { const c = await caches.open(k);
            for (const q of await c.keys()) if (ids.some((i) => q.url.endsWith('/packs/' + i + '.json'))) n++; } return n; }"""
        core = "async () => { for (const k of await caches.keys()) if (k.startsWith('vidya-v-')) return (await (await caches.open(k)).keys()).length; return 0; }"
        pg.wait_for_function(f"async () => (await ({core})()) >= {len(version['files'])}", timeout=120000)
        r["service_worker__first_visit_saves_none_of_them"] = pg.evaluate(saved, ids) == 0 and not got
        again(pg, "Learner two")                                    # the service worker now answers the requests
        # a device that installed the app between 18 and 25 Dec 2026 holds copies of these packs and has no note that they were removed
        pg.evaluate("""async (ids) => { for (const k of await caches.keys()) if (k.startsWith('vidya-v-')) { const c = await caches.open(k);
            for (const i of ids) await c.put('packs/' + i + '.json', await fetch('packs/' + i + '.json?fresh=1', { cache: 'no-store' })); }
            const p = JSON.parse(localStorage.getItem('vo.prefs') || '{}'); delete p.waitingDropped; localStorage.setItem('vo.prefs', JSON.stringify(p)); }""", ids)
        had = pg.evaluate(saved, ids)
        again(pg, "Learner two")
        r["old_install__unused_copies_are_removed_once"] = (had == len(ids) and pg.evaluate(saved, ids) == 0 and pg.evaluate(loaded, ids) == 0
                                                            and pg.evaluate("() => JSON.parse(localStorage.getItem('vo.prefs')).waitingDropped === true"))
        pg.context.set_offline(True)                                  # offline, and the packs are not saved here
        pg.click("#btn-settings"); pg.wait_for_selector("[data-k='reviewer']"); pg.check("[data-k='reviewer']")
        pg.wait_for_selector(".toast", timeout=30000); told = " ".join(pg.inner_text(".toast").split())
        pg.click("#btn-home"); pg.wait_for_selector(f"main [data-broad='{broad}']", timeout=30000)
        r["offline__a_reviewer_is_told_and_the_app_goes_on"] = told.startswith("The lesson list could not be loaded.") and pg.evaluate(loaded, ids) == 0
        notes["offline_message"] = told
        again(pg, "Learner two")                                    # a reviewer's start, still without a connection and without copies
        pg.evaluate("() => window.__vidya._test.viewReviewList()"); pg.wait_for_selector("#revpack")
        pg.wait_for_selector(".toast", timeout=30000)
        r["offline__a_reviewers_start_without_copies_is_told_at_the_review_list"] = (
            " ".join(pg.inner_text(".toast").split()).startswith("The lesson list could not be loaded.") and pg.evaluate(loaded, ids) == 0)
        pg.evaluate("() => window.__vidya._test.viewAbout()"); pg.wait_for_selector("#livecount")
        r["offline__the_about_page_still_counts_the_waiting_lessons"] = [int(x.replace(",", "")) for x in pg.evaluate(
            "() => [...document.querySelectorAll('#livecount bdi')].map((b) => b.innerText)")][1:2] == [all_waiting]
        pg.context.set_offline(False)                                 # online again: the review list fetches them
        pg.evaluate("() => window.__vidya._test.viewReviewList()"); pg.wait_for_selector("#revpack")
        r["offline__back_online_the_review_list_fetches_them"] = pg.evaluate(loaded, ids) == len(ids)
        pg.wait_for_function(f"async (ids) => (await ({saved})(ids)) === ids.length", arg=ids, timeout=60000)
        r["service_worker__a_reviewers_device_saves_them_for_offline_use"] = pg.evaluate(saved, ids) == len(ids)
        pg.context.set_offline(True); again(pg, "Learner two")        # reviewer mode is still on: every pack is read from the device
        r["service_worker__they_are_still_there_after_an_offline_restart"] = pg.evaluate(loaded, ids) == len(ids)
        pg.click("#btn-settings"); pg.wait_for_selector("[data-k='reviewer']"); pg.uncheck("[data-k='reviewer']")
        again(pg, "Learner two")                                      # reviewer mode off: a learner's start, still without a connection
        r["reviewer__copies_stay_when_reviewer_mode_is_switched_off"] = pg.evaluate(loaded, ids) == 0 and pg.evaluate(saved, ids) == len(ids)
        pg.click("#btn-settings"); pg.wait_for_selector("[data-k='reviewer']"); pg.check("[data-k='reviewer']")
        pg.wait_for_function("(ids) => ids.every((i) => !!window.__vidya.packs[i])", arg=ids, timeout=60000)
        r["reviewer__and_are_read_from_the_device_without_a_connection"] = pg.evaluate(loaded, ids) == len(ids) and pg.locator(".toast").count() == 0
        pg.context.set_offline(False)
        pg.context.close()
        b.close()
    srv.shutdown()
    r["no_page_errors"] = not errors
    out = {"checks": r, "passed": all(r.values()), "errors": errors[:5], "notes": notes}
    (RUN / "results.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


if __name__ == "__main__":
    sys.exit(0 if main()["passed"] else 1)
