# Vidya Open: strict language test (D60). Every screen, and a lesson from every course, in each translated language.
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
# Conducted independently; not an official Brunel University London project. Licence: AGPL-3.0-only.
"""Fails if a screen shown in a chosen language still has English text (or a half-and-half line), outside what is meant to
stay English. Allowed: the small English original under titles and terms (.en-sub), names and code ([data-notr]), numbers,
symbols and formulas, the terms in tests/e2e/lang_allow.json, and an English lesson the learner chose to read ("Read it in
English for now" is never pressed here). Writes runs/tests/lang_strict.json with every finding, per language and screen."""
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).parent))
from app_e2e import serve  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
LANGS = ["guj", "hin", "spa", "por", "fra", "ind", "rus", "ben", "urd", "arb", "prs", "pbt", "swh", "amh", "hau", "cmn"]
LATIN_LANGS = {"spa", "por", "fra", "ind", "swh", "hau"}
EN_STOP = set("the and of to is are this that your you with for what how why lesson lessons answer question questions next back show "
              "practice learn learning words word check try here start finish course page more from about".split())

COLLECT = r"""(allow) => {
  const skip = (el) => el.closest('[data-notr], .en-sub, script, style, code, kbd, .calc, [aria-hidden="true"], [hidden]');
  const vis = (el) => { const r = el.getBoundingClientRect(); const cs = getComputedStyle(el); return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none'; };
  const out = [];
  const w = document.createTreeWalker(document.querySelector('#app') || document.body, NodeFilter.SHOW_TEXT);
  let n; while ((n = w.nextNode())) { const el = n.parentElement; const t = n.nodeValue.replace(/\s+/g, ' ').trim();
    if (!t || !el || !vis(el)) continue;
    const nonum = !!el.closest('[data-nonum], code, pre, kbd, input, textarea, .calc, svg');
    if (skip(el)) continue;                                   // [data-notr] text is also never digit-converted by the app (SKIP_NUM)
    out.push({t, eng: true, num: !nonum}); }
  document.querySelectorAll('[placeholder], [aria-label], [title]').forEach(el => { if (skip(el) || !vis(el)) return;
    ['placeholder', 'aria-label', 'title'].forEach(a => { const v = el.getAttribute(a); if (v) out.push({t: v.trim(), eng: true, num: false}); }); });
  return out;
}"""


def strip_allowed(t, allow_phrases):
    """D61: remove allowed technical tokens whole (letters, digits, hyphens: SHA-256, NLLB-200, ISO 639-3) before both checks."""
    for ph in allow_phrases:
        t = re.sub(r"(?<![A-Za-z0-9])" + re.escape(ph) + r"(?![A-Za-z0-9])", " ", t, flags=re.I)
    return t


def latin_words(t):
    return re.findall(r"[A-Za-z][A-Za-z0-9'’-]{2,}", t)   # D61: whole technical tokens (SHA-256 stays one token)


def bad_text(t, iso, allow):
    words = [w for w in latin_words(t) if w.lower() not in allow]
    if iso in LATIN_LANGS:
        en = [w for w in re.findall(r"[A-Za-z']+", t.lower()) if w in EN_STOP]
        return len(en) >= 2 and len(en) >= 0.3 * max(1, len(re.findall(r"[A-Za-z']+", t)))
    return len(words) >= 1


