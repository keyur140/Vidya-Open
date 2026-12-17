# Vidya Open: exercise generators with answers computed by code (never by an AI)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""One deterministic generator per skill. Each item carries:
  answer  - canonical answer string computed here with exact integer/Fraction arithmetic
  type    - int | frac | dec | choice
  verify  - an independent SymPy expression (or rule) re-checked by checker.py (second, separate path)
"""
from __future__ import annotations

import math
import random
import zlib
from fractions import Fraction as F

from . import svg

GEN = {}


def gen(skill_id):
    def deco(fn):
        GEN[skill_id] = fn
        return fn
    return deco


def fr(x: F) -> str:
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def item(prompt, answer, typ, verify=None, choices=None, tol=None, svg_=None, hint=None, solution=None, rule=None):
    d = {"prompt": prompt, "answer": str(answer), "type": typ}
    if verify is not None:
        d["verify"] = verify
    if rule is not None:
        d["rule"] = rule
    if choices is not None:
        d["choices"] = choices
    if tol is not None:
        d["tol"] = tol
    if svg_:
        d["svg"] = svg_
    if hint:
        d["hint"] = hint
    if solution:
        d["solution"] = solution
    return d


def shuffled_choices(r, correct, distractors):
    opts = [correct] + [d for d in dict.fromkeys(distractors) if d != correct][:3]
    r.shuffle(opts)
    return opts


# ------------------------------------------------------------------ ISCED 0
@gen("count_10")
def _(r):
    n = r.randint(1, 10)
    kind = r.choice(list(svg.OBJECTS))
    return item(f"How many {kind}?", n, "int", f"{n}", svg_=svg.objects(n, kind, label=f"some {kind}"), hint="Tap each one and count out loud.")


@gen("count_20")
def _(r):
    n = r.randint(11, 20)
    kind = r.choice(list(svg.OBJECTS))
    return item(f"How many {kind}?", n, "int", f"{n}", svg_=svg.objects(n, kind, label=f"some {kind}"), hint="Count the first row of ten, then keep going.")


@gen("compare")
def _(r):
    a, b = r.sample(range(1, 10), 2)
    ans = "Group A" if a > b else "Group B"
    return item("Which group has more?", ans, "choice", choices=["Group A", "Group B"], svg_=svg.two_groups_cartoon(a, b, r.choice(list(svg.OBJECTS))),
                rule={"compare": [a, b]}, hint="Count each group.")


@gen("shapes")
def _(r):
    kind = r.choice(["circle", "triangle", "square", "rectangle"])
    names = {"circle": "Circle", "triangle": "Triangle", "square": "Square", "rectangle": "Rectangle"}
    return item("What shape is this?", names[kind], "choice", choices=["Circle", "Triangle", "Square", "Rectangle"],
                svg_=svg.shape(kind, r.randint(0, 4), r.choice([0.6, 0.75, 0.9, 1.0])), rule={"shape": kind}, hint="Count the sides and corners.")


@gen("add_10")
def _(r):
    a = r.randint(0, 9)
    b = r.randint(0, 10 - a)
    kind = r.choice(list(svg.OBJECTS))
    return item(f"{a} + {b} = ?", a + b, "int", f"{a}+{b}", svg_=svg.objects(a + b, kind, label=f"{a} {kind} and {b} more") if a + b else None,
                hint=f"Start at {a} and count on {b}.")


@gen("sub_10")
def _(r):
    a = r.randint(1, 10)
    b = r.randint(0, a)
    kind = r.choice(list(svg.OBJECTS))
    return item(f"{a} − {b} = ?", a - b, "int", f"{a}-{b}", svg_=svg.objects(a, kind, crossed=b, label=f"{a} {kind}, {b} crossed out"),
                hint=f"Start at {a} and count back {b}. The crossed-out ones are taken away.")


# ------------------------------------------------------------------ ISCED 1
@gen("place_value")
def _(r):
    n = r.randint(10, 99)
    if r.random() < 0.5:
        return item(f"How many tens are in {n}?", n // 10, "int", f"floor({n}/10)")
    return item(f"How many ones are in {n}?", n % 10, "int", f"Mod({n},10)")


@gen("add_100")
def _(r):
    a = r.randint(10, 89)
    b = r.randint(1, 99 - a)
    return item(f"{a} + {b} = ?", a + b, "int", f"{a}+{b}", hint="Add the ones first, then the tens.")


@gen("sub_100")
def _(r):
    a = r.randint(20, 99)
    b = r.randint(1, a)
    return item(f"{a} − {b} = ?", a - b, "int", f"{a}-{b}", hint="Start with the ones; borrow if needed.")


@gen("add_sub_1000")
def _(r):
    a = r.randint(100, 899)
    if r.random() < 0.5:
        b = r.randint(10, 999 - a)
        return item(f"{a} + {b} = ?", a + b, "int", f"{a}+{b}")
    b = r.randint(10, a)
    return item(f"{a} − {b} = ?", a - b, "int", f"{a}-{b}")


@gen("times_tables")
def _(r):
    a, b = r.randint(2, 12), r.randint(2, 12)
    return item(f"{a} × {b} = ?", a * b, "int", f"{a}*{b}")


@gen("division_facts")
def _(r):
    a, b = r.randint(2, 12), r.randint(2, 12)
    return item(f"{a * b} ÷ {a} = ?", b, "int", f"{a * b}/{a}", hint=f"Which number times {a} is {a * b}?")


@gen("long_mult")
def _(r):
    a = r.randint(12, 99)
    b = r.randint(3, 9) if r.random() < 0.5 else r.randint(11, 39)
    return item(f"{a} × {b} = ?", a * b, "int", f"{a}*{b}", hint="Split into tens and ones.")


@gen("long_div")
def _(r):
    d = r.randint(3, 9)
    q = r.randint(12, 120)
    return item(f"{d * q} ÷ {d} = ?", q, "int", f"{d * q}/{d}", hint="Work from the left digit.")


@gen("fractions_intro")
def _(r):
    den = r.randint(2, 8)
    num = r.randint(1, den - 1)
    return item("What fraction of the bar is shaded? (write it like 2/5)", f"{num}/{den}", "frac", f"Rational({num},{den})",
                svg_=svg.fraction_bar(num, den), hint="Count all the equal parts, then the shaded ones.")


@gen("equiv_fractions")
def _(r):
    den = r.randint(2, 9)
    num = r.randint(1, den - 1)
    k = r.randint(2, 6)
    return item(f"Simplify {num * k}/{den * k} fully.", fr(F(num, den)), "frac", f"Rational({num * k},{den * k})",
                hint="Divide top and bottom by the same number.")


@gen("add_frac_same")
def _(r):
    den = r.randint(3, 12)
    a = r.randint(1, den - 1)
    b = r.randint(1, den - 1)
    return item(f"{a}/{den} + {b}/{den} = ? (simplify)", fr(F(a, den) + F(b, den)), "frac", f"Rational({a},{den})+Rational({b},{den})")


@gen("decimals_intro")
def _(r):
    if r.random() < 0.5:
        n = r.randint(1, 9)
        return item(f"Write {n}/10 as a decimal.", f"0.{n}", "dec", f"Rational({n},10)", tol=0.0001)
    n = r.randint(11, 99)
    return item(f"Write {n}/100 as a decimal.", f"{n / 100:.2f}", "dec", f"Rational({n},100)", tol=0.0001)


@gen("time")
def _(r):
    h = r.randint(1, 12)
    m = r.choice([0, 15, 30, 45]) if r.random() < 0.7 else r.choice(range(0, 60, 5))
    ans = f"{h}:{m:02d}"
    wrong = [f"{h}:{(m + 30) % 60:02d}", f"{h % 12 + 1}:{m:02d}", f"{(m // 5) or 12}:{(h * 5) % 60:02d}"]
    return item("What time does the clock show?", ans, "choice", choices=shuffled_choices(r, ans, wrong),
                svg_=svg.clock(h, m), rule={"time": [h, m]}, hint="Short hand: hours. Long hand: minutes (5 for each number).")


@gen("perimeter_area")
def _(r):
    l, w = r.randint(2, 15), r.randint(1, 12)
    if r.random() < 0.5:
        return item(f"A rectangle is {l} cm long and {w} cm wide. What is its area in cm²?", l * w, "int", f"{l}*{w}")
    return item(f"A rectangle is {l} cm long and {w} cm wide. What is its perimeter in cm?", 2 * (l + w), "int", f"2*({l}+{w})")


@gen("units")
def _(r):
    kind = r.choice(["m_cm", "km_m", "kg_g", "l_ml", "cm_m"])
    n = r.randint(2, 20)
    if kind == "m_cm":
        return item(f"How many centimetres are in {n} m?", n * 100, "int", f"{n}*100")
    if kind == "km_m":
        return item(f"How many metres are in {n} km?", n * 1000, "int", f"{n}*1000")
    if kind == "kg_g":
        return item(f"How many grams are in {n} kg?", n * 1000, "int", f"{n}*1000")
    if kind == "l_ml":
        return item(f"How many millilitres are in {n} litres?", n * 1000, "int", f"{n}*1000")
    c = n * 50
    return item(f"Write {c} cm in metres.", fr(F(c, 100)) if c % 100 == 0 else f"{c / 100:g}", "dec", f"Rational({c},100)", tol=0.0001)


@gen("bar_charts")
def _(r):
    labels = r.sample(["Apples", "Bananas", "Mangoes", "Oranges", "Grapes", "Pears"], 4)
    vals = [r.randint(1, 10) for _ in labels]
    i = r.randrange(4)
    if r.random() < 0.6:
        return item(f"How many {labels[i]}?", vals[i], "int", f"{vals[i]}", svg_=svg.bar_chart(labels, vals))
    j = (i + 1) % 4
    return item(f"How many more {labels[i]} than {labels[j]}? (can be negative)", vals[i] - vals[j], "int", f"{vals[i]}-{vals[j]}",
                svg_=svg.bar_chart(labels, vals))


# ------------------------------------------------------------------ ISCED 2
@gen("negatives")
def _(r):
    a, b = r.randint(-20, 20), r.randint(-20, 20)
    op = r.choice(["+", "-", "×"])
    pb = f"({b})" if b < 0 else f"{b}"
    if op == "+":
        return item(f"{a} + {pb} = ?", a + b, "int", f"({a})+({b})")
    if op == "-":
        return item(f"{a} − {pb} = ?", a - b, "int", f"({a})-({b})")
    a, b = r.randint(-12, 12), r.randint(-12, 12)
    pb = f"({b})" if b < 0 else f"{b}"
    return item(f"{a} × {pb} = ?", a * b, "int", f"({a})*({b})")


@gen("order_ops")
def _(r):
    a, b, c, d = (r.randint(1, 12) for _ in range(4))
    forms = [(f"{a} + {b} × {c}", a + b * c, f"{a}+{b}*{c}"),
             (f"({a} + {b}) × {c}", (a + b) * c, f"({a}+{b})*{c}"),
             (f"{a} × {b} − {c} × {d}", a * b - c * d, f"{a}*{b}-{c}*{d}"),
             (f"{a * c} ÷ {c} + {b}²", a + b * b, f"{a * c}/{c}+{b}**2")]
    p, ans, v = r.choice(forms)
    return item(f"{p} = ?", ans, "int", v)


@gen("primes")
def _(r):
    # Typed answer (no guessing): the smallest prime factor; a prime's smallest prime factor is itself.
    n = r.randint(4, 120)
    spf = next(k for k in range(2, n + 1) if n % k == 0)
    return item(f"What is the smallest prime factor of {n}? (If {n} is prime, type {n}.)", spf, "int", f"min(primefactors({n}))",
                hint="Try dividing by 2, 3, 5, 7, 11 in order. If nothing works, the number is prime.")


@gen("hcf_lcm")
def _(r):
    g = r.randint(2, 12)
    a, b = g * r.randint(1, 9), g * r.randint(1, 9)
    while a == b:
        b = g * r.randint(1, 9)
    if r.random() < 0.5:
        return item(f"Find the HCF of {a} and {b}.", math.gcd(a, b), "int", f"gcd({a},{b})")
    return item(f"Find the LCM of {a} and {b}.", a * b // math.gcd(a, b), "int", f"lcm({a},{b})")


@gen("frac_ops")
def _(r):
    x = F(r.randint(1, 9), r.randint(2, 9))
    y = F(r.randint(1, 9), r.randint(2, 9))
    op = r.choice(["+", "−", "×", "÷"])
    res = {"+": x + y, "−": x - y, "×": x * y, "÷": x / y}[op]
    sy = {"+": "+", "−": "-", "×": "*", "÷": "/"}[op]
    return item(f"{fr(x)} {op} {fr(y)} = ? (simplest form)", fr(res), "frac",
                f"Rational({x.numerator},{x.denominator}){sy}Rational({y.numerator},{y.denominator})")


@gen("percent")
def _(r):
    p = r.choice([5, 10, 12, 15, 20, 25, 30, 40, 50, 60, 75, 80])
    n = r.choice(range(20, 401, 20))
    res = F(p * n, 100)
    return item(f"What is {p}% of {n}?", fr(res) if res.denominator == 1 else f"{float(res):g}", "dec", f"Rational({p},100)*{n}", tol=0.0001)


@gen("ratio")
def _(r):
    a, b = r.randint(1, 7), r.randint(1, 7)
    unit = r.randint(2, 15)
    total = (a + b) * unit
    return item(f"Share {total} in the ratio {a} : {b}. What is the second share?", b * unit, "int", f"{total}*{b}/({a}+{b})")


@gen("powers")
def _(r):
    if r.random() < 0.5:
        b, e = r.randint(2, 9), r.randint(2, 4)
        return item(f"{b}^{e} = ?", b ** e, "int", f"{b}**{e}")
    n = r.randint(2, 20)
    return item(f"√{n * n} = ?", n, "int", f"sqrt({n * n})")


@gen("expressions")
def _(r):
    a, b, x = r.randint(2, 9), r.randint(-10, 10), r.randint(-6, 9)
    sb = f"+ {b}" if b >= 0 else f"− {-b}"
    return item(f"Find {a}x {sb} when x = {x}.", a * x + b, "int", f"{a}*({x})+({b})")


@gen("linear_eq")
def _(r):
    a = r.randint(2, 9)
    x = r.randint(-10, 12)
    b = r.randint(-15, 15)
    c = a * x + b
    sb = f"+ {b}" if b >= 0 else f"− {-b}"
    return item(f"Solve {a}x {sb} = {c}. x = ?", x, "int", f"solve({a}*x+({b})-({c}),x)[0]")


@gen("gradient")
def _(r):
    x1, y1 = r.randint(-5, 5), r.randint(-5, 5)
    dx = r.choice([1, 2, 3, 4])
    m = r.randint(-5, 5)
    x2, y2 = x1 + dx, y1 + m * dx
    return item(f"Find the gradient of the line through ({x1}, {y1}) and ({x2}, {y2}).", m, "int", f"Rational({y2}-({y1}),{x2}-({x1}))")


@gen("angles")
def _(r):
    if r.random() < 0.6:
        a = r.randint(20, 100)
        b = r.randint(20, 160 - a)
        return item(f"A triangle has angles {a}° and {b}°. What is the third angle in degrees?", 180 - a - b, "int", f"180-{a}-{b}")
    a = r.randint(10, 170)
    return item(f"Two angles lie on a straight line. One is {a}°. What is the other?", 180 - a, "int", f"180-{a}")


TRIPLES = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (9, 40, 41)]


@gen("pythagoras")
def _(r):
    a, b, c = r.choice(TRIPLES)
    k = r.randint(1, 3)
    a, b, c = a * k, b * k, c * k
    if r.random() < 0.6:
        return item(f"A right-angled triangle has shorter sides {a} and {b}. How long is the hypotenuse?", c, "int", f"sqrt({a}**2+{b}**2)")
    return item(f"A right-angled triangle has hypotenuse {c} and one side {a}. How long is the other side?", b, "int", f"sqrt({c}**2-{a}**2)")


@gen("circles")
def _(r):
    rad = r.randint(1, 15)
    if r.random() < 0.5:
        return item(f"Find the area of a circle of radius {rad}, to 1 decimal place.", f"{math.pi * rad * rad:.1f}", "dec", f"pi*{rad}**2", tol=0.05)
    return item(f"Find the circumference of a circle of radius {rad}, to 1 decimal place.", f"{2 * math.pi * rad:.1f}", "dec", f"2*pi*{rad}", tol=0.05)


@gen("averages")
def _(r):
    n = r.randint(3, 7)
    vals = sorted(r.randint(1, 20) for _ in range(n))
    kind = r.choice(["mean", "median", "range"])
    shown = vals[:]
    r.shuffle(shown)
    lst = ", ".join(map(str, shown))
    if kind == "mean":
        return item(f"Find the mean of {lst}. (fraction if needed)", fr(F(sum(vals), n)), "frac", f"Rational({sum(vals)},{n})")
    if kind == "median":
        med = F(vals[n // 2]) if n % 2 else F(vals[n // 2 - 1] + vals[n // 2], 2)
        return item(f"Find the median of {lst}.", fr(med), "frac", f"median([{','.join(map(str, vals))}])")
    return item(f"Find the range of {lst}.", vals[-1] - vals[0], "int", f"{vals[-1]}-{vals[0]}")


@gen("probability")
def _(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    return item(f"A bag has {a} red and {b} blue balls. One is picked at random. What is P(red)? (simplest fraction)",
                fr(F(a, a + b)), "frac", f"Rational({a},{a}+{b})")


# ------------------------------------------------------------------ ISCED 3
@gen("quadratics")
def _(r):
    p, q = r.sample(range(-9, 10), 2)
    b, c = -(p + q), p * q
    sb = f"+ {b}x" if b >= 0 else f"− {-b}x"
    sc = f"+ {c}" if c >= 0 else f"− {-c}"
    return item(f"Solve x² {sb} {sc} = 0. Give the larger root.", max(p, q), "int", f"Max(*solve(x**2+({b})*x+({c}),x))")


@gen("simultaneous")
def _(r):
    x, y = r.randint(-8, 10), r.randint(-8, 10)
    a1, b1, a2, b2 = r.randint(1, 5), r.randint(1, 5), r.randint(1, 5), r.randint(-5, -1)
    c1, c2 = a1 * x + b1 * y, a2 * x + b2 * y
    co = lambda c, v: (v if c == 1 else f"{c}{v}")
    return item(f"Solve: {co(a1, 'x')} + {co(b1, 'y')} = {c1} and {co(a2, 'x')} − {co(-b2, 'y')} = {c2}. Find x.", x, "int",
                f"solve([{a1}*x+{b1}*y-({c1}),{a2}*x+({b2})*y-({c2})],[x,y])[x]")


@gen("indices")
def _(r):
    a, m, n = r.randint(2, 9), r.randint(2, 9), r.randint(2, 9)
    kind = r.choice(["mul", "div", "pow"])
    if kind == "mul":
        return item(f"{a}^{m} × {a}^{n} = {a}^k. Find k.", m + n, "int", f"log({a}**{m}*{a}**{n},{a})")
    if kind == "div":
        return item(f"{a}^{m + n} ÷ {a}^{n} = {a}^k. Find k.", m, "int", f"log({a}**{m + n}/{a}**{n},{a})")
    return item(f"({a}^{m})^{n} = {a}^k. Find k.", m * n, "int", f"log(({a}**{m})**{n},{a})")


@gen("trig")
def _(r):
    hyp = r.randint(5, 30)
    ang = r.choice([20, 25, 30, 35, 40, 45, 50, 55, 60, 70])
    if r.random() < 0.5:
        return item(f"A right triangle has hypotenuse {hyp} and angle {ang}°. Find the side opposite the angle, to 1 d.p.",
                    f"{hyp * math.sin(math.radians(ang)):.1f}", "dec", f"{hyp}*sin({ang}*pi/180)", tol=0.05)
    return item(f"A right triangle has hypotenuse {hyp} and angle {ang}°. Find the side adjacent to the angle, to 1 d.p.",
                f"{hyp * math.cos(math.radians(ang)):.1f}", "dec", f"{hyp}*cos({ang}*pi/180)", tol=0.05)


@gen("sequences")
def _(r):
    a, d, n = r.randint(-10, 20), r.choice([i for i in range(-7, 9) if i]), r.randint(8, 50)
    first = ", ".join(str(a + k * d) for k in range(4))
    return item(f"Find term number {n} of the sequence {first}, …", a + (n - 1) * d, "int", f"{a}+({n}-1)*({d})")


@gen("functions")
def _(r):
    a, b, x = r.randint(2, 6), r.randint(-5, 5), r.randint(-4, 5)
    sb = f"+ {b}" if b >= 0 else f"− {-b}"
    return item(f"f(x) = {a}x {sb} and g(x) = x². Find f(g({x})).", a * x * x + b, "int", f"{a}*({x})**2+({b})")


@gen("differentiation")
def _(r):
    a, n, b, x0 = r.randint(1, 6), r.randint(2, 4), r.randint(-6, 6), r.randint(-3, 3)
    sb = f"+ {b}x" if b >= 0 else f"− {-b}x"
    return item(f"f(x) = {a}x^{n} {sb}. Find f′({x0}).", a * n * x0 ** (n - 1) + b, "int",
                f"diff({a}*x**{n}+({b})*x,x).subs(x,{x0})")


@gen("integration")
def _(r):
    a, n, lo = r.randint(1, 6), r.randint(1, 3), r.randint(0, 2)
    hi = lo + r.randint(1, 3)
    res = F(a, n + 1) * (F(hi) ** (n + 1) - F(lo) ** (n + 1))
    return item(f"Evaluate the integral of {a}x^{n} dx from {lo} to {hi}. (exact)", fr(res), "frac",
                f"integrate({a}*x**{n},(x,{lo},{hi}))")


@gen("logs")
def _(r):
    b, e = r.randint(2, 6), r.randint(0, 5)
    return item(f"log base {b} of {b ** e} = ?", e, "int", f"log({b ** e},{b})")


@gen("spread")
def _(r):
    vals = [r.randint(1, 12) for _ in range(r.randint(3, 5))]
    n = len(vals)
    mean = F(sum(vals), n)
    var = sum((F(v) - mean) ** 2 for v in vals) / n
    lst = ", ".join(map(str, vals))
    if r.random() < 0.5:
        return item(f"Find the range of {lst}.", max(vals) - min(vals), "int", f"{max(vals)}-{min(vals)}")
    return item(f"Find the population variance of {lst}. (exact fraction)", fr(var), "frac",
                f"sum([(v-Rational({sum(vals)},{n}))**2 for v in [{','.join(map(str, vals))}]])/{n}")


@gen("binomial")
def _(r):
    n = r.randint(2, 6)
    k = r.randint(0, n)
    p = r.choice([F(1, 2), F(1, 3), F(1, 4), F(2, 3), F(1, 6)])
    res = math.comb(n, k) * p ** k * (1 - p) ** (n - k)
    return item(f"A trial succeeds with probability {fr(p)}. In {n} independent trials, what is P(exactly {k} successes)? (exact)",
                fr(res), "frac", f"binomial({n},{k})*Rational({p.numerator},{p.denominator})**{k}*(1-Rational({p.numerator},{p.denominator}))**({n}-{k})")


@gen("combinatorics")
def _(r):
    n = r.randint(4, 12)
    k = r.randint(1, min(5, n))
    if r.random() < 0.5:
        return item(f"How many ways can you choose {k} items from {n} if order does not matter?", math.comb(n, k), "int", f"binomial({n},{k})")
    return item(f"How many ways can you arrange {k} of {n} different items in a row?", math.perm(n, k), "int", f"factorial({n})/factorial({n}-{k})")


# ------------------------------------------------------------------ ISCED 6
@gen("matrices")
def _(r):
    if r.random() < 0.6:
        a, b, c, d = (r.randint(-6, 9) for _ in range(4))
        return item(f"Find the determinant of [[{a}, {b}], [{c}, {d}]].", a * d - b * c, "int", f"Matrix([[{a},{b}],[{c},{d}]]).det()")
    m = [[r.randint(-3, 4) for _ in range(3)] for _ in range(3)]
    det = (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
           + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
    return item(f"Find the determinant of {m}.", det, "int", f"Matrix({m}).det()")


@gen("vectors")
def _(r):
    u = [r.randint(-6, 6) for _ in range(3)]
    v = [r.randint(-6, 6) for _ in range(3)]
    if r.random() < 0.6:
        return item(f"Find the dot product of ({u[0]}, {u[1]}, {u[2]}) and ({v[0]}, {v[1]}, {v[2]}).", sum(a * b for a, b in zip(u, v)), "int",
                    f"Matrix({u}).dot(Matrix({v}))")
    a, b, c = r.choice(TRIPLES)
    return item(f"Find the magnitude of the vector ({a}, {b}).", c, "int", f"sqrt({a}**2+{b}**2)")


@gen("complex")
def _(r):
    a, b, c, d = (r.choice([i for i in range(-6, 7) if i]) for _ in range(4))
    if r.random() < 0.5:
        return item(f"Find the real part of ({a} + {b}i)({c} + {d}i).".replace("+ -", "− "), a * c - b * d, "int", f"re(({a}+{b}*I)*({c}+{d}*I))")
    return item(f"Find the imaginary part of ({a} + {b}i)({c} + {d}i).".replace("+ -", "− "), a * d + b * c, "int", f"im(({a}+{b}*I)*({c}+{d}*I))")


@gen("limits")
def _(r):
    a = r.choice([i for i in range(-6, 7) if i])
    b = r.randint(-6, 6)
    # (x - a)(x + b) / (x - a) -> a + b as x -> a
    p1, p0 = b - a, -a * b
    num = "x²" + (f" + {p1}x" if p1 > 0 else f" − {-p1}x" if p1 < 0 else "") + (f" + {p0}" if p0 > 0 else f" − {-p0}" if p0 < 0 else "")
    den = f"x − {a}" if a > 0 else f"x + {-a}"
    return item(f"Find the limit as x → {a} of ({num}) / ({den}).", a + b, "int", f"limit((x**2+({p1})*x+({p0}))/(x-({a})),x,{a})")


@gen("series")
def _(r):
    a = r.randint(1, 12)
    rr = r.choice([F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(-1, 2)])
    if r.random() < 0.5:
        return item(f"Find the sum to infinity of the geometric series with first term {a} and ratio {fr(rr)}. (exact)",
                    fr(F(a) / (1 - rr)), "frac", f"{a}/(1-Rational({rr.numerator},{rr.denominator}))")
    n = r.randint(3, 6)
    res = F(a) * (1 - rr ** n) / (1 - rr)
    return item(f"Find the sum of the first {n} terms of the geometric series with first term {a} and ratio {fr(rr)}. (exact)",
                fr(res), "frac", f"summation({a}*Rational({rr.numerator},{rr.denominator})**k,(k,0,{n - 1}))")


@gen("regression")
def _(r):
    n = r.randint(3, 5)
    xs = sorted(r.sample(range(0, 10), n))
    ys = [r.randint(0, 12) for _ in xs]
    xb, yb = F(sum(xs), n), F(sum(ys), n)
    sxx = sum((x - xb) ** 2 for x in xs)
    sxy = sum((x - xb) * (y - yb) for x, y in zip(xs, ys))
    pts = ", ".join(f"({x}, {y})" for x, y in zip(xs, ys))
    return item(f"Find the least-squares slope b for the points {pts}. (exact)", fr(sxy / sxx), "frac",
                f"(lambda X,Y: sum([(a-Rational(sum(X),len(X)))*(b-Rational(sum(Y),len(Y))) for a,b in zip(X,Y)])/sum([(a-Rational(sum(X),len(X)))**2 for a in X]))({xs},{ys})")


@gen("eigen")
def _(r):
    l1, l2 = r.sample(range(-4, 8), 2)
    # Build a symmetric-free 2x2 with known eigenvalues: A = P diag(l1,l2) P^-1 with P = [[1,k],[0,1]]
    k = r.randint(-3, 3)
    a, b, c, d = l1, k * (l2 - l1), 0, l2
    if r.random() < 0.5:  # transpose variant
        a, b, c, d = a, c, b, d
    return item(f"Find the largest eigenvalue of [[{a}, {b}], [{c}, {d}]].", max(l1, l2), "int", f"Max(*Matrix([[{a},{b}],[{c},{d}]]).eigenvals().keys())")


@gen("expectation")
def _(r):
    vals = r.sample(range(-5, 11), 3)
    ps = r.choice([(F(1, 4), F(1, 4), F(1, 2)), (F(1, 3), F(1, 3), F(1, 3)), (F(1, 2), F(1, 3), F(1, 6)), (F(1, 5), F(2, 5), F(2, 5))])
    e = sum(v * p for v, p in zip(vals, ps))
    desc = ", ".join(f"{v} with probability {fr(p)}" for v, p in zip(vals, ps))
    return item(f"X takes {desc}. Find E[X]. (exact)", fr(e), "frac",
                "+".join(f"({v})*Rational({p.numerator},{p.denominator})" for v, p in zip(vals, ps)))


@gen("logic")
def _(r):
    # Typed answer (no guessing): how many rows of the truth table make the statement true?
    forms = [("p AND q", "AND2"), ("p OR q", "OR2"), ("if p then q", "IF2"), ("p if and only if q", "IFF2"), ("NOT p", "NOT1"),
             ("p AND q AND r", "AND3"), ("p OR q OR r", "OR3"), ("(p AND q) OR r", "ANDOR3"), ("p AND (q OR r)", "ANDOR3B"),
             ("if p then (q AND r)", "IFAND3"), ("NOT (p OR q)", "NOR2"), ("(p OR q) AND NOT r", "ORNOT3")] + [('p OR NOT q', 'ORNOT2'), ('NOT p AND q', 'NOTAND2'), ('if q then p', 'IFQP2'), ('NOT (p AND q)', 'NAND2'), ('p if and only if NOT q', 'XOR2'), ('(p OR q) AND (p OR r)', 'ORAND3'), ('(if p then q) AND (if q then r)', 'CHAIN3'), ('NOT p OR (q AND r)', 'NOTOR3'), ('exactly one of p, q, r is true', 'ONE3'), ('at least two of p, q, r are true', 'TWO3')]
    stmt, code = r.choice(forms)
    nvars = 3 if code == "ANDOR3B" else int(code[-1])
    import itertools
    fn = {"AND2": lambda p, q, r_: p and q, "OR2": lambda p, q, r_: p or q, "IF2": lambda p, q, r_: (not p) or q,
          "IFF2": lambda p, q, r_: p == q, "NOT1": lambda p, q, r_: not p, "AND3": lambda p, q, r_: p and q and r_,
          "OR3": lambda p, q, r_: p or q or r_, "ANDOR3": lambda p, q, r_: (p and q) or r_, "ANDOR3B": lambda p, q, r_: p and (q or r_),
          "IFAND3": lambda p, q, r_: (not p) or (q and r_), "NOR2": lambda p, q, r_: not (p or q), "ORNOT3": lambda p, q, r_: (p or q) and not r_, "ORNOT2": lambda p,q,r_: p or not q, "NOTAND2": lambda p,q,r_: (not p) and q, "IFQP2": lambda p,q,r_: (not q) or p, "NAND2": lambda p,q,r_: not (p and q), "XOR2": lambda p,q,r_: p != q, "ORAND3": lambda p,q,r_: (p or q) and (p or r_), "CHAIN3": lambda p,q,r_: ((not p) or q) and ((not q) or r_), "NOTOR3": lambda p,q,r_: (not p) or (q and r_), "ONE3": lambda p,q,r_: (p + q + r_) == 1, "TWO3": lambda p,q,r_: (p + q + r_) >= 2}[code]
    vars_ = "p" if nvars == 1 else ("p and q" if nvars == 2 else "p, q and r")
    rows = list(itertools.product([True, False], repeat=nvars))
    count = sum(bool(fn(*(list(v) + [False] * (3 - nvars)))) for v in rows)
    return item(f"The truth table for '{stmt}' has {len(rows)} rows (all true/false choices of {vars_}). In how many rows is it true?",
                count, "int", rule=None, verify=None, hint="List every row: T/F for each letter, then work out the statement.") | {"rule": {"truthcount": [code, nvars]}}



# ------------------------------------------------------------------ ISCED 7
@gen("bayes")
def _(r):
    prev = r.choice([F(1, 100), F(1, 50), F(1, 20), F(1, 10), F(1, 5)])
    sens = r.choice([F(9, 10), F(19, 20), F(99, 100), F(4, 5)])
    fpr = r.choice([F(1, 10), F(1, 20), F(1, 100), F(1, 5)])
    post = sens * prev / (sens * prev + fpr * (1 - prev))
    R_ = lambda f: f"Rational({f.numerator},{f.denominator})"
    return item(f"A disease affects {fr(prev)} of people. A test detects it in {fr(sens)} of sick people and wrongly says positive for "
                f"{fr(fpr)} of healthy people. Someone tests positive. What is the probability they have the disease? (exact)",
                fr(post), "frac", f"({R_(sens)}*{R_(prev)})/({R_(sens)}*{R_(prev)}+{R_(fpr)}*(1-{R_(prev)}))")


@gen("taylor")
def _(r):
    a, n = r.choice([-3, -2, -1, 2, 3, 4]), r.randint(2, 5)
    if r.random() < 0.5:
        return item(f"Find the coefficient of x^{n} in the Taylor series of e^({a}x) about 0. (exact)", fr(F(a) ** n / math.factorial(n)), "frac",
                    f"series(exp({a}*x),x,0,{n + 1}).removeO().coeff(x,{n})")
    return item(f"Find the coefficient of x^{n} in the Taylor series of 1/(1 − {a}x) about 0.".replace("− -", "+ "), a ** n, "int",
                f"series(1/(1-({a})*x),x,0,{n + 1}).removeO().coeff(x,{n})")


@gen("markov")
def _(r):
    p = r.choice([F(1, 10), F(1, 5), F(1, 4), F(1, 3), F(1, 2), F(2, 5)])
    q = r.choice([F(1, 10), F(1, 5), F(1, 4), F(1, 3), F(1, 2), F(3, 5)])
    R_ = lambda f: f"Rational({f.numerator},{f.denominator})"
    return item(f"A two-state chain moves from A to B with probability {fr(p)} and from B to A with probability {fr(q)}. "
                "In the long run, what fraction of the time is it in state A? (exact)", fr(q / (p + q)), "frac",
                f"(lambda v: v[0]/(v[0]+v[1]))((Matrix([[1-{R_(p)},{R_(p)}],[{R_(q)},1-{R_(q)}]]).T-eye(2)).nullspace()[0])")


@gen("char_roots")
def _(r):
    r1, r2 = r.sample([i for i in range(-6, 7) if i], 2)
    b, c = -(r1 + r2), r1 * r2
    sb = f"+ {b}y′" if b > 0 else (f"− {-b}y′" if b < 0 else "")
    sc = f"+ {c}y" if c > 0 else f"− {-c}y"
    return item(f"For y″ {sb} {sc} = 0, find the larger root of the characteristic equation.".replace("  ", " "), max(r1, r2), "int",
                f"Max(*solve(x**2+({b})*x+({c}),x))")


@gen("radius_conv")
def _(r):
    a, k = r.randint(2, 9), r.randint(0, 2)
    nk = {0: "", 1: "n·", 2: "n²·"}[k]
    return item(f"Find the radius of convergence of the series Σ {nk}xⁿ / {a}ⁿ (n from 1 to ∞).", a, "int",
                f"1/limit(Abs((n+1)**{k}/{a}**(n+1))/Abs(n**{k}/{a}**n),n,oo)")


# ------------------------------------------------------------------ driver
def items_for(skill_id: str, n: int, seed: int) -> list[dict]:
    if skill_id not in GEN:
        return []
    r = random.Random(seed ^ zlib.crc32(skill_id.encode()))
    out, seen, tries = [], set(), 0
    while len(out) < n and tries < n * 30:
        tries += 1
        it = GEN[skill_id](r)
        key = it["prompt"] + it.get("svg", "") if it else None
        if it is None or key in seen:
            continue
        seen.add(key)
        it["id"] = f"{skill_id}-{len(out) + 1:03d}"
        out.append(it)
    return out
