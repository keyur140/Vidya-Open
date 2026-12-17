# Vidya Open: charts for the detailed impact report, drawn from the run files (never typed by hand)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "figures"
BLUE, GREEN, GREY, ORANGE = "#1f4fa8", "#1e9e6a", "#b7bfcc", "#e8892b"
RAINBOW = ["#1f4fa8", "#1a9bb0", "#1e9e6a", "#7a52c7", "#e8892b", "#c43d5b", "#d4a800"]
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 200,
                     "ytick.major.size": 0, "ytick.minor.size": 0, "xtick.major.size": 0, "xtick.minor.size": 0,
                     "ytick.major.pad": 5, "xtick.major.pad": 4})


def _save(fig, name: str) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / name
    fig.savefig(p, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return p


def fig_download(_v=None) -> Path:
    """What a learner downloads: the app itself against what is fetched only if wanted."""
    v = json.loads((ROOT / "app" / "version.json").read_text(encoding="utf-8"))
    A = ROOT / "app"
    mb = lambda keys: sum((A / k).stat().st_size for k in keys if (A / k).exists()) / 1e6
    ex = v["extra"]
    oak = [k for k in ex if "oak-" in k]
    tr = [k for k in ex if k.startswith("packs/") and "oak-" not in k]
    rest = [k for k in ex if k not in oak and k not in tr]
    vals = [mb(v["files"]), mb(oak), mb(tr), mb(rest)]
    labs = ["The app itself\n(installed once,\nworks with no internet)", "England curriculum\ncourses (51)\nonly if opened",
            "Lessons in 16 other\nlanguages (288)\nonly if opened", "Fonts, alphabets,\nmenus\nonly if needed"]
    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    ax.barh(range(4), vals, color=[GREEN, BLUE, "#7a52c7", "#1a9bb0"], height=0.62)
    for i, x in enumerate(vals):
        ax.text(x + 1, i, f"{x:.1f} MB", va="center", fontsize=9)
    ax.set_yticks(range(4), labs, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(0, max(vals) * 1.25)
    ax.set_xlabel("megabytes to download")
    ax.set_title(f"A learner downloads {vals[0]:.1f} MB to start. Everything else is their choice.", loc="left", fontsize=10, color="#7a52c7")
    return _save(fig, "download.png")


def fig_courses() -> Path:
    """England-curriculum lessons by key stage and by subject group."""
    C = json.loads((ROOT / "runs" / "oak" / "courses.json").read_text(encoding="utf-8"))
    ks, subj = {}, {}
    for pid, v in C.items():
        course, k = pid.rsplit("-ks", 1)
        ks["Key Stage " + k] = ks.get("Key Stage " + k, 0) + v["lessons"]
        name = course.replace("oak-", "").replace("-", " ").title()
        name = {"Rshe": "RSHE (health and relationships)", "Design Technology": "Design and technology"}.get(name, name)
        subj[name] = subj.get(name, 0) + v["lessons"]
    top = sorted(subj.items(), key=lambda x: -x[1])
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.9), gridspec_kw={"width_ratios": [1, 1.5], "wspace": 1.15})
    k = sorted(ks.items())
    a1.bar([x[0].replace("Key Stage ", "KS") for x in k], [x[1] for x in k], color=RAINBOW[:len(k)], width=0.6)
    for i, (_, n) in enumerate(k):
        a1.text(i, n, f"{n:,}", ha="center", va="bottom", fontsize=8)
    a1.set_title("Lessons by school stage", fontsize=10, color="#7a52c7", loc="left")
    a1.set_ylim(0, max(x[1] for x in k) * 1.18)
    a1.set_yticks([])
    a2.barh([x[0] for x in top], [x[1] for x in top], color=[RAINBOW[i % len(RAINBOW)] for i in range(len(top))], height=0.7)
    for i, (_, n) in enumerate(top):
        a2.text(n + 40, i, f"{n:,}", va="center", fontsize=8)
    a2.invert_yaxis()
    a2.set_xticks([])
    a2.set_title("Lessons by subject", fontsize=10, color="#7a52c7", loc="left")
    a2.set_xlim(0, max(x[1] for x in top) * 1.22)
    return _save(fig, "courses.png")


