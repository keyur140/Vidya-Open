"""Vidya Open: licence and robots check of the official word sources the author approved on 27 Dec 2026 (D83).

Author: KEYUR SHAILESHKUMAR PATEL, ORCID 0009-0008-5261-043X. Conducted independently; not an official Brunel University London project.

For each source: read its robots.txt, and only if robots.txt allows it, read the page that states its licence or terms
(one request per page, 5 seconds apart, the project's User-Agent). Nothing is downloaded beyond these pages, nothing is
written to the repository, and no page is kept: the run log shows the HTTP status, the SHA-256 of the page and the lines
that speak about licence, copyright or reuse, so that the licence can be read before any word list is used.
A host that refuses automated readers, or answers 403, 429 or 503, is not read again.
Usage: python3 scripts/wordsources/check.py   (runs on GitHub Actions: .github/workflows/word-sources-check.yml)
"""
import hashlib, html, json, re, sys, time, urllib.error, urllib.parse, urllib.request, urllib.robotparser

UA = "VidyaOpen/0.1 (open-science education research; https://orcid.org/0009-0008-5261-043X)"
SOURCES = [   # the list shown to the author before any read (Claude Doc of 27 Dec 2026); licence pages only
    ("iate", "IATE, EU term base", ["https://iate.europa.eu/legal-notice", "https://iate.europa.eu/download-iate"]),
    ("eurovoc", "EuroVoc thesaurus", ["https://op.europa.eu/en/web/eu-vocabularies/dataset/-/resource?uri=http://publications.europa.eu/resource/dataset/eurovoc"]),
    ("cldr", "Unicode CLDR", ["https://raw.githubusercontent.com/unicode-org/cldr-json/main/LICENSE"]),
    ("wikidata-lexemes", "Wikidata lexemes", ["https://www.wikidata.org/wiki/Wikidata:Licensing"]),
    ("esperanto-akademio", "Akademio de Esperanto, Oficiala Radikaro", ["https://www.akademio-de-esperanto.org/"]),
    ("occitan-congres", "Congrès Permanent de la Lenga Occitana", ["https://www.locongres.org/"]),
    ("galician-portal", "Portal das Palabras (Real Academia Galega)", ["https://portaldaspalabras.gal/"]),
    ("galician-termigal", "Termigal", ["https://termigal.gal/"]),
    ("welsh-termcymru", "TermCymru (Welsh Government)", ["https://www.gov.wales/termcymru"]),
    ("welsh-porth-termau", "Porth Termau Cenedlaethol Cymru", ["https://termau.cymru/"]),
    ("maltese-gabra", "Ġabra (University of Malta)", ["https://mlrs.research.um.edu.mt/resources/gabra/"]),
    ("norwegian-ordbank", "Norsk ordbank (Språkbanken)", ["https://www.nb.no/sprakbanken/ressurskatalog/oai-nb-no-sbr-5/"]),
]
KEY = re.compile(r"licen[cs]|copyright|creative commons|\bcc[ -]by|\bcc0\b|reuse|re-use|open government|permis|terms of use|"
                 r"rajtoj|permesil|llicència|licenza|licenza|lisens|trwydded|hawlfraint|licenza|liċenzja|dreits|dereitos", re.I)
STOP = {403, 429, 503}

def text_lines(body: bytes) -> list:
    t = body.decode("utf-8", "replace")
    t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", t)
    t = re.sub(r"(?s)<[^>]+>", "\n", t)
    return [re.sub(r"\s+", " ", html.unescape(x)).strip() for x in t.split("\n") if x.strip()]

def robots_ok(url: str) -> tuple:
    p = urllib.parse.urlsplit(url); r = f"{p.scheme}://{p.netloc}/robots.txt"
    try:
        with urllib.request.urlopen(urllib.request.Request(r, headers={"User-Agent": UA}), timeout=30) as f:
            rules = f.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        if e.code in (401, 403): return False, f"robots.txt answered {e.code}: treated as a refusal"
        return True, f"robots.txt answered {e.code}: no rules"
    except Exception as e:
        return False, f"robots.txt not readable ({type(e).__name__}): not read"
    rp = urllib.robotparser.RobotFileParser(); rp.parse(rules.splitlines())
    ok = rp.can_fetch(UA, url)
    return ok, "robots.txt allows this page" if ok else "robots.txt refuses this page"

def main() -> int:
    out, stopped = [], set()
    for sid, name, pages in SOURCES:
        for url in pages:
            host = urllib.parse.urlsplit(url).netloc
            rec = {"source": sid, "name": name, "url": url}
            if host in stopped:
                rec.update(read=False, why="host refused earlier in this run"); out.append(rec); continue
            ok, why = robots_ok(url); rec["robots"] = why
            if not ok:
                rec["read"] = False; out.append(rec); stopped.add(host); continue
            time.sleep(5)
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as f:
                    body = f.read(3_000_000); rec.update(read=True, status=f.status, final_url=f.geturl(),
                                                       content_type=f.headers.get("Content-Type", ""))
            except urllib.error.HTTPError as e:
                rec.update(read=False, status=e.code); out.append(rec)
                if e.code in STOP: stopped.add(host)
                continue
            except Exception as e:
                rec.update(read=False, why=f"{type(e).__name__}"); out.append(rec); continue
            rec["sha256"] = hashlib.sha256(body).hexdigest()
            lines = [x[:300] for x in text_lines(body) if KEY.search(x)]
            rec["licence_lines"] = lines[:15]; out.append(rec)
            time.sleep(5)
    for r in out:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    print("SUMMARY", json.dumps([(r["source"], r.get("read"), r.get("status"), r.get("robots", r.get("why"))) for r in out], ensure_ascii=False))
    return 0

if __name__ == "__main__":
    sys.exit(main())
