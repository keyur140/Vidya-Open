# Claude API runs on GitHub Actions (decision D81)

**Author:** KEYUR SHAILESHKUMAR PATEL, ORCID 0009-0008-5261-043X. *Conducted independently; not an official Brunel University London project.*

## In plain words
This folder holds the small program that sends work to the Claude AI service from GitHub, where the author's key is stored as a secret.
It can spend at most 20 dollars in all. Before each run it works out the most that run could cost and refuses to start if the total could
go over the limit. Every run and its cost are written down on the branch `api-runs`.

## How to run a job
1. Put a job folder under `jobs/api/<name>/` on any branch, with
   - `job.json`: `{"name": "<name>", "purpose": "one line", "model": "claude-opus-5-5", "effort": "medium", "max_tokens": 8000, "system_file": "system.txt"}` (`system_file` is optional);
   - `requests.jsonl`: one `{"custom_id": "...", "prompt": "..."}` per line (custom_id: 1 to 64 of `A-Z a-z 0-9 _ -`, each once).
2. Check it without the API: `python scripts/api/run_batch.py check jobs/api/<name>` prints the worst case in US dollars.
3. Start the workflow **claude-api** by hand with `job_ref` (the branch), `job_path` and `max_usd` (most this run may cost).
4. Results: `results/<name>/<run id>/results.jsonl` and `summary.json` on the branch `api-runs`; the spending is in `ledger.json` there.
   If a batch has not ended when the run stops (about 5 hours), start the workflow again with `mode: collect` and the batch id.

## Rules
- The cap (`CAP_USD` in the workflow) is changed only on the author's word.
- The key is never printed, logged or stored; the script does not read it (the SDK takes it from the environment).
- Results are drafts. Nothing from the API reaches the app without the review and the checks that the decision log describes.