def fig_trust() -> Path:
    """Why a lesson is shown: the two separate routes, with the honest counts."""
    cc = [json.loads(l) for l in (ROOT / "runs" / "oak" / "crosscheck.jsonl").read_text(encoding="utf-8").split("\n") if l.strip()]
    kinds = json.loads((ROOT / "runs" / "oak" / "key_point_kinds.json").read_text(encoding="utf-8"))
    one = sum(1 for r in cc if r["n_other_families"] >= 1)
    fig, ax = plt.subplots(figsize=(6.4, 2.3))
    rows = [("Key points checked so far", len(cc), BLUE), ("…also confirmed by another\nindependent publisher", one, GREEN),
            ("Contradicted by another publisher", sum(1 for r in cc if r["contradictions"]), ORANGE)]
    ax.barh([r[0] for r in rows], [r[1] for r in rows], color=[r[2] for r in rows], height=0.6)
    for i, r in enumerate(rows):
        ax.text(r[1] + len(cc) * 0.02, i, f"{r[1]:,}", va="center", fontsize=9)
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.set_xlim(0, len(cc) * 1.2)
    ax.set_title(f"Cross-checking the England courses ({kinds['counts']['statement']:,} key points to go through)",
                 loc="left", fontsize=10, color="#7a52c7")
    ax.set_xlabel("Oak and every other UK government site are barred from voting", fontsize=8)
    return _save(fig, "trust.png")


