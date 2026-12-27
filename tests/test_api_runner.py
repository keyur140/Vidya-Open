"""The Claude API runner keeps its spending cap (decision D81). No network: the API is never called here."""
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("run_batch", ROOT / "scripts/api/run_batch.py")
rb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rb)


def make_job(tmp_path, requests, **over):
    job = {"name": "t-job", "purpose": "test", "model": "claude-opus-5-5", "effort": "medium", "max_tokens": 1000}
    job.update(over)
    (tmp_path / "job.json").write_text(json.dumps(job))
    (tmp_path / "requests.jsonl").write_text("".join(json.dumps(r) + "\n" for r in requests))
    return tmp_path


def test_worst_case_bounds_input_and_output(tmp_path):
    d = make_job(tmp_path, [{"custom_id": "a", "prompt": "x" * 950}])
    job, system, reqs = rb.load_job(d)
    worst = rb.worst_case_usd(job, 0, reqs)
    # 1,000 input tokens at the batch cache-write rate ($2.50/M) + 1,000 output tokens at the batch output rate ($10/M)
    assert worst == pytest.approx(1000 * 2.5e-6 + 1000 * 10e-6)


def test_cap_rule_counts_reservations_and_refuses_overruns():
    ledger = {"entries": [{"reserved_usd": 6.0, "actual_usd": 2.5}, {"reserved_usd": 4.0, "actual_usd": None}]}
    assert rb.spent_usd(ledger) == 6.5
    assert rb.may_start(ledger, cap=20, max_usd=15, worst=13.5)[0]   # 6.5 + 13.5 = 20
    assert not rb.may_start(ledger, cap=20, max_usd=20, worst=13.6)[0]   # 6.5 + 13.6 > 20
    assert not rb.may_start(ledger, cap=20, max_usd=5, worst=5.01)[0]    # above the run's own limit


def test_usage_cost_at_batch_rates():
    usage = {"input_tokens": 1_000_000, "output_tokens": 1_000_000,
             "cache_creation_input_tokens": 1_000_000, "cache_read_input_tokens": 1_000_000}
    assert rb.usage_usd("claude-opus-5-5", usage) == pytest.approx((4 + 20 + 5 + 0.2) / 2)


@pytest.mark.parametrize("requests,over,word", [
    ([{"custom_id": "a", "prompt": "p"}, {"custom_id": "a", "prompt": "q"}], {}, "twice"),
    ([{"custom_id": "bad id", "prompt": "p"}], {}, "custom_id"),
    ([{"custom_id": "a", "prompt": " "}], {}, "empty"),
    ([{"custom_id": "a", "prompt": "p"}], {"model": "other-model"}, "price"),
    ([{"custom_id": "a", "prompt": "p"}], {"effort": "huge"}, "effort"),
    ([{"custom_id": "a", "prompt": "p"}], {"max_tokens": 0}, "max_tokens"),
    ([{"custom_id": "a", "prompt": "p"}], {"system_file": "../outside.txt"}, "inside"),
])
def test_bad_jobs_are_refused(tmp_path, requests, over, word):
    (tmp_path / "job").mkdir()
    d = make_job(tmp_path / "job", requests, **over)
    (tmp_path / "outside.txt").write_text("s")
    with pytest.raises(rb.JobError, match=word):
        rb.load_job(d)


def test_the_workflow_fixes_the_cap_and_keeps_the_key_secret():
    wf = (ROOT / ".github/workflows/claude-api.yml").read_text()
    assert 'CAP_USD: "20"' in wf
    assert "cap_usd" not in wf.split("inputs:")[1].split("permissions:")[0]   # the cap is not a dispatch input
    assert wf.count("secrets.ANTHROPIC_API_KEY") == 2                         # only the two steps that call the API
    src = (ROOT / "scripts/api/run_batch.py").read_text()
    assert "ANTHROPIC_API_KEY" not in src.split('"""', 2)[2]                 # the script never touches the key
