# Vidya Open: assemble the offline app (copy packs + data, write service worker with precache list)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
from __future__ import annotations

import json
import shutil

from . import levels
from .provenance import ROOT, canonical_json, sha256_bytes, sha256_file, write_json
from .subjects import topics

APP = ROOT / "app"

SW_TEMPLATE = """/* Vidya Open: service worker (offline-first cache; the learner decides when to update). Written by vidya/build_app.py.
   Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
   Conducted independently; not an official Brunel University London project.

   This file does not change from build to build. Which version of the app is shown is decided by a small note
   ("current") kept on the device, and that note changes only when the learner presses Update (decision D28). */
const META = "vidya-meta", PREFIX = "vidya-v-";
const current = async () => { const r = await (await caches.open(META)).match("current"); return r ? r.text() : null; };
const savedLater = (path) => path.includes("/packs/") || path.includes("/langcourse/") || path.includes("/data/ui/") || path.includes("/fonts/");
self.addEventListener("install", (e) => e.waitUntil((async () => {
  if (!(await current())) {                                           // first visit only: save the app for offline use
    const resp = await fetch("version.json", { cache: "no-store" }), m = await resp.clone().json();
    const c = await caches.open(PREFIX + m.version);
    await c.addAll(["./", ...Object.keys(m.files)]); await c.put("version.json", resp);
    await (await caches.open(META)).put("current", new Response(m.version));
  }
  await self.skipWaiting();
})()));
self.addEventListener("activate", (e) => e.waitUntil((async () => {
  const cur = await current();
  for (const k of await caches.keys()) if (k.startsWith("vidya-") && k !== META && k !== PREFIX + cur && !k.startsWith(PREFIX + "next-")) await caches.delete(k);
  await self.clients.claim();
})()));
self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET") return;
  const url = new URL(e.request.url);
  if (url.origin !== location.origin) return;
  if (url.searchParams.has("fresh")) { e.respondWith(fetch(e.request, { cache: "no-store" })); return; }   // update check and update download
  e.respondWith((async () => {
    const cur = await current(), c = cur ? await caches.open(PREFIX + cur) : null;
    const hit = c && (await c.match(e.request, { ignoreSearch: true }));
    if (hit) return hit;
    const resp = await fetch(e.request);
    // Lesson packs in other languages, course files and fonts are saved the first time they are opened, then work offline.
    if (c && resp.ok && savedLater(url.pathname)) c.put(e.request, resp.clone());
    return resp;
  })());
});
"""


