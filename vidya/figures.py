# Vidya Open: result figures for the docs (read from reports/results.json; never typed by hand)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
from __future__ import annotations

import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from .provenance import ROOT  # noqa: E402

OUT = ROOT / "docs" / "figures"
BLUE, GREEN, ORANGE, RED, PURPLE, GREY = "#1f4fa8", "#1e9e6a", "#e8892b", "#c43d5b", "#7a52c7", "#9aa3b2"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False, "axes.spines.right": False})

NICE = {"genuine_exact": "Genuine: exact quote", "genuine_sentence": "Genuine: one sentence", "number_swap": "Error: number changed",
        "fabricated_quote": "Error: invented quote", "wrong_source": "Error: wrong source", "drift": "Error: off-topic wording",
        "chat_with_number": "Error: number in chat", "short_quote": "Error: tiny quote", "invented_source": "Error: fake source",
        "chat_claim_no_digits": "Error: claim hidden in chat"}


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    R = json.loads((ROOT / "reports" / "results.json").read_text())
    # F1 verifier
    per = R["study2_partA_verifier_planted_errors"]["per_category_correct_verdict"]
    keys = ["genuine_exact", "genuine_sentence"] + [k for k in per if not k.startswith("genuine")]
    vals = [100 * per[k]["p"] for k in keys]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    cols = [GREEN if k.startswith("genuine") else BLUE for k in keys]
    ax.barh([NICE[k] for k in keys][::-1], vals[::-1], color=cols[::-1])
    for i, v in enumerate(vals[::-1]):
        ax.text(min(v, 99) - 1, i, f"{v:.1f}%", va="center", ha="right", color="white", fontsize=10, fontweight="bold")
    ax.set_xlim(0, 100); ax.set_xlabel("Correct verdict (%)")
    ax.set_title("Tutor checker: genuine lines pass, planted errors are blocked", fontsize=12, loc="left")
    fig.tight_layout(); fig.savefig(OUT / "f1_verifier.png", dpi=200); plt.close(fig)
    # F2 pack by level
    pack = json.loads((ROOT / "packs" / "maths-en.json").read_text())
    names = {0: "Early\nchildhood", 1: "Primary", 2: "Lower\nsecondary", 3: "Upper\nsecondary", 6: "Bachelor's", 7: "Master's"}
    lv = sorted({s["level"] for s in pack["skills"]})
    lessons = [sum(s["level"] == L for s in pack["skills"]) for L in lv]
    items = [sum(len(s["items"]) for s in pack["skills"] if s["level"] == L) for L in lv]
    fig, ax = plt.subplots(figsize=(8, 4))
    pal = [ORANGE, GREEN, BLUE, PURPLE, RED, "#1a9bb0"]
    b = ax.bar([names[L] for L in lv], items, color=pal)
    for r, n, l in zip(b, items, lessons):
        ax.text(r.get_x() + r.get_width() / 2, r.get_height() + 10, f"{n} exercises\n{l} lessons", ha="center", fontsize=9.5)
    ax.set_ylabel("Exercises"); ax.set_ylim(0, max(items) * 1.25)
    ax.set_title("Maths pack: from first numbers to Master's level (every answer checked twice)", fontsize=12, loc="left")
    fig.tight_layout(); fig.savefig(OUT / "f2_pack_levels.png", dpi=200); plt.close(fig)
    # F3 synthetic learners
    E = R["exploratory_E1_synthetic_learners"]["groups"]
    rules = list(next(iter(E.values()))["rules"].keys())
    fig, ax = plt.subplots(figsize=(8, 4.2))
    w = 0.2
    rc = [BLUE, GREEN, RED, PURPLE]
    for j, rn in enumerate(rules):
        ys = [100 * E[g]["rules"][rn]["false_mastery_among_declared"]["p"] for g in E]
        xs = [i + (j - 1.5) * w for i in range(len(E))]
        ax.bar(xs, ys, w, label=rn, color=rc[j])
        for x_, y_ in zip(xs, ys):
            ax.text(x_, y_ + 0.3, f"{y_:.1f}", ha="center", fontsize=8)
    ax.set_xticks(range(len(E))); ax.set_xticklabels([f"{g}\n(guess {E[g]['guess']})" for g in E])
    ax.set_ylabel("False mastery (%)"); ax.legend(frameon=False, fontsize=9)
    ax.set_title("Synthetic learners: how often 'mastered' is only a lucky streak", fontsize=12, loc="left")
    fig.tight_layout(); fig.savefig(OUT / "f3_synthetic_learners.png", dpi=200); plt.close(fig)
    # F4 readability
    E2 = R["exploratory_E2_readability"]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    cl = {0: ORANGE, 1: GREEN, 2: BLUE, 3: PURPLE, 6: RED, 7: "#1a9bb0"}
    for rrow in E2["rows"]:
        ax.scatter(rrow["start_age"], rrow["fk_grade"], s=46, color=cl[rrow["level"]], alpha=.85, edgecolor="white")
    xs = list(range(0, 23))
    ax.plot(xs, [max(0, x - 5) + 2 for x in xs], "--", color=GREY, label="2 grades above age (too hard)")
    ax.set_xlabel("Typical starting age of the lesson"); ax.set_ylabel("Reading grade (Flesch-Kincaid)")
    for L, c in cl.items():
        ax.scatter([], [], color=c, label=f"ISCED {L}")
    ax.legend(frameon=False, fontsize=8.5, ncol=2)
    ax.set_title("E2: every lesson is now easy enough to read for its age", fontsize=12, loc="left")
    fig.tight_layout(); fig.savefig(OUT / "f4_readability.png", dpi=200); plt.close(fig)
    # F5 journey curve
    E3 = R["exploratory_E3_course_journey"]
    jc = E3["journey_curve"]
    x = list(range(1, len(jc["median"]) + 1))
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.fill_between(x, jc["p25"], jc["p75"], color=BLUE, alpha=.18, label="middle 50% of learners")
    ax.plot(x, jc["median"], color=BLUE, lw=2.5, label="median learner")
    lvls = jc["levels"]
    for k in range(1, len(lvls)):
        if lvls[k] != lvls[k - 1]:
            ax.axvline(k + 0.5, color=GREY, lw=1, ls=":")
    starts = [0] + [k for k in range(1, len(lvls)) if lvls[k] != lvls[k - 1]]
    for st_ in starts:
        ax.text(st_ + 1, max(jc["p75"]) * 0.97, f"ISCED {lvls[st_]}", fontsize=8, color=GREY)
    ax.set_xlabel("Lessons completed (in the app's order)"); ax.set_ylabel("Total questions answered")
    ax.legend(frameon=False, loc="lower right")
    ax.set_title(f"E3: the whole course for {E3['n_learners']:,} simulated learners", fontsize=12, loc="left")
    fig.tight_layout(); fig.savefig(OUT / "f5_journey.png", dpi=200); plt.close(fig)
    # F6 per level
    bl = E3["by_level"]
    Ls = list(bl)
    fig, ax1 = plt.subplots(figsize=(8, 4))
    ax1.bar([f"ISCED {L}" for L in Ls], [bl[L]["median_questions_for_level"] for L in Ls], color=[cl[int(L)] for L in Ls])
    ax1.set_ylabel("Median questions to finish the level")
    ax2 = ax1.twinx()
    ax2.plot([f"ISCED {L}" for L in Ls], [100 * bl[L]["share_lessons_mastered"] for L in Ls], "o-", color="#14306b", lw=2)
    ax2.set_ylim(80, 100.5); ax2.set_ylabel("Lessons mastered (%)")
    ax2.spines["right"].set_visible(True)
    ax1.set_title("E3: practice needed and mastery reached, by level", fontsize=12, loc="left")
    fig.tight_layout(); fig.savefig(OUT / "f6_levels.png", dpi=200); plt.close(fig)
    A = R.get("exploratory_all_subjects")
    if A:
        V = A["verification"]
        if V.get("by_pack"):
            # F7: 3-source verification by pack
            res = json.loads((ROOT / "runs" / "verify3" / "fact_verification.json").read_text())
            packs_ = sorted({r["pack"] for r in res if not r["planted_false"]})
            fig, ax = plt.subplots(figsize=(8.5, 4.4))
            cols = ["#d9dde5", "#f2c38f", "#7fb3e6", GREEN, "#0d6b45", "#073d27"]
            bottom = [0] * len(packs_)
            for k in range(0, 6):
                vals = [sum(1 for r in res if not r["planted_false"] and r["pack"] == pk and r["n_publishers"] == k) for pk in packs_]
                if any(vals):
                    ax.bar([pk.replace("-en", "") for pk in packs_], vals, bottom=bottom, color=cols[k], label=f"{k} publisher{'s' if k != 1 else ''}" + (" (verified)" if k >= 3 else ""))
                    bottom = [b + v for b, v in zip(bottom, vals)]
            ax.set_ylim(0, max(bottom) * 1.08)          # full bars always visible (QA fix: tallest bar was clipped)
            ax.set_ylabel("Facts"); ax.legend(frameon=False, fontsize=8, ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.22))
            ax.set_title("3-source check: how many independent publishers support each fact", fontsize=12, loc="left")
            plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
            fig.tight_layout(); fig.savefig(OUT / "f7_verification.png", dpi=200); plt.close(fig)
        # F8: verifier gate by pack
        gp = A["verifier_gate_all"]["by_pack"]
        ks = sorted(gp)
        fig, ax = plt.subplots(figsize=(8.5, 3.8))
        x = range(len(ks))
        ax.bar([i - .2 for i in x], [100 * gp[k]["detect"]["p"] for k in ks], .4, color=BLUE, label="planted errors blocked")
        ax.bar([i + .2 for i in x], [100 * gp[k]["false_reject"]["p"] for k in ks], .4, color=RED, label="genuine lines wrongly blocked")
        ax.set_xticks(list(x)); ax.set_xticklabels([k.replace("-en", "") for k in ks], rotation=30, ha="right"); ax.set_ylabel("%"); ax.set_ylim(0, 105)
        ax.legend(frameon=False, fontsize=9, loc="center right")
        ax.set_title("Tutor checker in every subject (planted-error test)", fontsize=12, loc="left")
        fig.tight_layout(); fig.savefig(OUT / "f8_gate_all.png", dpi=200); plt.close(fig)
        # F9: readability all subjects
        rows = A["readability_rows"]
        pk_cols = {}
        palette = [BLUE, ORANGE, GREEN, RED, PURPLE, "#1a9bb0", "#8b5a2b", "#e0a100", "#5a6577", "#14306b"]
        fig, ax = plt.subplots(figsize=(8.5, 4.2))
        for r_ in rows:
            c = pk_cols.setdefault(r_["pack"], palette[len(pk_cols) % len(palette)])
            ax.scatter(r_["start_age"], r_["fk_grade"], s=36, color=c, alpha=.85, edgecolor="white")
        xs = list(range(0, 23)); ax.plot(xs, [max(0, x - 5) + 2 for x in xs], "--", color=GREY)
        for k, c in pk_cols.items():
            ax.scatter([], [], color=c, label=k.replace("-en", ""))
        ax.legend(frameon=False, fontsize=7.5, ncol=4); ax.set_xlabel("Typical starting age"); ax.set_ylabel("Reading grade")
        ax.set_title("Reading level of every lesson in every subject (dashed: too hard)", fontsize=12, loc="left")
        fig.tight_layout(); fig.savefig(OUT / "f9_readability_all.png", dpi=200); plt.close(fig)
    f10_languages()
    return sorted(p.name for p in OUT.glob("*.png"))


