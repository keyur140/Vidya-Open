# Vidya Open: collect every piece of interface text (buttons, menus, messages) from the app's source
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Interface text is found by reading the JavaScript and HTML source, not by hand, so nothing is forgotten.

A small scanner walks the JavaScript (strings, template strings, comments, regular expressions), takes every string,
and keeps the parts a person can read: the text between HTML tags and the values of aria-label, placeholder, title
and alt. A value inserted by code (`${...}`) becomes a numbered placeholder: `${n} lessons` -> "{0} lessons".
The app looks text up with the same normalisation at run time (app/js/i18n.js)."""
from __future__ import annotations

import html
import json
import re

from .provenance import ROOT

APP = ROOT / "app"
JS_FILES = ("app.js", "sims.js", "tutor.js", "calc.js", "search.js", "store.js", "i18n.js", "langcourse.js")
MARK = "\x00"
REGEX_BEFORE = set("(,=:[!&|?{};\n")


def scan_strings(src: str) -> list[str]:
    """Every string and template literal in JavaScript source; `${...}` inside a template becomes MARK."""
    out, i, n = [], 0, len(src)

    def template(i):                     # i is just after the opening backtick; returns (text, index after closing backtick)
        buf = []
        while i < n:
            c = src[i]
            if c == "\\":
                buf.append(src[i + 1] if src[i + 1] not in "nrt" else " ")
                i += 2
            elif c == "`":
                return "".join(buf), i + 1
            elif c == "$" and src[i + 1:i + 2] == "{":
                i = code(i + 2, stop_at_brace=True)
                buf.append(MARK)
            else:
                buf.append(c)
                i += 1
        return "".join(buf), i

    def code(i, stop_at_brace=False):    # scans code; collects literals; returns index after the matching "}" if asked
        depth, prev = 0, "\n"
        while i < n:
            c = src[i]
            if c in "\"'":
                j, buf = i + 1, []
                while j < n and src[j] != c:
                    if src[j] == "\\":
                        buf.append(src[j + 1] if src[j + 1] not in "nrt" else " ")
                        j += 2
                    else:
                        buf.append(src[j])
                        j += 1
                out.append("".join(buf))
                i, prev = j + 1, c
            elif c == "`":
                text, i = template(i + 1)
                out.append(text)
                prev = "`"
            elif c == "/" and src[i + 1:i + 2] == "/":
                i = src.find("\n", i)
                i = n if i < 0 else i
            elif c == "/" and src[i + 1:i + 2] == "*":
                j = src.find("*/", i + 2)
                i = n if j < 0 else j + 2
            elif c == "/" and prev in REGEX_BEFORE:          # a regular-expression literal
                j, in_class = i + 1, False
                while j < n and (src[j] != "/" or in_class):
                    if src[j] == "\\":
                        j += 1
                    elif src[j] == "[":
                        in_class = True
                    elif src[j] == "]":
                        in_class = False
                    elif src[j] == "\n":
                        break
                    j += 1
                i, prev = j + 1, "/"
            else:
                if stop_at_brace:
                    if c == "{":
                        depth += 1
                    elif c == "}":
                        if depth == 0:
                            return i + 1
                        depth -= 1
                if not c.isspace():
                    prev = c
                i += 1
        return i

    code(0)
    return out


ATTR = re.compile(r"""\b(?:aria-label|placeholder|title|alt)\s*=\s*(["'])(.*?)\1""", re.S)
TAG = re.compile(r"<[^<>]*>")
LETTERS = re.compile(r"[A-Za-z]{2,}")
SELECTOR = re.compile(r"^[#.\[]|^[a-z0-9_-]+$|^https?:|^data:|^\w+/\w+|[{};=]|^[a-z]+(-[a-z]+)+$")


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def number_marks(s: str) -> str:
    k = iter(range(100))
    return re.sub(MARK, lambda m: "{" + str(next(k)) + "}", s)


def is_text(s: str) -> bool:
    literal = re.sub(r"\{\d+\}", " ", s)
    words = LETTERS.findall(literal)
    return bool(words) and len("".join(words)) >= 2 and not SELECTOR.search(s.strip()) if " " not in s.strip() else bool(words)


def pieces(literal: str, is_template_or_html: bool) -> list[str]:
    """Readable parts of one source string."""
    got = []
    if "<" in literal and ">" in literal:
        for m in ATTR.finditer(literal):
            got.append(m.group(2))
        got += TAG.split(literal)
    elif is_template_or_html or " " in literal.strip() or re.fullmatch(r"[A-Z][a-z]+[.!?…]?", literal.strip()):
        got.append(literal)
    out = []
    for g in got:
        g = number_marks(norm(g))
        g = re.sub(r"^(?:\{\d+\}\s*)+$", "", g)
        if g and is_text(g) and len(g) <= 400:
            out.append(g)
    return out


def collect() -> dict:
    found: dict[str, set] = {}

    def add(s, where):
        found.setdefault(s, set()).add(where)

    for f in JS_FILES:
        p = APP / "js" / f
        if not p.exists():
            continue
        for lit in scan_strings(p.read_text(encoding="utf-8")):
            for s in pieces(lit, MARK in lit):
                add(s, f)
    page = (APP / "index.html").read_text(encoding="utf-8")
    page = re.sub(r"(?s)<!--.*?-->|<script.*?</script>|<head>.*?</head>", " ", page)
    for s in pieces(page, True):
        add(s, "index.html")
    # names that come from data files and are shown as interface text
    isced = json.loads((APP / "data" / "isced.json").read_text(encoding="utf-8"))
    for r in isced:
        for k in ("broad_name", "narrow_name", "detailed_name"):
            if r.get(k):
                add(norm(r[k]), "isced")
    cm = json.loads((APP / "data" / "curriculum_map.json").read_text(encoding="utf-8"))
    for t in (cm.get("topics") if isinstance(cm, dict) else cm) or []:
        if isinstance(t, dict) and t.get("topic"):
            add(norm(t["topic"]), "curriculum_map")
    # D61: dynamic labels built in code (aria-labels with a title appended) and names shown from data files
    for t in ("Next lesson: {0}", "Previous lesson: {0}", "Post-secondary", "Master's"):
        add(t, "dynamic")
    cl = APP / "data" / "curriculum_links.json"
    if cl.exists():
        for v in (json.loads(cl.read_text(encoding="utf-8")).get("curricula") or {}).values():
            if v and isinstance(v, list) and v[0]:
                add(norm(v[0]), "curriculum_links")
    for f in sorted((ROOT / "runs" / "translate").glob("*.json")):
        try:
            nm = json.loads(f.read_text(encoding="utf-8")).get("language")
        except ValueError:
            nm = None
        if nm:
            add(nm, "language_names")
    from .langcourse.concepts import UNITS                       # course unit titles (shown in the learner's "I speak" language)
    for u in UNITS:
        add(norm(u["title"] if isinstance(u, dict) else u[1]), "langcourse")
    return {k: sorted(v) for k, v in sorted(found.items())}


if __name__ == "__main__":
    c = collect()
    print(len(c), "interface strings")
    for k, v in list(c.items())[:400]:
        if "isced" not in v and "curriculum_map" not in v:
            print("  ", repr(k)[:110], v)
