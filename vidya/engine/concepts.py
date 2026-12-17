# Vidya Open — D61 step 2: the meaning list (concept IDs) of the course.
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
"""One concept per (subject, English word or short phrase). Sources inside the project only:
glossary terms (with their definitions), short choices/answers/labels (<= 3 words, not a
sentence) and the curated dictionary keys (vidya/mt_terms/*.json). Concept id: <subject>:<slug>."""
import glob, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "engine" / "concepts.json"
ART = re.compile(r"^(a|an|the|to)\s+", re.I)


def norm(t: str) -> str:
    return ART.sub("", t.strip().strip(".,;:!?").strip()).strip()


def slug(t: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", norm(t).lower()).strip("_")


def build() -> dict:
    from vidya.translate import lesson_strings, split_sentences, needs_translation, SVG_TEXT
    con: dict[str, dict] = {}

    def add(subj, term, kind, definition=None, where=None):
        n = norm(term)
        if not n or re.search(r"\d", n) or len(n.split()) > 3 or not needs_translation(n):
            return
        cid = f"{subj}:{slug(n)}"
        c = con.setdefault(cid, {"id": cid, "subject": subj, "en": n, "kinds": [], "definition": None, "used_in": []})
        if kind not in c["kinds"]:
            c["kinds"].append(kind)
        if definition and not c["definition"]:
            c["definition"] = definition
        if where and where not in c["used_in"]:
            c["used_in"].append(where)

    for f in sorted(glob.glob(str(ROOT / "packs" / "*-en.json"))):
        pk = json.loads(Path(f).read_text(encoding="utf-8"))
        sj = pk["id"].rsplit("-", 1)[0]
        for s in pk["skills"]:
            w = f"{pk['id']}:{s['id']}"
            for g in s.get("glossary") or []:
                add(sj, g["term"], "glossary", g.get("definition"), w)
            for it in s["items"]:
                if it["type"] in ("text", "choice"):
                    for x in [it.get("answer")] + list(it.get("choices") or []) + list(it.get("alts") or []):
                        if isinstance(x, str) and not x.rstrip().endswith((".", "?", "!")):
                            add(sj, x, "answer", where=w)
            for m in SVG_TEXT.finditer(s.get("visual") or ""):
                add(sj, m.group(2), "picture", where=w)
    for tf in glob.glob(str(ROOT / "vidya" / "mt_terms" / "*.json")):
        for key in json.loads(Path(tf).read_text(encoding="utf-8")).get("terms", {}):
            term, _, sj = key.partition("@")
            if sj:
                add(sj, term, "dictionary")
            elif not any(c["en"].lower() == term.lower() for c in con.values()):
                add("general", term, "dictionary")
    out = {"concepts": sorted(con.values(), key=lambda c: c["id"]), "count": len(con),
           "author": "KEYUR SHAILESHKUMAR PATEL (https://orcid.org/0009-0008-5261-043X)"}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = build()
    from collections import Counter
    print(o["count"], Counter(k for c in o["concepts"] for k in c["kinds"]), Counter(c["subject"] for c in o["concepts"]).most_common(25))