if __name__ == "__main__":
    print(build())


def f10_languages():
    """Share of sentences passing all automatic translation checks, per language."""
    R = json.loads((ROOT / "reports" / "results.json").read_text())
    LG = R.get("exploratory_all_languages") or {}
    rows = LG.get("by_language") or []
    if not rows:
        return
    rows = sorted(rows, key=lambda r: r["sentences_pass"]["p"])
    fig, ax = plt.subplots(figsize=(8.5, max(2.6, 0.34 * len(rows) + 1.2)))
    y = range(len(rows))
    p = [100 * r["sentences_pass"]["p"] for r in rows]
    lo = [100 * (r["sentences_pass"]["p"] - r["sentences_pass"]["ci95"][0]) for r in rows]
    hi = [100 * (r["sentences_pass"]["ci95"][1] - r["sentences_pass"]["p"]) for r in rows]
    ax.barh(list(y), p, xerr=[lo, hi], color=[PURPLE if r["direction"] == "rtl" else BLUE for r in rows], ecolor="#333", capsize=2)
    ax.set_yticks(list(y)); ax.set_yticklabels([f"{r['language']} ({r['iso']})" for r in rows], fontsize=8)
    ax.set_xlim(0, 100); ax.set_xlabel("Sentences passing all automatic checks (%), with 95% interval")
    for yi, v in zip(y, p):
        ax.text(min(v + 1, 93), yi, f"{v:.0f}%", va="center", fontsize=7)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=BLUE, label="left-to-right script"), Patch(color=PURPLE, label="right-to-left script")], frameon=False, fontsize=8,
              loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    fig.tight_layout(); fig.savefig(OUT / "f10_languages.png", dpi=200); plt.close(fig)
