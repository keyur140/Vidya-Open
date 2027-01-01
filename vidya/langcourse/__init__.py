"""Language course modules (app/data/langcourse/).

File names: a module is stored as <ISO 639-3 code>.json, except where the code is a reserved
device name on Windows (con, prn, aux, nul, com0-9, lpt0-9). Such a file cannot be created or
checked out on Windows, so it is stored as <code>_.json. The index (modules.json) keeps the
plain codes; app/js/langcourse.js applies the same rule when it fetches a module.
"""
import hashlib
import json
import re

_WINDOWS_RESERVED = re.compile(r"^(con|prn|aux|nul|com[0-9]|lpt[0-9])$", re.I)


def module_file(code: str) -> str:
    """File name of the course module for a language code."""
    return f"{code}_.json" if _WINDOWS_RESERVED.match(code) else f"{code}.json"


def content_sha256(d: dict) -> str:
    """The fingerprint of what a module teaches. Full courses (format 2) also have texts and lessons."""
    keys = ("letters", "numbers", "days", "months", "items", "sentences") + (("texts", "lessons") if d.get("format") == "vidya-langcourse/2" else ())
    return hashlib.sha256(json.dumps({k: d[k] for k in keys}, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def tier_of(d: dict) -> int:
    """What a module without a full course (tier 1) can offer: 2 basics (letters or days), 3 at least twenty words, 4 information only."""
    return 2 if d["letters"] or d["days"] else 3 if len(d["items"]) >= 20 else 4
