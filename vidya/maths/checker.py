# Vidya Open: independent answer checker (second computation path, SymPy)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Re-derives every answer key with SymPy (or a separate rule) and compares it with the
generator's answer. A single mismatch blocks the pack build. The `verify` strings are
produced by our own generators (never by user input or an AI), so evaluating them is safe."""
from __future__ import annotations

from fractions import Fraction

import sympy as sp

x, y, k = sp.symbols("x y k")


def _median(vals):
    v = sorted(sp.Rational(a) for a in vals)
    n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


NS = {name: getattr(sp, name) for name in (
    "Rational", "sqrt", "pi", "sin", "cos", "log", "floor", "Mod", "gcd", "lcm", "solve", "Max", "diff",
    "integrate", "binomial", "factorial", "Matrix", "re", "im", "I", "limit", "summation", "primefactors")}
NS["min"] = min
NS.update({"exp": sp.exp, "series": sp.series, "eye": sp.eye, "Abs": sp.Abs, "oo": sp.oo, "n": sp.Symbol("n", positive=True, integer=True)})
NS.update({"x": x, "y": y, "k": k, "median": _median, "sum": sum, "zip": zip, "len": len, "sorted": sorted})


def _parse_answer(ans: str, typ: str):
    if typ == "int":
        return sp.Integer(int(ans))
    if typ == "frac":
        f = Fraction(ans)
        return sp.Rational(f.numerator, f.denominator)
    if typ == "dec":
        return sp.Float(ans)
    raise ValueError(typ)


def _isprime(n):
    return bool(sp.isprime(n))


P_, Q_, R_ = sp.symbols("P Q R")
TRUTH_EXPR = {"AND2": sp.And(P_, Q_), "OR2": sp.Or(P_, Q_), "IF2": sp.Implies(P_, Q_), "IFF2": sp.Equivalent(P_, Q_), "NOT1": sp.Not(P_),
              "AND3": sp.And(P_, Q_, R_), "OR3": sp.Or(P_, Q_, R_), "ANDOR3": sp.Or(sp.And(P_, Q_), R_), "ANDOR3B": sp.And(P_, sp.Or(Q_, R_)),
              "IFAND3": sp.Implies(P_, sp.And(Q_, R_)), "NOR2": sp.Not(sp.Or(P_, Q_)), "ORNOT3": sp.And(sp.Or(P_, Q_), sp.Not(R_)),
              "ORNOT2": sp.Or(P_, sp.Not(Q_)),
              "NOTAND2": sp.And(sp.Not(P_), Q_),
              "IFQP2": sp.Implies(Q_, P_),
              "NAND2": sp.Not(sp.And(P_, Q_)),
              "XOR2": sp.Equivalent(P_, sp.Not(Q_)),
              "ORAND3": sp.And(sp.Or(P_, Q_), sp.Or(P_, R_)),
              "CHAIN3": sp.And(sp.Implies(P_, Q_), sp.Implies(Q_, R_)),
              "NOTOR3": sp.Or(sp.Not(P_), sp.And(Q_, R_)),
              "ONE3": sp.Or(sp.And(P_, sp.Not(Q_), sp.Not(R_)), sp.And(sp.Not(P_), Q_, sp.Not(R_)), sp.And(sp.Not(P_), sp.Not(Q_), R_)),
              "TWO3": sp.Or(sp.And(P_, Q_), sp.And(P_, R_), sp.And(Q_, R_))}


def _truthcount(code, nvars):
    from itertools import product
    syms = [P_, Q_, R_][:nvars]
    nv = 3 if code == "ANDOR3B" else int(code[-1])
    syms = [P_, Q_, R_][:nv]
    return sum(bool(TRUTH_EXPR[code].subs(dict(zip(syms, vals)))) for vals in product([sp.true, sp.false], repeat=nv))


RULES = {
    "truthcount": lambda v, a: a == str(_truthcount(v[0], v[1])),
    "compare": lambda v, a: a == ("Group A" if v[0] > v[1] else "Group B"),
    "shape": lambda v, a: a.lower() == v,
    "time": lambda v, a: a == f"{v[0]}:{v[1]:02d}",
    "isprime": lambda v, a: a == ("Yes" if _isprime(v) else "No"),
    "logic": lambda v, a: a == str(bool({"AND": sp.And, "OR": sp.Or, "IF": sp.Implies, "IFF": sp.Equivalent,
                                         "NOT": lambda P, Q: sp.Not(P)}[v[0]](sp.true if v[1] else sp.false, sp.true if v[2] else sp.false))),
}


def check_item(it: dict) -> tuple[bool, str]:
    if "rule" in it:
        (name, val), = it["rule"].items()
        ok = RULES[name](val, it["answer"])
        if it["type"] == "choice" and it["answer"] not in it.get("choices", []):
            return False, "answer not among choices"
        return ok, f"rule {name}"
    if "verify" not in it:
        return False, "no verification path"
    expected = sp.nsimplify(eval(it["verify"], {"__builtins__": {}, **NS}))  # noqa: S307 (own generated code)
    got = _parse_answer(it["answer"], it["type"])
    if it["type"] == "dec":
        ok = abs(float(sp.N(expected)) - float(got)) <= float(it.get("tol", 1e-9)) + 1e-12
    else:
        ok = sp.simplify(expected - got) == 0
    return ok, f"expected {expected}"


def check_items(items: list[dict]) -> dict:
    fails = []
    for it in items:
        try:
            ok, why = check_item(it)
        except Exception as ex:  # any evaluation error is a failure, never skipped
            ok, why = False, f"error: {ex}"
        if not ok:
            fails.append({"id": it.get("id"), "prompt": it["prompt"], "answer": it["answer"], "why": why})
    return {"checked": len(items), "failed": len(fails), "failures": fails}
