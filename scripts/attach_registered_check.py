# Vidya Open: give the starter lessons the fact check of the registered run (18 December 2026).
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Conducted independently; not an official Brunel University London project. Licence: AGPL-3.0-only (code)
"""Usage: python3 scripts/attach_registered_check.py [--packs DIR] [--write]

The starter lessons (packs/<subject>-en.json and their translations) still carry the development check of 13 November 2026.
The registered run of 18 December 2026 checked the same facts again, once, with the frozen verifier. This program puts that
result into the packs, in the same form as vidya/apply_verification.py, and changes nothing else in them. It touches starter
packs only: no England course, no lesson added after the freeze, no maths pack. A fact counts only if its text in the pack is the
text that was checked. Approvals of named experts are kept. Without --write it only reports what would change."""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from vidya.provenance import canonical_json, sha256_bytes, write_json  # noqa: E402

RUN = ROOT / "runs" / "confirmatory" / "study4" / "partial.jsonl"


def load_rows(path: Path = RUN) -> dict:
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if r.get("planted_false"):
            continue
        key = (r["pack"], r["fact_id"])
        if key in out:
            raise SystemExit(f"two results for {key}")
        out[key] = r
    return out


def verification(pack_id: str, s: dict, rows: dict) -> dict:
    """The verification field of one lesson, from the rows of the registered run."""
    got = []
    for k, _ in enumerate(s["facts"]):
        r = rows.get((pack_id, f"{s['id']}#f{k + 1}"))
        if r is None:
            raise SystemExit(f"{pack_id} {s['id']} fact {k + 1}: no result in the registered run")
        old = (s["verification"]["facts"][k] or {}).get("fact")
        if r["fact"] != old:
            raise SystemExit(f"{pack_id} {s['id']} fact {k + 1}: the text checked is not the text in the pack")
        got.append(r)
    return {"status": "verified" if all(r["status"] == "verified" for r in got) else "held", "n_facts": len(got),
            "n_verified": sum(r["status"] == "verified" for r in got), "n_min_publishers": min((r["n_publishers"] for r in got), default=0),
            "independence_rule": "3 publisher families (strict, D14)", "checked_utc": max(r["checked_utc"] for r in got),
            "recheck": {"mode": "continuous", "safety_net_max_age_days": 30},
            "facts": [{"fact": r["fact"], "status": r["status"], "publishers": r["publishers_supporting"],
                       "evidence": [{"publisher": e["publisher"], "url": e["url"], "sentence_sha256": e["window_sha256"]} for e in r["supports"]]} for r in got]}


def attach(packs: Path, write: bool) -> dict:
    rows = load_rows()
    ids = {i for i in {k[0] for k in rows} if json.loads((packs / f"{i}.json").read_text(encoding="utf-8")).get("requires_verification")}   # maths is checked by code
    new, before, after, opened = {}, Counter(), Counter(), {"before": [], "after": []}
    for pid in sorted(ids):
        f = packs / f"{pid}.json"
        p = json.loads(f.read_text(encoding="utf-8"))
        for s in p["skills"]:
            v = verification(pid, s, rows)
            for x, c in ((s["verification"], before), (v, after)):
                c.update(y["status"] for y in x["facts"])
            for x, name in ((s["verification"], "before"), (v, "after")):
                if x["status"] == "verified":
                    opened[name].append(f"{pid}:{s['id']}")
            new[pid, s["id"]] = v
    used = 0
    changed = 0
    for f in sorted(packs.glob("*.json")):
        if f.name.endswith(".build_report.json"):
            continue
        p = json.loads(f.read_text(encoding="utf-8"))
        src = p["id"] if p["id"] in ids else (p.get("translation") or {}).get("source_pack")
        if src not in ids:
            continue
        for s in p["skills"]:
            if (src, s["id"]) in new:
                s["verification"] = new[src, s["id"]]
                used += 1
        p["content_sha256"] = sha256_bytes(canonical_json({"skills": p["skills"], "facts": p["facts"]}))
        changed += 1
        if write:
            write_json(f, p, pretty=False)
    return {"packs": changed, "lessons_with_the_new_check": used, "starter_facts_before": dict(before), "starter_facts_after": dict(after),
            "lessons_fully_confirmed": opened, "written": write}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--packs", type=Path, default=ROOT / "packs")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    print(json.dumps(attach(a.packs, a.write), indent=1))
