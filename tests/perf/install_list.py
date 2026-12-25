# Vidya Open: what a device saves when the app is installed (the files listed in version.json)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""The service worker saves the files that version.json lists under "files" at the first visit; every other file is saved
when it is first fetched. This script counts that list for one build of the app: number of files, bytes as stored, and
bytes compressed with gzip level 6, the way tests/perf/measure.py serves them (text files compressed, the rest as they are).
It also says how many packs of the build are added packs in which no lesson can be opened by a learner (decision D71) and
whether they are on the list.

Usage: python tests/perf/install_list.py LABEL [APPDIR]     (APPDIR: the app folder of the build, default app/)
The result is added to runs/perf/install_list.json under LABEL; the other labels in the file are kept.
An older build is taken from the repository history, for example:
    mkdir /tmp/rel && git archive ceeeae4 app | tar -x -C /tmp/rel && python tests/perf/install_list.py release_0.1.0 /tmp/rel/app"""
import gzip
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "runs" / "perf" / "install_list.json"
TEXT = (".js", ".json", ".css", ".html", ".svg", ".webmanifest", ".txt")
RULE = ("files listed in version.json under 'files' (saved by the service worker at the first visit); bytes_gzip: text files "
        "(.js .json .css .html .svg .webmanifest .txt) compressed with gzip level 6, other files as they are")


def measure(app: Path) -> dict:
    v = json.loads((app / "version.json").read_text(encoding="utf-8"))

    def size(names):
        raw = gz = 0
        for n in names:
            b = (app / n).read_bytes()
            raw += len(b)
            gz += len(gzip.compress(b, 6)) if Path(n).suffix in TEXT else len(b)
        return raw, gz

    index = []
    if (app / "data" / "packs_index.json").exists():
        index = json.loads((app / "data" / "packs_index.json").read_text(encoding="utf-8"))
    added = sorted(f"packs/{f.name}" for f in (app / "packs").glob("plus*-en.json"))       # the packs added on 18 Dec 2026 (D65)
    marked = sorted(f"packs/{x['id']}.json" for x in index if x.get("added") and not x.get("lessons_shown"))
    raw, gz = size(v["files"])
    araw, agz = size(added)
    return {"app_version": v["version"], "files": len(v["files"]), "bytes": raw, "bytes_gzip": gz,
            "added_packs": len(added), "added_packs_bytes": araw, "added_packs_bytes_gzip": agz,
            "added_packs_on_the_list": sum(n in v["files"] for n in added),
            "added_packs_marked_as_waiting_only_in_the_index": len(marked)}


def main(label: str, app_dir=None) -> dict:
    app = Path(app_dir) if app_dir else ROOT / "app"
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"rule": RULE, "builds": {}}
    out["rule"] = RULE
    out["builds"][label] = measure(app)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({label: out["builds"][label]}, indent=1))
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
