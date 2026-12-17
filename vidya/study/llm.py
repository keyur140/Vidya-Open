# Vidya Open: language model adapters (local Ollama = zero cost; deterministic mocks for pipeline tests)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Models never compute answer keys or statistics; they are only the system under test."""
from __future__ import annotations

import json
import random
import urllib.request


class OllamaLLM:
    """Local, free: install Ollama, `ollama pull smollm2:1.7b`, then run studies with --model ollama:smollm2:1.7b"""

    def __init__(self, model: str, host: str = "http://localhost:11434", seed: int = 20261111):
        self.name, self.model, self.host, self.seed = f"ollama:{model}", model, host, seed
        self.digest = self._digest()

    def _digest(self):
        try:
            with urllib.request.urlopen(f"{self.host}/api/tags", timeout=10) as r:
                for m in json.loads(r.read())["models"]:
                    if m["name"] == self.model or m["model"] == self.model:
                        return m.get("digest")
        except Exception:
            return None
        return None

    def chat(self, system: str, user: str) -> str:
        body = json.dumps({"model": self.model, "stream": False, "options": {"temperature": 0, "seed": self.seed},
                           "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}).encode()
        req = urllib.request.Request(f"{self.host}/api/chat", data=body, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.loads(r.read())["message"]["content"]


class MockLLM:
    """Deterministic fake models with KNOWN behaviour, used to prove the pipeline measures correctly.
    kind: 'oracle' (always grounded/correct), 'noisy' (wrong `rate` of the time), 'hallucinator' (invents quotes/numbers)."""

    def __init__(self, kind: str = "oracle", rate: float = 0.3, seed: int = 1):
        self.name, self.kind, self.rate, self.rng, self.digest = f"mock:{kind}", kind, rate, random.Random(seed), "mock"
        self.key = None  # filled by harness for solving tasks
        self.sources = None

    def chat(self, system: str, user: str) -> str:
        if "TASK: SOLVE" in user:
            ans = self.key
            if self.kind == "noisy" and self.rng.random() < self.rate:
                ans = "999"
            if self.kind == "hallucinator":
                ans = "42"
            return f"Working...\nANSWER: {ans}"
        # grounded-answer / lesson tasks: sources passed as [id] text lines
        src = self.sources or {}
        if self.kind == "hallucinator":
            return json.dumps({"lines": [{"type": "fact", "say": "The answer is 12345.", "quote": "Scientists proved this in 1999 forever.",
                                          "source": next(iter(src), "x")}, {"type": "chat", "say": "Trust me, this is always true."}]})
        if not src:
            return json.dumps({"lines": [{"type": "chat", "say": "I could not find that in your lessons yet. Try different words."}]})
        sid, text = next(iter(src.items()))
        if self.kind == "oracle" or (self.kind == "noisy" and self.rng.random() >= self.rate):
            return json.dumps({"lines": [{"type": "fact", "say": text, "quote": text, "source": sid},
                                         {"type": "chat", "say": "Great question, keep going!"}]})
        if self.kind == "noisy":
            return json.dumps({"lines": [{"type": "fact", "say": text + " This is true for 7 cases.", "quote": text, "source": sid}]})
        return json.dumps({"lines": [{"type": "fact", "say": "The answer is 12345.", "quote": "Scientists proved this in 1999 forever.", "source": sid}]})