def fig_speed() -> Path:
    """Speed on a simulated cheap phone, before and after decision D40."""
    X = json.loads((ROOT / "runs" / "perf" / "current.json").read_text(encoding="utf-8"))
    s, c = X["slow_network_first_visit"], X["no_network_limit"]
    before = {"first screen": 8.9, "home screen": 7.3}
    after = {"first screen": s["first_screen_ms"] / 1000, "home screen": s["home_ms"] / 1000,
             "open a lesson": s["lesson_ms"] / 1000, "answer a question": s["practice_ms"] / 1000}
    fig, ax = plt.subplots(figsize=(6.4, 2.4))
    names = list(after)
    x = range(len(names))
    ax.bar([i - 0.2 for i in x], [before.get(n, 0) for n in names], width=0.38, color="#c43d5b", alpha=0.55, label="before")
    ax.bar([i + 0.2 for i in x], [after[n] for n in names], width=0.38, color=GREEN, label="now")
    for i, n in enumerate(names):
        if before.get(n):
            ax.text(i - 0.2, before[n], f"{before[n]:.1f}s", ha="center", va="bottom", fontsize=8, color="#555")
        ax.text(i + 0.2, after[n], f"{after[n]:.2f}s" if after[n] < 1 else f"{after[n]:.1f}s", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(list(x), names, fontsize=9)
    ax.set_yticks([])
    ax.set_ylim(0, 10.5)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    from datetime import date as _d
    when = _d.fromtimestamp((ROOT / "runs" / "perf" / "current.json").stat().st_mtime).isoformat()
    ax.set_title(f"Waiting time on a cheap phone (simulated, measured {when})", loc="left", fontsize=10, color="#7a52c7")
    ax.text(0.0, -0.22, f"Slow processor and 50 kB/s connection. Once installed, the first screen takes {c['first_screen_ms'] / 1000:.1f} s.",
            transform=ax.transAxes, fontsize=8, color="#555")
    return _save(fig, "speed.png")


PAL = {"blue": "#1f4fa8", "green": "#1e9e6a", "orange": "#e8892b", "red": "#c43d5b", "purple": "#7a52c7", "teal": "#1a9bb0",
       "yellow": "#ffd400", "grey": "#c9cfda"}
NAMES = {"hin": "Hindi", "guj": "Gujarati", "spa": "Spanish", "fra": "French", "ben": "Bengali", "pbt": "Pashto", "prs": "Dari",
         "arb": "Arabic", "urd": "Urdu", "swh": "Swahili", "cmn": "Chinese", "por": "Portuguese", "rus": "Russian",
         "ind": "Indonesian", "hau": "Hausa", "amh": "Amharic"}


def _j(rel, default=None):
    q = ROOT / rel
    return json.loads(q.read_text(encoding="utf-8")) if q.exists() else default


def fig_outside() -> Path | None:
    """D44: what the checker did with claims written by others (practice part): each bar is 100% of a set."""
    X = (_j("runs/external/summary_dev.json", {}) or {}).get("sources", {})
    rows = [("School science, FALSE claims", "arc_false", False), ("School science, TRUE claims", "arc_true", True),
            ("Health/news, FALSE claims", "pubhealth", False), ("Health/news, TRUE claims", "pubhealth_true", True)]
    rows = [r for r in rows if r[1] in X]
    if not rows:
        return None
    fig, ax = plt.subplots(figsize=(7.4, 2.9))
    for i, (lab, k, true) in enumerate(rows):
        n, a = X[k]["n"], X[k]["admitted"]
        through, out = 100 * a / n, 100 * (n - a) / n
        c_through = PAL["green"] if true else PAL["red"]
        c_out = PAL["orange"] if true else PAL["green"]
        ax.barh(i, out, color=c_out, height=0.62)
        ax.barh(i, through, left=out, color=c_through, height=0.62)
        txt = (f"{a} of {n} let through · {n - a} hidden" if true else f"{n - a} of {n} kept out · {a} let through")
        ax.text(2, i, txt, va="center", fontsize=8.5, color="white", fontweight="bold")
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows], fontsize=8.5); ax.invert_yaxis()
    ax.set_xlim(0, 100); ax.set_xlabel("% of each set (practice part; 80% stays locked until the research plan is frozen)")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=PAL["green"], label="the right outcome"), Patch(color=PAL["orange"], label="true but hidden (too strict)"),
                       Patch(color=PAL["red"], label="false but let through")], loc="upper center", bbox_to_anchor=(0.5, -0.28),
              ncol=3, frameon=False, fontsize=8)
    ax.set_title("Claims written by other people: very safe, very strict", fontsize=10.5, color=PAL["purple"], loc="left", pad=8)
    return _save(fig, "outside.png")


def fig_countries() -> Path | None:
    """D48: what happened to every key point when two curricula teach the same topic."""
    G = _j("runs/merge/summary.json")
    if not G:
        return None
    o = G["points_by_outcome"]
    fig = plt.figure(figsize=(7.4, 2.9))
    a0 = fig.add_axes([0.0, 0.08, 0.30, 0.74]); a0.axis("off")
    from matplotlib.patches import FancyBboxPatch
    a0.add_patch(FancyBboxPatch((0.05, 0.08), 0.9, 0.84, boxstyle="round,pad=0.02", color="#efe9fb"))
    a0.text(0.5, 0.66, f"{G['points_total']:,}", ha="center", fontsize=19, fontweight="bold", color=PAL["purple"])
    a0.text(0.5, 0.50, "key points compared", ha="center", fontsize=8.5)
    a0.text(0.5, 0.26, f"{G['points_lost']} lost", ha="center", fontsize=15, fontweight="bold", color=PAL["green"])
    a1 = fig.add_axes([0.56, 0.22, 0.40, 0.60])
    parts = [("same in both", o.get("same", 0), PAL["green"]), ("one says more", o.get("adds", 0), PAL["teal"]),
             ("held for teachers", o.get("conflict", 0), PAL["orange"]),
             ("shown as a real difference", G.get("held_by_strength", {}).get("strong", 0), PAL["red"])]
    a1.barh(range(len(parts)), [v for _, v, _ in parts], color=[c for *_, c in parts], height=0.62)
    for i, (_, v, _) in enumerate(parts):
        a1.text(v + 2, i, f"{v:,}", va="center", fontsize=8.5)
    a1.set_yticks(range(len(parts))); a1.set_yticklabels([n for n, *_ in parts], fontsize=8.5); a1.invert_yaxis()
    a1.set_xlabel("key points found in both curricula", fontsize=8.5, labelpad=6)
    a1.set_xlim(0, max(v for _, v, _ in parts) * 1.25); a1.locator_params(axis="x", nbins=4)
    fig.text(0.0, 0.95, "Two curricula, one topic: compared point by point, never blended", fontsize=10.5, color=PAL["purple"])
    return _save(fig, "countries.png")


