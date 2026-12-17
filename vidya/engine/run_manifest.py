# Vidya Open: run manifest (D61) - freeze and verify the exact inputs of a translation pass.
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; 2) KP26 Research Lab, London, UK
# Note: Conducted independently; not an official Brunel University London project.
"""Usage:
  python3 -m vidya.engine.run_manifest start <iso> <pass> "<command>" <logfile>   # hashes inputs BEFORE the run
  python3 -m vidya.engine.run_manifest end <iso> <pass>                           # re-hashes inputs and hashes outputs AFTER
A pass whose inputs changed while it ran is marked invalid ("inputs_unchanged": false) and must be repeated."""
import datetime, glob, hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AUTHOR = {"name": "KEYUR SHAILESHKUMAR PATEL", "orcid": "https://orcid.org/0009-0008-5261-043X"}


def H(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def inputs(iso: str) -> dict:
    fs = [f"vidya/mt_terms/{iso}.json", f"vidya/mt_review/{iso}.json", f"vidya/lexicon/{iso}.json",
          f"vidya/engine/patterns/{iso}.json", "vidya/engine/patterns/en.json", "vidya/translate.py",
          "vidya/engine/patterns.py", "vidya/engine/recurring_terms.py", f"runs/engine/recurring_terms_{iso}.json",
          f"runs/translate/labse/{iso}.json", f"runs/translate/labse/{iso}-sentences.json",
          f"runs/translate/audit/{iso}-release-gate.json"]
    fs += sorted(str(Path(p).relative_to(ROOT)) for p in glob.glob(str(ROOT / "packs" / "*-en.json")))
    return {f: (H(ROOT / f) if (ROOT / f).exists() else None) for f in fs}


def outputs(iso: str) -> dict:
    fs = [f"runs/translate/{iso}.json", f"runs/translate/ledger/{iso}.json", f"runs/translate/failed/{iso}.json",
          f"runs/translate/review_queue/{iso}.json"]
    fs += sorted(str(Path(p).relative_to(ROOT)) for p in glob.glob(str(ROOT / "packs" / f"*-{iso}.json")))
    return {f: (H(ROOT / f) if (ROOT / f).exists() else None) for f in fs}


def now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def main(a):
    mode, iso, pss = a[0], a[1], a[2]
    f = ROOT / "runs" / "translate" / "manifests" / f"{iso}-pass{pss}.json"
    if mode == "start":
        m = {"language": iso, "pass": int(pss), "command": a[3], "log": a[4], "started": now(), "inputs_before": inputs(iso), "author": AUTHOR}
    else:
        m = json.loads(f.read_text(encoding="utf-8"))
        after = inputs(iso)
        m.update(ended=now(), inputs_after=after, inputs_unchanged=(after == m["inputs_before"]), outputs=outputs(iso),
                 changed_during_run=[k for k in after if after[k] != m["inputs_before"].get(k)])
        led = ROOT / "runs" / "translate" / "ledger" / f"{iso}.json"
        if led.exists():
            L = json.loads(led.read_text(encoding="utf-8"))
            m["ledger_summary"] = {k: L[k] for k in ("sentences", "ok", "ready", "by_method") if k in L}
    f.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f.relative_to(ROOT), "inputs_unchanged=" + str(m.get("inputs_unchanged", "n/a")))


if __name__ == "__main__":
    main(sys.argv[1:])
