#!/usr/bin/env python3
# Vidya Open: one command to rebuild everything, run every check and study, and write all reports
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""
Usage:
  python run_all.py                         # offline: build + all checks + Study 1 preview + Study 2 A/B + harness validation
  python run_all.py --fetch                 # also download public sources (internet once) -> real Atlas (Study 1)
  python run_all.py --model ollama:smollm2:1.7b   # also run Study 2 Part C and Study 3 with a free local model
Outputs: reports/RESULTS.md, reports/results.json, runs/<step>/manifest.json, SHA256SUMS.txt, MERKLE_ROOT.txt
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from vidya import AUTHOR, MASTER_SEED, __version__  # noqa: E402
from vidya import build_app, catalog, taxonomy  # noqa: E402
from vidya.maths import build_pack  # noqa: E402
from vidya.provenance import run_manifest, write_json, write_sha256sums  # noqa: E402
from vidya.study import atlas, content_eval, exploratory, learner_sim, tutor_eval  # noqa: E402
from vidya.verifier import VERSION as VERIFIER_VERSION  # noqa: E402


def step(name, fn, results):
    t = time.time()
    print(f"▶ {name} …", flush=True)
    out = fn()
    results[name] = out
    print(f"  done in {time.time() - t:.1f}s", flush=True)
    return out


def make_model(spec):
    from vidya.study.llm import OllamaLLM, MockLLM
    if spec.startswith("ollama:"):
        return OllamaLLM(spec.split(":", 1)[1])
    if spec.startswith("mock:"):
        return MockLLM(spec.split(":", 1)[1])
    raise SystemExit("--model must be ollama:<name> or mock:<kind>")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true", help="download public sources (needs internet once)")
    ap.add_argument("--model", help="ollama:<model> (free, local) for Study 2 Part C and Study 3")
    ap.add_argument("--per-level", type=int, default=60)
    ap.add_argument("--verify", action="store_true", help="re-run the 3-source fact check (needs internet; slow)")
    a = ap.parse_args()
    R = {"project": "Vidya Open", "version": __version__, "verifier": VERIFIER_VERSION, "seed": MASTER_SEED, "author": AUTHOR}

    step("taxonomy", taxonomy.build, R)
    step("catalog", lambda: catalog.validate(catalog.load()), R)
    step("maths_pack", build_pack.build, R)
    from vidya import curriculum_map
    from vidya.subjects import build_packs as subject_packs
    step("curriculum_map_all_subjects", curriculum_map.build, R)
    step("subject_packs", subject_packs.build, R)
    if a.verify:
        from vidya import verify3_run
        step("verify3_run_3_source_check", lambda: {"facts": len(verify3_run.main()["results"])}, R)
    if (ROOT / "runs" / "verify3" / "fact_verification.json").exists():
        from vidya import calibrate
        step("calibration_D22", calibrate.run, R)
        from vidya import apply_verification
        step("apply_verification_gate", apply_verification.apply, R)
    from vidya import ui_translate
    from vidya.langcourse import build as lc_build, all_languages as lc_all, course as lc_course, fonts as lc_fonts
    step("interface_translation", lambda: ui_translate.main([]), R)
    step("language_courses_full", lambda: lc_build.main([]), R)
    step("language_courses_all_modules", lc_all.main, R)
    step("language_courses_lessons_D90", lambda: lc_course.main([]), R)
    step("language_course_fonts", lc_fonts.main, R)
    # Phase 3 additions (decisions D27, D31, D32, D35, D36): all offline; each uses what is already on disk
    from vidya import language_quality, phase3_cards, search_words
    step("search_everyday_words_D27", search_words.build, R)
    step("language_quality_D32", language_quality.build, R)
    if (ROOT / "data" / "oak" / "lessons.jsonl").exists():
        from vidya import oak_courses
        step("england_curriculum_courses_D35", lambda: {"packs": len(oak_courses.build())}, R)
        from vidya import oak_claims
        step("oak_key_point_kinds_D39", lambda: oak_claims.build()["counts"], R)
        if (ROOT / "data" / "_cache" / "corpora" / "govsources_manifest.json").exists():
            step("phase3_data_cards", lambda: phase3_cards.write() or {"written": 2}, R)
    if (ROOT / "data" / "oak" / "lessons.jsonl").exists():
        from vidya import curriculum_merge
        step("curriculum_merge_D48", lambda: {k: v for k, v in curriculum_merge.run().items() if not k.startswith("_")}, R)
    step("app_bundle", build_app.build, R)
    from vidya import impact_charts, impact_detailed            # the impact report is rebuilt with every build, so it never goes stale
    from vidya import strictness                                  # pass-rule table + exploratory support curve (no sealed claim read)
    step("outside_test_strictness", lambda: {"sealed_n": strictness.run()["sealed_arc_false_n"]}, R)
    step("impact_figures", impact_charts.build, R)
    step("impact_report_detailed", lambda: {"personal": impact_detailed.build(),
                                            "for_others": impact_detailed.build(ROOT / "reports" / "Impact_In_Detail_for_others.pdf", personal=False)}, R)
    if a.fetch:
        from vidya.fetch.sources import fetch_all
        step("fetch_public_sources", fetch_all, R)
    from vidya.study import confirmatory                          # D52: frozen confirmatory analysis, dry run on simulated counts
    step("confirmatory_analysis_dry_run", lambda: {"all_scenarios_match": confirmatory.dry_run()["all_scenarios_match"]}, R)
    step("study1_atlas_synthetic_validation", atlas.validate_synthetic, R)
    s1 = step("study1_atlas", atlas.run, R)
    step("study2_partA_verifier_planted_errors", tutor_eval.gate_test, R)
    step("study2_partB_retrieval", tutor_eval.retrieval_test, R)
    step("study2_partC_harness_validation_mock_models", tutor_eval.validate_harness, R)
    step("study3_harness_validation_mock_models", content_eval.validate_harness, R)
    step("exploratory_E1_synthetic_learners", learner_sim.run, R)
    step("exploratory_E2_readability", exploratory.e2_readability, R)
    step("exploratory_E3_course_journey", exploratory.e3_journey, R)
    from vidya.study import all_subjects
    step("exploratory_all_subjects", all_subjects.run, R)
    from vidya.study import languages as languages_study
    step("exploratory_all_languages", languages_study.run, R)
    if a.model:
        m = make_model(a.model)
        run_dir = ROOT / "runs" / f"model_{m.name.replace(':', '_').replace('/', '_')}"
        acc = step("study2_partC_model_accuracy", lambda: tutor_eval.model_accuracy(m, per_level=a.per_level), R)
        write_json(run_dir / "item_level_results.json", acc.pop("rows"))
        step("study2_partC_tutor_block_rate", lambda: tutor_eval.tutor_block_rate(m), R)
        step("study3_ai_written_lessons", lambda: content_eval.generate_and_check(m, save_dir=run_dir), R)

    write_json(ROOT / "reports" / "results.json", R)
    (ROOT / "reports" / "RESULTS.md").write_text(render_md(R, s1), encoding="utf-8")
    # keep the README's plain-words block in step with the latest results
    import re as _re
    from vidya.plain import markdown as _plain
    rd = (ROOT / "README.md").read_text(encoding="utf-8")
    rd = _re.sub(r"<!-- PLAIN:START -->.*?<!-- PLAIN:END -->",
                 lambda m: "<!-- PLAIN:START -->\n" + _plain(R, heading="## In plain words (for everyone)") + "\n<!-- PLAIN:END -->", rd, flags=_re.S)
    (ROOT / "README.md").write_text(rd, encoding="utf-8")
    from vidya import brief_docs, exploratory_report, figures, impact_report
    step("figures", figures.build, {})
    step("impact_report_pdf", impact_report.build, {})
    step("impact_report_official_pdf", lambda: impact_report.build(ROOT / "reports" / "Impact_Summary.pdf", personal=False), {})
    from vidya import ethics_pdf
    step("ethics_review_pdf", ethics_pdf.build, {})
    step("project_brief_and_introduction_pdfs", lambda: [brief_docs.project_brief(), brief_docs.introduction()], {})
    if (ROOT / "runs" / "app_e2e" / "results.json").exists() and (ROOT / "docs" / "figures" / "lesson_gallery.png").exists():
        step("exploratory_run_report_pdf", exploratory_report.build, {})
    write_json(ROOT / "runs" / "run_all" / "manifest.json", run_manifest(
        "run_all", {"catalog": ROOT / "data/catalog/catalog.yaml", "pack": ROOT / "packs/maths-en.json"},
        {"results": ROOT / "reports/results.json", "report": ROOT / "reports/RESULTS.md",
         "project_brief": ROOT / "reports/Project_Brief.pdf", "introduction": ROOT / "reports/Introduction.pdf",
         "impact_report": ROOT / "reports/impact_report.pdf", "exploratory_report": ROOT / "reports/Exploratory_Run_Report.pdf"},
        {"fetch": a.fetch, "model": a.model, "per_level": a.per_level},
        notes="Exploratory until the OSF preregistration is frozen; see preregistration/osf_preregistration.md"))
    root = write_sha256sums(ROOT)
    gates_ok = all(R["maths_pack"]["gates"].values()) and R["study1_atlas_synthetic_validation"]["passed"] \
        and R["study2_partC_harness_validation_mock_models"]["passed"] and R["study3_harness_validation_mock_models"]["passed"] \
        and R["exploratory_E1_synthetic_learners"]["validation"]["passed"] \
        and all(R["exploratory_E2_readability"]["validation"].values())
    print(f"\nMerkle root: {root}\nAll gates passed: {gates_ok}\nReport: reports/RESULTS.md")
    return 0 if gates_ok else 1


