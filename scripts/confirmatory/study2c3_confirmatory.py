# Vidya Open: the registered small-model study (Study 2 Part C with H5, and Study 3), run once (written before any result)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Usage:
  python3 scripts/confirmatory/study2c3_confirmatory.py run <ollama model tag>   # once per model; refuses if its result exists
  python3 scripts/confirmatory/study2c3_confirmatory.py analyse                   # registered decisions with everything run so far

run: exactly the steps of `run_all.py --model ollama:<tag>` (preregistration 5.4 and 6), with the frozen functions unchanged:
     tutor_eval.model_accuracy(model, per_level=60)   -> Study 2 Part C accuracy by level and H5 (one-sided Wald p of the slope)
     tutor_eval.tutor_block_rate(model)               -> valid-JSON rate of tutor answers and lines blocked by rule
     content_eval.generate_and_check(model, ...)      -> Study 3 shippable-lesson and line pass rates
     Ollama at temperature 0, seed 20261111 (vidya/study/llm.py, unchanged). The model's digest is recorded.
     The only addition is a response log: every (system, user) prompt is sent to the model once, and its answer is appended
     to runs/confirmatory/study2c/<model>/responses.jsonl before it is used. If the machine stops during the run, the run
     continues from the log, so no prompt is ever asked twice and no answer is ever replaced. The same prompt asked twice
     in one run (some items have identical text) also takes the logged answer; at temperature 0 with a fixed seed the
     model would give the same answer, and answers_reused_from_log counts both cases.
     If the model gives no answer within the frozen client's 600-second limit (a small model can repeat itself without
     stopping), the prompt counts as answered with an empty answer: wrong for a maths item, invalid for a tutor answer, not
     shippable for a lesson. The error is logged and counted (deviation DEV-7, written during the run, before any result).
     If Ollama itself ends an answer because the model repeats one token without end (HTTP 500 with the text "prediction
     aborted, token repeat limit reached"), the prompt is recorded the same way: an empty answer, the error text logged,
     counted apart from the 600-second cases (deviation DEV-8, written on 22 December 2026 after the fourth model stopped
     on such a prompt and before any result of that model was counted). Any other failure still stops the run.
     Also reported (pre-stated in 5.4): a sensitivity analysis of H5 without the picture-based items.
analyse: H5 p for each model enters the frozen vidya.study.confirmatory.analyse() together with all earlier counts
     (runs/confirmatory/results_confirmatory_2a.json, unchanged). Writes runs/confirmatory/results_confirmatory_final.json.

Easy words: four small free AI models answer the planned maths questions and write the planned lessons, once each. We keep
every answer, and the maths that decides pass or fail was fixed before.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from vidya.study import confirmatory as C  # noqa: E402
from vidya.study import content_eval as CE  # noqa: E402
from vidya.study import tutor_eval as T  # noqa: E402
from vidya.study.llm import OllamaLLM  # noqa: E402

OUT = ROOT / "runs" / "confirmatory" / "study2c"
FROZEN = ["packs/maths-en.json", "vidya/verifier.py", "vidya/study/tutor_eval.py", "vidya/study/content_eval.py",
          "vidya/study/llm.py", "vidya/study/confirmatory.py", "vidya/study/stats.py", "run_all.py"]
MODELS = ["smollm2:1.7b", "qwen2.5:1.5b", "hf.co/allenai/OLMo-2-0425-1B-Instruct-GGUF:Q4_K_M", "phi3.5:3.8b"]


def _sha(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def _slug(tag: str) -> str:
    return tag.replace("/", "_").replace(":", "_")


REPEAT_GUARD = "token repeat limit reached"   # text of Ollama's own error when it ends an answer that repeats one token


def _ended_by_ollama(e: Exception) -> str | None:
    """D68 DEV-8: the error text if Ollama itself ended the answer because the model repeated one token without end, else None."""
    import urllib.error
    if not isinstance(e, urllib.error.HTTPError) or e.code != 500:
        return None
    try:
        body = e.read().decode("utf-8", "replace").strip()
    except Exception:  # noqa: BLE001
        return None
    return f"no answer, ended by Ollama: {body}"[:300] if REPEAT_GUARD in body else None


class LoggedOllama(OllamaLLM):
    """The frozen Ollama client; each answer is written to a log first, and a prompt already in the log is not asked again."""

    def __init__(self, tag: str, log: Path):
        super().__init__(tag)
        self.log, self.seen, self.asked, self.reused, self.no_answer, self.ended = log, {}, 0, 0, 0, 0
        if log.exists():
            for line in log.read_text(encoding="utf-8").splitlines():
                r = json.loads(line)
                self.seen[r["key"]] = r["answer"]
                guard = REPEAT_GUARD in (r.get("error") or "")
                self.ended += guard
                self.no_answer += bool(r.get("error")) and not guard

    def chat(self, system: str, user: str) -> str:
        key = hashlib.sha256(json.dumps([self.model, self.digest, system, user]).encode()).hexdigest()
        if key in self.seen:
            self.reused += 1
            return self.seen[key]
        t0 = time.time()
        err = None
        try:
            ans = super().chat(system, user)
        except Exception as e:   # D68 DEV-7: no answer within the frozen client's 600 s = an empty answer
            guard = _ended_by_ollama(e)   # D68 DEV-8: Ollama ended an answer that repeated one token = an empty answer
            if guard:
                ans, err = "", guard
                self.ended += 1
            elif isinstance(e, TimeoutError) or isinstance(getattr(e, "reason", None), TimeoutError):
                ans, err = "", f"no answer within 600 s: {type(e).__name__}: {e}"[:300]
                self.no_answer += 1
            else:
                raise            # any other failure (for example Ollama not running) stops the run; nothing is logged
        with self.log.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"key": key, "seconds": round(time.time() - t0, 2), "answer": ans, **({"error": err} if err else {})},
                               ensure_ascii=False) + "\n")
        self.seen[key] = ans
        self.asked += 1
        return ans


