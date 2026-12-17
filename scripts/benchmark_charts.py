#!/usr/bin/env python3
# Vidya Open: draw the benchmark charts from the result files in this repository. Nothing is typed by hand.
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; 2) KP26 Research Lab, London, UK
# Note: Conducted independently; not an official Brunel University London project.
# Usage: python3 scripts/benchmark_charts.py     (run scripts/benchmarks_table.py first; writes docs/figures/f11..f13)
# Colours: blue = passed, orange = failed. This pair stays apart for colour-blind readers (checked, OKLab distance 33),
# and every bar also carries its number, so colour is never the only signal.
import collections, datetime, glob, json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
OUT = "docs/figures"
BLUE, ORANGE, INK, MUTED, GRID = "#1f4fa8", "#e8892b", "#1d2433", "#5b6475", "#e3e7ee"
LANG = {'guj': 'Gujarati', 'amh': 'Amharic', 'arb': 'Arabic', 'ben': 'Bengali', 'cmn': 'Chinese (Mandarin)', 'fra': 'French',
        'hau': 'Hausa', 'hin': 'Hindi', 'ind': 'Indonesian', 'pbt': 'Pashto', 'por': 'Portuguese (Brazil)', 'prs': 'Dari',
        'rus': 'Russian', 'spa': 'Spanish', 'swh': 'Swahili', 'urd': 'Urdu'}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GRID, "text.color": INK,
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": INK})


def _style(ax):
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.tick_params(length=0); ax.xaxis.grid(True, color=GRID, linewidth=0.8); ax.set_axisbelow(True)


def _stacked(ax, names, passed, failed):
    y = range(len(names))
    ax.barh(y, passed, color=BLUE, height=0.62, label="passed (0 serious errors)", edgecolor="white", linewidth=1.5)
    ax.barh(y, failed, left=passed, color=ORANGE, height=0.62, label="failed (kept on record, fixed, audited again)",
            edgecolor="white", linewidth=1.5)
    for i, (p, f) in enumerate(zip(passed, failed)):
        if p: ax.text(p / 2, i, str(p), ha="center", va="center", color="white", fontweight="bold", fontsize=9)
        if f: ax.text(p + f / 2, i, str(f), ha="center", va="center", color=INK, fontweight="bold", fontsize=9)
        ax.text(p + f + 0.25, i, f"{p + f} audits", va="center", color=MUTED, fontsize=9)
    ax.set_yticks(list(y)); ax.set_yticklabels(names); ax.invert_yaxis(); _style(ax)


def build():
    os.makedirs(OUT, exist_ok=True)
    A = json.load(open("runs/benchmarks/translation_audits.json", encoding="utf-8"))
    n_all, n_fail = len(A), sum(not a["pass"] for a in A)

    # F11: audits per language
    c = collections.defaultdict(lambda: [0, 0])
    for a in A: c[a["language"]][0 if a["pass"] else 1] += 1
    order = sorted(c, key=lambda k: (-sum(c[k]), LANG[k]))
    fig, ax = plt.subplots(figsize=(9, 6.2))
    _stacked(ax, [LANG[k] for k in order], [c[k][0] for k in order], [c[k][1] for k in order])
    ax.set_xlim(0, max(sum(v) for v in c.values()) + 3.5); ax.set_xlabel("Blind audits run")
    ax.set_title(f"Every blind translation audit: {n_all} run, {n_fail} failed, all on record", loc="left", fontsize=12, fontweight="bold")
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    fig.text(0.01, 0.01, "Graders are AI, blind to which texts were changed. No native-speaker review yet. Source: runs/benchmarks/translation_audits.json",
             fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(f"{OUT}/f11_audits_by_language.png", dpi=170, facecolor="white"); plt.close(fig)

    # F12: audits per kind
    k = collections.defaultdict(lambda: [0, 0]); items = collections.Counter()
    for a in A: k[a["part"]][0 if a["pass"] else 1] += 1; items[a["part"]] += a["n"]
    kinds = [x for x in ("lesson", "interface", "mini (lesson + interface)", "word senses by course") if x in k]
    nice = {"lesson": "Lesson sentences", "interface": "Buttons and messages", "mini (lesson + interface)": "Texts changed after an audit",
            "word senses by course": "Word meanings by course"}
    fig, ax = plt.subplots(figsize=(9, 3.2))
    _stacked(ax, [f"{nice[x]}\n{items[x]:,} items graded" for x in kinds], [k[x][0] for x in kinds], [k[x][1] for x in kinds])
    ax.set_xlim(0, max(sum(v) for v in k.values()) + 7); ax.set_xlabel("Blind audits run")
    ax.set_title(f"What the audits checked ({sum(items.values()):,} items graded in all)", loc="left", fontsize=12, fontweight="bold")
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    fig.tight_layout(); fig.savefig(f"{OUT}/f12_audits_by_kind.png", dpi=170, facecolor="white"); plt.close(fig)

    # F13: minutes of the final translation pass per language (one series, one colour)
    mins = {}
    for f in glob.glob("runs/translate/manifests/*-pass44.json"):
        m = json.load(open(f, encoding="utf-8"))
        t = lambda s: datetime.datetime.fromisoformat(s)
        mins[m["language"]] = (t(m["ended"]) - t(m["started"])).total_seconds() / 60
    order = sorted(mins, key=lambda x: -mins[x])
    fig, ax = plt.subplots(figsize=(9, 5.6))
    ax.barh(range(len(order)), [mins[x] for x in order], color=BLUE, height=0.62)
    for i, x in enumerate(order): ax.text(mins[x] + 0.15, i, f"{mins[x]:.1f} min", va="center", color=MUTED, fontsize=9)
    ax.set_yticks(range(len(order))); ax.set_yticklabels([LANG[x] for x in order]); ax.invert_yaxis(); _style(ax)
    ax.set_xlim(0, max(mins.values()) * 1.15); ax.set_xlabel("Minutes on one ordinary computer (4 CPU cores, no GPU)")
    ax.set_title(f"Final build of 6,379 sentences per language: {sum(mins.values()):.1f} minutes for all {len(mins)}", loc="left",
                 fontsize=12, fontweight="bold")
    fig.text(0.01, 0.01, "Start and end times of the final pass (pass 44), two languages running at a time. Source: runs/translate/manifests/*-pass44.json",
             fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(f"{OUT}/f13_build_minutes.png", dpi=170, facecolor="white"); plt.close(fig)
    return {"audits": n_all, "failed": n_fail, "items": sum(items.values()), "minutes": round(sum(mins.values()), 1)}


if __name__ == "__main__":
    print(build())