def pct(d):
    lo, hi = d["ci95"]
    return f"{100 * d['p']:.1f}% ({d['k']}/{d['n']}; 95% CI {100 * lo:.1f}–{100 * hi:.1f}%)"


def render_md(R, s1):
    pk, g, rt = R["maths_pack"], R["study2_partA_verifier_planted_errors"], R["study2_partB_retrieval"]
    tx = R["taxonomy"]
    lines = [
        "# Vidya Open: Results report",
        "",
        f"Version {R['version']} · verifier {R['verifier']} · seed {R['seed']} · generated {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}",
        "",
        "**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student, "
        "Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK. "
        "*Conducted independently; not an official Brunel University London project.* Sole author.",
        "",
        "> **Status label:** EXPLORATORY / DEVELOPMENT. Nothing here is confirmatory until the OSF preregistration is frozen. "
        "Verifier rules were changed during development (decisions D1–D3 in DECISIONS.md); the numbers below are after those changes.",
        "",
        __import__("vidya.plain", fromlist=["markdown"]).markdown(R),
        "## 1. The 'everything' grid",
        f"- Subjects: {tx['fields_detailed']} UNESCO ISCED-F detailed fields; levels: {tx['levels']} (ISCED 0–8); languages: {tx['languages']:,} ISO 639-3 codes ({tx['living_languages']:,} living).",
        f"- Grid cells (field × level × language): **{tx['grid_cells_field_x_level_x_language']:,}**. Known-answer gates: {sum(tx['gates'].values())}/{len(tx['gates'])} passed.",
        "",
        "## 2. Mathematics pack (built and verified)",
        f"- {pk['stats']['skills']} lessons from first numbers (age 0–2, with a grown-up) to Master's level; {pk['stats']['items']:,} exercises; {pk['stats']['facts']} verified fact sentences.",
        f"- Answer keys re-checked by an independent SymPy path: **{pk['checker']['checked'] - pk['checker']['failed']:,}/{pk['checker']['checked']:,} agree**. Build gates: {sum(pk['gates'].values())}/{len(pk['gates'])} passed.",
        f"- Pack SHA-256: `{pk['pack_sha256']}`",
        "",
        "## 3. Study 1: Free Education Atlas",
        f"- Synthetic validation: {sum(R['study1_atlas_synthetic_validation']['checks'].values())}/{len(R['study1_atlas_synthetic_validation']['checks'])} known-answer checks passed; "
        f"H2 false-positive rate in null worlds {100 * R['study1_atlas_synthetic_validation']['h2_null_false_positive_rate']:.1f}%.",
        f"- Evidence status: **{s1['evidence']['status']}** ({s1['evidence']['records']} evidence records).",
    ]
    if s1["evidence"]["fetched_sources_included"]:
        p = s1["primary"]
        lines += [f"- Share of all cells with structured open learning material: {pct(p['share_cells_structured_open'])}",
                  f"- Living languages with **no** structured open material: {pct(p['languages_with_zero_structured_open'])}",
                  f"- Gini of coverage across languages: {p['gini_structured_coverage_across_languages']:.3f}"]
    else:
        lines += ["- Real Atlas numbers need one internet run: `python run_all.py --fetch`. The catalog-only preview is NOT a result and is not reported."]
    lines += [
        "",
        "## 4. Study 2: Verified tutor",
        "### Part A: planted-error test of the verifier (every passage in the maths pack)",
        f"- Passages: {g['n_sources']}; test cases: {g['n_cases']:,}.",
        f"- **H3 detection** of planted errors: {pct(g['H3_detection'])}; one-sided binomial vs 95%: p = {g['H3_detection']['p_value']:.2e}.",
        f"- **H4 false rejection** of genuine lines: {pct(g['H4_false_rejection'])}; one-sided binomial vs 5%: p = {g['H4_false_rejection']['p_value']:.2e}.",
        "",
        "| Case type | Correct verdict |", "|---|---|",
    ] + [f"| {k} | {pct(v)} |" for k, v in g["per_category_correct_verdict"].items()] + [
        "",
        "Remaining misses: *drift* cases where an unrelated sentence happens to share most content words with the cited source, and "
        "*short_quote* cases where the first three words already form a whole, true sentence (so they are not errors).",
        "",
        "### Part B: offline search finds the right lesson",
        f"- Top-3 hit from the lesson title: {pct(rt['top3_hit_from_title'])}; from half of a fact's words: {pct(rt['top3_hit_from_half_fact'])}.",
        "",
        "### Part C: small on-device models",
        f"- Harness validated with mock models: {R['study2_partC_harness_validation_mock_models']['checks']}.",
    ]
    if "study2_partC_model_accuracy" in R:
        acc = R["study2_partC_model_accuracy"]
        lines += [f"- Model **{acc['model']}** (digest {acc['model_digest']}):"] + \
                 [f"  - ISCED {L}: {pct(v)}" for L, v in acc["by_level"].items()] + \
                 [f"  - H5 slope per level: {acc['H5_logit_slope_per_level']}, one-sided p = {acc['H5_p_one_sided']}",
                  f"- Tutor lines blocked: {pct(R['study2_partC_tutor_block_rate']['lines_blocked'])}"]
    else:
        lines += ["- Not run yet. Run free on your own computer: install Ollama, `ollama pull smollm2:1.7b`, then `python run_all.py --model ollama:smollm2:1.7b`."]
    lines += ["", "## 5. Study 3: AI-written lessons", f"- Harness validated with mock models: {R['study3_harness_validation_mock_models']['checks']}."]
    if "study3_ai_written_lessons" in R:
        s3 = R["study3_ai_written_lessons"]
        lines += [f"- Shippable lessons: {pct(s3['lessons_shippable'])}; lines passing the verifier: {pct(s3['lines_passing'])}"]
    else:
        lines += ["- Not run yet (needs a local model; same command as Part C)."]
    e1 = R["exploratory_E1_synthetic_learners"]
    lines += ["", "## 6. Exploratory E1: synthetic learners test the mastery rule (no humans)",
              f"- Model: Bayesian Knowledge Tracing learners ({e1['n_per_group']:,} per group; priors {e1['priors']}); up to {e1['max_attempts']} attempts.",
              f"- Known-answer checks: {sum(e1['validation']['checks'].values())}/{len(e1['validation']['checks'])} passed "
              f"(pure-guesser exact {e1['validation']['exact_p_declared_pure_guesser_p05']:.4f} vs simulated {e1['validation']['simulated']:.4f}).",
              "", "| Item format | Mastery rule | Declared mastered | False mastery (among declared) | Median attempts |", "|---|---|---|---|---|"]
    for gname, gv in e1["groups"].items():
        for rn, sv in gv["rules"].items():
            lines.append(f"| {gname} (guess {gv['guess']}) | {rn} | {100 * sv['declared']['p']:.1f}% | {pct(sv['false_mastery_among_declared'])} | {sv['attempts_median']:.0f} |")
    lines += ["", "Reading: the earlier rule (v1) allowed lucky streaks on 2-option questions. After decision D5 the yes/no and true/false "
              "exercises were rewritten as typed answers, and the app now uses the guess-aware rule (v2) for any remaining choice questions "
              "(mainly picture questions for young children). A failed review also withdraws mastery. No finite test can be 100% certain, "
              "so the remaining rate is measured and reported."]
    e2, e3 = R["exploratory_E2_readability"], R["exploratory_E3_course_journey"]
    lines += ["", "## 7. Exploratory E2: are lessons easy enough to read for their age?",
              f"- {e2['n_lessons']} lessons; Flesch-Kincaid grade (own syllable counter, no downloads). Spearman level vs grade: "
              f"rho = {e2['spearman_level_vs_grade']['rho']:.2f}, p = {e2['spearman_level_vs_grade']['p']:.3f}.",
              f"- Lessons more than 2 school grades above the learner's age: {pct(e2['lessons_more_than_2_grades_above_age'])} "
              "(before decision D6 it was 7/65; those 7 were rewritten in simpler words).",
              "- Median grade by ISCED level: " + ", ".join(f"ISCED {L}: {v['median_fk']:.1f}" for L, v in e2["by_level"].items()) + ".",
              "- Limitation: readability formulas were built for English prose; maths symbols distort them. Young learners also hear lessons read aloud.",
              "", "## 8. Exploratory E3: a whole-course journey with synthetic learners",
              f"- {e3['n_learners']:,} simulated learners took all {e3['lessons']} lessons in the app's order, with mastery rule v2, one spaced review per lesson, and at most 60 questions per lesson (120 with re-learning).",
              f"- Median questions for the whole course: {e3['median_total_questions_whole_course']:.0f}. Learners who mastered every lesson within the limits: {pct(e3['share_learners_mastering_every_lesson'])}.",
              f"- False mastery overall: {pct(e3['false_mastery_overall_before_review'])} before review; {pct(e3['false_mastery_overall_after_review'])} after review. Reviews failed (and re-learned): {e3['reviews_failed']:,}.",
              "", "| ISCED level | Lessons | Median questions (IQR) | Lessons mastered |", "|---|---|---|---|"]
    for L, v in e3["by_level"].items():
        lines.append(f"| {L} | {v['lessons']} | {v['median_questions_for_level']:.0f} ({v['iqr'][0]:.0f}–{v['iqr'][1]:.0f}) | {100 * v['share_lessons_mastered']:.1f}% |")
    lines += ["", "Reading: the course is long but finishable. Harder levels need more practice, and slower simulated learners are the ones who do not finish within the limits. "
              "These are model assumptions, not real learners."]
    A = R.get("exploratory_all_subjects")
    if A:
        V = A["verification"]
        lines += ["", "## 9. All subjects (exploratory, English)", "", "| Pack | Lessons | Exercises | Facts | Levels | Lessons shown to learners |", "|---|---|---|---|---|---|"]
        for k, v in A["packs"].items():
            lines.append(f"| {v['title']} | {v['lessons']} | {v['items']:,} | {v['facts']} | {', '.join(map(str, v['levels']))} | {v['lessons_shown']}{' (3-source gate)' if v['requires_verification'] else ' (checked by code)'} |")
        cm = R.get("curriculum_map_all_subjects", {})
        lines += ["", f"Curriculum map: {cm.get('fields', '?')} UNESCO fields, {cm.get('topics', '?')} topics, {cm.get('field_level_cells_with_topics', '?')} field-by-level cells with topics.", ""]
        if V.get("facts_checked"):
            lines += ["## 10. 3-source fact verification (development run)",
                      f"- Facts checked: {V['facts_checked']} (subjects and maths); planted false facts: {V['planted_false_checked']}. Checked {V['checked_utc_range'][0]} to {V['checked_utc_range'][1]}.",
                      f"- **Verified by at least 3 independent publishers:** {pct(V['facts_verified_3plus'])}.",
                      f"- **Planted false facts that passed:** {pct(V['planted_false_verified'])} (must be 0). False facts with any support at all: {pct(V['planted_false_any_support'])}.",
                      f"- Facts with a contradicting source: {pct(V['facts_with_conflict'])}.",
                      "- Number of supporting publishers per fact: " + ", ".join(f"{k}: {n}" for k, n in V["publisher_count_distribution"].items()) + ".",
                      "- Publishers (supported / asked; a publisher is 'asked' only if it answered): " + "; ".join(
                          f"{k}: {v['supported']}/{v['asked']}" + (f", {v['not_asked']} not asked" if v["not_asked"] else "") + (f", {v['errors']} lookup errors" if v["errors"] else "")
                          for k, v in V.get("asked_by_publisher", {}).items()) + ".",
                      f"- Facts where at least one publisher lookup failed: {V.get('facts_with_any_lookup_error', 0)}.",
                      "- Independence rule: publishers are grouped into families by owner (all US government agencies are one family; Simple English and English Wikipedia are one family). A fact needs 3 different families (decision D14). Wikipedia is read from a dated snapshot of Simple English Wikipedia (2023-11-01), because the live site limits requests from the shared build network (D9).", "",
                      "| Pack | Facts | Verified (3+) | 2+ publishers | Conflicts |", "|---|---|---|---|---|"]
            lines += [f"| {k} | {v['facts']} | {v['verified']} | {v['two_or_more']} | {v['conflict']} |" for k, v in V["by_pack"].items()]
            lines += ["", "Planted false facts by kind: " + "; ".join(f"{k}: {v['verified']} accepted and {v['any_support']} with any support, of {v['n']}" for k, v in V.get("planted_false_by_kind", {}).items()) + ".",
                      f"True facts with at least one supporting publisher: {pct(V['facts_with_1plus_publisher'])}." if V.get("facts_with_1plus_publisher") else "",
                      "", "Reading: the checker (v7, decision D24) is strict on purpose. A sentence counts only if it is a real sentence from the source, contains the answer and the numbers, has the same yes/no polarity as the fact (a 'not' must match a 'not'), shares at least 80% of the fact's words, and THREE different open AI models each judge that it means the same as the fact (95% sure or more). A fact needs three different publisher families. The models only judge; they never write. Held lessons stay hidden from learners until three families confirm them or a named expert approves them (reviews/approvals.json)."]
            sets_f = ROOT / "runs" / "verify3" / "fact_verification.json"
            if sets_f.exists():
                rows_ = json.loads(sets_f.read_text())
                lines += ["", "| False-fact set | Size | Accepted (reached 3 families) | Status |", "|---|---|---|---|"]
                for k, lab in (("tuning", "Tuning set (used in development)"), ("holdout", "Held-out traps (used for diagnosis after the v6 run)"),
                               ("fresh", "Fresh traps (new, never seen; the real test of v7)")):
                    rs = [r for r in rows_ if r["planted_false"] and r.get("planted_set") == k]
                    acc = [r for r in rs if r["status"] == "verified"]
                    lines.append(f"| {lab} | {len(rs)} | {len(acc)} | {'✅ 0' if not acc else '❌ fails the zero rule'} |")
                    for r in acc:
                        lines.append(f"| ↳ accepted: \u201c{r['fact']}\u201d ({r['planted_kind']}) | | | |")
                lines += ["", "**Honest verdict:** v7 blocks every earlier failure (the six real failures of v6 on negation, sibling and unit traps are all blocked) "
                          "but lets through one fresh trap, a circular sentence made by swapping 'weather' for 'climate'. By the rule written before the run "
                          "(D24), v7 therefore **fails** the zero bar by one. The project lead chose to report this as a fail and add a guard against circular "
                          "sentences for the next pre-registered test, rather than reclassify the sentence. Compared with v6 (105/378 true facts verified, "
                          "6 real false facts accepted), v7 verifies far fewer true facts (see above): showing less is the price of not teaching something wrong. "
                          "One true fact ('Force is measured in newtons') was wrongly flagged as contradicted by a sentence about a spring scale; it stays held."]
        g = A["verifier_gate_all"]
        lines += ["", "## 11. Tutor checker and search in every subject (planted-error test)",
                  f"- All packs together: errors blocked {pct(g['detect'])}; genuine lines wrongly blocked {pct(g['false_reject'])}.", "",
                  "| Pack | Errors blocked | Genuine wrongly blocked | Search: top-3 from lesson title | Readability: too hard for age | Synthetic journey: median questions |", "|---|---|---|---|---|---|"]
        for k in sorted(g["by_pack"]):
            gg, rr, rd, jj = g["by_pack"][k], A["retrieval"][k], A["readability"][k], A["journeys"][k]
            lines.append(f"| {k} | {100 * gg['detect']['p']:.1f}% | {100 * gg['false_reject']['p']:.1f}% | {100 * rr['top3_hit_from_title']['p']:.0f}% | {rd['too_hard']['k']}/{rd['too_hard']['n']} | {jj['median_total']:.0f} |")
    LG = R.get("exploratory_all_languages") or {}
    if LG.get("languages"):
        lines += ["", "## 12. All languages (machine translation, then AI review and blind AI audits; exploratory)",
                  f"- Languages translated in this build: **{LG['languages']}** ({LG['languages_right_to_left']} written right to left). Model: {LG['model']} (licence {LG['model_licence']}).",
                  f"- Sentences passing every automatic check (numbers kept, signs kept, meaning kept in a round trip): {pct(LG['sentences_pass_all'])}.",
                  f"- Lessons offered to learners in translation (every sentence passes; otherwise the clean English lesson is shown): {LG['lessons_offered_total']} of {LG['lessons_total']}.",
                  f"- Native-speaker reviews so far: {LG['native_speaker_reviews']}. Every translated lesson is labelled as machine translation.",
                  "- After the automatic checks, an AI reviewer checked every sentence and rewrote the wrong ones, and blind AI audits were run for each "
                  "language until one found 0 serious errors. The numbers below are for the reviewed texts. Every audit, failed ones included, is listed in BENCHMARKS.md.", "",
                  "| Language | Code | Lessons offered | Sentences passing | Round-trip chrF | Exercises kept | Typed answers kept |", "|---|---|---|---|---|---|---|"]
        for r in LG["by_language"]:
            lines.append(f"| {r['language']}{' (right to left)' if r['direction'] == 'rtl' else ''} | {r['iso']} | {r['lessons_offered']}/{r['lessons']} | "
                         f"{100 * r['sentences_pass']['p']:.1f}% ({r['sentences_pass']['k']}/{r['sentences_pass']['n']}) | {r['mean_chrf_round_trip']:.2f} | "
                         f"{(str(r['exercises_kept']['k']) + '/' + str(r['exercises_kept']['n'])) if r['exercises_kept'] else '–'} | "
                         f"{(str(r['typed_answers_kept']['k']) + '/' + str(r['typed_answers_kept']['n'])) if r['typed_answers_kept'] else '–'} |")
        lines += ["", "Reading: these numbers say how often the automatic checks passed, not how good the translation reads to a native speaker. "
                  "A round trip can hide an error that is repeated in both directions. Sentences that fail stay in English, and exercises whose "
                  "answer cannot be found in the translated fact are dropped rather than guessed. Every language still needs a native reviewer."]
    rs_f = ROOT / "runs" / "responsive" / "results.json"
    ui_files = sorted(f for f in (ROOT / "app" / "data" / "ui").glob("*.json") if f.stem != "index")
    if ui_files:
        UI = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in ui_files}
        lines += ["", "## 13. The app's own buttons and menus in every language (exploratory)",
                  f"Interface phrases per language: {max(m['strings_total'] for m in UI.values())}. A first draft came from a word list, the same translation model "
                  "as the lessons and AI drafts; then an AI reviewer checked every phrase in every language and rewrote the wrong ones, and the interface "
                  "was blind-audited by AI (BENCHMARKS.md). Phrases that are the same in every language (such as \"{0} MB\") stay as they are. "
                  "No native speaker has checked any of it yet.", "",
                  "| Language | Phrases translated | Reviewed and rewritten | Reviewed and confirmed | Same as English |", "|---|---|---|---|---|"]
        for iso, m in sorted(UI.items(), key=lambda kv: (-kv[1]["translated"], kv[0])):
            lines.append(f"| {m['language_name']} ({iso}) | {m['translated']}/{m['strings_total']} | {m.get('reviewed_rewrite', 0)} | {m.get('reviewed_confirmed', 0)} | {m['kept_english']} |")
    if rs_f.exists():
        X = json.loads(rs_f.read_text(encoding="utf-8"))["summary"]
        lines += ["", "## 14. Does the app fit every screen? (automatic check, emulated screen sizes)",
                  f"- Screens checked: {X['screens_checked']} (5 screen sizes from a small phone, 320 px wide, to a desktop, 1920 px; light and dark; languages: {', '.join(X['languages'])}).",
                  f"- No sideways scrolling: {X['no_sideways_scroll']}/{X['screens_checked']}.",
                  f"- Menu in the right place (bottom on phones and tablets, side on laptops and desktops): {X['menu_place_ok']}/{X['screens_checked']}.",
                  f"- Menu translated on translated screens: {X['translated_menu_ok']}/{X['translated_screens']}. Right-to-left pages mirrored: {X['rtl_direction_ok']}/{X['rtl_screens']}.",
                  f"- Buttons shorter than 40 px found: {X['buttons_under_40px_total']}. Page errors: {len(X['page_errors'])}.",
                  "- Limit: screen sizes are emulated in one browser engine (Chrome). Real phones, tablets and other browsers should still be tried by hand."]
    lc_f, fn_f, cal_f = (ROOT / "runs" / "langcourse" / "all_languages.json", ROOT / "runs" / "langcourse" / "fonts.json",
                         ROOT / "runs" / "verify3" / "calibration.json")
    if lc_f.exists():
        L = json.loads(lc_f.read_text(encoding="utf-8")); bt = L["by_tier"]
        lines += ["", "## 15. Learn a language: a module for every language",
                  f"- Modules built by code: {L['modules']:,} (one per ISO 639-3 code).",
                  f"- Full courses: {bt.get('full course', 0)}; basics courses (Unicode CLDR): {bt.get('basics course', 0)}; "
                  f"word courses (Wiktionary): {bt.get('word course', 0)}; information only: {bt.get('information only', 0):,}.",
                  f"- Languages with at least one checked everyday word: {L['languages_with_any_words']:,}."]
        if fn_f.exists():
            F = json.loads(fn_f.read_text(encoding="utf-8"))
            lines.append(f"- Writing systems found in the course files: {F['scripts']}; free Noto fonts bundled: {F['fonts_bundled']} "
                         f"({F['total_bytes'] / 1e6:.1f} MB, each downloaded only when a page needs it).")
        lc_e2e = ROOT / "runs" / "langcourse_e2e" / "results.json"
        if lc_e2e.exists():
            E = json.loads(lc_e2e.read_text(encoding="utf-8"))["checks"]
            lines.append(f"- Browser test (both directions, English→Arabic and Arabic→English): {sum(bool(v) for v in E.values())}/{len(E)} checks passed.")
        lines.append("- Limit: no native speaker has checked any course yet; tiers reflect data available, not teaching quality.")
    if cal_f.exists():
        K = json.loads(cal_f.read_text(encoding="utf-8"))
        lines += ["", "## 16. Calibrating the meaning-check threshold (rule D22, fixed before the run)",
                  f"- True facts: {K['real_facts']}; false facts: tuning {K['false_sets'].get('tuning', 0)}, held-out {K['false_sets'].get('holdout', 0)} (incl. negation, sibling-term and unit traps).",
                  f"- Chosen threshold: {K['chosen_threshold']:.2f} (start 0.95). True facts verified: {K['true_verified_at_0.95']} at 0.95, {K['true_verified_at_chosen']} at the chosen value.", "",
                  "| Threshold | True facts verified | False (tuning) verified | False (held-out) verified |", "|---|---|---|---|"]
        for g in K["grid"]:
            lines.append(f"| {g['t']:.2f} | {g['true_verified']} | {g['false_verified_tuning']} | {g['false_verified_holdout']} |")
    # ---- Phase 3 (decisions D33-D38): England-curriculum courses, their cross-check, government sources, finder, numbers, teacher review
    ok_f, gov_f = ROOT / "runs" / "oak" / "courses.json", ROOT / "data" / "_cache" / "corpora" / "govsources_manifest.json"
    if ok_f.exists():
        C = json.loads(ok_f.read_text(encoding="utf-8"))
        man = json.loads((ROOT / "data" / "oak" / "manifest.json").read_text(encoding="utf-8"))
        cc = [json.loads(l) for l in (ROOT / "runs" / "oak" / "crosscheck.jsonl").read_text(encoding="utf-8").split("\n") if l.strip()] \
            if (ROOT / "runs" / "oak" / "crosscheck.jsonl").exists() else []
        L = sum(v["lessons"] for v in C.values()); Q = sum(v["questions"] for v in C.values()); D = sum(v["dropped_below_standard"] for v in C.values())
        lines += ["", "## 17. England-curriculum courses from Oak National Academy (decisions D35, D36)",
                  f"- Oak lesson pages read: **{man['pages']:,}** (every lesson page Oak publishes; {man.get('no_data', 0)} carried no lesson data). Built into **{len(C)} course packs**: "
                  f"{L:,} lessons and {Q:,} quiz questions. Lessons dropped for being below the Vidya lesson standard: {D}.",
                  "- Licence: Open Government Licence v3.0. Pictures, videos, slides and worksheets are not used, because not all of them are openly licensed.",
                  "- These lessons are shown on the authority of the publisher (England's national curriculum body) and are labelled so. "
                  "They are **not** counted as verified by three publisher families."]
        if cc:
            n1 = sum(1 for r in cc if r["n_other_families"] >= 1); n3 = sum(1 for r in cc if r["n_other_families"] >= 3)
            con = [r for r in cc if r["contradictions"]]
            lines += [f"- Cross-check so far (Oak's own family switched off, so no UK government site can vote): **{len(cc):,} key points checked**; "
                      f"at least one other family agrees for {n1} ({100 * n1 / len(cc):.1f}%); three or more for {n3} ({100 * n3 / len(cc):.1f}%); "
                      f"contradicted by another family: {len(con)}.",
                      "- Reading: a low agreement rate does not mean Oak is wrong. It says how much independent support exists, nothing more. "
                      "Two limits matter. First, the publishers we can read legally are general-knowledge sources (encyclopaedia, dictionaries, "
                      "textbooks, government science and health pages); a curriculum sentence about one Year 4 art technique may be true and "
                      "simply absent from all of them. Second, a classroom sentence ('we can use a number line to count on') is not the kind of "
                      "sentence an outside publisher writes at all."]
            from vidya import oak_claims
            bk = oak_claims.crosscheck_by_kind()
            if bk:
                kinds = json.loads((ROOT / "runs" / "oak" / "key_point_kinds.json").read_text(encoding="utf-8"))["counts"]
                lines += ["", "Split by kind of sentence (exploratory; plain word rules in `vidya/oak_claims.py`, which changes nothing a learner sees): "
                          + ", ".join(f"{k} {v:,}" for k, v in kinds.items()) + " of all key points.", "",
                          "| Kind of key point | Checked | At least 1 other family | 3 or more | Contradicted |", "|---|---|---|---|---|"]
                lines += [f"| {k} | {v['checked']:,} | {v['one_or_more']} | {v['three_or_more']} | {v['contradicted']} |"
                          for k, v in sorted(bk.items())]
                lines += ["", "This split is the honest reading of the rate above: classroom sentences are not confirmable by an outside publisher, "
                          "and they are counted separately rather than quietly dropped."]
        else:
            lines += ["- Cross-check not run yet: `python -m vidya.oak_crosscheck`."]
    if gov_f.exists():
        G = json.loads(gov_f.read_text(encoding="utf-8"))
        used = {k: v for k, v in G.items() if not k.startswith("_")}
        lines += ["", "## 18. Open government sources added to the fact checker (decision D33)",
                  f"- Sources read: **{len(used)}**; pages kept: **{sum(v.get('documents', 0) for v in used.values()):,}**. "
                  "Each country or union counts as ONE publisher family, so a country cannot confirm a fact three times by itself.",
                  f"- Sites left out and why (robots.txt blocking AI readers, no open licence, or refusing our reader): {len(G.get('_excluded', {}))}, "
                  "each listed with its reason in `data_cards/government_sources.md`.", "",
                  "| Source | Family | Pages kept | Licence |", "|---|---|---|---|"]
        lines += [f"| {v['publisher']} | {v['family']} | {v.get('documents', 0):,} | {v['licence']} |" for v in sorted(used.values(), key=lambda x: x["publisher"])]
    se_f, nm_f, rv_f = (ROOT / "runs" / "search" / "dev_eval.json", ROOT / "runs" / "numbers" / "results.json", ROOT / "runs" / "review_e2e" / "results.json")
    if se_f.exists():
        S = json.loads(se_f.read_text(encoding="utf-8")); a = S["right_lesson_in_top_3"]["all"]; ec = S.get("england_course_group") or {}
        lines += ["", "## 19. The lesson finder (decisions D27, D38)",
                  f"- Development test set ({a['n']} searches written before the finder was built): right lesson in the top 3 for **{a['finder']}/{a['n']}** "
                  f"(old exact-word search: {a['old']}/{a['n']}; without the everyday-word list: {a['no_word_list']}/{a['n']}).",
                  f"- England-curriculum course lessons are searched in a second group ({ec.get('course_lessons_searchable', 0):,} lessons searchable before "
                  f"their course is downloaded): {ec.get('test_searches_that_also_find_a_course_lesson', 0)} of {a['n']} searches also find one. "
                  "Mixing them into the one list was tried and rejected (it dropped the first figure to 71/80).",
                  f"- Finding a named course lesson ({ec.get('sampled_course_lessons', 0)} lessons sampled across all course packs): typing the lesson's own "
                  f"words with one letter-swap finds it first for {ec.get('found_from_own_words_with_one_typo_first', 0)} and in the top 8 for "
                  f"{ec.get('found_from_own_words_with_one_typo_in_8', 0)}; typing only its two longest words finds it in the top 8 for "
                  f"{ec.get('found_from_two_words_only_in_8', 0)}.",
                  "- Honest limit: this test set was used while building the finder, so it flatters it. A new set of 80 searches is written after the "
                  "preregistration freeze and scored without changing the finder (preregistration section 6d-3)."]
    if nm_f.exists():
        N = json.loads(nm_f.read_text(encoding="utf-8"))
        lines += ["", "## 20. Numbers in every language (decision D31)",
                  f"- Languages with number data (Unicode CLDR 48.2.0): {N.get('languages_with_number_data', '?')}; languages that change how numbers look: "
                  f"{N.get('languages_that_change_how_numbers_look', '?')}; languages with their own digits: {N.get('with_own_digits', '?')}.",
                  f"- Checks run: {N.get('checks', 0):,}; failures: **{N.get('failures', '?')}**. Differences from the browser's own formatter: "
                  f"{N.get('differences_from_browser_formatter', '?')} (listed in the run file)."]
    if rv_f.exists():
        V2 = json.loads(rv_f.read_text(encoding="utf-8"))["checks"]
        lines += ["", "## 21. Teacher review mode (decision D34)",
                  f"- Browser test: {sum(bool(v) for v in V2.values())}/{len(V2)} checks passed. A reviewer's approval is tied to the exact lesson text by "
                  "fingerprint, so an approval cannot survive an edit, and can be exported for other devices.",
                  "- Teacher approvals so far: 0. No teacher outside the project has used it yet."]
    pf = ROOT / "runs" / "perf" / "current.json"
    if pf.exists():
        X = json.loads(pf.read_text(encoding="utf-8"))
        s, c = X["slow_network_first_visit"], X["no_network_limit"]
        lines += ["", "## 22. Speed on a cheap phone (simulated; decision D40)",
                  f"- Setting: {X['device']}, {X['runs']} runs, 400 ms latency and 50 kB/s on first visit; gzip as a real static host serves.",
                  f"- First visit: first screen **{s['first_screen_ms'] / 1000:.1f} s**, home screen {s['home_ms'] / 1000:.1f} s, a lesson "
                  f"{s['lesson_ms'] / 1000:.2f} s, a question {s['practice_ms'] / 1000:.2f} s; {s['first_visit_bytes'] / 1000:.0f} kB in "
                  f"{s['requests']} requests before the home screen.",
                  f"- Already installed (no network limit): first screen {c['first_screen_ms'] / 1000:.1f} s, home {c['home_ms'] / 1000:.2f} s.",
                  "- The first screen does not wait for lessons, and the home screen waits only for the first pack; the other subjects arrive "
                  "behind it and the screen redraws itself once (D40). Before that change the same measurement was 8.9 s and 7.3 s.",
                  "- Limit: this is one browser engine with throttling, not a real phone on a real network."]
    mf = ROOT / "runs" / "merge" / "summary.json"
    if mf.exists():
        G = json.loads(mf.read_text(encoding="utf-8"))
        o = G["points_by_outcome"]
        lines += ["", "## 23. One topic, many curricula (decision D48)",
                  f"- Curricula compared: {', '.join(G['curricula'])}; lessons {G['lessons']:,}; topic links between curricula {G['topic_links']}.",
                  f"- Key points: {G['points_total']:,}; outcome per point: " + ", ".join(f"{k} {v:,}" for k, v in sorted(o.items())) + ".",
                  f"- **Points lost: {G['points_lost']}** (the build fails if this is not 0). Held for review: {G['held_for_review']} "
                  f"({', '.join(f'{k} {v}' for k, v in G['held_by_type'].items())}); shown to learners as a real difference: {G.get('held_by_strength', {}).get('strong', '?')}; list in `runs/merge/review_queue.json`.",
                  "- *Plain words:* when two curricula teach the same thing, both lessons stay; what is the same and what differs is shown; nothing is dropped."]
    xf = ROOT / "runs" / "external" / "summary_dev.json"
    if xf.exists():
        Xs = json.loads(xf.read_text(encoding="utf-8"))["sources"]
        lines += ["", "## 24. Outside test, development part only (decision D44; exploratory)"]
        for k, v in Xs.items():
            lines.append(f"- {k} ({v.get('role', 'false (safety)')}): {v['admitted']}/{v['n']} verified; contradicted {v['contradicted']}; held with no support "
                         f"{v['held_no_support']}; 95% interval of the admission rate {v.get('ci95_admission', ['?', '?'])[0]}–{v.get('ci95_admission', ['?', '?'])[1]}.")
        lines += ["- Honest reading: false claims were kept out mostly because no independent source supported them, not because they were recognised "
                  "as false. The true-claim controls show how much true knowledge passes. The sealed 80% is run once, after the freeze."]
        sf = ROOT / "runs" / "external" / "strictness.json"
        if sf.exists():
            SX = json.loads(sf.read_text(encoding="utf-8"))
            lines += ["", f"**Pass rules for the sealed school-science test (n = {SX['sealed_arc_false_n']}; arithmetic only, no sealed claim read):**", "",
                      "| Rule (one-sided 95% upper bound) | False claims allowed | Pass chance if real rate 0.1% | 0.5% | 1% |", "|---|---|---|---|---|"]
            for r in SX["pass_rules"]:
                q = r["p_pass_if_rate"]
                lines.append(f"| {r['rule']} | {r['max_admitted']} | {q['0.10%']} | {q['0.50%']} | {q['1.00%']} |")
            cv = SX["support_curve_dev"]
            lines += ["", "**Support curve (development part; exploratory):** claims admitted if the rule needed 1 / 2 / 3 publisher families:"]
            for k, v in cv.items():
                a = v["admitted_if_families_needed"]
                lines.append(f"- {k}: {a['1']['k']} / {a['2']['k']} / {a['3']['k']} of {v['n']}.")
    cf = ROOT / "runs" / "confirmatory" / "dry_run.json"
    if cf.exists():
        C = json.loads(cf.read_text(encoding="utf-8"))
        lines += ["", "## 24b. Confirmatory analysis dry run (decision D52; simulated counts, no real confirmatory data)",
                  f"- Scenarios: {len(C['scenarios'])}; all reached the decision written in advance: **{C['all_scenarios_match']}**.",
                  "- Rule: P1 is tested first at .05; P2 is tested at .05 only if P1 holds. Secondary (H3, HaluEval, H5 per model): one Holm family. "
                  "PubHealth: descriptive only (even 0 of 242 gives p = 0.088 against 1%)."]
        for s in C["scenarios"]:
            lines.append(f"  - {s['scenario']}: " + ", ".join(f"{k} {'holds' if v else 'not shown'}" for k, v in s["decisions"].items()))
    ez_f, cov_f, etr_f = ROOT / "runs/easy/summary.json", ROOT / "runs/levels/coverage.json", ROOT / "runs/easy_tr/summary.json"
    if ez_f.exists() and cov_f.exists():
        EZ, CV = json.loads(ez_f.read_text(encoding="utf-8")), json.loads(cov_f.read_text(encoding="utf-8"))
        tot = EZ["totals"]; n_all = sum(tot.values())
        nyp = sum(v.get("not_yet_processed", 0) for v in CV["easy_by_tier"].values())
        lines += ["", "## 24c. Lesson levels: Standard, Easy words, Go deeper (D54) and Find lessons (D55)",
                  f"- Lessons with levels: {CV['lessons']:,}. Go deeper links made from each lesson's own text: {CV['deep_links']['key_words']:,} key words, "
                  f"{CV['deep_links']['mistakes']:,} common mistakes, {CV['deep_links']['quiz']:,} quiz questions (pointers only; no new text).",
                  (f"- Easy words: all {n_all:,} sentences processed. " if not nyp else f"- Easy words, sentences processed so far: {n_all:,} (still to process: {nyp:,}). ") + f"Already easy for their age band: {tot.get('already easy', 0):,}; "
                  f"rewritten and passed every check: {tot.get('rewritten', 0):,}; kept as written: {tot.get('kept original', 0):,}. "
                  f"Median reading-grade drop when rewritten: {EZ.get('median_grade_drop_when_rewritten')}.",
                  "- Why rewrites were kept as written: " + ", ".join(f"{k} {v:,}" for k, v in sorted(EZ["kept_original_reasons"].items(), key=lambda x: -x[1])) + ".",
                  "", "| Age group | Already easy | Rewritten (passed) | Kept as written |", "|---|---|---|---|"]
        for g, c in sorted(EZ["by_age_group"].items(), key=lambda x: ["young", "middle", "older"].index(x[0].split()[0]) if x[0].split()[0] in ("young", "middle", "older") else 9):
            lines.append(f"| {g} | {c.get('already easy', 0):,} | {c.get('rewritten', 0):,} | {c.get('kept original', 0):,} |")
        if etr_f.exists():
            ET = json.loads(etr_f.read_text(encoding="utf-8"))
            lines += ["", "- Easy paragraphs translated with the lesson checks (used only if every sentence passed): "
                      + ", ".join(f"{k} {v['translated']}/{v['total']}" for k, v in sorted(ET.items())) + "."]
        au = ROOT / "runs/easy/audit_50.json"
        if au.exists():
            A = json.loads(au.read_text(encoding="utf-8")); c = A["counts"]; ci = A["clear_change_rate"]["ci95_clopper_pearson"]
            lines += [f"- **Audit (D58):** random sample of 50 accepted rewrites: {c['same facts']} same facts, {c['small loss or shift']} small loss or shift, "
                      f"{c['clear change']} clear change of meaning ({100 * c['clear change'] / 50:.0f}%, 95% interval {100 * ci[0]:.1f}%–{100 * ci[1]:.1f}%); labelled by the AI build "
                      "assistant, not a teacher. The judges do not separate these cases, so the app always shows the exact checked words under every simpler sentence."]
        li = ROOT / "app/data/lesson_index.json"
        if li.exists():
            lines.append(f"- Find lessons index: {len(json.loads(li.read_text(encoding='utf-8'))['rows']):,} lessons, loaded only when opened.")
    from vidya import svg_check as _svgc
    _svgc.run()
    hq, mp = ROOT / "runs/levels/hidden_questions.json", ROOT / "runs/tests/max_plan_e2e.json"
    if hq.exists() and mp.exists():
        rm = json.loads(hq.read_text(encoding="utf-8"))["removed"]; ck = json.loads(mp.read_text(encoding="utf-8"))
        c = ck["checks"]; wv = c.get("_why_coverage", {"questions": 0, "with_why": 0})
        nb = sum("bold" in r["reason"] for r in rm)
        lines += ["", "## 24d. Lesson page rebuilt after a whole-app audit (D59)",
                  f"- Questions removed at build time because they point at something the app cannot show: {len(rm)} ({nb} a lost bold word, {len(rm) - nb} a missing picture), logged in `runs/levels/hidden_questions.json`; none can be reached from practice, tests, filter counts, mistake retries or Go deeper.",
                  f"- \"Why?\" after an answer (only when a lesson sentence really matches): {wv['with_why']:,} of {wv['questions']:,} questions ({100 * wv['with_why'] / max(1, wv['questions']):.0f}%).",
                  f"- \"Next\" resolves (next lesson, or course page at the end) on all {c.get('_next_checked_lessons', 0):,} visible English lessons.",
                  f"- Browser regression checks (`tests/e2e/max_plan_e2e.py`, phone size): {sum(1 for k, v in c.items() if not k.startswith('_') and v)} of {sum(1 for k in c if not k.startswith('_'))} pass."]
    pc = ROOT / "runs/pictures/check.json"
    if pc.exists():
        P_ = json.loads(pc.read_text(encoding="utf-8"))
        lines += ["", "## 24e. Pictures checked by code (D59c)",
                  f"- Pictures checked: {P_['pictures_checked']:,}; hard failures (invalid SVG, no viewBox, no label, broken numbers): {P_['hard_failures']}; a number in a picture label that the lesson does not state: {sum(v for k, v in P_['problems_by_kind'].items() if k.startswith('number'))}.",
                  f"- Labels that may be wider than their picture (estimate; the app shrinks them to fit): {P_['problems_by_kind'].get('text may be cut off', 0)}.",
                  "- Lesson map on every lesson without a picture; warm-up question from the previous lesson (see D59c)."]
    lines += ["", "## 25. Integrity", "Every file is listed with its SHA-256 in `SHA256SUMS.txt`; `python verify.py` re-checks them and rebuilds the pack byte-for-byte.", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    sys.exit(main())
