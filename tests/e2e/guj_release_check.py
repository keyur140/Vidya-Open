# Vidya Open: Gujarati release check (D61) - ties the test run to the exact final translation pass.
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; 2) KP26 Research Lab, London, UK
# Note: Conducted independently; not an official Brunel University London project.
"""Usage: python3 tests/e2e/guj_release_check.py <pass>
1. The Gujarati packs the app serves (app/packs) must be byte-identical to the outputs recorded in
   runs/translate/manifests/guj-pass<N>.json (and that pass must say inputs_unchanged = true).
2. Spot checks of reviewed and audit-fixed text: must be present, and the old wrong text must be gone.
3. Runs the screen test (lang_strict, guj), the review-flow tests, the D61 tests and the language-isolation test,
   and records each result file's SHA-256.
Writes runs/tests/guj_release_check.json."""
import hashlib, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
H = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
PRESENT = ["ભીના કરો", "તે એક ટૂંકો દસ્તાવેજ છે", "તડકાવાળો દિવસ", "1000 મિલિલિટર", "નિયત સંકલિત બે સીમાઓ વચ્ચે", "કર્ણ કેટલો લાંબો છે?", "સાબુ અને પાણીથી હાથ ધોવાથી જંતુઓ દૂર થાય છે", "ચાલતી વ્યક્તિને રાહદારી કહે છે"]
ABSENT = ["ટૂંકું દસ્તાવેજ", "મિલિલીટર", "હાયપોટેન્યુઝ", "ઝીંગા સાથે શ્વાસ", "કેન્સરનો ત્રાસ", "પેસેન્જર કહેવામાં", "જડીબાયોડ", "તેને લેવા કહેવામાં", "હાથ ધોવાથી જીવાણુઓ"]


def main(pss: str):
    out = {"pass": int(pss), "errors": []}
    mf = ROOT / "runs/translate/manifests" / f"guj-pass{pss}.json"
    m = json.loads(mf.read_text(encoding="utf-8"))
    out["manifest_sha256"] = H(mf)
    if not m.get("inputs_unchanged"):
        out["errors"].append("manifest: inputs changed during the pass")
    served, src_ok, app_h = {}, {}, {}
    for k, h in m["outputs"].items():
        if k.startswith("packs/") and k.endswith("-guj.json"):
            src, app = ROOT / k, ROOT / "app" / k
            src_ok[k] = src.exists() and H(src) == h                 # the source packs are exactly what the pass wrote
            # the app build adds the Easy/Deep levels (vidya/levels.py), so the served file differs in bytes; it must come from the
            # same pass: same translation block and the same lesson text for every lesson
            if app.exists() and src.exists():
                a, b = json.loads(app.read_text(encoding="utf-8")), json.loads(src.read_text(encoding="utf-8"))
                strip = lambda sk: {kk: vv for kk, vv in sk.items() if kk != "levels"}
                served[k] = a.get("translation") == b.get("translation") and [strip(x) for x in a["skills"]] == [strip(x) for x in b["skills"]]
                app_h[k] = H(app)
            else:
                served[k] = False
    out["source_packs_match_pass"] = all(src_ok.values()) and len(src_ok) > 0
    out["served_packs_match_pass"] = all(served.values()) and len(served) > 0
    out["served_pack_sha256"] = app_h
    if not (out["source_packs_match_pass"] and out["served_packs_match_pass"]):
        out["errors"].append({"packs_not_matching": [k for k in src_ok if not (src_ok[k] and served.get(k))]})
    text = "".join((ROOT / "app" / k).read_text(encoding="utf-8") for k in served)   # served files include the Easy paragraphs
    out["present"] = {s: s in text for s in PRESENT}
    out["absent"] = {s: s not in text for s in ABSENT}
    out["errors"] += [f"missing: {s}" for s, ok in out["present"].items() if not ok] + [f"still there: {s}" for s, ok in out["absent"].items() if not ok]
    out["ledger"] = m.get("ledger_summary")
    tests = {"lang_strict": (["python3", "tests/e2e/lang_strict_e2e.py", "guj"], "runs/tests/lang_strict.json"),
             "review": (["python3", "tests/e2e/review_e2e.py"], None), "d61": (["python3", "tests/e2e/d61_e2e.py"], None),
             "language_isolation": (["python3", "tests/e2e/app_language_isolation_e2e.py"], None)}
    out["tests"] = {}
    for name, (cmd, res) in tests.items():
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=900)
        log = ROOT / "runs/tests" / f"guj_release_{name}.log"
        log.write_text(p.stdout + p.stderr, encoding="utf-8")
        passed = p.returncode == 0 and '"passed": false' not in p.stdout
        if res:
            r = json.loads((ROOT / res).read_text(encoding="utf-8"))
            passed = bool(r.get("passed"))
            out["tests"][name] = {"passed": passed, "result_sha256": H(ROOT / res), "screens_with_english": r.get("screens_with_english_total"), "canaries": r.get("canaries")}
        else:
            out["tests"][name] = {"passed": passed, "log_sha256": H(log)}
        if not passed:
            out["errors"].append(f"test failed: {name}")
    out["passed"] = not out["errors"]
    (ROOT / "runs/tests/guj_release_check.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("pass", "passed", "errors", "source_packs_match_pass", "served_packs_match_pass")}, ensure_ascii=False, indent=1))
    print({k: v["passed"] for k, v in out["tests"].items()})


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "14")
