# Vidya Open: put the drafted lessons of the batch runs into data/added/lessons/<field>.json (one file per field)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Usage: python scripts/added_content/assemble.py <results of run a> [<results of run b> ...]
A later run replaces an earlier run for the same field and level (run b follows the project's own curriculum map).
Every lesson must pass the shape checks of gen_lessons.check_lesson; ids must be unique among themselves and against the
lessons of version 0.1.0. Hand corrections live in data/added/corrections.json and are applied last, so a re-run keeps them.
Writes data/added/lessons/*.json and runs/added/assemble_report.json."""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_lessons as g  # noqa: E402

BANDS = {0: "early", 1: "primary", 2: "lower_sec", 3: "upper_sec", 4: "vocational", 5: "vocational", 6: "bachelor", 7: "master", 8: "doctoral"}


def words(s: str) -> set[str]:
    return {w.rstrip("s") for w in re.findall(r"[a-z]+", s.lower()) if len(w) > 2 and w not in {"and", "the", "for", "with", "how", "what", "basics"}}


def main(paths: list[str]) -> dict:
    boxes = json.loads((Path(__file__).parent / "boxes.json").read_text(encoding="utf-8"))
    box = {b["field"]: b for b in boxes["boxes"]}
    existing = set(boxes["existing_ids"])
    chosen: dict[tuple[str, int], dict] = {}
    runs = []
    for n, p in enumerate(paths):
        tag = chr(ord("a") + n)
        rows = [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()]
        ok = seen_in_file = 0
        skipped = []
        for r in rows:
            if r.get("stop_reason") != "end_turn":
                continue
            try:
                data = json.loads(r["text"])
            except Exception:                                 # noqa: BLE001
                continue
            for l in data.get("lessons", []):
                seen_in_file += 1
                if l.get("level") in box[r["field"]]["missing"] and not g.check_lesson(l):
                    chosen[(r["field"], l["level"])] = {**json.loads(json.dumps(l)), "_run": tag}
                    ok += 1
                else:
                    skipped.append(f"{r['field']}:{l.get('level')}")
        runs.append({"run": tag, "file": Path(p).name, "sha256": __import__("hashlib").sha256(Path(p).read_bytes()).hexdigest(), "fields": len(rows), "lessons_in_file": seen_in_file, "lessons_passing_checks": ok, "lessons_skipped": skipped})
    corr_f = ROOT / "data" / "added" / "corrections.json"
    corrections = json.loads(corr_f.read_text(encoding="utf-8")) if corr_f.exists() else {}
    # further corrections, one file per round of the own review: data/added/corrections/*.json (same keys; "replace" and "patch")
    for part in sorted((ROOT / "data" / "added" / "corrections").glob("*.json")):
        pd = json.loads(part.read_text(encoding="utf-8"))
        for kind in ("replace", "patch", "retitle", "map_goal_exceptions", "drop_alternatives", "patch_late", "icons"):
            for key, v in pd.get(kind, {}).items():
                assert key not in corrections.setdefault(kind, {}), f"{part.name}: {kind} {key} is given twice"
                corrections[kind][key] = v
        corrections.setdefault("drop", []).extend(pd.get("drop", []))
    for key, l in corrections.get("replace", {}).items():      # "0711:5" -> a whole corrected lesson
        f, lv = key.split(":")
        chosen[(f, int(lv))] = {**l, "_run": "hand"}
    for key in corrections.get("drop", []):
        f, lv = key.split(":")
        chosen.pop((f, int(lv)), None)
    patched = {}
    for key, fields in corrections.get("patch", {}).items():    # "0414:2" -> {"facts.0": "...", "glossary.1": {...}, "mcq": {...}, "_why": "..."}
        f, lv = key.split(":")
        l = chosen[(f, int(lv))]
        assert key not in corrections.get("replace", {}), f"{key}: both replace and patch"
        for path, value in fields.items():
            if path == "_why":
                continue
            node, parts = l, path.split(".")
            for part in parts[:-1]:
                node = node[int(part)] if isinstance(node, list) else node[part]
            last = int(parts[-1]) if isinstance(node, list) else parts[-1]
            assert (last < len(node)) if isinstance(node, list) else (last in node), f"{key}: no field {path}"
            node[last] = value
        l["_run"] = l["_run"] + "+patch"
        patched[key] = {"fields": sorted(k for k in fields if k != "_why"), "why": fields.get("_why", "")}
    retitled = {}
    for key, title in corrections.get("retitle", {}).items():   # "0922:0" -> a new title; the lesson text is unchanged
        f, lv = key.split(":")
        retitled[key] = {"from": chosen[(f, int(lv))]["title"], "to": title}
        chosen[(f, int(lv))]["title"] = title
    dropped_alts, dropped_absent = {}, {}
    for key, spec in corrections.get("drop_alternatives", {}).items():   # "0221:5" -> {"0": ["surah"], "_why": "..."}: accepted answers removed from a gap
        f, lv = key.split(":")
        l = chosen[(f, int(lv))]
        for i, gone in spec.items():
            if i == "_why":
                continue
            fact = l["facts"][int(i)]
            m = re.search(r"\[\[([^\]]+)\]\]", fact)
            alts = m.group(1).split("|")
            # a later patch may already have rewritten the fact without that alternative: record it, do not fail
            absent = [g for g in gone if g not in alts[1:]]
            if absent:
                dropped_absent.setdefault(key, []).extend(absent)
            keep = [a for a in alts if a not in gone]
            l["facts"][int(i)] = fact[:m.start()] + "[[" + "|".join(keep) + "]]" + fact[m.end():]
        l["_run"] = l["_run"] + ("+alts" if "+alts" not in l["_run"] else "")
        dropped_alts[key] = {k: v for k, v in spec.items() if k != "_why"}
    for key, fields in corrections.get("patch_late", {}).items():   # same as "patch", applied last; used after the blind sweep, may touch any lesson
        f, lv = key.split(":")
        l = chosen[(f, int(lv))]
        for path, value in fields.items():
            if path == "_why":
                continue
            node, parts = l, path.split(".")
            for part in parts[:-1]:
                node = node[int(part)] if isinstance(node, list) else node[part]
            last = int(parts[-1]) if isinstance(node, list) else parts[-1]
            assert (last < len(node)) if isinstance(node, list) else (last in node), f"{key}: no field {path}"
            node[last] = value
        l["_run"] = l["_run"] + ("+late" if "+late" not in l["_run"] else "")
        patched.setdefault(key, {"fields": [], "why": ""})
        patched[key] = {"fields": sorted(set(patched[key]["fields"]) | {k for k in fields if k != "_why"}), "why": (patched[key]["why"] + " | " if patched[key]["why"] else "") + fields.get("_why", "")}
    for key, spec in corrections.get("icons", {}).items():          # picture icons only, applied last (18 Dec 2026 icon review)
        f, lv = key.split(":")
        l = chosen[(f, int(lv))]
        for idx, icon in spec["items"].items():
            assert icon in g.ICONS, f"{key}: unknown icon {icon}"
            l["picture"]["items"][int(idx)]["icon"] = icon
        l["_run"] = l["_run"] + ("+icons" if "+icons" not in l["_run"] else "")
        patched.setdefault(key, {"fields": [], "why": ""})
        patched[key] = {"fields": sorted(set(patched[key]["fields"]) | {f"picture.items.{i}.icon" for i in spec["items"]}),
                        "why": (patched[key]["why"] + " | " if patched[key]["why"] else "") + spec.get("_why", "")}
    # ids: unique among the new lessons and against version 0.1.0
    seen: Counter = Counter()
    for (f, lv) in sorted(chosen):
        l = chosen[(f, lv)]
        if l["id"] in existing or seen[l["id"]]:
            l["id"] = f"{l['id'][:34]}_{f}{lv}"[:40]
        seen[l["id"]] += 1
    assert len(seen) == len(chosen) and not (set(seen) & existing)
    errors = {f"{f}:{lv}": e for (f, lv), l in sorted(chosen.items()) if (e := g.check_lesson({k: v for k, v in l.items() if k != "_run"}))}
    out_dir = ROOT / "data" / "added" / "lessons"
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*.json"):
        old.unlink()
    by_field = defaultdict(list)
    for (f, lv), l in sorted(chosen.items()):
        by_field[f].append(l)
    for f, ls in by_field.items():
        doc = {"field": f, "name": box[f]["name"], "runs": {str(l["level"]): l["_run"] for l in ls},
               "lessons": [{k: v for k, v in l.items() if k != "_run"} for l in ls]}
        (out_dir / f"{f}.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    missing = [f"{b['field']}:{lv}" for b in boxes["boxes"] for lv in b["missing"] if (b["field"], lv) not in chosen]
    # does a lesson follow the project's curriculum map where the map names goals for its band?
    off_map = []
    for (f, lv), l in sorted(chosen.items()):
        goals = box[f].get("map", {}).get(str(lv))
        if goals and not any(len(words(l["title"]) & words(gl)) >= max(1, min(2, len(words(gl)))) for gl in goals):
            off_map.append({"box": f"{f}:{lv}", "title": l["title"], "goals": goals, "run": l["_run"],
                            "recorded_reason": corrections.get("map_goal_exceptions", {}).get(f"{f}:{lv}")})
    titles = Counter(l["title"].lower() for l in chosen.values())
    terms = defaultdict(set)
    for l in chosen.values():
        for x in l["glossary"]:
            terms[x["term"].lower()].add(x["definition"])
    long0 = [f"{f}:{lv}" for (f, lv), l in chosen.items() if lv == 0 and any(len(s.split()) > 14 for b in l["body"] for s in re.split(r"(?<=[.!?])\s+", b))]
    rep = {"runs": runs, "boxes_filled": len(chosen), "boxes_still_empty": missing, "by_run": dict(Counter(l["_run"] for l in chosen.values())),
           "by_level": {str(k): v for k, v in sorted(Counter(lv for _, lv in chosen).items())}, "shape_errors": errors,
           "map_goal_boxes": sum(1 for (f, lv) in chosen if box[f].get("map", {}).get(str(lv))), "titles_not_matching_a_map_goal": off_map,
           "retitled": retitled, "hand_written": sorted(corrections.get("replace", {})), "patched": patched, "dropped_alternatives": dropped_alts, "dropped_alternatives_already_absent": dropped_absent, "duplicate_titles": sorted(t for t, c in titles.items() if c > 1),
           "glossary_terms_with_two_definitions": sorted(t for t, d in terms.items() if len(d) > 1), "level0_sentences_over_14_words": sorted(long0)}
    (ROOT / "runs" / "added").mkdir(parents=True, exist_ok=True)
    (ROOT / "runs" / "added" / "assemble_report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    return rep


if __name__ == "__main__":
    r = main(sys.argv[1:])
    print(json.dumps({k: (v if not isinstance(v, (list, dict)) or len(v) < 12 else f"{len(v)} entries") for k, v in r.items()}, ensure_ascii=False, indent=1))
