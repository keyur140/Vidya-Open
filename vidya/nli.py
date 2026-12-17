# Vidya Open: meaning-based sentence check (natural language inference) with a small open model, run locally
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Does a source sentence ENTAIL a lesson fact, CONTRADICT it, or neither?

The model only JUDGES a pair of sentences; it never writes lesson content. It is an open model, pinned by name and
revision, run on the CPU at zero cost. Every judgment is cached by SHA-256 of the pair, so reports can be re-derived
without the model. The model is validated on planted false facts before any of its judgments are used (decision D15).
"""
from __future__ import annotations

import json
import os
from pathlib import Path

from .provenance import ROOT, sha256_bytes

MODEL = os.environ.get("VIDYA_NLI_MODEL", "MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli")
CACHE = ROOT / "data" / "_cache" / "nli" / (MODEL.replace("/", "__") + ".json")
ENTAIL_MIN = 0.95          # set before looking at results; not tuned on the planted-false test
CONTRA_MIN = 0.98


# second, independent judge (checker v7, decision D24): a larger model of a different training mix
MODEL2 = os.environ.get("VIDYA_NLI_MODEL2", "MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli")


class Judge:
    def __init__(self, model: str = MODEL):
        self.model_name = model
        self.cache_path = ROOT / "data" / "_cache" / "nli" / (model.replace("/", "__") + ".json")
        self.cache = json.loads(self.cache_path.read_text()) if self.cache_path.exists() else {}
        self.model = self.tok = None
        self.new = 0
        self.revision = self.cache.get("__revision__")

    def _load(self):
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
        torch.set_num_threads(max(1, os.cpu_count() or 1))
        self.tok = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(self.model_name).eval()
        self.labels = [self.model.config.id2label[i].lower() for i in range(self.model.config.num_labels)]
        self.revision = getattr(self.model.config, "_commit_hash", None)
        self.cache["__revision__"] = self.revision
        self.torch = torch

    def probs(self, pairs: list[tuple[str, str]]) -> list[dict]:
        """pairs = [(premise sentence from a source, hypothesis = the lesson fact)] -> [{'entailment','neutral','contradiction'}]"""
        keys = [sha256_bytes((p + "\n" + h).encode()) for p, h in pairs]
        todo = [i for i, k in enumerate(keys) if k not in self.cache]
        if todo:
            if self.model is None:
                self._load()
            for s in range(0, len(todo), 16):
                idx = todo[s:s + 16]
                enc = self.tok([pairs[i][0] for i in idx], [pairs[i][1] for i in idx], truncation=True, max_length=192, padding=True, return_tensors="pt")
                with self.torch.no_grad():
                    pr = self.torch.softmax(self.model(**enc).logits, dim=-1).tolist()
                for i, row in zip(idx, pr):
                    self.cache[keys[i]] = {lab: round(float(v), 4) for lab, v in zip(self.labels, row)}
                    self.new += 1
        return [self.cache[k] for k in keys]

    def save(self):
        if self.new:
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            self.cache_path.write_text(json.dumps(self.cache))
            self.new = 0


MODEL3 = os.environ.get("VIDYA_NLI_MODEL3", "roberta-large-mnli")      # third judge, different model family (D24)
_JUDGE, _JUDGE2, _JUDGE3 = None, None, None


def judge() -> Judge:
    global _JUDGE
    if _JUDGE is None:
        _JUDGE = Judge(MODEL)
    return _JUDGE


def judge2() -> Judge:
    global _JUDGE2
    if _JUDGE2 is None:
        _JUDGE2 = Judge(MODEL2)
    return _JUDGE2


def judge3() -> Judge:
    global _JUDGE3
    if _JUDGE3 is None:
        _JUDGE3 = Judge(MODEL3)
    return _JUDGE3
