# Vidya Open: starter lessons for every remaining UNESCO ISCED-F field (registry, pictures, explanations)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Registers the starter lessons from starters_a.py and starters_b.py so that all 80 fields have at least one lesson.
Pictures are original labelled diagrams (three steps or three parts) drawn by code from the lesson's own words."""
from __future__ import annotations

from .starters_a import A
from .starters_b import B

ROWS = A + B
AGES = {0: "3-5", 1: "6-11", 2: "11-14", 3: "14-18", 4: "16+", 6: "18+"}
NEW_PACKS = {
    "life": ("Early years and personal skills", ["0011", "0031"]),
    "teaching": ("Education and teaching", ["0111", "0112", "0113", "0114"]),
    "humanities": ("Design, crafts, beliefs and ideas", ["0211", "0212", "0214", "0221", "0223", "0232"]),
    "society": ("Society and information", ["0313", "0314", "0321", "0322"]),
    "business": ("Business and office skills", ["0411", "0413", "0414", "0415", "0416", "0417"]),
    "engineering": ("Engineering, making and building", ["0711", "0712", "0713", "0714", "0715", "0716", "0721", "0722", "0723", "0724", "0731", "0732"]),
    "farming": ("Farming, forests and animals", ["0811", "0812", "0821", "0831", "0841"]),
    "care": ("Health care and social care", ["0913", "0914", "0915", "0916", "0917", "0921", "0922", "0923"]),
    "services": ("Services, sport and safety", ["1011", "1012", "1014", "1031", "1032", "1041"]),
}
STARTER_EXPLAIN = {r[2]: (r[15], r[16]) for r in ROWS}
FLOWS = {r[2]: r[14] for r in ROWS}

C = {"b": "#1f4fa8", "o": "#e8892b", "g": "#1e9e6a", "r": "#c43d5b", "p": "#7a52c7", "y": "#ffc53d", "t": "#1a9bb0", "n": "#14306b", "k": "#5a6577"}


