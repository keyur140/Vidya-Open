# Vidya Open: illustrations for every core-subject lesson (original SVG drawings, CC BY-SA 4.0)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
from __future__ import annotations

from xml.sax.saxutils import escape as xml_escape

import math

from ..maths.svg import PAL, _svg, objects

B, O, G, R, P, Y, T, N = "#1f4fa8", "#e8892b", "#1e9e6a", "#c43d5b", "#7a52c7", "#ffc53d", "#1a9bb0", "#14306b"


def txt(x, y, s, size=13, fill="#17202e", anchor="middle", bold=False):
    s = xml_escape(str(s))                                      # D59c: "&" in a label made the picture invalid (it never showed)
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{" font-weight=\"bold\"" if bold else ""}>{s}</text>'


def arrow(x1, y1, x2, y2, col="#5a6577"):
    a = math.atan2(y2 - y1, x2 - x1)
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="3"/>'
            f'<polygon points="{x2},{y2} {x2 - 9 * math.cos(a - .4):.1f},{y2 - 9 * math.sin(a - .4):.1f} {x2 - 9 * math.cos(a + .4):.1f},{y2 - 9 * math.sin(a + .4):.1f}" fill="{col}"/>')


def chip(x, y, w, h, label, fill, fc="#fff", size=13):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}"/>' + txt(x + w / 2, y + h / 2 + 5, label, size, fc, bold=True)


