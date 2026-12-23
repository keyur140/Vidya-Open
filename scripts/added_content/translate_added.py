"""Machine drafts of the added English lessons (packs/plusNN-en.json) in the 16 app languages.

Uses the same translator and the same sentence checks as the 0.1.0 language packs (vidya.translate, NLLB-200 600M int8,
round trip + numbers + signs + script purity + LaBSE threshold calibrated per language in November). Only the place where
run records go is different: runs/translate_added/ instead of runs/translate/, so the 0.1.0 ledgers, review queues and
audit flags are never overwritten. The per-language LaBSE thresholds are copied from runs/translate/labse/ (not recalibrated).
A translated added pack carries audit flag False and reviewed_by_native_speaker False: drafts, shown only where the app's
rules allow (every sentence passed the checks, and the English lesson itself is verified or approved).

Usage: python3 scripts/added_content/translate_added.py [nllb codes ...] [--packs plus00,plus01]
Resumable: a language with runs/translate_added/<iso>.json is skipped.
"""
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from vidya import translate as T  # noqa: E402

APP16 = ["guj_Gujr", "hin_Deva", "ben_Beng", "urd_Arab", "arb_Arab", "prs_Arab", "pbt_Arab", "spa_Latn", "fra_Latn",
         "por_Latn", "rus_Cyrl", "zho_Hans", "ind_Latn", "swh_Latn", "hau_Latn", "amh_Ethi"]


def main(argv):
    only = None
    if "--packs" in argv:
        i = argv.index("--packs")
        only = set(argv[i + 1].split(","))
        argv = argv[:i] + argv[i + 2:]
    codes = [a for a in argv if a in T.LANGS] or APP16
    T.OUT_RUN = ROOT / "runs" / "translate_added"
    (T.OUT_RUN / "labse").mkdir(parents=True, exist_ok=True)
    files = sorted(p for p in (ROOT / "packs").glob("plus*-en.json") if only is None or p.stem.split("-")[0] in only)
    for c in codes:
        iso = T.LANGS[c][0]
        for f in (ROOT / "runs" / "translate" / "labse").glob(f"{iso}*.json"):
            dst = T.OUT_RUN / "labse" / f.name
            if not dst.exists():
                shutil.copyfile(f, dst)
        if (T.OUT_RUN / f"{iso}.json").exists():
            print(f"== {c}: done before, skipped", flush=True)
            continue
        print(f"== {T.LANGS[c][1]} ({c}) {len(files)} packs", flush=True)
        r = T.run_language(c, packs=files)
        print(f"   done in {r['seconds']} s: lessons offered {r['total']['lessons_offered']}/{r['total']['lessons']}; "
              f"sentences passing {r['sentence_checks']['pass']}/{r['sentence_checks']['unique_sentences']}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