def _icon(name: str) -> str:
    """Small original pictograms on a 40x40 grid."""
    b, o, g, r, p, y, t, n, k = (C[x] for x in "bogrpytnk")
    I = {
        "sun": f'<circle cx="20" cy="20" r="9" fill="{y}"/>' + "".join(f'<line x1="20" y1="3" x2="20" y2="8" stroke="{o}" stroke-width="3" stroke-linecap="round" transform="rotate({a} 20 20)"/>' for a in range(0, 360, 45)),
        "drop": f'<path d="M20 4 C12 16 8 21 8 27 a12 12 0 0 0 24 0 C32 21 28 16 20 4z" fill="{t}"/>',
        "bowl": f'<path d="M5 18 h30 a15 15 0 0 1 -30 0z" fill="{o}"/><rect x="14" y="32" width="12" height="3" rx="1.5" fill="{n}"/><path d="M14 13 q2 -4 0 -8 M20 13 q2 -4 0 -8 M26 13 q2 -4 0 -8" stroke="{k}" stroke-width="2" fill="none" stroke-linecap="round"/>',
        "smile": f'<circle cx="20" cy="20" r="15" fill="{y}"/><circle cx="14" cy="16" r="2.2" fill="{n}"/><circle cx="26" cy="16" r="2.2" fill="{n}"/><path d="M12 23 q8 8 16 0" stroke="{n}" stroke-width="2.5" fill="none" stroke-linecap="round"/>',
        "heart": f'<path d="M20 34 C4 22 6 8 14 8 c3 0 5 2 6 4 c1 -2 3 -4 6 -4 c8 0 10 14 -6 26z" fill="{r}"/>',
        "person": f'<circle cx="20" cy="10" r="6" fill="{b}"/><path d="M8 36 c0 -12 5 -17 12 -17 s12 5 12 17z" fill="{b}"/>',
        "book": f'<path d="M4 9 q8 -4 16 0 q8 -4 16 0 v22 q-8 -4 -16 0 q-8 -4 -16 0z" fill="{p}"/><line x1="20" y1="9" x2="20" y2="31" stroke="#fff" stroke-width="2"/>',
        "gear": f'<circle cx="20" cy="20" r="11" fill="none" stroke="{k}" stroke-width="7" stroke-dasharray="5.2 3.4"/><circle cx="20" cy="20" r="8" fill="{k}"/><circle cx="20" cy="20" r="3.5" fill="#fff"/>',
        "star": f'<polygon points="20,3 24.7,14.5 37,15.5 27.6,23.6 30.6,35.7 20,29.2 9.4,35.7 12.4,23.6 3,15.5 15.3,14.5" fill="{y}" stroke="{o}" stroke-width="1.5"/>',
        "box": f'<rect x="6" y="12" width="28" height="22" rx="3" fill="{o}"/><path d="M6 12 l14 -7 l14 7" fill="none" stroke="{n}" stroke-width="2.5" stroke-linejoin="round"/><line x1="20" y1="12" x2="20" y2="34" stroke="#fff" stroke-width="2"/>',
        "chat": f'<path d="M5 8 h30 a3 3 0 0 1 3 3 v14 a3 3 0 0 1 -3 3 h-16 l-8 7 v-7 h-6 a3 3 0 0 1 -3 -3 v-14 a3 3 0 0 1 3 -3z" fill="{t}"/><circle cx="13" cy="18" r="2" fill="#fff"/><circle cx="20" cy="18" r="2" fill="#fff"/><circle cx="27" cy="18" r="2" fill="#fff"/>',
        "chart": f'<rect x="6" y="22" width="7" height="12" fill="{b}"/><rect x="16" y="14" width="7" height="20" fill="{g}"/><rect x="26" y="7" width="7" height="27" fill="{o}"/><line x1="3" y1="35" x2="37" y2="35" stroke="{n}" stroke-width="2"/>',
        "eye": f'<path d="M3 20 q17 -18 34 0 q-17 18 -34 0z" fill="#fff" stroke="{n}" stroke-width="2.5"/><circle cx="20" cy="20" r="7" fill="{b}"/><circle cx="20" cy="20" r="3" fill="{n}"/>',
        "bulb": f'<path d="M20 4 a11 11 0 0 1 7 19.5 v4.5 h-14 v-4.5 a11 11 0 0 1 7 -19.5z" fill="{y}" stroke="{o}" stroke-width="1.5"/><rect x="14" y="30" width="12" height="3" rx="1" fill="{k}"/><rect x="16" y="34" width="8" height="3" rx="1" fill="{k}"/>',
        "hand": f'<path d="M12 36 v-16 l-4 -6 a2.5 2.5 0 0 1 4 -3 l3 4 v-9 a2.3 2.3 0 0 1 4.6 0 v7 v-9 a2.3 2.3 0 0 1 4.6 0 v9 v-7 a2.3 2.3 0 0 1 4.6 0 v9 v-4 a2.2 2.2 0 0 1 4.4 0 v13 q0 12 -10 12z" fill="{o}"/>',
        "house": f'<polygon points="20,4 37,19 3,19" fill="{r}"/><rect x="8" y="19" width="24" height="17" fill="{o}"/><rect x="17" y="25" width="7" height="11" fill="{n}"/>',
        "scale": f'<line x1="20" y1="6" x2="20" y2="34" stroke="{n}" stroke-width="3"/><line x1="6" y1="11" x2="34" y2="11" stroke="{n}" stroke-width="3"/><path d="M1 22 h12 a6 6 0 0 1 -12 0z" fill="{b}"/><path d="M27 22 h12 a6 6 0 0 1 -12 0z" fill="{b}"/><line x1="7" y1="11" x2="7" y2="22" stroke="{k}" stroke-width="1.5"/><line x1="33" y1="11" x2="33" y2="22" stroke="{k}" stroke-width="1.5"/><rect x="12" y="33" width="16" height="3" fill="{n}"/>',
        "globe": f'<circle cx="20" cy="20" r="15" fill="{t}"/><ellipse cx="20" cy="20" rx="6.5" ry="15" fill="none" stroke="#fff" stroke-width="1.6"/><line x1="5" y1="20" x2="35" y2="20" stroke="#fff" stroke-width="1.6"/><path d="M8 12 q12 5 24 0 M8 28 q12 -5 24 0" fill="none" stroke="#fff" stroke-width="1.6"/>',
        "check": f'<circle cx="20" cy="20" r="15" fill="{g}"/><path d="M11 20 l6 7 l12 -13" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>',
        "coin": f'<circle cx="20" cy="20" r="15" fill="{y}" stroke="{o}" stroke-width="2.5"/><circle cx="20" cy="20" r="9" fill="none" stroke="{o}" stroke-width="2"/>',
        "minus": f'<rect x="5" y="16" width="30" height="8" rx="4" fill="{k}"/>',
        "tree": f'<rect x="17" y="24" width="6" height="13" fill="#8a5a2b"/><circle cx="20" cy="15" r="12" fill="{g}"/>',
        "leaf": f'<path d="M6 34 C4 14 16 4 36 4 C36 24 26 36 6 34z" fill="{g}"/><path d="M8 32 L30 10" stroke="#fff" stroke-width="2" stroke-linecap="round"/>',
        "tool": f'<rect x="17" y="14" width="6" height="24" rx="2" fill="#8a5a2b"/><rect x="7" y="4" width="26" height="11" rx="2" fill="{k}"/>',
        "bolt": f'<polygon points="23,2 7,23 18,23 15,38 33,15 21,15" fill="{y}" stroke="{o}" stroke-width="1.5" stroke-linejoin="round"/>',
        "shield": f'<path d="M20 3 l14 5 v10 c0 9 -6 15 -14 19 c-8 -4 -14 -10 -14 -19 v-10z" fill="{b}"/><path d="M13 19 l5 6 l9 -11" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>',
        "cross": f'<rect x="3" y="3" width="34" height="34" rx="6" fill="#fff" stroke="{r}" stroke-width="2"/><rect x="16" y="8" width="8" height="24" fill="{r}"/><rect x="8" y="16" width="24" height="8" fill="{r}"/>',
        "fish": f'<ellipse cx="18" cy="20" rx="13" ry="8" fill="{t}"/><polygon points="29,20 38,12 38,28" fill="{t}"/><circle cx="11" cy="18" r="1.8" fill="{n}"/>',
        "scissors": f'<circle cx="11" cy="30" r="5.5" fill="none" stroke="{r}" stroke-width="3"/><circle cx="29" cy="30" r="5.5" fill="none" stroke="{r}" stroke-width="3"/><line x1="14" y1="26" x2="30" y2="4" stroke="{k}" stroke-width="3.5" stroke-linecap="round"/><line x1="26" y1="26" x2="10" y2="4" stroke="{k}" stroke-width="3.5" stroke-linecap="round"/>',
        "flame": f'<path d="M20 3 c2 8 12 12 12 22 a12 12 0 0 1 -24 0 c0 -6 4 -9 5 -14 c3 2 4 4 4 7 c2 -4 3 -9 3 -15z" fill="{o}"/><path d="M20 20 c1 4 5 5 5 10 a5 5 0 0 1 -10 0 c0 -4 4 -5 5 -10z" fill="{y}"/>',
        "seed": f'<ellipse cx="20" cy="22" rx="9" ry="13" fill="#8a5a2b" transform="rotate(20 20 22)"/><path d="M20 12 q2 -8 9 -8" stroke="{g}" stroke-width="2.5" fill="none" stroke-linecap="round"/>',
    }
    return I[name]