def write_curriculum_links() -> int:
    """D48: for each lesson, the same topic in other curricula (country views) and every difference found, from runs/merge/."""
    from .curriculum_merge import OUT as MOUT, links_for_app, load_lessons
    f = APP / "data" / "curriculum_links.json"
    if not (MOUT / "topics.jsonl").exists():
        if f.exists():
            f.unlink()
        return 0
    les = {l["key"]: l for l in load_lessons()}
    names = {"vidya": ["Vidya Open (international)", None], "england": ["England (Oak National Academy)", "GB"]}
    out = {}
    for me, links in links_for_app().items():
        rows = []
        for x in links:
            o = les.get(x["pack"] + "|" + x["skill"])
            if not o or me not in les:
                continue
            rows.append({"p": x["pack"], "s": x["skill"], "t": o["title"], "c": x["curriculum"], "same": x["same"], "adds": x["adds"],
                         "d": [{"type": d["type"], "note": d["note"], "strength": d.get("strength", "strong"), "mine": les[me]["points"][d["my_point"]], "theirs": o["points"][d["their_point"]]}
                               for d in x["differences"]]})
        if rows:
            out[me] = rows
    f.write_text(json.dumps({"curricula": names, "links": out}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return len(out)


def learner_may_open(pack: dict, s: dict) -> bool:
    """The app's rule for showing a lesson to a learner (app.js `verified`), without the approvals made on one device: the pack
    needs no fact check, or every fact was verified, or the lesson is an official text, or a named expert approved its facts."""
    from .subjects import topics
    return (not pack.get("requires_verification") or topics.shown(s)
            or str((s.get("verification") or {}).get("status") or "").startswith("official-"))


def write_version(app_dir=None, notes=None) -> dict:
    """Write version.json: the list of app files with their SHA-256 fingerprints. The app uses it to check that an update
    arrived complete and unchanged before switching to it. Signed if a release key is given (see vidya/release_sign.py)."""
    import hashlib
    from datetime import date
    app = app_dir or APP
    lc = app / "data" / "langcourse"
    full = set(json.loads((lc / "index.json").read_text(encoding="utf-8"))) if (lc / "index.json").exists() else set()
    # Full language courses and their explanations (D90) are saved when first opened and refreshed by an update; the small modules are saved when first opened, have no fingerprint in this list, and are taken along by an update (update.js).
    course = lambda p: p.parent.name == "langcourse" and p.stem.removeprefix("bank_") in full and p.name != "eng.json"
    lazy = lambda p: (course(p) or (p.parent.name == "packs" and not p.name.endswith("-en.json")) or (p.parent.name == "ui" and p.name != "index.json")
                      or (p.parent.name == "fonts" and p.suffix == ".ttf") or p.name in ("course_titles.json", "topic_titles.json", "curriculum_links.json", "lesson_index.json"))
    skip = lambda p: p.name in ("sw.js", "version.json") or (p.parent.name == "langcourse" and p.name not in ("modules.json", "index.json", "eng.json") and not course(p))
    # D71: an added pack (D65) in which no lesson can be opened by a learner yet is of use only to a reviewer. It is not
    # saved at install; the app fetches it when reviewer mode is on, and the service worker keeps it from then on.
    waiting = set()
    if (app / "data" / "packs_index.json").exists():
        waiting = {x["id"] for x in json.loads((app / "data" / "packs_index.json").read_text(encoding="utf-8")) if x.get("added") and not x.get("lessons_shown")}
    files, extra = {}, {}
    for p in sorted(app.rglob("*")):
        if p.is_file() and not skip(p):
            (extra if lazy(p) or (p.parent.name == "packs" and p.stem in waiting) else files)[p.relative_to(app).as_posix()] = sha256_file(p)
    h = hashlib.sha256()
    for k, v in sorted({**files, **extra}.items()):
        h.update(f"{k} {v}\n".encode())
    build = h.hexdigest()
    if notes is None:
        nf = ROOT / "data" / "release_notes.json"
        notes = json.loads(nf.read_text(encoding="utf-8")) if nf.exists() else []
    from . import __version__
    out = {"app": "Vidya Open", "licence": "AGPL-3.0-only (code); CC BY-SA 4.0 (original lesson content); material from others keeps its own licence",
           "charter": "ETHICAL_CHARTER.md v1.0 — made for learning, never against learners (D47)", "app_version": __version__, "version": f"{__version__}+{build[:12]}", "built": date.today().isoformat(),
           "notes": notes, "digest": build, "files": files, "extra": extra, "signature": None}
    (app / "version.json").write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
    return out


def build() -> dict:
    (APP / "packs").mkdir(exist_ok=True)
    (APP / "data").mkdir(exist_ok=True)
    ids, index, level_packs, hidden_log = [], [], [], []
    for old_f in (APP / "packs").glob("*.json"):
        old_f.unlink()
    titles, topic_titles = [], []
    for f in sorted((ROOT / "packs").glob("*.json")):
        if f.name.endswith(".build_report.json"):
            continue
        course = f.stem.startswith("oak-")                  # England-curriculum course packs (D35): English, downloaded when opened
        topic = f.stem.startswith("topics-")                # lessons for open-curriculum topics (D69): English, downloaded when opened
        lang_tag = f.stem.rsplit("-", 1)[-1] if not f.stem.endswith("-en") and not course and not topic else None
        if lang_tag and not (ROOT / "runs" / "translate" / f"{lang_tag}.json").exists():
            continue                                        # a language still being translated is not shipped half-done
        pk = json.loads(f.read_text(encoding="utf-8"))
        tr0 = pk.get("translation") or {}                     # D54: Easy / Deep levels (Deep = pointers only; Easy = gate-passed sentences)
        src_pk = json.loads((ROOT / "packs" / f"{tr0['source_pack']}.json").read_text(encoding="utf-8")) if tr0.get("source_pack") else None
        levels.drop_broken_items(pk, hidden_log)                # D59: before levels, so the Deep map never points at a removed question
        levels.enrich(pk, src_pk)
        pk["content_sha256"] = sha256_bytes(canonical_json({"skills": pk["skills"], "facts": pk["facts"]}))
        (APP / "packs" / f.name).write_text(json.dumps(pk, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        shown = [s for s in pk["skills"] if topics.shown(s)] if topic else []     # fact-checked, or approved by a named expert
        if topic:                                           # the lesson index and the level statistics hold only what learners may open
            level_packs.append({**pk, "skills": shown}) if shown else None
        else:
            level_packs.append(pk) if not tr0 else None
        tr = pk.get("translation") or {}
        index.append({"id": pk["id"], "language": pk["language"], "title": pk["title"], "bytes": (APP / "packs" / f.name).stat().st_size, "fields": pk.get("isced_fields", []),
                      "source": tr.get("source_pack"), "machine": bool(tr), "reviewed": bool(tr.get("reviewed_by_native_speaker")),
                      "language_name": tr.get("language_name", "English"), "lessons_offered": tr.get("lessons_offered")})
        if course:                                          # titles and key words only, so the lesson finder can find a course lesson before its course is downloaded
            # title and level only: adding each lesson's key words made the file 36% bigger AND the search worse
            # (275 first hits of 300 with key words, 286 without), because a word list dilutes a title match
            titles.extend([pk["id"], s["id"], s["title"], s["level"]] for s in pk["skills"])
            index[-1].update({"lazy": True, "lessons": len(pk["skills"]), "curriculum": "England", "key_stage": pk["skills"][0]["england"]["key_stage"],
                              "years": sorted({s["england"]["year"] for s in pk["skills"] if s["england"].get("year")})})
        elif topic:                                         # listed from the index, never loaded at start; the finder knows the lessons learners may open
            topic_titles.extend([pk["id"], s["id"], s["title"], s["level"]] for s in shown)
            index[-1].update({"lazy": True, "topics": True, "lessons": len(pk["skills"]), "lessons_shown": len(shown),
                              "lessons_verified": sum((s.get("verification") or {}).get("status") == "verified" for s in pk["skills"]),
                              "level": pk["isced_levels"][0], "field_name": pk["topics"]["field_name"]})
        elif pk["language"] == "eng":
            ids.append(f.stem)
            if pk.get("added_after_freeze"):                # D71: counted from the index while the pack is not on the device
                index[-1].update({"added": True, "lessons": len(pk["skills"]), "lessons_shown": sum(1 for s in pk["skills"] if learner_may_open(pk, s))})
    write_curriculum_links()
    from . import lesson_index                                  # D55: index behind "Find lessons" filters and the test builder
    idx_info = lesson_index.build(level_packs)
    (ROOT / "runs" / "levels").mkdir(parents=True, exist_ok=True)
    (ROOT / "runs" / "levels" / "hidden_questions.json").write_text(json.dumps({"rule": "questions that refer to bold text or a picture 'below' with no picture attached are removed from the app (D59)", "removed": hidden_log}, indent=1, ensure_ascii=False), encoding="utf-8")
    cov = levels.coverage(level_packs)
    (ROOT / "runs" / "levels").mkdir(parents=True, exist_ok=True)
    (ROOT / "runs" / "levels" / "coverage.json").write_text(json.dumps(cov, indent=1), encoding="utf-8")
    (APP / "data" / "course_titles.json").write_text(json.dumps(titles, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    # titles of the fact-checked topic lessons (D69), so the lesson finder can find one before its pack is downloaded
    (APP / "data" / "topic_titles.json").write_text(json.dumps(topic_titles, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    ids.sort(key=lambda x: (x != "maths-en", x))
    index.sort(key=lambda x: (x["language"] != "eng", x["language"], x["id"] != "maths-en", x["id"]))
    # English packs: loaded at start and cached at install, except an added pack with nothing a learner may open (D71)
    write_json(APP / "data" / "packs.json", ids, pretty=False)
    write_json(APP / "data" / "packs_index.json", index, pretty=False)         # every pack in every language (loaded on demand)
    from .curriculum_map import build as build_map
    build_map()
    langs = json.loads((ROOT / "data/taxonomy/languages_iso639_3.json").read_text(encoding="utf-8"))
    slim = [{"code": l["code"], "name": l["name"], "dir": l["direction"]} for l in langs if l["type"] in ("living", "constructed", None) or l["code"] == "eng"]
    write_json(APP / "data" / "languages.json", slim, pretty=False)
    shutil.copy2(ROOT / "data/taxonomy/isced_f_2013.json", APP / "data" / "isced.json")
    from .maths.svg import mascot
    (APP / "img").mkdir(exist_ok=True)
    for mood in ("happy", "cheer", "wink", "think"):
        (APP / "img" / f"vidi-{mood}.svg").write_text(
            "<!-- Vidi the owl: original Vidya Open mascot. Author: KEYUR SHAILESHKUMAR PATEL (ORCID 0009-0008-5261-043X). "
            "Conducted independently; not an official Brunel University London project. CC BY-SA 4.0 -->\n" + mascot(mood, 120), encoding="utf-8")
    (APP / "sw.js").write_text(SW_TEMPLATE, encoding="utf-8")
    v = write_version()
    return {"lesson_index": idx_info, "files": len(v["files"]) + 1, "files_saved_when_first_used": len(v["extra"]), "languages_in_app": len(slim), "cache_version": v["version"]}


if __name__ == "__main__":
    print(build())