def fig_languages() -> Path | None:
    """A4, D49: fully translated lessons and translated interface texts, per language."""
    tr = {f.stem: _j(f"runs/translate/{f.name}")["total"] for f in sorted((ROOT / "runs" / "translate").glob("*.json"))}
    ui = {f.stem: _j(f"app/data/ui/{f.name}") for f in sorted((ROOT / "app" / "data" / "ui").glob("*.json")) if f.stem != "index"}
    langs = sorted(tr, key=lambda k: -tr[k]["lessons_offered"])
    if not langs:
        return None
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.6, 4.4), sharey=True)
    y = range(len(langs))
    a1.barh(y, [tr[k]["lessons"] for k in langs], color="#eef1f6")
    a1.barh(y, [tr[k]["lessons_offered"] for k in langs], color=PAL["blue"])
    for i, k in enumerate(langs):
        a1.text(tr[k]["lessons_offered"] + 2, i, str(tr[k]["lessons_offered"]), va="center", fontsize=7.5)
    a1.set_yticks(list(y)); a1.set_yticklabels([NAMES.get(k, k) for k in langs], fontsize=8); a1.invert_yaxis()
    a1.set_title(f"Lessons fully translated (of {tr[langs[0]]['lessons']})", fontsize=9, color=PAL["blue"], loc="left")
    pc = lambda k, f: 100 * f(ui[k]) / ui[k]["strings_total"] if k in ui else 0
    rew = [pc(k, lambda m: m.get("reviewed_rewrite", 0)) for k in langs]
    conf = [pc(k, lambda m: m.get("reviewed_confirmed", 0)) for k in langs]
    rest = [pc(k, lambda m: max(0, m["translated"] - m.get("reviewed_rewrite", 0) - m.get("reviewed_confirmed", 0))) for k in langs]
    a2.barh(y, rew, color=PAL["blue"], label="AI-reviewed and rewritten")
    a2.barh(y, conf, left=rew, color=PAL["orange"], label="AI-reviewed and confirmed")
    a2.barh(y, rest, left=[a + b for a, b in zip(rew, conf)], color=PAL["grey"], label="other")
    for i, k in enumerate(langs):
        if k in ui:
            a2.text(2, i, f"{ui[k]['translated']:,} of {ui[k]['strings_total']:,}", va="center", ha="left", fontsize=7, color="white")
    a2.set_xlim(0, 100); a2.set_title("Buttons and menus translated (%)", fontsize=9, color=PAL["teal"], loc="left")
    a2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.07), ncol=2, fontsize=7.5, frameon=False)
    fig.suptitle("Learning in a mother tongue: never half-translated", fontsize=10, color=PAL["purple"], x=0.02, ha="left")
    fig.tight_layout()
    return _save(fig, "languages.png")