def P_alphabet():
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    b = "".join(chip(8 + (i % 9) * 36, 8 + (i // 9) * 40, 32, 34, c, R if c in "AEIOU" else B, size=16) for i, c in enumerate(letters))
    return _svg(336, 132, b + txt(168, 128, "vowels in red", 11, R), "the alphabet with vowels in red")


def P_phonics():
    b = chip(10, 30, 50, 44, "c", B, size=22) + chip(70, 30, 50, 44, "a", R, size=22) + chip(130, 30, 50, 44, "t", B, size=22)
    b += arrow(190, 52, 222, 52) + chip(230, 26, 90, 52, "cat", G, size=24)
    return _svg(330, 100, b, "the sounds c, a, t blend into cat")


def P_nouns_verbs():
    return _svg(330, 110, chip(10, 20, 150, 70, "NOUN", B, size=20) + txt(85, 106, "teacher · city · ball", 11)
                + chip(170, 20, 150, 70, "VERB", O, size=20) + txt(245, 106, "run · eat · think", 11), "nouns name things, verbs show actions")


def P_sentences():
    return _svg(330, 90, txt(165, 40, '<tspan fill="#c43d5b" font-weight="bold">T</tspan>he sun is hot<tspan fill="#c43d5b" font-weight="bold">.</tspan>', 26)
                + txt(70, 75, "capital letter", 11, R) + txt(260, 75, "full stop", 11, R), "a sentence with a capital letter and a full stop")


def P_adjectives():
    return _svg(330, 110, objects(1, "balls")[objects(1, "balls").index(">") + 1:-6].replace('translate(24,26)', 'translate(60,50) scale(1.8)')
                + txt(220, 45, '<tspan fill="#7a52c7" font-weight="bold">big purple</tspan> ball', 17) + txt(220, 80, 'rolls <tspan fill="#e8892b" font-weight="bold">slowly</tspan>', 17),
                "a big purple ball rolls slowly")


def P_paragraphs():
    b = ""
    for i, (lab, c) in enumerate([("Introduction", B), ("Body", G), ("Body", G), ("Conclusion", O)]):
        b += f'<rect x="20" y="{10 + i * 30}" width="290" height="24" rx="6" fill="{c}" opacity=".85"/>' + txt(165, 27 + i * 30, lab, 12, "#fff", bold=True)
    return _svg(330, 132, b, "the parts of an essay")


def P_living():
    plant = '<rect x="68" y="60" width="6" height="40" fill="#30a46c"/><ellipse cx="60" cy="62" rx="14" ry="7" fill="#30a46c"/><ellipse cx="84" cy="56" rx="14" ry="7" fill="#30a46c"/><circle cx="71" cy="42" r="12" fill="#ffd60a"/>'
    rock = '<path d="M210 100 Q205 70 235 62 Q270 55 285 80 Q295 100 210 100 Z" fill="#8b8d98"/>'
    return _svg(330, 130, plant + txt(72, 122, "living", 13, G, bold=True) + rock + txt(250, 122, "non-living", 13, "#5a6577", bold=True), "a living plant and a non-living rock")


def P_plant():
    b = ('<circle cx="290" cy="30" r="20" fill="#ffd60a"/>' + arrow(270, 40, 200, 70, "#e0a100")
         + '<rect x="157" y="80" width="8" height="70" fill="#30a46c"/><ellipse cx="135" cy="95" rx="28" ry="12" fill="#30a46c"/><ellipse cx="188" cy="85" rx="28" ry="12" fill="#30a46c"/>'
         + '<rect x="40" y="150" width="250" height="18" fill="#8b5a2b"/>' + arrow(110, 160, 150, 135, B) + txt(70, 145, "water", 11, B)
         + arrow(60, 60, 120, 85, "#5a6577") + txt(45, 55, "CO₂", 12) + arrow(200, 95, 260, 120, G) + txt(275, 135, "O₂", 12, G))
    return _svg(330, 175, b, "photosynthesis: sunlight, water and carbon dioxide in, oxygen out")


def P_water_cycle():
    b = ('<rect x="0" y="130" width="340" height="40" fill="#3e9fff"/>' + txt(60, 158, "sea", 12, "#fff") + '<circle cx="300" cy="30" r="18" fill="#ffd60a"/>'
         + '<ellipse cx="170" cy="35" rx="45" ry="18" fill="#cfd8e3"/><ellipse cx="200" cy="30" rx="35" ry="15" fill="#e3e8ef"/>'
         + arrow(70, 125, 120, 55, O) + txt(55, 90, "evaporation", 11, O) + txt(170, 72, "condensation", 11, N)
         + "".join(f'<line x1="{215 + k * 12}" y1="55" x2="{210 + k * 12}" y2="75" stroke="{B}" stroke-width="2"/>' for k in range(5))
         + txt(270, 95, "precipitation", 11, B) + arrow(250, 118, 200, 128, B))
    return _svg(340, 170, b, "the water cycle")


def P_states():
    b = ("".join(f'<rect x="{20 + (k % 3) * 14}" y="{40 + (k // 3) * 14}" width="12" height="12" fill="{B}"/>' for k in range(9)) + txt(42, 110, "solid", 12, bold=True)
         + '<path d="M120 60 h70 v40 h-70 z" fill="#d6e8ff"/>' + "".join(f'<circle cx="{130 + (k % 4) * 15}" cy="{75 + (k // 4) * 12}" r="5" fill="{B}"/>' for k in range(8)) + txt(155, 125, "liquid", 12, bold=True)
         + "".join(f'<circle cx="{235 + (k * 37) % 70}" cy="{35 + (k * 23) % 70}" r="5" fill="{B}"/>' for k in range(8)) + txt(270, 125, "gas", 12, bold=True))
    return _svg(330, 135, b, "particles in a solid, a liquid and a gas")


def P_solar_system():
    sizes = [3, 5, 5, 4, 14, 12, 8, 8]
    cols = ["#9b8f86", "#e8c27a", "#3e9fff", "#d15a3a", "#d9a066", "#e6cf8f", "#8fd3e8", "#3a6fd8"]
    names = ["Mercury", "Venus", "Earth", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune"]
    b = '<circle cx="0" cy="70" r="40" fill="#ffd60a"/>'
    x = 52
    for s, c, nme in zip(sizes, cols, names):
        b += f'<circle cx="{x}" cy="70" r="{s}" fill="{c}"/>' + txt(x, 70 + s + 14 if nme not in ("Venus", "Mars", "Uranus") else 70 - s - 6, nme, 9)
        x += 2 * s + 22
    return _svg(x + 10, 120, b, "the Sun and the eight planets in order")


def P_atom():
    b = "".join(f'<ellipse cx="160" cy="75" rx="90" ry="28" fill="none" stroke="#9aa3b2" stroke-width="2" transform="rotate({a} 160 75)"/>' for a in (0, 60, 120))
    b += '<circle cx="152" cy="72" r="9" fill="#c43d5b"/><circle cx="168" cy="72" r="9" fill="#5a6577"/><circle cx="160" cy="84" r="9" fill="#c43d5b"/>'
    b += '<circle cx="250" cy="75" r="6" fill="#3e9fff"/><circle cx="115" cy="35" r="6" fill="#3e9fff"/>'
    b += txt(160, 145, "nucleus: protons (red) + neutrons (grey) · electrons (blue)", 11)
    return _svg(320, 152, b, "an atom with a nucleus and electrons")


def P_food_chain():
    b = chip(5, 40, 70, 40, "grass", G) + arrow(78, 60, 98, 60) + chip(100, 40, 70, 40, "rabbit", O) + arrow(173, 60, 193, 60) + chip(195, 40, 60, 40, "fox", R)
    b += arrow(258, 60, 270, 60) + chip(272, 40, 55, 40, "fungi", P, size=11) + txt(40, 100, "producer", 10) + txt(135, 100, "herbivore", 10) + txt(225, 100, "carnivore", 10) + txt(300, 100, "decomposer", 10)
    return _svg(332, 112, b, "a food chain from grass to rabbit to fox")


def P_forces():
    b = '<rect x="120" y="50" width="80" height="50" rx="6" fill="#ffd6a5"/>' + '<line x1="20" y1="100" x2="320" y2="100" stroke="#5a6577" stroke-width="3"/>'
    b += arrow(60, 75, 118, 75, B) + txt(70, 65, "push", 12, B) + arrow(260, 75, 202, 75, R) + txt(250, 65, "friction", 12, R) + arrow(160, 102, 160, 140, G) + txt(195, 135, "gravity", 12, G)
    return _svg(330, 150, b, "a box with push, friction and gravity forces")


def P_handwashing():
    steps = ["wet", "soap", "scrub 20 s", "rinse", "dry"]
    b = "".join(chip(4 + i * 66, 30, 60, 46, s, [B, P, O, T, G][i], size=11) + (arrow(64 + i * 66, 53, 70 + i * 66, 53) if i < 4 else "") for i, s in enumerate(steps))
    return _svg(336, 100, b, "five steps of handwashing")


def P_plate():
    b = '<circle cx="110" cy="80" r="70" fill="#fff" stroke="#9aa3b2" stroke-width="3"/>'
    parts = [(0, 140, G, "vegetables & fruit"), (140, 250, O, "carbohydrates"), (250, 360, R, "protein")]
    for a0, a1, c, lab in parts:
        r0, r1 = math.radians(a0 - 90), math.radians(a1 - 90)
        big = 1 if a1 - a0 > 180 else 0
        b += f'<path d="M110 80 L{110 + 64 * math.cos(r0):.1f} {80 + 64 * math.sin(r0):.1f} A64 64 0 {big} 1 {110 + 64 * math.cos(r1):.1f} {80 + 64 * math.sin(r1):.1f} Z" fill="{c}" opacity=".85"/>'
    b += txt(260, 55, "vegetables & fruit", 12, G) + txt(260, 85, "carbohydrates", 12, O) + txt(260, 115, "protein", 12, R) + '<rect x="200" y="125" width="18" height="30" rx="4" fill="#9ed2ff"/>' + txt(260, 145, "water", 12, B)
    return _svg(330, 162, b, "a healthy plate")


def P_tooth():
    b = '<path d="M120 20 Q160 5 200 20 Q215 70 195 130 Q185 150 178 120 Q170 90 160 90 Q150 90 142 120 Q135 150 125 130 Q105 70 120 20 Z" fill="#fff" stroke="#5a6577" stroke-width="3"/>'
    b += '<circle cx="145" cy="45" r="4" fill="#1a1a2e"/><circle cx="175" cy="45" r="4" fill="#1a1a2e"/><path d="M148 60 q12 10 24 0" stroke="#1a1a2e" stroke-width="3" fill="none"/>'
    b += '<rect x="230" y="40" width="80" height="12" rx="6" fill="#3e9fff" transform="rotate(-25 270 46)"/>' + txt(270, 110, "brush twice a day", 12, B)
    return _svg(330, 152, b, "a happy tooth and a toothbrush")


def P_heart():
    b = '<path d="M160 140 C60 80 80 10 160 50 C240 10 260 80 160 140 Z" fill="#e5484d"/>'
    b += arrow(160, 50, 160, 10, R) + txt(200, 20, "arteries: away", 11, R) + arrow(60, 40, 110, 60, B) + txt(50, 30, "veins: back", 11, B) + txt(160, 100, "4 chambers", 13, "#fff", bold=True)
    return _svg(320, 150, b, "the heart pumping blood")


def P_first_aid():
    b = '<rect x="110" y="20" width="110" height="110" rx="16" fill="#fff" stroke="#c43d5b" stroke-width="4"/><rect x="152" y="38" width="26" height="74" fill="#c43d5b"/><rect x="128" y="62" width="74" height="26" fill="#c43d5b"/>'
    b += txt(60, 75, "safe first", 12, N, bold=True) + txt(275, 60, "burn: cool", 12, B) + txt(275, 78, "running water", 12, B) + txt(275, 105, "bleeding: press", 12, R)
    return _svg(340, 145, b, "a first aid kit")


def P_microbes():
    b = '<ellipse cx="80" cy="70" rx="40" ry="18" fill="#30a46c"/>' + "".join(f'<line x1="{45 + k * 14}" y1="88" x2="{42 + k * 14}" y2="100" stroke="#30a46c" stroke-width="2"/>' for k in range(6)) + txt(80, 125, "bacterium", 12)
    b += '<circle cx="240" cy="70" r="25" fill="#c43d5b"/>' + "".join(f'<line x1="{240 + 25 * math.cos(math.radians(a)):.1f}" y1="{70 + 25 * math.sin(math.radians(a)):.1f}" x2="{240 + 35 * math.cos(math.radians(a)):.1f}" y2="{70 + 35 * math.sin(math.radians(a)):.1f}" stroke="#c43d5b" stroke-width="3"/>' for a in range(0, 360, 40)) + txt(240, 125, "virus", 12)
    return _svg(320, 135, b, "a bacterium and a virus (not to scale)")


def P_timeline():
    ev = [(30, "3000 BCE"), (110, "0"), (190, "1440 CE"), (270, "2000 CE")]
    b = '<line x1="15" y1="60" x2="310" y2="60" stroke="#14306b" stroke-width="4"/>' + arrow(300, 60, 318, 60, N)
    b += "".join(f'<circle cx="{x}" cy="60" r="8" fill="{PAL[i]}"/>' + txt(x, 90, lab, 11) for i, (x, lab) in enumerate(ev))
    return _svg(325, 105, b, "a timeline")


def P_pyramid():
    b = '<circle cx="270" cy="30" r="18" fill="#ffd60a"/><polygon points="40,130 130,30 220,130" fill="#e3b773" stroke="#b5894a" stroke-width="2"/>'
    b += '<polygon points="160,130 220,70 280,130" fill="#d9a85f"/><path d="M0 132 Q80 125 160 135 T330 132 V150 H0 Z" fill="#3e9fff"/>' + txt(60, 147, "the Nile", 11, "#fff")
    return _svg(330, 150, b, "pyramids by the Nile")


def P_printing():
    b = '<rect x="90" y="20" width="150" height="20" fill="#8b5a2b"/><rect x="155" y="40" width="20" height="40" fill="#5a6577"/><rect x="100" y="80" width="130" height="14" fill="#1a1a2e"/>'
    b += '<rect x="95" y="94" width="140" height="40" fill="#fff" stroke="#9aa3b2"/>' + txt(165, 120, "A B C", 16, bold=True) + txt(165, 150, "movable type, around 1440", 11)
    return _svg(330, 158, b, "a printing press")


def P_factory():
    b = '<rect x="40" y="70" width="220" height="70" fill="#9aa3b2"/><polygon points="40,70 90,45 90,70 140,45 140,70 190,45 190,70" fill="#7b8494"/>'
    b += '<rect x="215" y="20" width="22" height="50" fill="#5a6577"/>' + "".join(f'<circle cx="{232 + k * 14}" cy="{12 - k * 4}" r="{8 + k * 2}" fill="#cfd8e3"/>' for k in range(3))
    b += "".join(f'<rect x="{60 + k * 45}" y="95" width="22" height="18" fill="#ffd60a"/>' for k in range(4)) + txt(150, 160, "steam-powered factory", 11)
    return _svg(320, 168, b, "a steam-powered factory")


def P_globe_peace():
    b = '<circle cx="110" cy="80" r="60" fill="#3e9fff"/><path d="M80 40 q20 10 30 30 q-20 20 -40 5 z M120 90 q25 -5 35 15 q-10 20 -35 10 z" fill="#30a46c"/>'
    b += '<path d="M190 40 q60 -20 100 30 q-40 10 -60 -5 q-10 25 -40 25 z" fill="#fff" stroke="#9aa3b2"/>' + txt(240, 120, "1945: United Nations", 12, B, bold=True)
    return _svg(330, 150, b, "the globe and the founding of the United Nations")


def P_continents():
    blobs = [("N. America", 40, 40, R), ("S. America", 80, 100, O), ("Europe", 160, 32, P), ("Africa", 165, 85, Y), ("Asia", 240, 45, G), ("Australia", 270, 115, T), ("Antarctica", 160, 150, "#cfd8e3")]
    b = '<rect width="330" height="170" fill="#bfe0ff"/>' + txt(120, 80, "Atlantic", 10, B) + txt(305, 80, "Pacific", 10, B)
    b += "".join(f'<ellipse cx="{x}" cy="{y}" rx="{30 if n != "Asia" else 45}" ry="{18 if n != "Antarctica" else 10}" fill="{c}"/>' + txt(x, y + 4, n, 9, "#17202e", bold=True) for n, x, y, c in blobs)
    return _svg(330, 170, b, "a simple map of the seven continents (not to scale)")


def P_map():
    b = '<rect x="10" y="10" width="220" height="140" fill="#f2f7e8" stroke="#9aa3b2"/><path d="M10 100 Q80 80 120 110 T230 90" stroke="#3e9fff" stroke-width="6" fill="none"/>'
    b += '<rect x="60" y="30" width="18" height="14" fill="#c43d5b"/><circle cx="160" cy="45" r="8" fill="#30a46c"/>'
    b += '<rect x="240" y="10" width="85" height="80" fill="#fff" stroke="#9aa3b2"/>' + txt(282, 26, "KEY", 11, bold=True) + '<rect x="248" y="34" width="12" height="10" fill="#c43d5b"/>' + txt(295, 44, "house", 10) + '<circle cx="254" cy="58" r="6" fill="#30a46c"/>' + txt(295, 62, "tree", 10) + '<line x1="246" y1="78" x2="262" y2="78" stroke="#3e9fff" stroke-width="5"/>' + txt(295, 82, "river", 10)
    b += txt(282, 120, "N", 14, bold=True) + arrow(282, 145, 282, 125, N)
    return _svg(330, 160, b, "a map with a key and a compass arrow")


def P_globe_lines():
    b = '<circle cx="120" cy="80" r="70" fill="#bfe0ff" stroke="#1f4fa8" stroke-width="2"/>' + '<line x1="50" y1="80" x2="190" y2="80" stroke="#c43d5b" stroke-width="3"/>'
    b += "".join(f'<ellipse cx="120" cy="80" rx="{r}" ry="70" fill="none" stroke="#7a52c7" stroke-width="1.5"/>' for r in (25, 50))
    b += '<line x1="120" y1="10" x2="120" y2="150" stroke="#e8892b" stroke-width="3"/>' + txt(260, 84, "equator: 0° latitude", 11, R) + txt(260, 40, "Prime Meridian:", 11, O) + txt(260, 56, "0° longitude", 11, O)
    return _svg(340, 160, b, "the equator and the Prime Meridian on a globe")


def P_weather():
    b = '<circle cx="50" cy="45" r="22" fill="#ffd60a"/>' + '<ellipse cx="150" cy="45" rx="35" ry="16" fill="#cfd8e3"/>' + "".join(f'<line x1="{135 + k * 10}" y1="62" x2="{131 + k * 10}" y2="78" stroke="#3e9fff" stroke-width="2"/>' for k in range(4))
    b += '<rect x="245" y="20" width="14" height="80" rx="7" fill="#fff" stroke="#5a6577" stroke-width="2"/><rect x="249" y="55" width="6" height="40" fill="#c43d5b"/><circle cx="252" cy="104" r="11" fill="#c43d5b"/>'
    b += txt(50, 120, "sunny", 11) + txt(150, 120, "rain", 11) + txt(252, 135, "thermometer", 11)
    return _svg(320, 145, b, "weather symbols and a thermometer")


def P_volcano():
    b = '<polygon points="40,150 140,40 180,40 280,150" fill="#8b5a2b"/><path d="M140 40 Q160 0 180 40 Z" fill="#e5484d"/>'
    b += '<path d="M150 42 Q140 90 120 150 L135 150 Q150 95 162 45 Z" fill="#f76b15"/>' + '<rect x="0" y="150" width="320" height="22" fill="#5a4630"/>' + '<ellipse cx="160" cy="165" rx="40" ry="6" fill="#f76b15"/>'
    b += txt(260, 100, "lava (surface)", 11, R) + txt(260, 166, "magma (underground)", 11, "#fff")
    return _svg(330, 175, b, "a volcano with lava and magma")


def P_scales():
    b = '<rect x="155" y="30" width="10" height="110" fill="#5a6577"/><rect x="110" y="140" width="100" height="10" fill="#5a6577"/><line x1="70" y1="40" x2="250" y2="40" stroke="#5a6577" stroke-width="5"/>'
    b += '<path d="M40 90 Q70 110 100 90 Z" fill="#ffc53d"/><path d="M220 90 Q250 110 280 90 Z" fill="#ffc53d"/>' + '<line x1="70" y1="40" x2="45" y2="90" stroke="#5a6577"/><line x1="70" y1="40" x2="95" y2="90" stroke="#5a6577"/><line x1="250" y1="40" x2="225" y2="90" stroke="#5a6577"/><line x1="250" y1="40" x2="275" y2="90" stroke="#5a6577"/>'
    return _svg(320, 155, b + txt(160, 20, "fairness and justice", 12, N, bold=True), "the scales of justice")


def P_rights():
    items = ["life", "education", "expression", "equality"]
    b = "".join(chip(10 + (i % 2) * 160, 15 + (i // 2) * 55, 150, 45, it, [B, G, O, P][i]) for i, it in enumerate(items))
    return _svg(330, 125, b, "some human rights")


def P_ballot():
    b = '<rect x="90" y="60" width="140" height="90" rx="6" fill="#3e9fff"/><rect x="130" y="58" width="60" height="6" fill="#14306b"/>'
    b += '<rect x="138" y="15" width="44" height="55" fill="#fff" stroke="#9aa3b2" transform="rotate(-8 160 40)"/>' + '<path d="M148 38 l8 8 l16 -18" stroke="#1e9e6a" stroke-width="4" fill="none"/>' + txt(160, 115, "VOTE", 18, "#fff", bold=True)
    return _svg(320, 158, b, "a ballot box")


def P_contract():
    b = '<rect x="80" y="10" width="160" height="140" fill="#fff" stroke="#9aa3b2" stroke-width="2"/>' + txt(160, 35, "CONTRACT", 14, N, bold=True)
    b += "".join(f'<line x1="98" y1="{55 + k * 14}" x2="222" y2="{55 + k * 14}" stroke="#cfd8e3" stroke-width="3"/>' for k in range(4))
    b += '<path d="M100 130 q10 -15 20 0 t20 0" stroke="#1f4fa8" stroke-width="2" fill="none"/><path d="M175 130 q10 -15 20 0 t20 0" stroke="#c43d5b" stroke-width="2" fill="none"/>' + txt(270, 70, "offer", 12, B) + txt(270, 95, "+ acceptance", 12, R)
    return _svg(330, 158, b, "a contract with two signatures")


def P_computer():
    b = '<rect x="90" y="15" width="150" height="95" rx="8" fill="#14306b"/><rect x="100" y="25" width="130" height="75" fill="#bfe0ff"/><rect x="150" y="110" width="30" height="15" fill="#5a6577"/>'
    b += '<rect x="80" y="130" width="170" height="20" rx="4" fill="#9aa3b2"/>' + '<ellipse cx="275" cy="140" rx="12" ry="16" fill="#9aa3b2"/>' + txt(165, 68, "output", 13, N, bold=True) + txt(40, 145, "input", 12, B, bold=True)
    return _svg(320, 160, b, "a computer with input and output devices")


def P_algorithm():
    b = chip(110, 5, 110, 32, "start", G) + arrow(165, 38, 165, 52) + chip(90, 55, 150, 32, "boil water", B) + arrow(165, 88, 165, 102) + chip(90, 105, 150, 32, "add tea bag", B)
    b += arrow(165, 138, 165, 152) + chip(110, 155, 110, 32, "pour", O)
    return _svg(330, 192, b, "an algorithm as a flowchart")


def P_binary():
    b = "".join(chip(20 + i * 75, 30, 65, 50, d, B if d == "1" else "#9aa3b2", size=26) + txt(52 + i * 75, 100, str(2 ** (3 - i)), 12) for i, d in enumerate("0101"))
    return _svg(330, 140, b + txt(165, 130, "0101 = 4 + 1 = 5", 14, N, bold=True), "binary 0101 equals 5")


def P_lock():
    b = '<path d="M130 70 v-25 a30 30 0 0 1 60 0 v25" stroke="#5a6577" stroke-width="10" fill="none"/><rect x="110" y="70" width="100" height="75" rx="10" fill="#ffc53d"/><circle cx="160" cy="100" r="9" fill="#5a3e00"/><rect x="156" y="104" width="8" height="20" fill="#5a3e00"/>'
    return _svg(320, 155, b + txt(260, 95, "strong, unique", 12, G) + txt(260, 112, "passwords", 12, G), "a padlock for online safety")


def P_code():
    lines = ['<tspan fill="#c43d5b">for</tspan> i <tspan fill="#c43d5b">in</tspan> range(4):', '    move_forward()', '    turn_right()', '<tspan fill="#7a52c7">print</tspan>(<tspan fill="#1e9e6a">"Done!"</tspan>)']
    b = '<rect x="10" y="10" width="310" height="120" rx="10" fill="#14306b"/>' + "".join(f'<text x="24" y="{38 + k * 24}" font-size="14" fill="#e3e8ef" xml:space="preserve">{l}</text>' for k, l in enumerate(lines))
    return _svg(330, 140, b, "a short program with a loop")


def P_colour_wheel():
    cols = ["#e5484d", "#f76b15", "#ffd60a", "#30a46c", "#3e9fff", "#8e4ec6"]
    b = ""
    for i, c in enumerate(cols):
        a0, a1 = math.radians(i * 60 - 90), math.radians(i * 60 - 30)
        b += f'<path d="M110 80 L{110 + 65 * math.cos(a0):.1f} {80 + 65 * math.sin(a0):.1f} A65 65 0 0 1 {110 + 65 * math.cos(a1):.1f} {80 + 65 * math.sin(a1):.1f} Z" fill="{c}"/>'
    return _svg(330, 160, b + txt(255, 60, "red + yellow = orange", 11) + txt(255, 85, "yellow + blue = green", 11) + txt(255, 110, "blue + red = purple", 11), "a colour wheel")


def P_drum():
    b = '<ellipse cx="120" cy="60" rx="70" ry="20" fill="#ffd6a5" stroke="#8b5a2b" stroke-width="3"/><path d="M50 60 v55 a70 20 0 0 0 140 0 v-55" fill="#e5484d"/>'
    b += '<line x1="200" y1="20" x2="150" y2="55" stroke="#8b5a2b" stroke-width="6" stroke-linecap="round"/>' + "".join(f'<circle cx="{240 + k * 20}" cy="{60}" r="6" fill="{B}"/>' for k in range(4)) + txt(270, 90, "beat beat beat beat", 10)
    return _svg(330, 150, b, "a drum keeping the beat")


def P_staff():
    b = "".join(f'<line x1="10" y1="{30 + k * 14}" x2="320" y2="{30 + k * 14}" stroke="#333" stroke-width="1.5"/>' for k in range(5))
    b += '<ellipse cx="80" cy="72" rx="10" ry="7" fill="none" stroke="#000" stroke-width="2.5"/>' + txt(80, 118, "whole: 4", 11)
    b += '<ellipse cx="160" cy="65" rx="9" ry="6.5" fill="none" stroke="#000" stroke-width="2.5"/><line x1="169" y1="65" x2="169" y2="25" stroke="#000" stroke-width="2"/>' + txt(160, 118, "half: 2", 11)
    b += '<ellipse cx="240" cy="58" rx="9" ry="6.5" fill="#000"/><line x1="249" y1="58" x2="249" y2="18" stroke="#000" stroke-width="2"/>' + txt(240, 118, "quarter: 1", 11)
    return _svg(330, 128, b, "a staff with whole, half and quarter notes")


def P_perspective():
    b = '<rect width="330" height="80" fill="#bfe0ff"/><rect y="80" width="330" height="80" fill="#cfe8c4"/><line x1="0" y1="80" x2="330" y2="80" stroke="#5a6577"/>'
    b += '<polygon points="120,160 210,160 168,80 162,80" fill="#9aa3b2"/>' + '<circle cx="165" cy="80" r="4" fill="#c43d5b"/>'
    for k, (x, y, h) in enumerate([(95, 158, 48), (125, 125, 30), (143, 104, 18), (153, 92, 10)]):
        b += f'<rect x="{x - h * .08:.1f}" y="{y - h * .45:.1f}" width="{h * .16:.1f}" height="{h * .45:.1f}" fill="#8b5a2b"/><circle cx="{x}" cy="{y - h * .6:.1f}" r="{h * .3:.1f}" fill="#30a46c"/>'
        b += f'<rect x="{330 - x - h * .08:.1f}" y="{y - h * .45:.1f}" width="{h * .16:.1f}" height="{h * .45:.1f}" fill="#8b5a2b"/><circle cx="{330 - x}" cy="{y - h * .6:.1f}" r="{h * .3:.1f}" fill="#30a46c"/>'
    return _svg(330, 160, b + txt(250, 70, "vanishing point", 11, R), "a road in perspective")


def P_needs_wants():
    return _svg(330, 120, chip(10, 15, 150, 90, "", G) + txt(85, 45, "NEEDS", 16, "#fff", bold=True) + txt(85, 70, "food · water", 11, "#fff") + txt(85, 88, "shelter · clothes", 11, "#fff")
                + chip(170, 15, 150, 90, "", O) + txt(245, 45, "WANTS", 16, "#fff", bold=True) + txt(245, 70, "toys · games", 11, "#fff") + txt(245, 88, "sweets", 11, "#fff"), "needs and wants")


def P_budget():
    b = '<rect x="30" y="20" width="80" height="120" fill="#1e9e6a"/>' + txt(70, 155, "income 500", 11) + '<rect x="140" y="36" width="80" height="104" fill="#c43d5b"/>' + txt(180, 155, "expenses 420", 11)
    b += '<rect x="250" y="117" width="60" height="23" fill="#ffc53d"/>' + txt(280, 155, "saved 80", 11)
    return _svg(330, 162, b, "a budget: income, expenses and savings")


def P_coins_growth():
    vals = [100, 110, 121, 133.1]
    b = "".join(f'<rect x="{40 + i * 70}" y="{150 - v}" width="45" height="{v}" fill="{Y}" stroke="#e0a100"/>' + txt(62 + i * 70, 165, f"year {i}", 10) + txt(62 + i * 70, 145 - v, f"{v:g}", 11) for i, v in enumerate(vals))
    return _svg(330, 172, b, "savings growing with 10% compound interest")


PICTURES = {k[2:]: v for k, v in globals().items() if k.startswith("P_")}


def picture(key: str) -> str | None:
    f = PICTURES.get(key)
    if f:
        return f()
    from .starters import flow_picture
    return flow_picture(key, _svg, txt, arrow)          # starter lessons: a labelled three-card diagram
