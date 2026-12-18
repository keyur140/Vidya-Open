"""Language course modules (app/data/langcourse/).

File names: a module is stored as <ISO 639-3 code>.json, except where the code is a reserved
device name on Windows (con, prn, aux, nul, com0-9, lpt0-9). Such a file cannot be created or
checked out on Windows, so it is stored as <code>_.json. The index (modules.json) keeps the
plain codes; app/js/langcourse.js applies the same rule when it fetches a module.
"""
import re

_WINDOWS_RESERVED = re.compile(r"^(con|prn|aux|nul|com[0-9]|lpt[0-9])$", re.I)


def module_file(code: str) -> str:
    """File name of the course module for a language code."""
    return f"{code}_.json" if _WINDOWS_RESERVED.match(code) else f"{code}.json"