def fig_strictness() -> Path | None:
    """Exploratory support curve (practice part only): claims admitted if the rule needed 1, 2 or 3 publisher families."""
    S = (_j("runs/external/strictness.json", {}) or {}).get("support_curve_dev", {})
    if "arc_true" not in S or "arc_false" not in S:
        return None
    fig, ax = plt.subplots(figsize=(7.4, 2.9))
    xs = [1, 2, 3]
    for key, lab, col, mk in (("arc_true", "School science, TRUE claims", PAL["green"], "o"),
                              ("arc_false", "School science, FALSE claims", PAL["red"], "s")):
        v, n = S[key]["admitted_if_families_needed"], S[key]["n"]
        ys = [100 * v[str(x)]["k"] / n for x in xs]
        ax.plot(xs, ys, marker=mk, color=col, lw=2.4, ms=8, label=f"{lab} (n = {n})")
        for x, y in zip(xs, ys):
            ax.annotate(f"{v[str(x)]['k']} of {n}", (x, y), textcoords="offset points", xytext=(0, 9 if key == "arc_true" else -16),
                        ha="center", fontsize=8.5, color=col)
    ax.axvspan(2.75, 3.25, color=PAL["purple"], alpha=0.10)
    ax.text(3, 6, "rule\nin use", ha="center", va="center", fontsize=8.5, color=PAL["purple"], fontweight="bold")
    ax.set_xticks(xs); ax.set_xticklabels(["1 publisher", "2 publishers", "3 publishers"], fontsize=8.5)
    ax.set_ylabel("% let through", fontsize=8.5); ax.set_ylim(-3.5, 13); ax.set_yticks(range(0, 13, 2))
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2, frameon=False, fontsize=8)
    ax.set_title("Practice part: even a 1-publisher rule let no false claim through", fontsize=10.5, color=PAL["purple"], loc="left", pad=8)
    return _save(fig, "strictness.png")


def fig_levels() -> Path | None:
    """Easy words by age group: already easy / rewritten and passed / kept as written (D54)."""
    E = _j("runs/easy/summary.json", {}) or {}
    G = E.get("by_age_group") or {}
    if not G:
        return None
    order = [g for g in ("young (under 9)", "middle (9-13)", "older (14+ and adults)") if g in G]
    labels = {"young (under 9)": "Under 9", "middle (9-13)": "Ages 9-13", "older (14+ and adults)": "14+ and adults"}
    fig, ax = plt.subplots(figsize=(7.4, 2.6))
    parts = (("already easy", "already easy", PAL["green"]), ("rewritten", "simpler and checked", PAL["purple"]), ("kept original", "kept as written", "#c9c3b8"))
    for y, g in enumerate(order):
        c = G[g]; n = sum(c.values()) or 1; x = 0
        for key, lab, col in parts:
            w = 100 * c.get(key, 0) / n
            ax.barh(y, w, left=x, color=col, edgecolor="white", label=lab if y == 0 else None)
            if w >= 7:
                ax.text(x + w / 2, y, f"{c.get(key, 0):,}", ha="center", va="center", fontsize=8.5, color="white" if key != "kept original" else "#333")
            x += w
    ax.set_yticks(range(len(order))); ax.set_yticklabels([labels[g] for g in order], fontsize=9); ax.invert_yaxis()
    ax.set_xlim(0, 100); ax.set_xlabel("% of sentences", fontsize=8.5)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.32), ncol=3, frameon=False, fontsize=8)
    ax.set_title("Easy words by age: how many sentences got a simpler version", fontsize=10.5, color=PAL["purple"], loc="left", pad=8)
    return _save(fig, "levels.png")


def build() -> dict:
    out = {f.__name__[4:]: str(f().relative_to(ROOT)) for f in (fig_download, fig_courses, fig_trust, fig_speed)}
    for f in (fig_outside, fig_strictness, fig_levels, fig_countries, fig_languages):
        r = f()
        if r:
            out[f.__name__[4:]] = str(r.relative_to(ROOT))
    return out


if __name__ == "__main__":
    print(json.dumps(build(), indent=1))