def flow_picture(key: str, _svg, txt, arrow) -> str | None:
    """Three labelled cards. kind 'flow' joins them with arrows (a sequence); 'parts' shows them side by side."""
    spec = FLOWS.get(key)
    if not spec:
        return None
    kind, items, caption = spec
    body = ""
    for i, (icon, label) in enumerate(items):
        x = 6 + i * 112
        body += f'<rect x="{x}" y="8" width="100" height="98" rx="12" fill="#f4f7fc" stroke="#c9d3e6" stroke-width="1.5"/>'
        body += f'<g transform="translate({x + 24},16) scale(1.3)">{_icon(icon)}</g>'
        body += txt(x + 50, 94, label, 11, "#17202e", bold=True)
        if kind == "flow" and i < len(items) - 1:
            body += arrow(x + 101, 57, x + 111, 57)
    return _svg(336, 114, body, caption)


def register(SUBJECTS: dict, L) -> None:
    """Add the starter lessons to SUBJECTS (new packs, or appended to existing packs)."""
    for sid, (title, fields) in NEW_PACKS.items():
        SUBJECTS.setdefault(sid, dict(title=title, fields=list(fields), lessons=[]))
    for (pack, field, lid, title, level, b1, b2, eq, esteps, ea, facts, glossary, activity, mcq, _pic, _easy, _deep) in ROWS:
        subj = SUBJECTS[pack]
        if field not in subj["fields"]:
            subj["fields"].append(field)
        if any(l["id"] == lid for l in subj["lessons"]):
            continue
        q, correct, fi, wrongs = mcq
        subj["lessons"].append(L(lid, title, level, AGES[level], field, [], [b1, b2], {"q": eq, "steps": esteps, "a": ea}, facts,
                                 glossary, activity, [(q, correct, fi, wrongs)], lid))
