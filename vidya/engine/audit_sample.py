# Vidya Open — D61: draw the fixed-seed translation audit sample (30 per route) for one language.
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
"""Writes runs/translate/audit/<iso>-sample.json: for every route that made sentences (code-built, first-pass, n-best,
term-repair, ai-draft, frame, ...), 30 sentences drawn with a fixed seed (or all, if fewer). Grades are added to
runs/translate/audit/<iso>.json by the grader, with grader_kind "human" (native speaker) or "ai". Rule (set before
grading): a route passes when its sample has 0 serious errors (wrong meaning, wrong term, wrong number, broken formula).
Only a human audit can give the 🔵 label; an AI audit is recorded and reported, never shown as human checking."""
import json, random, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED, N = 61, 30


def main(iso: str, seed: int = SEED, ready_only: bool = False):
    """ready_only (D61 release audit): sample only what learners can see (the release gate's 'ready' sentences),
    grouped by release route: code-built, reviewed-confirmed, reviewed-rewrite."""
    led = json.loads((ROOT / "runs" / "translate" / "ledger" / f"{iso}.json").read_text(encoding="utf-8"))["ledger"]
    by = {}
    for en, v in sorted(led.items()):
        if not (v.get("ok") and v.get("text")):
            continue
        if ready_only:
            if v["method"] == "reviewed-rewrite-gated":
                route = "reviewed-rewrite-gated"                          # not yet released: this audit decides
            elif not v.get("ready"):
                continue
            elif v["method"] in ("code-built", "reviewed-rewrite", "frame"):
                route = v["method"]
            else:
                route = "reviewed-confirmed"
        else:
            route = v["method"]
        by.setdefault(route, []).append({"en": en, "tr": v["text"], "check": v.get("check"), "pattern": v.get("pattern")})
    SEED_ = seed
    rnd = random.Random(SEED_)
    sample = {m: (rnd.sample(xs, N) if len(xs) > N else xs) for m, xs in sorted(by.items())}
    out = ROOT / "runs" / "translate" / "audit" / (f"{iso}-release-sample-seed{seed}.json" if ready_only else f"{iso}-sample.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"language": iso, "seed": SEED_, "ready_only": ready_only, "per_route": N, "route_sizes": {m: len(x) for m, x in by.items()},
                               "rule": "a route passes with 0 serious errors in its sample", "sample": sample,
                               "author": "KEYUR SHAILESHKUMAR PATEL (https://orcid.org/0009-0008-5261-043X)"}, ensure_ascii=False, indent=1), encoding="utf-8")
    print({m: len(x) for m, x in sample.items()})


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0] if a else "guj", int(a[1]) if len(a) > 1 else SEED, "--ready" in a)