def main(chrome="/usr/bin/google-chrome", langs=None):
    allow = {x.lower() for x in json.loads((ROOT / "tests/e2e/lang_allow.json").read_text())["allow"]}
    phrases = sorted(json.loads((ROOT / "tests/e2e/lang_allow.json").read_text())["allow"], key=len, reverse=True)
    srv = serve(); url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    report, total, canaries = {}, 0, {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        for iso in langs or LANGS:
            pg = b.new_context(viewport={"width": 390, "height": 844}).new_page()
            pg.goto(url); pg.wait_for_selector("#add")
            pg.evaluate("(l) => { const S = window.__vidya; S.prefs.lang = l; S.prefs.langAuto = false; window.VidyaStore.savePrefs(S.prefs); }", iso)
            pg.reload(); pg.wait_for_selector("#add")
            pg.click("#add"); pg.fill("#nm", "Asha"); pg.select_option("#age", "Adult"); pg.click("#save"); pg.wait_for_timeout(1500)
            pg.wait_for_function("() => window.__vidya.loading && window.__vidya.loading.done >= window.__vidya.loading.total", timeout=180000)
            pg.wait_for_timeout(800)
            found = {}

            uses_native = bool(pg.evaluate("() => { const f = window.__vidya.numFmt; return !!(f && f.digits && f.digits !== '0123456789'); }"))   # D61: this language shows its own digits

            def scan(name):
                pg.wait_for_timeout(400)
                rows = pg.evaluate(COLLECT, sorted(allow))
                bad = sorted({r["t"] for r in rows if r["eng"] and bad_text(strip_allowed(r["t"], phrases), iso, allow)})
                if uses_native:
                    bad += sorted({"[western digits] " + r["t"] for r in rows if r["num"] and re.search(r"[0-9]", strip_allowed(r["t"], phrases))})
                if bad:
                    found[name] = bad[:40]

            scan("home")
            for nav in ("langs", "practice", "cards", "certs", "settings"):
                if pg.locator(f"#nav [data-nav={nav}]").count():
                    pg.click(f"#nav [data-nav={nav}]"); scan(nav)
            # D61 screens: About (charter, contents, technology, live counts), review list, search with the "Show them" line
            pg.click("#nav [data-nav=home]"); pg.wait_for_timeout(300)
            pg.evaluate("() => window.__vidya._test.viewAbout()"); pg.wait_for_selector("#tech"); scan("about")
            canaries.setdefault(iso, {})["orcid_unchanged"] = "0009-0008-5261-043X" in pg.inner_text("main")
            pg.evaluate("() => window.__vidya._test.viewReviewList()"); pg.wait_for_selector("[data-rv]"); scan("review")
            pg.evaluate("() => window.__vidya._test.viewSearch('a')"); pg.wait_for_selector("#find"); scan("search")
            # canaries: the test must catch a planted English sentence and (where the language has its own digits) a planted Western-digit count
            pg.evaluate("() => { const d = document.createElement('p'); d.id = 'canary'; d.textContent = 'This sentence was left in English by mistake.'; document.querySelector('main').appendChild(d); }")
            rows = pg.evaluate(COLLECT, sorted(allow))
            canaries[iso]["english_canary_caught"] = any(bad_text(strip_allowed(r["t"], phrases), iso, allow) for r in rows if r["eng"] and "left in English" in r["t"])
            if uses_native:                                        # the digit rule itself, on a planted row (the app converts real DOM numbers at once)
                canaries[iso]["digit_canary_caught"] = bool(re.search(r"[0-9]", strip_allowed("42 lessons are ready", phrases))) and \
                    not re.search(r"[0-9]", strip_allowed("SHA-256 · NLLB-200 · ISO 639-3", phrases))
            pg.evaluate("() => { document.getElementById('canary')?.remove(); }")
            packs = pg.evaluate("(l) => Object.values(window.__vidya.packs).filter(p => p.language === l).map(p => [p.id, window.__vidya._vis(p).map(s => s.id)])", iso)
            for pid, sids in packs:
                if not sids:
                    continue
                pg.evaluate("([a,b]) => window.__vidya.openLesson(a,b)", [pid, sids[0]]); pg.wait_for_timeout(300)
                scan(f"{pid}/{sids[0]}")
                for mode in ("easy", "deep"):
                    if pg.locator(f"[data-mode='{mode}']").count():
                        pg.click(f"[data-mode='{mode}']"); scan(f"{pid}/{sids[0]}/{mode}")
            report[iso] = {"screens_with_english": len(found), "findings": found}
            total += len(found)
            print(iso, "screens with English:", len(found), flush=True)
            pg.context.close()
        b.close()
    srv.shutdown()
    can_ok = all(all(v.values()) for v in canaries.values())
    out = {"languages": report, "screens_with_english_total": total, "canaries": canaries, "passed": total == 0 and can_ok}
    (ROOT / "runs" / "tests").mkdir(parents=True, exist_ok=True)
    (ROOT / "runs/tests/lang_strict.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out["passed"]


if __name__ == "__main__":
    sys.exit(0 if main(langs=[a for a in sys.argv[1:] if len(a) == 3] or None) else 1)