def _h5_without_pictures(rows: list, pack: dict) -> dict:
    import numpy as np
    import statsmodels.api as sm
    from scipy.stats import norm
    pic = {it["id"] for s in pack["skills"] for it in s["items"] if it.get("svg")}
    keep = [r for r in rows if r["item"] not in pic]
    X = sm.add_constant(np.array([r["level"] for r in keep], dtype=float))
    y = np.array([r["correct"] for r in keep], dtype=float)
    out = {"n_items": len(keep), "picture_items_left_out": len(rows) - len(keep), "slope": None, "p_one_sided": None}
    if 0 < y.sum() < len(y):
        try:
            fit = sm.Logit(y, X).fit(disp=0)
            out["slope"], out["p_one_sided"] = float(fit.params[1]), float(norm.cdf(float(fit.tvalues[1])))
        except Exception as e:  # reported, never hidden
            out["error"] = repr(e)
    return out


def run(tag: str) -> None:
    d = OUT / _slug(tag)
    res_file = d / "result.json"
    if res_file.exists():
        sys.exit(f"refused: {res_file} exists (the registered study runs once per model)")
    d.mkdir(parents=True, exist_ok=True)
    m = LoggedOllama(tag, d / "responses.jsonl")
    if not m.digest:
        sys.exit(f"refused: model {tag} is not installed in Ollama (no digest)")
    t0 = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    started = json.loads((d / "started.json").read_text())["started_utc"] if (d / "started.json").exists() else t0
    (d / "started.json").write_text(json.dumps({"started_utc": started, "model": tag, "digest": m.digest}) + "\n")
    acc = T.model_accuracy(m, per_level=60)
    rows = acc.pop("rows")
    (d / "item_level_results.json").write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")
    block = T.tutor_block_rate(m)
    s3 = CE.generate_and_check(m, save_dir=d)
    out = {"study": "Study 2 Part C (H5) and Study 3, confirmatory", "model_tag": tag, "model": m.name, "model_digest": m.digest,
           "seed": m.seed, "temperature": 0, "started_utc": started, "ended_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "prompts_asked": m.asked, "answers_reused_from_log": m.reused, "prompts_without_an_answer_in_600_s": m.no_answer,
           "prompts_ended_by_ollama_repeat_guard": m.ended,
           "frozen_sha256": {f: _sha(f) for f in FROZEN},
           "study2c_accuracy": acc, "study2c_h5_without_picture_items": _h5_without_pictures(rows, T.load_pack()),
           "study2c_tutor_block_rate": block, "study3_ai_written_lessons": s3}
    res_file.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "frozen_sha256"}, indent=1, default=str)[:4000])


def analyse() -> None:
    prev_f = ROOT / "runs" / "confirmatory" / "results_confirmatory_2a.json"
    prev = json.loads(prev_f.read_text(encoding="utf-8"))
    counts = dict(prev["counts"])
    h5, inputs, missing = {}, {str(prev_f.relative_to(ROOT)): _sha(str(prev_f.relative_to(ROOT)))}, []
    for tag in MODELS:
        f = OUT / _slug(tag) / "result.json"
        if not f.exists():
            missing.append(tag)
            continue
        r = json.loads(f.read_text(encoding="utf-8"))
        h5[r["model"]] = r["study2c_accuracy"]["H5_p_one_sided"]
        inputs[str(f.relative_to(ROOT))] = _sha(str(f.relative_to(ROOT)))
    counts["H5"] = h5
    dec = C.analyse(counts)
    out = {"written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "counts": counts, "decisions": dec,
           "models_not_run": missing, "inputs": inputs}
    p = ROOT / "runs" / "confirmatory" / "results_confirmatory_final.json"
    p.write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    print(json.dumps(out["decisions"], indent=1, default=str))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "run":
        run(sys.argv[2])
    elif len(sys.argv) > 1 and sys.argv[1] == "analyse":
        analyse()
    else:
        sys.exit(__doc__)
