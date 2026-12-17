# Vidya Open: maths answers re-solved by a second, independent program (D61 benchmark, facts only)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; 2) KP26 Research Lab, London, UK
# Note: Conducted independently; not an official Brunel University London project.
"""The maths pack's answers are made by the generator code (vidya/maths). This program does not import that code: it reads only
the question text as a learner sees it, solves it with its own parser (Python fractions), and compares. It reports how many
questions it could solve on its own (coverage) and every disagreement. Questions it cannot parse are counted, never guessed.
Writes runs/benchmarks/maths_second_solver.json."""
import hashlib, json, re, sys, time
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "packs" / "maths-en.json"
OPS = {"+": lambda a, b: a + b, "−": lambda a, b: a - b, "-": lambda a, b: a - b, "×": lambda a, b: a * b, "÷": lambda a, b: a / b}
NUM = r"(-?\d+(?:\.\d+)?(?:/\d+)?)"


def num(s: str) -> F:
    return F(s)


def norm(ans: str):
    ans = str(ans).strip()
    try:
        return F(ans)
    except (ValueError, ZeroDivisionError):
        return ans



def _expr(text):
    """Small recursive-descent evaluator over Fractions (no eval). Supports + − × ÷ ² ( ) and a/b."""
    toks = re.findall(r"\d+|[-+−×÷²()/]", text.replace(" ", ""))
    if "".join(toks) != text.replace(" ", ""):
        return None
    pos = [0]
    def peek(): return toks[pos[0]] if pos[0] < len(toks) else None
    def take(): pos[0] += 1; return toks[pos[0] - 1]
    def atom():
        t = peek()
        if t in ("-", "−"): take(); return -atom()
        if t == "(":
            take(); v = add()
            if take() != ")": raise ValueError
        elif t is not None and t.isdigit():
            v = F(int(take()))
            # a written fraction a/b is one number (binds tighter than × and ÷)
            if peek() == "/" and pos[0] + 1 < len(toks) and toks[pos[0] + 1].isdigit():
                take(); v = v / int(take())
        else:
            raise ValueError
        while peek() == "²": take(); v = v * v
        return v
    def mul():
        v = atom()
        while peek() in ("×", "÷"):
            o = take(); w = atom()
            v = v * w if o == "×" else v / w
        return v
    def add():
        v = mul()
        while peek() in ("+", "-", "−"):
            o = take(); w = mul(); v = v + w if o == "+" else v - w
        return v
    try:
        v = add()
        return v if pos[0] == len(toks) else None
    except (ValueError, ZeroDivisionError):
        return None


