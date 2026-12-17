# Vidya Open: deterministic SVG pictures for early-years and visual items
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Small, accessible SVGs (each has a <title> so screen readers can describe it)."""
from __future__ import annotations

import math
from xml.sax.saxutils import escape as xml_escape

PAL = ["#2f6fdf", "#e0752d", "#2a9d6f", "#c43d5b", "#7a52c7"]


def _svg(w, h, body, title):
    title = xml_escape(str(title), {'"': "&quot;"})
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{title}"><title>{title}</title>{body}</svg>')


def dots(n, color=0, label=None):
    cols = 5
    rows = max(1, math.ceil(n / cols))
    body = "".join(
        f'<circle cx="{20 + (i % cols) * 36}" cy="{20 + (i // cols) * 36}" r="13" fill="{PAL[color % 5]}"/>'
        for i in range(n))
    return _svg(cols * 36 + 4, rows * 36 + 4, body, label or f"{n} dots")


def two_groups(a, b):
    def g(n, x0, c):
        return "".join(f'<circle cx="{x0 + (i % 3) * 30}" cy="{22 + (i // 3) * 30}" r="11" fill="{PAL[c]}"/>' for i in range(n))
    rows = max(math.ceil(a / 3), math.ceil(b / 3), 1)
    body = (g(a, 20, 0) + f'<text x="45" y="{rows * 30 + 32}" font-size="18" text-anchor="middle">A</text>'
            + f'<line x1="110" y1="0" x2="110" y2="{rows * 30 + 40}" stroke="#999"/>'
            + g(b, 135, 1) + f'<text x="165" y="{rows * 30 + 32}" font-size="18" text-anchor="middle">B</text>')
    return _svg(220, rows * 30 + 42, body, f"Group A has {a}, group B has {b}")


def shape(kind, color=2, scale=1.0):
    c = PAL[color % 5]
    if kind == "circle":
        body = f'<circle cx="60" cy="60" r="45" fill="{c}"/>'
    elif kind == "triangle":
        body = f'<polygon points="60,12 110,105 10,105" fill="{c}"/>'
    elif kind == "square":
        body = f'<rect x="15" y="15" width="90" height="90" fill="{c}"/>'
    else:  # rectangle
        body = f'<rect x="5" y="30" width="110" height="60" fill="{c}"/>'
    body = f'<g transform="translate({60 - 60 * scale:.1f},{60 - 60 * scale:.1f}) scale({scale})">{body}</g>'
    return _svg(120, 120, body, "a shape")  # title deliberately does not give the answer


def fraction_bar(num, den):
    w = 300 / den
    body = "".join(f'<rect x="{i * w:.2f}" y="5" width="{w:.2f}" height="50" fill="{PAL[0] if i < num else "#fff"}" '
                   f'stroke="#333" stroke-width="2"/>' for i in range(den))
    return _svg(302, 60, body, f"a bar split into {den} equal parts with some shaded")


def clock(h, m):
    cx = cy = 80
    marks = "".join(
        f'<text x="{cx + 60 * math.sin(math.radians(30 * k)):.1f}" y="{cy - 60 * math.cos(math.radians(30 * k)) + 6:.1f}" '
        f'font-size="15" text-anchor="middle">{k}</text>' for k in range(1, 13))
    ha = math.radians(30 * (h % 12) + 0.5 * m)
    ma = math.radians(6 * m)
    body = (f'<circle cx="{cx}" cy="{cy}" r="75" fill="#fff" stroke="#333" stroke-width="3"/>{marks}'
            f'<line x1="{cx}" y1="{cy}" x2="{cx + 38 * math.sin(ha):.1f}" y2="{cy - 38 * math.cos(ha):.1f}" stroke="#333" stroke-width="6" stroke-linecap="round"/>'
            f'<line x1="{cx}" y1="{cy}" x2="{cx + 58 * math.sin(ma):.1f}" y2="{cy - 58 * math.cos(ma):.1f}" stroke="{PAL[3]}" stroke-width="3" stroke-linecap="round"/>'
            f'<circle cx="{cx}" cy="{cy}" r="4"/>')
    return _svg(160, 160, body, "a clock face")


def bar_chart(labels, values):
    top = max(values)
    n = len(values)
    bw = 50
    body = []
    for k in range(0, top + 1):
        y = 170 - k * (150 / top)
        body.append(f'<line x1="30" y1="{y:.1f}" x2="{40 + n * (bw + 15)}" y2="{y:.1f}" stroke="#ddd"/>'
                    f'<text x="24" y="{y + 4:.1f}" font-size="11" text-anchor="end">{k}</text>')
    for i, (lab, v) in enumerate(zip(labels, values)):
        x = 40 + i * (bw + 15)
        hgt = v * (150 / top)
        body.append(f'<rect x="{x}" y="{170 - hgt:.1f}" width="{bw}" height="{hgt:.1f}" fill="{PAL[i % 5]}"/>'
                    f'<text x="{x + bw / 2}" y="188" font-size="12" text-anchor="middle">{lab}</text>')
    return _svg(50 + n * (bw + 15), 195, "".join(body), "a bar chart of " + ", ".join(labels))


# ============================================================ cartoon objects for young learners (original designs)
def _apple(x, y, s=1.0):
    return (f'<g class="obj" transform="translate({x},{y}) scale({s})"><circle cx="0" cy="4" r="14" fill="#e5484d"/>'
            f'<circle cx="-5" cy="-1" r="4" fill="#ff8a8f" opacity=".7"/><rect x="-1.5" y="-16" width="3" height="8" fill="#6b4226"/>'
            f'<ellipse cx="6" cy="-12" rx="6" ry="3" fill="#30a46c" transform="rotate(-25 6 -12)"/></g>')


def _star(x, y, s=1.0):
    pts = " ".join(f"{x + s * 15 * math.cos(math.radians(-90 + 36 * k)) * (1 if k % 2 == 0 else .45):.1f},"
                   f"{y + s * 15 * math.sin(math.radians(-90 + 36 * k)) * (1 if k % 2 == 0 else .45):.1f}" for k in range(10))
    return f'<g class="obj"><polygon points="{pts}" fill="#ffc53d" stroke="#e0a100" stroke-width="1.5"/><circle cx="{x - 4 * s}" cy="{y - 1}" r="1.6" fill="#5a3e00"/><circle cx="{x + 4 * s}" cy="{y - 1}" r="1.6" fill="#5a3e00"/></g>'


def _fish(x, y, s=1.0):
    return (f'<g class="obj" transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="0" rx="15" ry="9" fill="#3e9fff"/>'
            f'<polygon points="12,0 22,-8 22,8" fill="#3e9fff"/><circle cx="-7" cy="-2" r="2.5" fill="#fff"/><circle cx="-7" cy="-2" r="1.2" fill="#123"/></g>')


def _ball(x, y, s=1.0):
    return (f'<g class="obj" transform="translate({x},{y}) scale({s})"><circle r="14" fill="#8e4ec6"/>'
            f'<path d="M-14 0 A14 14 0 0 0 14 0" fill="none" stroke="#fff" stroke-width="3"/><circle cx="-5" cy="-6" r="3" fill="#fff" opacity=".5"/></g>')


def _flower(x, y, s=1.0):
    petals = "".join(f'<circle cx="{8 * math.cos(math.radians(a)):.1f}" cy="{8 * math.sin(math.radians(a)):.1f}" r="6" fill="#f76b15"/>' for a in range(0, 360, 60))
    return f'<g class="obj" transform="translate({x},{y}) scale({s})">{petals}<circle r="5.5" fill="#ffd60a"/></g>'


OBJECTS = {"apples": _apple, "stars": _star, "fish": _fish, "balls": _ball, "flowers": _flower}


def objects(n, kind="apples", crossed=0, label=None, cols=5):
    """n cartoon objects in rows of `cols`; the last `crossed` are crossed out (for taking away)."""
    rows = max(1, math.ceil(n / cols))
    fn = OBJECTS[kind]
    body = []
    for i in range(n):
        x, y = 24 + (i % cols) * 40, 26 + (i // cols) * 42
        body.append(fn(x, y))
        if i >= n - crossed:
            body.append(f'<line x1="{x - 15}" y1="{y - 15}" x2="{x + 15}" y2="{y + 15}" stroke="#222" stroke-width="4" stroke-linecap="round"/>')
    return _svg(cols * 40 + 8, rows * 42 + 10, "".join(body), label or f"{n} {kind}")


def two_groups_cartoon(a, b, kind="apples"):
    fn = OBJECTS[kind]
    rows = max(math.ceil(a / 3), math.ceil(b / 3), 1)
    g = lambda n, x0: "".join(fn(x0 + (i % 3) * 32, 24 + (i // 3) * 34, .85) for i in range(n))
    body = (f'<rect x="2" y="2" width="112" height="{rows * 34 + 44}" rx="12" fill="#eef6ff"/>' + g(a, 26)
            + f'<text x="58" y="{rows * 34 + 36}" font-size="18" font-weight="bold" text-anchor="middle">A</text>'
            + f'<rect x="126" y="2" width="112" height="{rows * 34 + 44}" rx="12" fill="#fff4e8"/>' + g(b, 150)
            + f'<text x="182" y="{rows * 34 + 36}" font-size="18" font-weight="bold" text-anchor="middle">B</text>')
    return _svg(240, rows * 34 + 48, body, f"Group A has {a}, group B has {b}")


# ============================================================ the mascot (original character "Vidi" the owl)
def mascot(mood="happy", size=120):
    eye = '<circle cx="-14" cy="-8" r="5" fill="#1a1a2e"/><circle cx="14" cy="-8" r="5" fill="#1a1a2e"/>' if mood != "wink" else \
        '<circle cx="-14" cy="-8" r="5" fill="#1a1a2e"/><path d="M8 -8 q6 -5 12 0" stroke="#1a1a2e" stroke-width="3" fill="none"/>'
    mouth = {"happy": '<path d="M-6 8 q6 7 12 0" stroke="#e8892b" stroke-width="3" fill="#ffb347"/>',
             "cheer": '<path d="M-8 6 q8 12 16 0 z" fill="#e8892b"/>', "wink": '<path d="M-6 8 q6 7 12 0" stroke="#e8892b" stroke-width="3" fill="#ffb347"/>',
             "think": '<circle cx="0" cy="10" r="3" fill="#e8892b"/>'}[mood]
    arms = ('<path d="M-38 10 q-14 -22 -6 -34" stroke="#3a6fd8" stroke-width="9" stroke-linecap="round" fill="none"/>'
            '<path d="M38 10 q14 -22 6 -34" stroke="#3a6fd8" stroke-width="9" stroke-linecap="round" fill="none"/>') if mood == "cheer" else \
        ('<ellipse cx="-38" cy="18" rx="9" ry="18" fill="#3a6fd8"/><ellipse cx="38" cy="18" rx="9" ry="18" fill="#3a6fd8"/>')
    body = (f'<g transform="translate(60,64)">{arms}<ellipse cx="0" cy="12" rx="36" ry="40" fill="#1f4fa8"/>'
            '<ellipse cx="0" cy="22" rx="22" ry="26" fill="#cfe0ff"/>'
            '<polygon points="-30,-30 -22,-52 -10,-34" fill="#1f4fa8"/><polygon points="30,-30 22,-52 10,-34" fill="#1f4fa8"/>'
            '<circle cx="-14" cy="-8" r="13" fill="#fff"/><circle cx="14" cy="-8" r="13" fill="#fff"/>' + eye +
            '<circle cx="-10" cy="-12" r="2" fill="#fff"/><circle cx="18" cy="-12" r="2" fill="#fff"/>'
            '<polygon points="-5,2 5,2 0,9" fill="#ffb347"/>' + mouth +
            '<rect x="-24" y="-44" width="48" height="8" rx="2" fill="#14306b"/><polygon points="-30,-44 30,-44 0,-58" fill="#14306b"/>'
            '<line x1="22" y1="-48" x2="30" y2="-34" stroke="#ffd400" stroke-width="3"/><circle cx="30" cy="-33" r="3.5" fill="#ffd400"/>'
            '<ellipse cx="-12" cy="52" rx="9" ry="4" fill="#ffb347"/><ellipse cx="12" cy="52" rx="9" ry="4" fill="#ffb347"/></g>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 124" width="{size}" height="{size}" role="img" aria-label="Vidi the owl"><title>Vidi the owl</title>{body}</svg>'


# ============================================================ one illustration per lesson
def _numline(lo, hi, marks=(), jumps=(), labels=None):
    w = 300
    sx = lambda v: 20 + (v - lo) * (w - 40) / (hi - lo)
    b = [f'<line x1="10" y1="60" x2="{w - 10}" y2="60" stroke="#333" stroke-width="2"/>']
    for v in range(lo, hi + 1):
        b.append(f'<line x1="{sx(v):.1f}" y1="54" x2="{sx(v):.1f}" y2="66" stroke="#333"/><text x="{sx(v):.1f}" y="82" font-size="11" text-anchor="middle">{labels(v) if labels else v}</text>')
    for a, c, col in jumps:
        mid = (sx(a) + sx(c)) / 2
        b.append(f'<path d="M{sx(a):.1f} 54 Q{mid:.1f} 10 {sx(c):.1f} 54" stroke="{col}" stroke-width="3" fill="none"/>'
                 f'<polygon points="{sx(c):.1f},54 {sx(c) - 6:.1f},44 {sx(c) + 5:.1f},45" fill="{col}"/>')
    for v, col in marks:
        b.append(f'<circle cx="{sx(v):.1f}" cy="60" r="6" fill="{col}"/>')
    return _svg(w, 92, "".join(b), "a number line")


def _blocks(t, o):
    b = []
    for i in range(t):
        b.append("".join(f'<rect x="{12 + i * 22}" y="{10 + k * 12}" width="18" height="11" fill="#3e9fff" stroke="#fff"/>' for k in range(10)))
    for k in range(o):
        b.append(f'<rect x="{30 + t * 22}" y="{118 - k * 13}" width="12" height="12" fill="#f76b15" stroke="#fff"/>')
    b.append(f'<text x="10" y="148" font-size="13">{t} tens + {o} ones = {10 * t + o}</text>')
    return _svg(max(200, 60 + t * 22), 156, "".join(b), "tens rods and ones cubes")


def _pie(num, den):
    b = []
    for k in range(den):
        a0, a1 = 2 * math.pi * k / den - math.pi / 2, 2 * math.pi * (k + 1) / den - math.pi / 2
        x0, y0, x1, y1 = 70 + 60 * math.cos(a0), 70 + 60 * math.sin(a0), 70 + 60 * math.cos(a1), 70 + 60 * math.sin(a1)
        b.append(f'<path d="M70 70 L{x0:.1f} {y0:.1f} A60 60 0 0 1 {x1:.1f} {y1:.1f} Z" fill="{PAL[1] if k < num else "#fff"}" stroke="#333" stroke-width="2"/>')
    b.append(f'<text x="150" y="80" font-size="26" font-weight="bold">{num}/{den}</text>')
    return _svg(210, 140, "".join(b), f"a pie cut into {den} equal slices")


def _right_triangle(a=3, b=4, c=5, angle=None):
    body = (f'<polygon points="30,150 230,150 230,30" fill="#e3ebfa" stroke="#1f4fa8" stroke-width="3"/>'
            f'<rect x="216" y="136" width="14" height="14" fill="none" stroke="#1f4fa8" stroke-width="2"/>'
            f'<text x="130" y="170" font-size="15" text-anchor="middle">{a}</text><text x="245" y="95" font-size="15">{b}</text>'
            f'<text x="115" y="80" font-size="15" fill="#c43d5b">{c}</text>')
    if angle:
        body += f'<path d="M70 150 A40 40 0 0 0 63 129" stroke="#e8892b" stroke-width="3" fill="none"/><text x="76" y="142" font-size="13" fill="#e8892b">{angle}</text>'
    return _svg(270, 180, body, "a right-angled triangle")


def _grid_rect(l, w):
    s = 22
    cells = "".join(f'<rect x="{10 + i * s}" y="{10 + j * s}" width="{s}" height="{s}" fill="#e1f5ec" stroke="#1e9e6a"/>' for i in range(l) for j in range(w))
    return _svg(20 + l * s + 70, 20 + w * s, cells + f'<text x="{20 + l * s}" y="{20 + w * s / 2}" font-size="14">{l} × {w} = {l * w}</text>', "a rectangle made of squares")


def _axes(fn=None, pts=(), shade=None, line=None, title="graph"):
    W_, H_, X0, Y0, sc = 260, 200, 40, 160, 22
    b = [f'<line x1="10" y1="{Y0}" x2="{W_ - 6}" y2="{Y0}" stroke="#333"/><line x1="{X0}" y1="{H_ - 6}" x2="{X0}" y2="6" stroke="#333"/>']
    if shade:
        a, c = shade
        poly = [f"{X0 + a * sc},{Y0}"] + [f"{X0 + (a + (c - a) * k / 40) * sc:.1f},{Y0 - fn(a + (c - a) * k / 40) * sc:.1f}" for k in range(41)] + [f"{X0 + c * sc},{Y0}"]
        b.append(f'<polygon points="{" ".join(poly)}" fill="#e8892b" opacity=".35"/>')
    if fn:
        path = " ".join(f"{X0 + x / 10 * sc:.1f},{Y0 - fn(x / 10) * sc:.1f}" for x in range(-15, 95) if -1 < fn(x / 10) < 7.2)
        b.append(f'<polyline points="{path}" fill="none" stroke="#1f4fa8" stroke-width="3"/>')
    if line:
        (x1, y1), (x2, y2) = line
        b.append(f'<line x1="{X0 + x1 * sc}" y1="{Y0 - y1 * sc}" x2="{X0 + x2 * sc}" y2="{Y0 - y2 * sc}" stroke="#c43d5b" stroke-width="3"/>')
    for x, y in pts:
        b.append(f'<circle cx="{X0 + x * sc}" cy="{Y0 - y * sc}" r="5" fill="#1e9e6a"/>')
    return _svg(W_, H_, "".join(b), title)


def _angles():
    return _svg(260, 150, '<polygon points="20,130 240,130 150,20" fill="#efe9fb" stroke="#7a52c7" stroke-width="3"/>'
                '<text x="45" y="122" font-size="14">50°</text><text x="195" y="122" font-size="14">60°</text><text x="140" y="52" font-size="14">70°</text>'
                '<text x="70" y="148" font-size="12">50° + 60° + 70° = 180°</text>', "a triangle with its three angles")


def _circle():
    return _svg(220, 150, '<circle cx="80" cy="75" r="62" fill="#e0f4f7" stroke="#1a9bb0" stroke-width="3"/><line x1="80" y1="75" x2="142" y2="75" stroke="#c43d5b" stroke-width="3"/>'
                '<circle cx="80" cy="75" r="4"/><text x="100" y="68" font-size="14" fill="#c43d5b">r</text><text x="150" y="60" font-size="13">A = π r²</text>'
                '<text x="150" y="85" font-size="13">C = 2 π r</text>', "a circle with its radius")


def _bag(red, blue):
    balls = "".join(_ball(40 + (i % 4) * 30, 70 + (i // 4) * 28, .8).replace("#8e4ec6", "#e5484d" if i < red else "#3e9fff") for i in range(red + blue))
    return _svg(200, 150, '<path d="M15 40 Q100 10 185 40 L170 140 Q100 155 30 140 Z" fill="#fdf0e2" stroke="#b5651d" stroke-width="3"/>' + balls +
                f'<text x="100" y="168" font-size="13" text-anchor="middle">P(red) = {red}/{red + blue}</text>', "a bag of red and blue balls").replace('viewBox="0 0 200 150"', 'viewBox="0 0 200 176"')


def _matrix():
    return _svg(240, 110, '<text x="10" y="62" font-size="40">[</text><text x="40" y="45" font-size="20">3   1</text><text x="40" y="80" font-size="20">2   4</text>'
                '<text x="98" y="62" font-size="40">]</text><text x="125" y="58" font-size="14">det = 3×4 − 1×2</text><text x="125" y="80" font-size="14">= 10</text>', "a 2 by 2 matrix")


def _vectors():
    return _axes(pts=(), line=((0, 0), (3, 4)), title="a vector") .replace("</svg>", '<text x="120" y="60" font-size="13">(3, 4): length 5</text></svg>')


def _venn():
    return _svg(240, 130, '<circle cx="90" cy="65" r="50" fill="#3e9fff" opacity=".45"/><circle cx="150" cy="65" r="50" fill="#f76b15" opacity=".45"/>'
                '<text x="62" y="70" font-size="16">p</text><text x="172" y="70" font-size="16">q</text><text x="120" y="70" font-size="11" text-anchor="middle">both</text>', "two overlapping circles")


def _clock_pic():
    return clock(3, 30)


def _bars():
    return bar_chart(["Apples", "Bananas", "Mangoes"], [6, 3, 8])


def _tree():
    return _svg(240, 150, '<circle cx="120" cy="20" r="8" fill="#1f4fa8"/>'
                '<line x1="120" y1="28" x2="60" y2="80" stroke="#333" stroke-width="2"/><line x1="120" y1="28" x2="180" y2="80" stroke="#333" stroke-width="2"/>'
                '<text x="70" y="50" font-size="12">0.01</text><text x="155" y="50" font-size="12">0.99</text>'
                '<circle cx="60" cy="88" r="7" fill="#c43d5b"/><circle cx="180" cy="88" r="7" fill="#1e9e6a"/>'
                '<line x1="60" y1="95" x2="35" y2="135" stroke="#333"/><line x1="60" y1="95" x2="85" y2="135" stroke="#333"/>'
                '<line x1="180" y1="95" x2="155" y2="135" stroke="#333"/><line x1="180" y1="95" x2="205" y2="135" stroke="#333"/>'
                '<text x="10" y="148" font-size="11">sick: test + / −</text><text x="140" y="148" font-size="11">well: test + / −</text>', "a probability tree")


def _markov():
    return _svg(240, 120, '<circle cx="60" cy="60" r="28" fill="#e3ebfa" stroke="#1f4fa8" stroke-width="3"/><circle cx="180" cy="60" r="28" fill="#fdf0e2" stroke="#e8892b" stroke-width="3"/>'
                '<text x="60" y="65" font-size="15" text-anchor="middle">Sun</text><text x="180" y="65" font-size="15" text-anchor="middle">Rain</text>'
                '<path d="M88 50 Q120 25 152 50" stroke="#333" stroke-width="2" fill="none"/><path d="M152 70 Q120 95 88 70" stroke="#333" stroke-width="2" fill="none"/>'
                '<text x="112" y="30" font-size="12">0.2</text><text x="112" y="100" font-size="12">0.4</text>', "a two-state Markov chain")


def lesson_visual(skill_id):
    """A deterministic illustration for every lesson (None if no picture fits)."""
    sq = lambda x: x * x
    V = {
        "first_numbers": lambda: objects(5, "stars", label="five stars to count together"),
        "count_10": lambda: objects(7, "apples"), "count_20": lambda: objects(13, "fish"),
        "compare": lambda: two_groups_cartoon(5, 3), "shapes": lambda: _svg(330, 90, "".join(
            f'<g transform="translate({10 + i * 80},5) scale(.65)">{shape(k)[shape(k).index(">") + 1:shape(k).rindex("</svg>")]}</g>' for i, k in enumerate(["circle", "triangle", "square", "rectangle"])), "four shapes"),
        "add_10": lambda: objects(5, "balls"), "sub_10": lambda: objects(7, "apples", crossed=2, label="seven apples, two taken away"),
        "place_value": lambda: _blocks(4, 7), "add_100": lambda: _blocks(3, 8), "sub_100": lambda: _numline(30, 40, jumps=((38, 33, "#c43d5b"),)),
        "add_sub_1000": lambda: _blocks(5, 6), "times_tables": lambda: objects(12, "flowers", label="3 rows of 4 flowers", cols=4),
        "division_facts": lambda: objects(10, "stars", label="10 stars shared into 2 rows of 5"),
        "long_mult": lambda: _grid_rect(6, 4), "long_div": lambda: objects(15, "balls", label="15 balls in 3 rows of 5"),
        "fractions_intro": lambda: _pie(3, 4), "equiv_fractions": lambda: _svg(310, 130, fraction_bar(1, 2)[fraction_bar(1, 2).index(">") + 1:-6]
                                                                             + f'<g transform="translate(0,65)">{fraction_bar(2, 4)[fraction_bar(2, 4).index(">") + 1:-6]}</g>', "one half equals two quarters"),
        "add_frac_same": lambda: fraction_bar(5, 7), "decimals_intro": lambda: _numline(0, 10, marks=((7, "#c43d5b"),), labels=lambda v: "0" if v == 0 else ("1" if v == 10 else f".{v}")),
        "time": _clock_pic, "perimeter_area": lambda: _grid_rect(5, 3), "units": lambda: _numline(0, 10).replace("a number line", "a ruler"),
        "bar_charts": _bars, "negatives": lambda: _numline(-5, 5, jumps=((-4, 5, "#1e9e6a"),)),
        "order_ops": lambda: _svg(300, 70, '<text x="10" y="40" font-size="22">3 + <tspan fill="#c43d5b" font-weight="bold">4 × 2</tspan> = 3 + 8 = 11</text>', "multiplication first"),
        "primes": lambda: _svg(300, 120, "".join(f'<rect x="{10 + (i % 10) * 28}" y="{10 + (i // 10) * 28}" width="26" height="26" rx="4" fill="{"#ffc53d" if all((i + 1) % d for d in range(2, int((i + 1) ** .5) + 1)) and i > 0 else "#eef3fb"}"/>'
                                                  f'<text x="{23 + (i % 10) * 28}" y="{28 + (i // 10) * 28}" font-size="11" text-anchor="middle">{i + 1}</text>' for i in range(30)), "primes up to 30 highlighted"),
        "hcf_lcm": _venn, "frac_ops": lambda: _pie(7, 12), "percent": lambda: _svg(300, 70, "".join(f'<rect x="{10 + i * 28}" y="15" width="26" height="40" fill="{"#1e9e6a" if i < 2 else "#e1f5ec"}"/>' for i in range(10)) + '<text x="10" y="68" font-size="12">20% = 2 out of 10 parts</text>', "20 percent"),
        "ratio": lambda: _svg(300, 70, "".join(f'<rect x="{10 + i * 28}" y="15" width="26" height="30" fill="{"#e5484d" if i < 2 else "#3e9fff"}"/>' for i in range(5)) + '<text x="160" y="36" font-size="14">red : blue = 2 : 3</text>', "ratio 2 to 3"),
        "powers": lambda: _grid_rect(4, 4), "expressions": lambda: _svg(300, 70, '<text x="10" y="40" font-size="22">3<tspan fill="#c43d5b">x</tspan> + 2, x = 4 → 14</text>', "substitution"),
        "linear_eq": lambda: _svg(300, 120, '<polygon points="150,100 135,115 165,115" fill="#333"/><line x1="40" y1="100" x2="260" y2="100" stroke="#333" stroke-width="4"/>'
                                            '<text x="60" y="90" font-size="18">3x + 5</text><text x="190" y="90" font-size="18">20</text>', "a balanced scale"),
        "gradient": lambda: _axes(line=((0, 1), (2, 5)), pts=((0, 1), (2, 5)), title="a line through two points"),
        "angles": _angles, "pythagoras": _right_triangle, "circles": _circle,
        "averages": lambda: bar_chart(["2", "3", "3", "8"], [2, 3, 3, 8]), "probability": lambda: _bag(3, 5),
        "quadratics": lambda: _axes(fn=lambda x: (x - 2) * (x - 3) + 0.5 * 0 + 0, pts=((2, 0), (3, 0)), title="a parabola crossing at 2 and 3"),
        "simultaneous": lambda: _axes(line=((0, 6), (6, 0)), pts=((4, 2),), title="two lines meeting at one point").replace("</svg>", '<line x1="40" y1="160" x2="172" y2="94" stroke="#1f4fa8" stroke-width="3"/></svg>'),
        "indices": lambda: _svg(300, 70, '<text x="10" y="42" font-size="22">2³ × 2⁴ = 2<tspan font-weight="bold" fill="#c43d5b">⁷</tspan></text>', "add the indices"),
        "trig": lambda: _right_triangle("adj", "opp", "hyp", "θ"),
        "sequences": lambda: _numline(0, 20, marks=((5, "#1f4fa8"), (8, "#1f4fa8"), (11, "#1f4fa8"), (14, "#1f4fa8"))),
        "functions": lambda: _svg(300, 80, '<rect x="100" y="15" width="100" height="50" rx="10" fill="#efe9fb" stroke="#7a52c7" stroke-width="3"/><text x="150" y="46" font-size="16" text-anchor="middle">f(x)=2x+1</text>'
                                           '<text x="30" y="46" font-size="18">3 →</text><text x="215" y="46" font-size="18">→ 7</text>', "a function machine"),
        "differentiation": lambda: _axes(fn=lambda x: 0.4 * x * x, line=((0.5, -0.4), (3.5, 2.0)), title="a curve and its tangent"),
        "integration": lambda: _axes(fn=lambda x: 0.4 * x * x, shade=(0, 3), title="area under a curve"),
        "logs": lambda: _axes(fn=lambda x: math.log2(x) + 2 if x > 0.05 else -9, title="a logarithm curve"),
        "spread": lambda: _numline(0, 10, marks=((2, "#1f4fa8"), (4, "#1f4fa8"), (6, "#1f4fa8"))),
        "binomial": lambda: bar_chart(["0", "1", "2", "3"], [1, 3, 3, 1]), "combinatorics": lambda: objects(6, "balls", label="choose 2 of 6 balls"),
        "matrices": _matrix, "vectors": _vectors,
        "complex": lambda: _axes(pts=((2, 3),), line=((0, 0), (2, 3)), title="a complex number as a point"),
        "limits": lambda: _axes(fn=lambda x: x + 1 if abs(x - 2) > 0.05 else 99, title="a line with a hole").replace("</svg>", f'<circle cx="{40 + 2 * 22}" cy="{160 - 3 * 22}" r="5" fill="#fff" stroke="#c43d5b" stroke-width="2"/></svg>'),
        "series": lambda: _svg(300, 80, "".join(f'<rect x="{10 + 280 * (1 - 0.5 ** k):.1f}" y="10" width="{280 * 0.5 ** (k + 1):.1f}" height="26" fill="{PAL[k % 5]}" stroke="#fff"/>' for k in range(8))
                               + '<text x="10" y="58" font-size="13">1 + ½ + ¼ + … = 2 (the whole bar is 2)</text>', "halves filling a bar"),
        "regression": lambda: _axes(pts=((1, 2), (2, 4), (3, 5), (4, 5.5), (5, 7)), line=((0, 1), (6, 8)), title="points and a best-fit line"),
        "eigen": lambda: _axes(line=((0, 0), (3, 3)), title="a direction that only stretches").replace("</svg>", '<line x1="40" y1="160" x2="62" y2="138" stroke="#1e9e6a" stroke-width="5"/><text x="120" y="70" font-size="13">A v = 3 v</text></svg>'),
        "expectation": lambda: bar_chart(["1", "2", "3", "4", "5", "6"], [1, 1, 1, 1, 1, 1]), "logic": _venn,
        "bayes": _tree, "taylor": lambda: _axes(fn=lambda x: math.exp(x / 2), title="a curve approximated by polynomials").replace("</svg>", '<polyline points="18,149 150,116 240,94" fill="none" stroke="#c43d5b" stroke-width="2" stroke-dasharray="5 4"/></svg>'),
        "markov": _markov, "char_roots": lambda: _axes(fn=lambda x: 3 * math.exp(-0.6 * x), title="a decaying solution"),
        "radius_conv": lambda: _numline(-4, 4, marks=((-3, "#c43d5b"), (3, "#c43d5b"))),
    }
    f = V.get(skill_id)
    return f() if f else None
