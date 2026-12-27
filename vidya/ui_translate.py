# Vidya Open: translate the app's own interface (buttons, menus, messages) into every finished language
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Writes app/data/ui/<language>.json: {"strings": {English text: translated text}, ...}.

Three sources, in this order:
  1. "glossary"  the shortest button words (Home, Back, Save...) come from vidya/ui_glossary.py, because a translation model
                 cannot know that "Home" on a button means "start page";
  2. "model"     longer text goes through the same open translation model and the same checks as the lessons
                 (numbers kept, signs kept, meaning kept when translated back); placeholders such as {0} must survive;
  3. English     anything that fails a check stays in English. Showing English is safer than showing a wrong button.
Short text (one or two words) from the model is accepted only if translating it back gives the same words."""
from __future__ import annotations

import json
from pathlib import Path
import re
import sys
import time

from .provenance import ROOT, write_json
from .translate import colon_marks, LANGS, MODEL_LICENCE, MODEL_NAME, OUT_RUN, Engine, PackTranslator, needs_translation
from .ui_glossary import glossary
from .ui_strings import collect

OUT = ROOT / "app" / "data" / "ui"
RUN = ROOT / "runs" / "ui_translate"
DRAFTS = Path(__file__).resolve().parent / "ui_drafts"
PLURALS = Path(__file__).resolve().parent / "ui_plurals.json"
JUNK = re.compile(r"""^[#.\[(]|=\s*["']|use strict|^\w+\s*=|(?:\{|(?<!\{\d)\})\s*$|^s are$|li\[hidden\]|svg$|\d+px\b|ORCID|sans-serif|^(small ghost|ok second|feedback near|fraction pie)$|^a an the is |^input, textarea|^\{"lines"|^You are a kind tutor""")
PH = re.compile(r"\{(\d+)\}")
EDGE = re.compile(r"^([^A-Za-z{“\"(]*)(.*?)([^A-Za-z0-9}.!?…”\")%]*)$", re.S)


def split_edges(s: str):
    m = EDGE.match(s)
    return (m.group(1), m.group(2), m.group(3)) if m else ("", s, "")


def protect(core: str) -> str:
    return PH.sub(lambda m: str(9000 + int(m.group(1))), core)


def restore(text: str) -> str:
    return re.sub(r"900(\d)", lambda m: "{" + m.group(1) + "}", text)


def plain(s: str) -> str:
    return re.sub(r"[^a-z0-9 ]", "", s.lower()).strip()


# Meaning check for AI drafts (set before use): cosine similarity between the English text and the closest of up to four
# back-translations, with an open sentence-embedding model (Apache-2.0). Labels need >= 0.55, sentences >= 0.75.
SIM_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
SIM_SHORT, SIM_LONG = 0.55, 0.75
_ST = None


def _similarity(items: list[tuple[str, list[str]]]) -> list[float]:
    global _ST
    if not items:
        return []
    try:
        if _ST is None:
            from sentence_transformers import SentenceTransformer
            _ST = SentenceTransformer(SIM_MODEL)
    except Exception:
        return [0.0] * len(items)                                             # model missing: the stricter checks alone decide
    from sentence_transformers import util
    out = []
    for en, bts in items:
        if not bts:
            out.append(0.0); continue
        e = _ST.encode([en] + bts, convert_to_tensor=True)
        out.append(float(util.cos_sim(e[0:1], e[1:]).max()))
    return out


NAME_KEYS = {"ETHICAL_CHARTER.md": "ETHICAL_CHARTER.md", "Escape": "Escape", "Esc": "Esc", "Tab": "Tab", "Enter": "Enter"}


SAME_MARK_QUOTES = {"swe"}   # D77 (27 Dec 2026): Swedish writes ”…” and ’…’, the same mark on both sides (as its lessons do)


def symbols_kept(en: str, tr: str, iso: str | None = None) -> bool:
    """D61: emoji/pictographs and curly quotation marks must appear as often in the translation as in the English."""
    import unicodedata
    keep = [c for c in en if unicodedata.category(c) in ("So", "Pi", "Pf") or c in "“”‘’"]
    tr = tr.replace("«", "“").replace("»", "”").replace("„", "“")   # 3 Dec 2026: the language's own quotation marks count as quotation marks
    if iso in SAME_MARK_QUOTES:                                        # D77: each English opening and closing mark needs one ” (or ’)
        if tr.count("”") < en.count("“") + en.count("”") or tr.count("’") < en.count("‘") + en.count("’"):
            return False
        keep = [c for c in keep if c not in "“”‘’"]
    return all(tr.count(c) >= en.count(c) for c in set(keep))


def ui_gate_ok(iso: str, en: str, draft: str) -> bool:
    """D61: runs/ui_translate/audit/<iso>-gate.json records a blind audit of every gated interface draft; a draft is
    released only if the audit passed overall (0 serious) AND it graded this exact text (same English, same draft)."""
    f = RUN / "audit" / f"{iso}-gate.json"
    try:
        g = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return bool(g.get("pass")) and g.get("graded", {}).get(en) == draft


def build_language(iso: str, strings: dict) -> dict:
    nllb = next(k for k, v in LANGS.items() if v[0] == iso)
    _, name, direction = LANGS[nllb]
    gl = glossary(iso)
    out, src = {}, {}
    todo = {}                                                  # key -> (prefix, core, suffix)
    for key, where in strings.items():
        if JUNK.search(key) or not needs_translation(key):
            continue
        if key in gl:
            out[key], src[key] = gl[key], "glossary"
            continue
        if key in NAME_KEYS:                                   # D61: a name, file name or key label is shown as it is, not translated
            out[key], src[key] = NAME_KEYS[key], "name"
            continue
        pre, core, suf = split_edges(key)
        bare = core.rstrip(":…").strip()
        if bare in gl:
            out[key], src[key] = pre + gl[bare] + core[len(bare):] + suf, "glossary"
            continue
        m = re.fullmatch(r"(.+?) (\([\d–\-+ ]+\))", core)          # "Primary (5–12)": word-list name, the age range kept as it is
        if m and m.group(1) in gl:
            out[key], src[key] = pre + gl[m.group(1)] + " " + m.group(2) + suf, "glossary"
            continue
        if core and needs_translation(core):
            todo[key] = (pre, core, suf, where)
    eng = Engine(nllb)
    pt = PackTranslator(eng, use_nli=True)
    pt.prepare([protect(c) for _, c, _, _ in todo.values()])
    for key, (pre, core, suf, where) in todo.items():
        p = protect(core)
        v = pt.verdict.get(p)
        if not (v and v["ok"]):
            continue
        t = restore(v.get("text") or eng.cache["fwd"][p])                 # A3: may be a retried (wide-beam or clause-by-clause) text
        if sorted(PH.findall(t)) != sorted(PH.findall(core)):
            continue                                           # a placeholder was lost or doubled: keep English
        from .translate import KEEP_NAMES
        if any(nm in core and nm not in t for nm in KEEP_NAMES):
            continue                                           # D61: a product/licence/standard name was transliterated: not used
        if not symbols_kept(core, t, iso):
            continue                                           # D61: an emoji or quotation mark was dropped (e.g. "Tap 🔊"): not used
        from_data = bool(set(where) & {"isced", "curriculum_map"})
        if len(core.split()) <= 2 and not from_data and plain(eng.cache["bt"].get(v.get("text") or eng.cache["fwd"][p], "")) != plain(p):
            continue                                           # short button text must survive the round trip exactly
        out[key], src[key] = pre + t + suf, "model"
    # ---- 3. AI drafts (vidya/ui_drafts/<iso>.json) for what the open model could not translate safely. A draft is used only
    #         if it passes the SAME checks as a model translation: numbers, signs and {placeholders} kept, script purity, and
    #         meaning kept when the open model translates it back (bi-entailment >= 0.70 or chrF >= 0.60; for one or two words,
    #         chrF >= 0.50 or the English word back). Labelled "AI draft" in source_of; never presented as native-checked.
    dfile = DRAFTS / f"{iso}.json"
    drafts = json.loads(dfile.read_text(encoding="utf-8")).get("strings", {}) if dfile.exists() else {}
    want = [(k, drafts[k]) for k in strings if k not in out and k in drafts and not JUNK.search(k) and needs_translation(k)]
    rejected, gated = [], []
    if want:
        pairs = [(protect(k), protect(d)) for k, d in want]                      # whole strings: numbers at the edges are compared too
        checks = pt._check(pairs)
        eng.back_nbest([d for _, d in pairs])
        from .translate import chrf as _chrf
        sims = _similarity([(en_p, eng.cache["btn"].get(tr_p, [])) for en_p, tr_p in pairs])
        for (k, d), (en_p, tr_p), v, sim in zip(want, pairs, checks, sims):
            ph_ok = sorted(PH.findall(d)) == sorted(PH.findall(k))
            nbest = eng.cache["btn"].get(tr_p, [])
            best_chrf = max([v["chrf"] or 0] + [_chrf(en_p, b) for b in nbest])
            core = plain(split_edges(k)[1]) or plain(k)
            if len(core.split()) <= 3:                                           # labels and topic names: the meaning must come back
                mean_ok = best_chrf >= 0.50 or any(core in plain(b) for b in nbest) or sim >= SIM_SHORT
            else:
                mean_ok = v["ok"] or ((v["bi"] or 0) >= 0.70) or best_chrf >= 0.60 or sim >= SIM_LONG
            ph_ok = ph_ok and symbols_kept(k, d, iso)
            if ph_ok and v["t1"] and v["t2"] and v["pure"] and mean_ok:
                out[k], src[k] = d, "ai-draft"
            elif ph_ok and v["t1"] and v["t2"] and v["pure"]:
                # D61 (author's decision 2026-11-24): passes every deterministic check, fails only the round-trip/meaning
                # check -> audit-gated; shown only after a blind audit of ALL gated strings found 0 serious errors
                gated.append({"en": k, "draft": d, "back_translations": nbest, "similarity": round(sim, 3), "best_chrf": round(best_chrf, 3)})
                if ui_gate_ok(iso, k, d):
                    out[k], src[k] = d, "ai-draft-audited"
            else:
                rejected.append({"en": k, "draft": d, "back_translations": nbest, "similarity": round(sim, 3), "checks": {kk: v[kk] for kk in ("t1", "t2", "pure", "bi")},
                                 "best_chrf": round(best_chrf, 3), "placeholders_ok": ph_ok})
        RUN.mkdir(parents=True, exist_ok=True)
        write_json(RUN / f"drafts_rejected_{iso}.json", rejected)
        write_json(RUN / f"drafts_gated_{iso}.json", gated)
    # ---- 4. D61 (3 Dec 2026): interface review store vidya/mt_review/<iso>-ui.json (same rule as lesson sentences). A blind
    #         audit found model texts that passed every automatic check but were wrong ("skipped" as a non-word), so a
    #         reviewer's rewrite replaces the model/draft text. It must keep placeholders and symbols and pass the deterministic
    #         checks (numbers, signs, script); if it also passes the meaning check it is used ("reviewed-rewrite"), otherwise it is
    #         audit-gated: shown only after a blind audit graded this exact text (ui_gate_ok). A failed or not-yet-audited rewrite
    #         leaves the string in English, never the text the reviewer rejected. "confirmed" marks a text the reviewer accepted.
    rfile = ROOT / "vidya" / "mt_review" / f"{iso}-ui.json"
    rev = json.loads(rfile.read_text(encoding="utf-8")).get("items", {}) if rfile.exists() else {}
    rw = [(k, r["tr"]) for k, r in rev.items() if k in strings and r.get("status") == "rewritten" and r.get("tr")]
    held, failed = [], []
    if rw:
        for (k, t), v in zip(rw, pt._check_draft([(protect(k), protect(t)) for k, t in rw])):
            ok_det = sorted(PH.findall(t)) == sorted(PH.findall(k)) and symbols_kept(k, t, iso) and v["t1"] and v["t2"] and v["pure"]
            if ok_det and v["ok"]:
                out[k], src[k] = t, "reviewed-rewrite"
            elif ok_det and ui_gate_ok(iso, k, t):
                out[k], src[k] = t, "reviewed-rewrite-audited"
            else:
                out.pop(k, None); src.pop(k, None)
                (held if ok_det else failed).append({"en": k, "tr": t, "checks": {kk: v.get(kk) for kk in ("t1", "t2", "pure", "bi", "chrf")}})
        write_json(RUN / f"review_gated_{iso}.json", held)
        write_json(RUN / f"review_failed_{iso}.json", failed)
    for k, r in rev.items():
        if r.get("status") == "confirmed" and out.get(k) == r.get("tr") and src.get(k) in ("model", "ai-draft", "ai-draft-audited", "glossary"):
            src[k] = "reviewed-confirmed"
    out = {k: colon_marks(k, v) for k, v in out.items()}                   # visarga written for a colon -> ":" (29 Nov 2026)
    eng.save()
    n = sum(1 for k in strings if not JUNK.search(k) and needs_translation(k))
    meta = {"language": iso, "language_name": name, "direction": direction, "strings_total": n, "translated": len(out),
            "from_glossary": sum(v == "glossary" for v in src.values()), "from_model": sum(v == "model" for v in src.values()),
            "from_ai_draft": sum(v == "ai-draft" for v in src.values()), "ai_drafts_rejected_by_checks": len(rejected), "ai_drafts_gated": len(gated),
            "ai_drafts_gated_released": sum(v == "ai-draft-audited" for v in src.values()),
            "ai_draft_meaning_model": SIM_MODEL,
            "reviewed_rewrite": sum(v in ("reviewed-rewrite", "reviewed-rewrite-audited") for v in src.values()),
            "reviewed_confirmed": sum(v == "reviewed-confirmed" for v in src.values()),
            "reviewed_held_for_audit": len(held), "reviewed_failed_checks": len(failed),
            "kept_english": n - len(out), "model": MODEL_NAME, "model_licence": MODEL_LICENCE,
            "status": "machine translation, AI-drafted word list and AI drafts, all passed automatic checks; not yet checked by a native speaker",
            "licence": "CC BY-NC 4.0"}
    # ---- plural forms (B2): only for texts that are translated, and only forms that keep their {0} (except zero/one/two,
    #      where a language may say the number in words, e.g. Arabic "درسان" = two lessons)
    pl_all = json.loads(PLURALS.read_text(encoding="utf-8")).get(iso, {}) if PLURALS.exists() else {}
    plurals = {k: {c: f for c, f in forms.items() if "{0}" in f or c in ("zero", "one", "two")}
               for k, forms in pl_all.items() if k in out}
    meta["plural_forms"] = sum(len(v) for v in plurals.values())
    OUT.mkdir(parents=True, exist_ok=True)
    body = {**meta, "strings": dict(sorted(out.items())), "source_of": dict(sorted(src.items()))}
    if plurals:
        body["plurals"] = plurals
    write_json(OUT / f"{iso}.json", body, pretty=False)
    return meta


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    strings = collect()
    langs = argv or sorted(p.stem for p in OUT_RUN.glob("*.json"))
    RUN.mkdir(parents=True, exist_ok=True)
    summary = {}
    for iso in langs:
        t0 = time.time()
        summary[iso] = build_language(iso, strings)
        summary[iso]["seconds"] = round(time.time() - t0, 1)
        m = summary[iso]
        print(f"  ui {iso}: {m['translated']}/{m['strings_total']} translated ({m['from_glossary']} word list, {m['from_model']} model, {m['from_ai_draft']} AI draft, {m['ai_drafts_rejected_by_checks']} drafts rejected), {m['kept_english']} kept in English, {m['seconds']}s", flush=True)
        write_json(RUN / "summary.json", {"interface_strings": len(strings), "languages": summary})
        write_json(OUT / "index.json", sorted(p.stem for p in OUT.glob("*.json") if p.stem != "index"), pretty=False)
    return summary


if __name__ == "__main__":
    main()