def solve(q: str):
    q = q.strip()
    m = re.fullmatch(NUM + r"\s*([+−\-×÷])\s*" + NUM + r"\s*=\s*\?\s*(\(simplify\))?", q)
    if m:
        return OPS[m.group(2)](num(m.group(1)), num(m.group(3)))
    m = re.fullmatch(r"How many (tens|ones|hundreds) are in (\d+)\?", q)
    if m:
        n = int(m.group(2)); return F({"ones": n % 10, "tens": (n // 10) % 10, "hundreds": (n // 100) % 10}[m.group(1)])
    m = re.fullmatch(r"Write (\d+)/(100|1000|10) as a decimal\.", q)
    if m:
        return F(int(m.group(1)), int(m.group(2)))
    m = re.fullmatch(r"Simplify (\d+)/(\d+) fully\.", q)
    if m:
        return F(int(m.group(1)), int(m.group(2)))
    m = re.fullmatch(r"What is (\d+)% of (\d+)\?", q)
    if m:
        return F(int(m.group(1)), 100) * int(m.group(2))
    m = re.fullmatch(r"What is (\d+) squared\?", q)
    if m:
        return F(int(m.group(1)) ** 2)
    m = re.fullmatch(r"A rectangle is (\d+) cm long and (\d+) cm wide\. What is its (area|perimeter) in cm²?\?", q) or \
        re.fullmatch(r"A rectangle is (\d+) cm long and (\d+) cm wide\. What is its (area|perimeter) in cm\?", q)
    if m:
        a, b = int(m.group(1)), int(m.group(2)); return F(a * b if m.group(3) == "area" else 2 * (a + b))
    m = re.fullmatch(r"A triangle has angles (\d+)° and (\d+)°\. What is the third angle in degrees\?", q)
    if m:
        return F(180 - int(m.group(1)) - int(m.group(2)))
    m = re.fullmatch(r"Find the (mean|median|range) of ([-\d, ]+)\.(?: \(fraction if needed\))?", q)
    if m:
        xs = sorted(F(int(x)) for x in m.group(2).split(","))
        if m.group(1) == "mean": return sum(xs) / len(xs)
        if m.group(1) == "range": return xs[-1] - xs[0]
        n = len(xs); return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2
    m = re.fullmatch(r"Solve (-?\d+)x ([+−-]) (\d+) = (-?\d+)\. x = \?", q)
    if m:
        a, c, rhs = int(m.group(1)), int(m.group(3)), int(m.group(4)); c = c if m.group(2) == "+" else -c; return F(rhs - c, a)
    m = re.fullmatch(r"Find the gradient of the line through \((-?\d+), (-?\d+)\) and \((-?\d+), (-?\d+)\)\.", q)
    if m:
        x1, y1, x2, y2 = map(int, m.groups()); return F(y2 - y1, x2 - x1)
    m = re.fullmatch(r"(\d+)\^(\d+) = \?", q)
    if m:
        return F(int(m.group(1)) ** int(m.group(2)))
    m = re.fullmatch(r"What is the smallest prime factor of (\d+)\? \(If \d+ is prime, type \d+\.\)", q)
    if m:
        n = int(m.group(1)); return F(next(d for d in range(2, n + 1) if n % d == 0))
    m = re.fullmatch(r"Find the (LCM|HCF) of (\d+) and (\d+)\.", q)
    if m:
        import math
        a, b = int(m.group(2)), int(m.group(3)); return F(math.gcd(a, b) if m.group(1) == "HCF" else a * b // math.gcd(a, b))
    m = re.fullmatch(r"A bag has (\d+) red and (\d+) blue balls\. One is picked at random\. What is P\((red|blue)\)\? \(simplest fraction\)", q)
    if m:
        r_, b_ = int(m.group(1)), int(m.group(2)); return F(r_ if m.group(3) == "red" else b_, r_ + b_)
    m = re.fullmatch(r"A right-angled triangle has shorter sides (\d+) and (\d+)\. How long is the hypotenuse\?", q)
    if m:
        import math
        h2 = int(m.group(1)) ** 2 + int(m.group(2)) ** 2; r_ = math.isqrt(h2); return F(r_) if r_ * r_ == h2 else None
    m = re.fullmatch(r"A right-angled triangle has hypotenuse (\d+) and one side (\d+)\. How long is the other side\?", q)
    if m:
        import math
        o2 = int(m.group(1)) ** 2 - int(m.group(2)) ** 2; r_ = math.isqrt(o2); return F(r_) if r_ * r_ == o2 else None
    m = re.fullmatch(r"Share (\d+) in the ratio (\d+) : (\d+)\. What is the (first|second) share\?", q)
    if m:
        t, a, b = map(int, m.groups()[:3]); return F(t * (a if m.group(4) == "first" else b), a + b)
    m = re.fullmatch(r"How many ways can you choose (\d+) items from (\d+) if order does not matter\?", q)
    if m:
        import math
        return F(math.comb(int(m.group(2)), int(m.group(1))))
    m = re.fullmatch(r"How many ways can you arrange (\d+) of (\d+) different items in a row\?", q)
    if m:
        import math
        return F(math.perm(int(m.group(2)), int(m.group(1))))
    m = re.fullmatch(r"A trial succeeds with probability (\d+)/(\d+)\. In (\d+) independent trials, what is P\(exactly (\d+) successes\)\? \(exact\)", q)
    if m:
        import math
        pr = F(int(m.group(1)), int(m.group(2))); n, k = int(m.group(3)), int(m.group(4)); return math.comb(n, k) * pr ** k * (1 - pr) ** (n - k)
    m = re.fullmatch(r"(\d+)\^(\d+) ([×÷]) \1\^(\d+) = \1\^k\. Find k\.", q)
    if m:
        return F(int(m.group(2)) + int(m.group(4)) if m.group(3) == "×" else int(m.group(2)) - int(m.group(4)))
    m = re.fullmatch(r"\((\d+)\^(\d+)\)\^(\d+) = \1\^k\. Find k\.", q)
    if m:
        return F(int(m.group(2)) * int(m.group(3)))
    m = re.fullmatch(r"f\(x\) = (\d+)x\^(\d+) ([+−]) (\d+)x\. Find f′\((-?\d+)\)\.", q)
    if m:
        a, n, b, x = int(m.group(1)), int(m.group(2)), int(m.group(4)), int(m.group(5)); b = b if m.group(3) == "+" else -b
        return F(a * n * x ** (n - 1) + b)
    m = re.fullmatch(r"Find the (area|circumference) of a circle of radius (\d+), to 1 decimal place\.", q)
    if m:
        import math
        r_ = int(m.group(2)); v = math.pi * r_ * r_ if m.group(1) == "area" else 2 * math.pi * r_
        return F(str(round(v + 1e-12, 1)))
    m = re.fullmatch(r"log base (\d+) of (\d+) = \?", q)
    if m:
        b_, n = int(m.group(1)), int(m.group(2)); k = 0; v = 1
        while v < n: v *= b_; k += 1
        return F(k) if v == n else None
    m = re.fullmatch(r"(.+) = \?(?: \(simplest form\))?", q)
    if m and re.fullmatch(r"[\d\s+\-−×÷²()/]+", m.group(1)):
        v = _expr(m.group(1))
        if v is not None: return v
    m = re.fullmatch(r"Write (\d+) (cm|mm|m|g|ml) in (metres|centimetres|kilograms|litres)\.", q)
    if m:
        f = {("cm", "metres"): F(1, 100), ("mm", "centimetres"): F(1, 10), ("m", "centimetres"): F(100),
             ("g", "kilograms"): F(1, 1000), ("ml", "litres"): F(1, 1000)}.get((m.group(2), m.group(3)))
        return F(int(m.group(1))) * f if f is not None else None
    m = re.fullmatch(r"Two angles lie on a straight line\. One is (\d+)°\. What is the other\?", q)
    if m:
        return F(180 - int(m.group(1)))
    m = re.fullmatch(r"Find (-?\d+)x ([+−]) (\d+) when x = (-?\d+)\.", q)
    if m:
        a, b_, x = int(m.group(1)), int(m.group(3)), int(m.group(4)); return F(a * x + (b_ if m.group(2) == "+" else -b_))
    m = re.fullmatch(r"f\(x\) = (\d+)x ([+−]) (\d+) and g\(x\) = x²\. Find f\(g\((-?\d+)\)\)\.", q)
    if m:
        a, b_, x = int(m.group(1)), int(m.group(3)), int(m.group(4)); return F(a * x * x + (b_ if m.group(2) == "+" else -b_))
    m = re.fullmatch(r"Solve x² ([+−]) (\d+)x ([+−]) (\d+) = 0\. Give the (larger|smaller) root\.", q)
    if m:
        import math
        b_ = int(m.group(2)) * (1 if m.group(1) == "+" else -1); c = int(m.group(4)) * (1 if m.group(3) == "+" else -1)
        disc = b_ * b_ - 4 * c; r_ = math.isqrt(disc) if disc >= 0 else -1
        if r_ < 0 or r_ * r_ != disc: return None
        roots = (F(-b_ - r_, 2), F(-b_ + r_, 2)); return roots[1] if m.group(5) == "larger" else roots[0]
    m = re.fullmatch(r"Solve: (\d*)x ([+−]) (\d*)y = (-?\d+) and (\d*)x ([+−]) (\d*)y = (-?\d+)\. Find (x|y)\.", q)
    if m:
        g = m.groups(); n = lambda t: int(t) if t else 1
        a1, b1, c1 = n(g[0]), n(g[2]) * (1 if g[1] == "+" else -1), int(g[3])
        a2, b2, c2 = n(g[4]), n(g[6]) * (1 if g[5] == "+" else -1), int(g[7])
        det = a1 * b2 - a2 * b1
        if det == 0: return None
        return F(c1 * b2 - c2 * b1, det) if g[8] == "x" else F(a1 * c2 - a2 * c1, det)
    m = re.fullmatch(r"Find the population variance of ([-\d, ]+)\. \(exact fraction\)", q)
    if m:
        xs = [F(int(x)) for x in m.group(1).split(",")]; mu = sum(xs) / len(xs)
        return sum((x - mu) ** 2 for x in xs) / len(xs)
    m = re.fullmatch(r"Find the (real|imaginary) part of \((-?\d+) ([+−]) (\d+)i\)\((-?\d+) ([+−]) (\d+)i\)\.", q)
    if m:
        g = m.groups(); a, b_ = int(g[1]), int(g[3]) * (1 if g[2] == "+" else -1); c, d = int(g[4]), int(g[6]) * (1 if g[5] == "+" else -1)
        return F(a * c - b_ * d) if g[0] == "real" else F(a * d + b_ * c)
    m = re.fullmatch(r"X takes (.+)\. Find E\[X\]\. \(exact\)", q)
    if m:
        pairs = re.findall(r"(-?\d+) with probability (\d+)/(\d+)", m.group(1))
        ps = [F(int(n), int(d)) for _, n, d in pairs]
        return sum(int(v) * pr for (v, _, _), pr in zip(pairs, ps)) if sum(ps) == 1 else None
    m = re.fullmatch(r"Find the limit as x → (-?\d+) of \(x² (?:([+−]) (\d+)x)?(?: ?([+−]) (\d+))?\) / \(x ([+−]) (\d+)\)\.", q)
    if m:
        g = m.groups(); a = int(g[0]); sg = lambda t: 1 if t == "+" else -1
        b_ = sg(g[1]) * int(g[2]) if g[2] else 0; c = sg(g[3]) * int(g[4]) if g[4] else 0
        k = sg(g[5]) * int(g[6])
        if a + k != 0 or a * a + b_ * a + c != 0: return None
        return F(2 * a + b_)
    m = re.fullmatch(r"The truth table for '(.+)' has (\d+) rows \(all true/false choices of [pqr, and]+\)\. In how many rows is it true\?", q)
    if m:
        import itertools
        e = m.group(1); n = {2: 1, 4: 2, 8: 3}[int(m.group(2))]; vs = "pqr"[:n]
        special = {"exactly one of p, q, r is true": lambda t: sum(t) == 1, "at least two of p, q, r are true": lambda t: sum(t) >= 2}
        if e in special:
            f = special[e]
        else:
            x = e.replace("if and only if", "==")
            unit = r"(\([^()]*\)|NOT [pqr]|[pqr])"
            for _ in range(3): x = re.sub(r"if " + unit + r" then " + unit, r"((not \1) or \2)", x)
            x = x.replace("NOT", "not").replace("AND", "and").replace("OR", "or")
            x = re.sub(r"not ([pqr])", r"(not \1)", x)
            if not re.fullmatch(r"[pqr()=\s]*(?:(?:not|and|or)[pqr()=\s]*)*", x): return None
            f = lambda t, x=x: bool(eval(x, {"__builtins__": {}}, dict(zip(vs, t))))
        return F(sum(1 for t in itertools.product([False, True], repeat=n) if f(t)))
    m = re.fullmatch(r"Find the determinant of \[\[(-?\d+), (-?\d+)\], \[(-?\d+), (-?\d+)\]\]\.", q)
    if m:
        a, b_, c, d = map(int, m.groups()); return F(a * d - b_ * c)
    m = re.fullmatch(r"Find the largest eigenvalue of \[\[(-?\d+), (-?\d+)\], \[(-?\d+), (-?\d+)\]\]\.", q)
    if m:
        import math
        a, b_, c, d = map(int, m.groups()); tr, det = a + d, a * d - b_ * c; disc = tr * tr - 4 * det
        r_ = math.isqrt(disc) if disc >= 0 else -1
        return F(tr + r_, 2) if r_ >= 0 and r_ * r_ == disc else None
    m = re.fullmatch(r"Find the dot product of \(([-\d, ]+)\) and \(([-\d, ]+)\)\.", q)
    if m:
        u = [int(x) for x in m.group(1).split(",")]; v = [int(x) for x in m.group(2).split(",")]
        return F(sum(a * b_ for a, b_ in zip(u, v))) if len(u) == len(v) else None
    m = re.fullmatch(r"Find the magnitude of the vector \(([-\d, ]+)\)\.", q)
    if m:
        import math
        s2 = sum(int(x) ** 2 for x in m.group(1).split(",")); r_ = math.isqrt(s2); return F(r_) if r_ * r_ == s2 else None
    m = re.fullmatch(r"For y″(?: ([+−]) (\d+)y′)? ([+−]) (\d+)y = 0, find the (larger|smaller) root of the characteristic equation\.", q)
    if m:
        import math
        g = m.groups(); b_ = (1 if g[0] == "+" else -1) * int(g[1]) if g[1] else 0; c = (1 if g[2] == "+" else -1) * int(g[3])
        disc = b_ * b_ - 4 * c; r_ = math.isqrt(disc) if disc >= 0 else -1
        if r_ < 0 or r_ * r_ != disc: return None
        return F(-b_ + r_, 2) if g[4] == "larger" else F(-b_ - r_, 2)
    m = re.fullmatch(r"Find the determinant of \[\[(-?\d+), (-?\d+), (-?\d+)\], \[(-?\d+), (-?\d+), (-?\d+)\], \[(-?\d+), (-?\d+), (-?\d+)\]\]\.", q)
    if m:
        a, b_, c, d, e, f, g, h, i = map(int, m.groups())
        return F(a * (e * i - f * h) - b_ * (d * i - f * g) + c * (d * h - e * g))  # cofactor expansion along row 1
    m = re.fullmatch(r"Find the radius of convergence of the series Σ (?:n(?:²)?·)?xⁿ / (\d+)ⁿ \(n from 1 to ∞\)\.", q)
    if m:
        return F(int(m.group(1)))  # ratio test: polynomial factor in n does not change the radius
    m = re.fullmatch(r"Find the coefficient of x\^(\d+) in the Taylor series of 1/\(1 \+ (\d+)x\) about 0\.", q)
    if m:
        return F((-int(m.group(2))) ** int(m.group(1)))  # geometric series in (−kx)
    m = re.fullmatch(r"Find the coefficient of x\^(\d+) in the Taylor series of e\^\((-?)(\d+)x\) about 0\. \(exact\)", q)
    if m:
        import math
        n = int(m.group(1)); k = -int(m.group(3)) if m.group(2) else int(m.group(3))
        return F(k ** n, math.factorial(n))
    m = re.fullmatch(r"How many (centimetres|metres|millilitres|grams) are in (\d+) (m|km|litres|kg)\?", q)
    if m:
        f = {("centimetres", "m"): 100, ("metres", "km"): 1000, ("millilitres", "litres"): 1000, ("grams", "kg"): 1000}.get((m.group(1), m.group(3)))
        return F(int(m.group(2)) * f) if f else None
    m = re.fullmatch(r"Find the coefficient of x\^(\d+) in the Taylor series of 1/\(1 − (\d+)x\) about 0\.", q)
    if m:
        return F(int(m.group(2)) ** int(m.group(1)))
    m = re.fullmatch(r"√(\d+) = \?", q)
    if m:
        import math
        n = int(m.group(1)); r_ = math.isqrt(n); return F(r_) if r_ * r_ == n else None
    m = re.fullmatch(r"Evaluate the integral of (\d+)x\^(\d+) dx from (-?\d+) to (-?\d+)\. \(exact\)", q)
    if m:
        a, n, lo, hi = map(int, m.groups()); return F(a, n + 1) * (F(hi) ** (n + 1) - F(lo) ** (n + 1))
    m = re.fullmatch(r"Find term number (\d+) of the sequence (-?\d+), (-?\d+), (-?\d+), (-?\d+), …", q)
    if m:
        k, *t = map(int, m.groups()); d = t[1] - t[0]
        if all(t[i + 1] - t[i] == d for i in range(3)): return F(t[0] + (k - 1) * d)
        return None
    m = re.fullmatch(r"A right triangle has hypotenuse (\d+) and angle (\d+)°\. Find the side (opposite|adjacent to) the angle, to 1 d\.p\.", q)
    if m:
        import math
        h, a = int(m.group(1)), math.radians(int(m.group(2)))
        v = h * (math.sin(a) if m.group(3) == "opposite" else math.cos(a)); return F(str(round(v + 1e-12, 1)))
    m = re.fullmatch(r"Find the least-squares slope b for the points ((?:\(-?\d+, -?\d+\)(?:, )?)+)\. \(exact\)", q)
    if m:
        pts = [(F(int(x)), F(int(y))) for x, y in re.findall(r"\((-?\d+), (-?\d+)\)", m.group(1))]
        n = len(pts); mx = sum(x for x, _ in pts) / n; my = sum(y for _, y in pts) / n
        sxx = sum((x - mx) ** 2 for x, _ in pts)
        return sum((x - mx) * (y - my) for x, y in pts) / sxx if sxx else None
    m = re.fullmatch(r"Find the sum to infinity of the geometric series with first term (-?\d+) and ratio (-?\d+)/(\d+)\. \(exact\)", q)
    if m:
        a, r_ = F(int(m.group(1))), F(int(m.group(2)), int(m.group(3))); return a / (1 - r_) if abs(r_) < 1 else None
    m = re.fullmatch(r"Find the sum of the first (\d+) terms of the geometric series with first term (-?\d+) and ratio (-?\d+)/(\d+)\. \(exact\)", q)
    if m:
        n, a = int(m.group(1)), F(int(m.group(2))); r_ = F(int(m.group(3)), int(m.group(4)))
        return sum(a * r_ ** i for i in range(n))
    m = re.fullmatch(r"A disease affects (\d+)/(\d+) of people\. A test detects it in (\d+)/(\d+) of sick people and wrongly says positive for (\d+)/(\d+) of healthy people\. Someone tests positive\. What is the probability they have the disease\? \(exact\)", q)
    if m:
        g = list(map(int, m.groups())); pd, se, fp = F(g[0], g[1]), F(g[2], g[3]), F(g[4], g[5])
        return pd * se / (pd * se + (1 - pd) * fp)
    m = re.fullmatch(r"A two-state chain moves from A to B with probability (\d+)/(\d+) and from B to A with probability (\d+)/(\d+)\. In the long run, what fraction of the time is it in state (A|B)\? \(exact\)", q)
    if m:
        ab, ba = F(int(m.group(1)), int(m.group(2))), F(int(m.group(3)), int(m.group(4)))
        pa = ba / (ab + ba); return pa if m.group(5) == "A" else 1 - pa
    return None


def solve_picture(q: str, svg: str):
    """Picture questions (added 2026-11-28): reads only the drawing's geometry (shapes, positions, hand angles, bar heights,
    axis labels). It never reads the picture's title or aria-label, because those are written by the generator."""
    import math
    body = re.sub(r"<title>.*?</title>", "", svg)
    def bars():
        grid = [float(y) for y in re.findall(r'<line x1="[\d.]+" y1="([\d.]+)" x2="[\d.]+" y2="[\d.]+" stroke="#ddd"', body)]
        nums = [F(v) for v in re.findall(r'<text x="[\d.]+" y="[\d.]+" font-size="11" text-anchor="end">(-?\d+)</text>', body)]
        if len(grid) < 2 or len(grid) != len(nums): return {}
        rects = re.findall(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)" fill=', body)
        labels = {float(x): t for x, t in re.findall(r'<text x="([\d.]+)" y="\d+" font-size="12" text-anchor="middle">(\w+)</text>', body)}
        val = {}
        for x, y, w, hgt in rects:
            cx = float(x) + float(w) / 2; top = float(y)
            hit = [n for g, n in zip(grid, nums) if abs(g - top) < 0.01]     # read the bar top off the grid line it reaches
            if cx in labels and len(hit) == 1: val[labels[cx]] = hit[0]
        return val
    m = re.fullmatch(r"How many (\w+)\?", q)
    if m and 'stroke="#ddd"' in body:                        # a bar chart: read the named bar
        v = bars().get(m.group(1)); return v
    m = re.fullmatch(r"How many \w+\?", q)
    if m:
        n = len(re.findall(r'<g class="obj"', body)); return F(n) if n else None
    if q == "Which group has more?":
        panels = [(float(x), float(x) + float(w)) for x, w in re.findall(r'<rect x="([\d.]+)" y="[\d.]+" width="([\d.]+)" height="[\d.]+" rx=', body)]
        if len(panels) != 2: return None
        xs = [float(re.search(r'(?:translate\(|points="|cx="|x=")([\d.]+)', g).group(1)) for g in re.findall(r'<g class="obj"[^>]*>.{0,40}', body)]
        a = sum(panels[0][0] <= x <= panels[0][1] for x in xs); b = sum(panels[1][0] <= x <= panels[1][1] for x in xs)
        if a + b != len(xs) or a == b: return None
        return "Group A" if a > b else "Group B"
    if q == "What shape is this?":
        g = re.search(r"<g transform=[^>]*>(.*?)</g>", body)
        if not g: return None
        e = g.group(1)
        if e.startswith("<circle"): return "Circle"
        mp = re.match(r'<polygon points="([^"]+)"', e)
        if mp: return "Triangle" if len(mp.group(1).split()) == 3 else None
        mr = re.match(r'<rect x="[\d.]+" y="[\d.]+" width="([\d.]+)" height="([\d.]+)"', e)
        if mr: return "Square" if float(mr.group(1)) == float(mr.group(2)) else "Rectangle"
        return None
    if q == "What time does the clock show?":
        hands = [(float(x2) - float(x1), float(y2) - float(y1)) for x1, y1, x2, y2 in
                 re.findall(r'<line x1="([\d.]+)" y1="([\d.]+)" x2="([\d.]+)" y2="([\d.]+)" stroke="[^"]+" stroke-width', body)]
        if len(hands) != 2: return None
        hands.sort(key=lambda d: math.hypot(*d))          # short hand = hours, long hand = minutes
        ang = [math.degrees(math.atan2(dx, -dy)) % 360 for dx, dy in hands]   # clockwise from 12
        mins = round(ang[1] / 6) % 60
        h = round((ang[0] - mins * 0.5) / 30) % 12 or 12
        return f"{h}:{mins:02d}"
    if q.startswith("What fraction of the bar is shaded?"):
        fills = re.findall(r'<rect [^>]*fill="(#[0-9a-fA-F]+)"', body)
        if not fills: return None
        return F(sum(f.lower() != "#fff" for f in fills), len(fills))
    m = re.fullmatch(r"How many more (\w+) than (\w+)\? \(can be negative\)", q)
    if m:
        val = bars()
        if m.group(1) not in val or m.group(2) not in val: return None
        return val[m.group(1)] - val[m.group(2)]
    return None


def main():
    pack = json.loads(PACK.read_text(encoding="utf-8"))
    total = solved = agree = pic_solved = 0; dis, unparsed = [], {}
    for sk in pack["skills"]:
        for it in sk["items"]:
            total += 1
            r = solve(it["prompt"])
            if r is None and it.get("svg"):
                r = solve_picture(it["prompt"], it["svg"])
                if r is not None: pic_solved += 1
            if r is None:
                key = re.sub(r"\d+", "N", it["prompt"])[:60]; unparsed[key] = unparsed.get(key, 0) + 1
                continue
            solved += 1
            a = norm(it.get("answer"))
            same = (isinstance(a, F) and a == r) or (isinstance(r, str) and r == str(it.get("answer")).strip())
            if not same and it["type"] == "dec" and isinstance(a, F):
                same = abs(float(a) - float(r)) < 1e-9
            if same:
                agree += 1
            else:
                dis.append({"skill": sk["id"], "prompt": it["prompt"], "pack_answer": it.get("answer"), "second_solver": str(r)})
    out = {"pack": "packs/maths-en.json", "pack_sha256": hashlib.sha256(PACK.read_bytes()).hexdigest(), "questions": total,
           "solved_independently": solved, "coverage": round(solved / total, 4), "agree": agree, "disagree": len(dis),
           "solved_from_picture": pic_solved,
           "disagreements": dis, "unparsed_patterns_top": sorted(unparsed.items(), key=lambda x: -x[1])[:25],
           "note": "the second solver reads only what a learner sees: the question text and, for picture questions, the drawing's geometry (never its title or aria-label); it never imports the generator code",
           "date_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "author": {"name": "KEYUR SHAILESHKUMAR PATEL", "orcid": "https://orcid.org/0009-0008-5261-043X"}}
    (ROOT / "runs" / "benchmarks").mkdir(parents=True, exist_ok=True)
    (ROOT / "runs" / "benchmarks" / "maths_second_solver.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print({k: out[k] for k in ("questions", "solved_independently", "solved_from_picture", "coverage", "agree", "disagree")})
    for d in dis[:10]: print(d)
    return out


if __name__ == "__main__":
    sys.exit(0 if main()["disagree"] == 0 else 1)
