# Vidya Open: 3-source fact verification (independent publishers), with contradiction detection
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""A fact is VERIFIED only if passages from >= 3 different PUBLISHERS support it and none contradicts it.

Support rule for one passage (a window of <= 2 sentences), all deterministic:
  S1 the fact's key answer (its [[gap]] term) appears in the window (light stemming),
  S2 every number in the fact appears in the window (number words 0-20 normalised to digits),
  S3 >= 60% of the fact's content stems appear in the window, S5 all within a short span (verifier v3),
  S4 no negation ("not", "never", "no", "cannot") within 4 words before the key answer unless the fact has it too.
Contradiction: a window with >= 60% content coverage and the key answer, whose numbers differ from the fact's numbers.

Publishers (independent organisations): Wikimedia (Wikipedia), Rice University (OpenStax textbooks), NASA,
US National Library of Medicine (MedlinePlus), Library of Congress. Only references + SHA-256 of the supporting
window are stored in packs; source text stays in the local cache (data/_cache, never redistributed).
Every request identifies itself honestly (User-Agent below) and is rate-limited.
"""
from __future__ import annotations

import html
import json
import math
import os
import re
import time
import urllib.parse
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from .provenance import ROOT, sha256_bytes, write_json

UA = "VidyaOpen/0.1 (open-science education research; https://orcid.org/0009-0008-5261-043X)"
CACHE = ROOT / "data" / "_cache" / "verify3"
GAP = re.compile(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]")
NUMW = {w: str(i) for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
                                         "sixteen seventeen eighteen nineteen twenty".split())}
NUMW.update({"hundred": "100", "eighteenth": "18th", "first": "1st", "second": "2nd", "third": "3rd"})
STOP = set(("a an the is are was were be been of to in on and or for with what how why does do it this that as at by from can so we you "
            "your our they their them its into than then there here if when which who will just very also all any each about more most "
            "some such only own same too called usually often one").split())
NEG = {"not", "never", "no", "cannot", "can't", "isn't", "aren't", "doesn't", "don't"}
# Re-checking is continuous, not a fixed calendar (decision by the project lead, 2026-11-11):
# facts are re-checked on EVERY release build, ON DEMAND at any time, and whenever a source page changes
# (Wikipedia revision id is stored). Cached source pages older than CACHE_MAX_AGE_HOURS are fetched again,
# so a re-check always reads the current sources. MAX_AGE_DAYS is only a safety net: a lesson whose last
# check is older than this is shown to the app as "check due".
CACHE_MAX_AGE_HOURS = float(os.environ.get("VIDYA_CACHE_MAX_AGE_HOURS", "24"))
MAX_AGE_DAYS = 30
RECHECK_POLICY = {"mode": "continuous", "triggers": ["every release build (run_all.py --verify)", "on demand at any time (python -m vidya.verify3_run)",
                  "a source page changes (stored revision id / content hash differs)"],
                  "source_cache_max_age_hours": CACHE_MAX_AGE_HOURS, "safety_net_max_age_days": MAX_AGE_DAYS}


# ------------------------------------------------------------------ text utilities
def norm(s: str) -> str:
    s = html.unescape(s).lower().replace("°", " degrees ").replace("–", "-").replace("—", "-")
    s = re.sub(r"(\d),(\d{3})", r"\1\2", s)
    return " ".join(NUMW.get(w, w) for w in re.findall(r"[a-z0-9]+(?:'[a-z]+)?|\d+(?:\.\d+)?", s))


def stem(w: str) -> str:
    for suf in ("ies", "es", "s", "ing", "ed"):
        if len(w) > 4 and w.endswith(suf):
            return w[: -len(suf)] + ("y" if suf == "ies" else "")
    return w


def stems(s: str) -> list[str]:
    return [stem(w) for w in norm(s).split() if w not in STOP]


# Number words that usually act as an article or as part of a name ("one kilogram", "Second World War", "first digit").
# They still MATCH digits in a source, but a source is not required to repeat them (verifier v4, decision D12).
SOFT_NUMBER_WORDS = {"one", "first", "second", "third", "eighteenth"}


def required_numbers(fact: str) -> set[str]:
    """Numbers a supporting sentence must contain: every number in the fact except soft number words."""
    soft = {NUMW[w] for w in re.findall(r"[a-z]+", html.unescape(fact).lower()) if w in SOFT_NUMBER_WORDS}
    literal = set(re.findall(r"\d+(?:\.\d+)?(?:st|nd|rd|th)?", re.sub(r"(\d),(\d{3})", r"\1\2", fact.lower())))
    return {n for n in numbers(fact) if n not in soft or n in literal}


def numbers(s: str) -> set[str]:
    return {w for w in norm(s).split() if re.fullmatch(r"\d+(?:\.\d+)?(?:st|nd|rd|th)?", w)}


def sentences(text: str) -> list[str]:
    return [x.strip() for x in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", re.sub(r"\s+", " ", text)) if len(x.strip()) > 20]


def windows(text: str):
    """Single sentences only (v2): a fact must be supported inside one sentence."""
    yield from sentences(text)


def parse_fact(raw: str):
    m = GAP.search(raw)
    key = m.group(1) if m else None
    alts = [a.strip() for a in (m.group(2) or "").split("|")] if m and m.group(2) else []
    return GAP.sub(lambda mm: mm.group(1), raw), key, alts


def _span_ok(tokens: list[str], need: list[str], max_extra: int = 6) -> bool:
    """All needed stems must occur within one contiguous span of len(need) + max_extra tokens (proximity rule)."""
    if not need:
        return True
    pos = defaultdict(list)
    for i, t in enumerate(tokens):
        pos[t].append(i)
    if any(n not in pos for n in need):
        return False
    width = len(set(need)) + max_extra
    events = sorted((i, n) for n in set(need) for i in pos[n])
    have, left, best = Counter(), 0, False
    for right in range(len(events)):
        have[events[right][1]] += 1
        while len(have) == len(set(need)):
            if events[right][0] - events[left][0] < width:
                return True
            have[events[left][1]] -= 1
            if not have[events[left][1]]:
                del have[events[left][1]]
            left += 1
    return best


BREAK = {"and", "or", "but", "while", "whereas", "than", "unlike", "except", "not", "nor", "versus", "vs", "no", "never", "without"}
LINK = {"is", "are", "was", "were", "be", "a", "an", "the", "called", "known", "as", "named", "termed", "means", "equals"}
ORDINAL_WORDS = {"fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "among"}
MAX_SENTENCE_TOKENS = 60          # longer "sentences" are menus, headings or lists, not prose
NUM_RE = r"\d+(?:\.\d+)?(?:st|nd|rd|th)?"


def _min_span(tokens: list[str], need: list[str]):
    """Smallest (lo, hi) token span that contains every needed stem, or None."""
    need_set = set(need)
    if not need_set:
        return None
    events = [(i, t) for i, t in enumerate(tokens) if t in need_set]
    have, left, best = Counter(), 0, None
    for right in range(len(events)):
        have[events[right][1]] += 1
        while len(have) == len(need_set):
            lo, hi = events[left][0], events[right][0]
            if best is None or hi - lo < best[1] - best[0]:
                best = (lo, hi)
            have[events[left][1]] -= 1
            if not have[events[left][1]]:
                del have[events[left][1]]
            left += 1
    return best


def _segments(fact: str, key: str | None):
    """Content stems of the fact before and after the key answer (soft number words dropped)."""
    req = required_numbers(fact)
    i = fact.find(key) if key else -1
    parts = [fact[:i], fact[i + len(key):]] if i >= 0 else [fact, ""]
    return [[x for x in stems(part) if not re.fullmatch(NUM_RE, x) or x in req] for part in parts]


def support(fact: str, key: str | None, alts: list[str], window: str) -> tuple[str, float]:
    """Returns ('support'|'contradict'|'none', coverage). Verifier v5 rules, all inside ONE sentence:
    S0 the sentence is real prose (<= 60 words);
    S1 the key answer is present;
    S2 every required number of the fact is present;
    S3 >= 70% of the fact's context words (everything except the key) are present;
    S4 no negation just before the key;
    S5 the context words sit together in a short span;
    S6 word order: >= 60% of neighbouring context-word pairs of the fact are also neighbours, in the same order, in the sentence;
    S7 link: the key touches that span (inside it, or within 4 words with no "and/or/but/than/not" and almost no other content word);
    S8 no hedge before a superlative ("third largest", "one of the largest", "among the largest")."""
    raw = norm(window).split()
    toks = [stem(w) for w in raw]
    wset = set(toks)
    if not stems(fact):
        return "none", 0.0
    keys = [k for k in [key] + alts if k]
    key_stems = [[stem(t) for t in norm(k).split() if t not in STOP] for k in keys]
    ks = next((k for k in key_stems if k and all(t in wset for t in k)), None)
    key_hit = not keys or ks is not None
    segs = _segments(fact, key)
    ctx = [x for seg in segs for x in seg if not re.fullmatch(NUM_RE, x)]
    present = [x for x in dict.fromkeys(ctx) if x in wset]
    cov = (len(present) / len(set(ctx))) if ctx else (1.0 if key_hit else 0.0)
    fn, wnums = required_numbers(fact), numbers(window)
    key_num = norm(key) if key and re.fullmatch(r"\d+(?:\.\d+)?", norm(key)) else None
    if key_num and len(key_num.split(".")[0]) >= 3 and key_num not in wnums and cov >= 0.8 and (fn - {key_num}) <= wnums and len(raw) <= MAX_SENTENCE_TOKENS:
        # Contradiction: same context, all the fact's other numbers, the key number missing, and a different number of the
        # same size close to the context (for example another year). Only for numbers of 3+ digits (small numbers are too common).
        rivals = [n for n in wnums - numbers(fact) if re.fullmatch(r"\d+", n) and len(n) == len(key_num.split(".")[0])]
        # ...and the sentence would fully SUPPORT the fact if the rival number were the key (same strict rules S0-S8).
        if any(support(re.sub(rf"(?<!\d){re.escape(key)}(?!\d)", r, fact, count=1), r, [], window)[0] == "support" for r in rivals):
            return "contradict", cov
        return "none", cov
    if len(raw) > MAX_SENTENCE_TOKENS or cov < 0.7 or not key_hit:                     # S0, S3, S1
        return "none", cov
    missing = [x for x in dict.fromkeys(ctx) if x not in wset]
    if len(missing) > len(set(ctx)) // 5 or any(x.endswith("est") and len(x) > 4 for x in missing):
        return "none", cov                              # S3 (v6): short facts need every context word; a superlative is never optional
    if fn and not fn <= wnums:                                                          # S2
        return "none", cov
    if keys and not any(n in norm(fact).split() for n in NEG):                         # S4
        for k in keys:
            kt = norm(k).split()
            for i in range(len(raw)):
                if raw[i:i + len(kt)] == kt and NEG & set(raw[max(0, i - 4):i]):
                    return "none", cov
    span = _min_span(toks, present)
    if span and span[1] - span[0] + 1 > len(present) + 8:                               # S5
        return "none", cov
    bigrams = [(seg[i], seg[i + 1]) for seg in segs for i in range(len(seg) - 1)]
    if bigrams:                                                                         # S6
        ctoks = [stem(w) for w in raw if w not in STOP]
        pairs = set(zip(ctoks, ctoks[1:]))
        if sum(bg in pairs for bg in bigrams) < math.ceil(0.6 * len(bigrams)):
            return "none", cov
    if ks and span:                                                                     # S7
        lo, hi = span
        ok = False
        for i, t in enumerate(toks):
            if t != ks[0] or not all(x in toks[i:i + len(ks) + 2] for x in ks):
                continue
            j = i + len(ks) - 1
            gap = [] if lo <= i <= hi or lo <= j <= hi else (raw[j + 1:lo] if j < lo else raw[hi + 1:i])
            extra = [g for g in gap if g not in STOP and g not in LINK]
            if len(gap) <= 4 and not (BREAK & set(gap)) and len(extra) <= (1 if bigrams else 0):
                ok = True
                break
        if not ok:
            return "none", cov
    if span:                                                                            # S8
        for p in range(span[0], span[1] + 1):
            if toks[p] in present and toks[p].endswith("est") and len(toks[p]) > 4:
                before = raw[max(0, p - 3):p]
                if any((re.fullmatch(r"\d+(?:st|nd|rd|th)", w) and w != "1st") or w in ORDINAL_WORDS for w in before) or \
                        any(before[q:q + 2] == ["1", "of"] for q in range(len(before))):
                    return "none", cov
    return "support", cov


# ------------------------------------------------------------------ HTTP with cache
def _get(url: str, timeout: int = 30) -> bytes:
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / (sha256_bytes(url.encode())[:24] + ".bin")
    if f.exists() and (time.time() - f.stat().st_mtime) < CACHE_MAX_AGE_HOURS * 3600:
        return f.read_bytes()                              # fresh enough; older copies are fetched again
    host = urllib.parse.urlparse(url).netloc
    gap = MIN_GAP.get(host, 0.15)
    wait = gap - (time.time() - _LAST.get(host, 0))
    if wait > 0:
        time.sleep(wait)                                   # polite per-host rate limit
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read()
            break
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or attempt == 5:
                raise
            ra = e.headers.get("Retry-After", "")
            time.sleep(float(ra) if ra.replace(".", "").isdigit() else min(60, 5 * 2 ** attempt))   # back off, never hammer
    _LAST[host] = time.time()
    f.write_bytes(data)                                    # only successful answers are cached
    return data


# Wikimedia asks API clients to stay well under ~1 request/second without a token; the first run did not and
# was throttled (HTTP 429) on 277/307 facts. Run 3 obeys this gap and the Retry-After header.
MIN_GAP = {"en.wikipedia.org": 1.1, "api.wikimedia.org": 1.1, "www.loc.gov": 3.0}
_LAST: dict = {}


def _strip_html(h: str) -> str:
    h = re.sub(r"(?is)<(script|style|nav|header|footer|noscript)\b.*?</\1>", " ", h)
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h)))


# ------------------------------------------------------------------ source adapters (publisher, list of (url, text))
def src_wikipedia(query: str, n: int = 3, key: str | None = None):
    """Wikipedia via Wikimedia's official API gateway (api.wikimedia.org, Core REST API). The Action API on
    en.wikipedia.org throttled this shared network (HTTP 429). Same honest User-Agent, 1.1 s gap, Retry-After obeyed.
    Search: /w/rest.php/v1/search/page. Text: /w/rest.php/v1/page/<title>/with_html -> plain text.
    The latest revision id is stored in the URL (oldid=...) so a later re-check can see if the page changed."""
    titles = []
    if key and not re.fullmatch(r"[\d.]+", key):
        titles.append(key[:1].upper() + key[1:])          # the key term's own article
    if n > 0:
        q = urllib.parse.quote(query)
        res = _get_json(f"https://api.wikimedia.org/core/v1/wikipedia/en/search/page?q={q}&limit={n}")
        titles += [h["key"] for h in res.get("pages", [])]
    out = []
    for title in dict.fromkeys(t.replace(" ", "_") for t in titles):
        t = urllib.parse.quote(title, safe="")
        try:
            page = json.loads(_get(f"https://api.wikimedia.org/core/v1/wikipedia/en/page/{t}/with_html"))
        except json.JSONDecodeError:
            continue                                        # the title is a redirect (HTML answer); the search step finds the real article
        except urllib.error.HTTPError as e:
            if e.code == 404:
                continue                                    # no article with that exact title
            raise
        html = page.get("html", "")
        html = re.sub(r"(?is)<(table|figure|sup)\b.*?</\1>", " ", html)   # drop infoboxes, captions, footnote marks
        rev = (page.get("latest") or {}).get("id")
        out.append((f"https://en.wikipedia.org/w/index.php?title={t}&oldid={rev}", _strip_html(html)))
    return out


class OpenStaxIndex:
    def __init__(self):
        self.docs = []
        for f in sorted((ROOT / "data" / "_cache" / "openstax").glob("*.json")):
            b = json.loads(f.read_text())
            for mid, m in b["modules"].items():
                if m.get("text"):
                    self.docs.append((f"https://openstax.org/details/books/{b['slug']} (module {mid}: {m.get('title', '')})", m["text"]))
        self.tf = [Counter(stems(t)) for _, t in self.docs]
        self.len = [sum(c.values()) for c in self.tf]
        self.avg = sum(self.len) / max(1, len(self.len))
        self.df = Counter(w for c in self.tf for w in c)
        self.inv = defaultdict(list)
        for i, c in enumerate(self.tf):
            for w in c:
                self.inv[w].append(i)

    def search(self, query: str, n: int = 4):
        N, sc = len(self.docs), defaultdict(float)
        for w in set(stems(query)):
            if w not in self.df:
                continue
            idf = math.log(1 + (N - self.df[w] + .5) / (self.df[w] + .5))
            for i in self.inv[w]:
                f = self.tf[i][w]
                sc[i] += idf * f * 2.4 / (f + 1.4 * (.25 + .75 * self.len[i] / self.avg))
        return [self.docs[i] for i, _ in sorted(sc.items(), key=lambda kv: -kv[1])[:n]]


def src_nasa(query: str, n: int = 2):
    q = urllib.parse.quote(query)
    out = []
    try:
        hits = json.loads(_get(f"https://science.nasa.gov/wp-json/wp/v2/search?search={q}&per_page={n}"))
    except Exception:
        return out
    for h in hits[:n]:
        try:
            out.append((h["url"], _strip_html(_get(h["url"]).decode("utf-8", "replace"))))
        except Exception:
            pass
    return out


def src_medlineplus(query: str, n: int = 3):
    q = urllib.parse.quote(query)
    try:
        root = ET.fromstring(_get(f"https://wsearch.nlm.nih.gov/ws/query?db=healthTopics&term={q}&retmax={n}"))
    except Exception:
        return []
    out = []
    for doc in root.iter("document"):
        txt = " ".join(_strip_html(c.text or "") for c in doc.iter("content"))
        out.append((doc.get("url", "https://medlineplus.gov"), txt))
    return out


def src_loc(query: str, n: int = 3):
    q = urllib.parse.quote(query)
    try:
        res = json.loads(_get(f"https://www.loc.gov/search/?q={q}&fo=json&c={n}", timeout=20))
    except Exception:
        return []
    out = []
    for r in res.get("results", [])[:n]:
        txt = " ".join(r.get("description", []) if isinstance(r.get("description"), list) else [str(r.get("description", ""))])
        out.append((r.get("url") or r.get("id", "https://www.loc.gov"), _strip_html(txt) + " " + str(r.get("title", ""))))
    return out


PUBLISHERS = {"Wikimedia Foundation (Wikipedia)": "wikipedia", "Rice University (OpenStax)": "openstax", "NASA": "nasa",
              "US National Library of Medicine (MedlinePlus)": "medlineplus", "Library of Congress": "loc"}


GENERIC = {"word", "words", "called", "process", "thing", "things", "people", "usually", "about", "which", "known", "part", "type", "kind", "number", "used", "make", "makes"}


def query_for(fact: str, key: str | None = None) -> str:
    """Short, sharp query: the key answer plus the most specific words (longest first), at most 5 terms."""
    words = [w for w in dict.fromkeys(norm(fact).split()) if w not in STOP and w not in GENERIC and len(w) > 2]
    kw = norm(key).split() if key else []
    rest = sorted([w for w in words if w not in kw], key=lambda w: (-len(w), words.index(w)))[: max(2, 5 - len(kw))]
    return " ".join(kw + rest)


WIKIPEDIA_ALL = os.environ.get("VIDYA_WIKIPEDIA_ALL", "0") == "1"   # 1 = ask live Wikipedia for every fact (slow on a shared network)

# Independence rule (decision D14, project lead): publishers are grouped into FAMILIES by owner. A fact needs support from
# 3 different families. All US federal agencies are ONE family; Simple English and English Wikipedia are ONE family.
FAMILY_OF = {"openstax": "Rice University (OpenStax)", "nasa": "US Government", "medlineplus": "US Government", "loc": "US Government",
             "wikipedia": "Wikimedia"}
ONLINE_NAME = {"openstax": "Rice University (OpenStax)", "nasa": "NASA", "medlineplus": "US National Library of Medicine (MedlinePlus)",
               "loc": "Library of Congress", "wikipedia": "Wikimedia Foundation (Wikipedia, live)"}
from .sources3 import govsources as _gov  # registers D33 publishers and families
LOCAL_ORDER = ("simplewiki", "wiktionary", "wordnet", "foldoc", "mdn", "mathsisfun", "who_un", "fao_ilo", "uk_public", "uk_more", "usgov_seed",
               "us_more", "canada", "esa", "icrc", "eu", "tate",       # D21: Wiktionary, Math is Fun, Canada, ESA, ICRC, EU, FAO/ILO, more UK and US pages
               # D33: open government sources (each country or union = one family; see sources3/govsources.py)
               "uk_oak", "uk_nhs", "uk_metoffice", "us_nasa", "us_usgs", "us_cdc", "us_eia", "us_cfpb", "us_nps", "eu_learning")
DEFAULT_ENABLED = LOCAL_ORDER + ("openstax", "nasa", "medlineplus")
_CORPORA: dict = {}


def corpus(name: str):
    from .sources3.corpora import LocalCorpus
    if name not in _CORPORA:
        _CORPORA[name] = LocalCorpus(name)
    return _CORPORA[name]


NEAR: dict = {}                                            # filled by _scan for the fact being checked
PRONOUN_START = {"it", "this", "that", "they", "these", "those", "he", "she", "its", "their", "such", "here", "there"}
MATCH_MODE = os.environ.get("VIDYA_MATCH", "meaning")      # "meaning" = two NLI judges + lexical guards (v7, D24); "lexical" = rules S0-S8 only


NEG_CUES = re.compile(r"\b(not|no|never|cannot|none|neither|nor|without)\b|n't\b", re.I)
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}")


def _excerpt(w: str) -> str:
    """First 25 words of a source sentence for the report, with any e-mail address removed (project rule: no e-mail anywhere)."""
    return EMAIL_RE.sub("[email address removed]", " ".join(w.split()[:25]))


COV_MIN_V7 = 0.8           # D24: was 0.5
# G4 (preregistered for the confirmatory run, after development run 7): a circular fact ("... climate ... is its climate") is never
# verified automatically. Off for the development runs already reported, so their numbers stay reproducible; on for confirmatory.
G4_CIRCULAR = os.environ.get("VIDYA_G4", "0") == "1"


def circular(fact: str, key: str | None) -> bool:
    if not key:
        return False
    ks = {stem(w) for w in norm(key).split() if w not in STOP}
    rest = norm(fact.replace(key, " ", 1)).split()
    return bool(ks) and ks <= {stem(w) for w in rest}


def negated(s: str) -> bool:
    return bool(NEG_CUES.search(s))


def features(fact: str, key: str | None, alts: list[str], window: str) -> dict:
    """Cheap guards used before the meaning model: real sentence, key answer present, required numbers present, context coverage."""
    raw = norm(window).split()
    wset = {stem(w) for w in raw}
    keys = [k for k in [key] + alts if k]
    key_stems = [[stem(t) for t in norm(k).split() if t not in STOP] for k in keys]
    ctx = [x for seg in _segments(fact, key) for x in seg if not re.fullmatch(NUM_RE, x)]
    cov = (sum(x in wset for x in set(ctx)) / len(set(ctx))) if ctx else 1.0
    return {"s0": 4 <= len(raw) <= MAX_SENTENCE_TOKENS, "key": not keys or any(ks and all(t in wset for t in ks) for ks in key_stems),
            "nums": required_numbers(fact) <= numbers(window), "cov": cov}


def _scan(fact, key, alts, pub, docs, contradictions):
    """Best supporting sentence in these documents (or None); contradicting sentences are appended.
    Meaning mode (v6): a sentence supports the fact only if it passes the guards (real sentence, key answer and numbers
    present) AND the NLI model says it entails the fact (p >= 0.95). A sentence that shares the context and that the
    model says contradicts the fact (p >= 0.98) is a contradiction. Lexical mode: rules S0-S8 only."""
    if MATCH_MODE != "meaning":
        best = None
        for url, text in docs:
            for w in windows(text):
                verdict, cov = support(fact, key, alts, w)
                if verdict == "support" and (best is None or cov > best[2]):
                    best = (url, w, cov)
                elif verdict == "contradict":
                    contradictions.append({"publisher": pub, "url": url, "window_sha256": sha256_bytes(w.encode()), "excerpt": _excerpt(w)})
        return best
    from .nli import CONTRA_MIN, ENTAIL_MIN, judge
    ent, con = [], []
    for url, text in docs:
        for w in windows(text):
            f = features(fact, key, alts, w)
            if not f["s0"]:
                continue
            # v7 (D24): same polarity, and at least 80% of the fact's context words present
            if f["key"] and f["nums"] and f["cov"] >= COV_MIN_V7 and negated(w) == negated(fact):
                ent.append((f["cov"], url, w))
            # a contradiction must be about the same thing: high context overlap, and not a sentence that starts with a
            # pronoun ("It is equal to 1000 kilograms" is about something named in an earlier sentence)
            if f["cov"] >= 0.8 and w.split()[0].lower().strip(",") not in PRONOUN_START:
                con.append((f["cov"], url, w))
    ent = sorted(ent, key=lambda x: -x[0])[:6]
    con = sorted(con, key=lambda x: -x[0])[:6]
    cand = list({(u, w) for _, u, w in ent + con})
    if not cand:
        return None
    pr = dict(zip(cand, judge().probs([(w, fact) for _, w in cand])))
    # v7 (D24): a second, independent judge, asked about every sentence the first judge rates >= 0.80 (the lowest value the
    # D22 calibration may try); the recorded score is the LOWER of the two, so a sentence counts only if BOTH judges agree
    from .nli import judge2, judge3
    first_ok = [(u, w) for _, u, w in ent if pr[(u, w)]["entailment"] >= 0.80]
    pr2 = dict(zip(first_ok, judge2().probs([(w, fact) for _, w in first_ok]))) if first_ok else {}
    pr3 = dict(zip(first_ok, judge3().probs([(w, fact) for _, w in first_ok]))) if first_ok else {}
    best, near = None, None
    for cov, url, w in ent:
        e1 = pr[(url, w)]["entailment"]
        e = min(e1, pr2.get((url, w), {"entailment": e1})["entailment"], pr3.get((url, w), {"entailment": e1})["entailment"])
        if near is None or e > near["e"]:
            near = {"e": round(e, 4), "cov": round(cov, 3), "window_sha256": sha256_bytes(w.encode())}
        if e >= ENTAIL_MIN and (best is None or e > best[3]):
            best = (url, w, cov, e)
    NEAR[pub] = near                                       # closest candidate, kept for threshold analysis (D22)
    # Contradiction (v6): the model alone is too quick to call unrelated sentences contradictions (seen in development:
    # 18 true facts were wrongly flagged). So a contradiction also needs a named RIVAL: the sentence does not contain the
    # fact's key answer, but it does entail the same statement with another word from the sentence in the key's place
    # (for example it supports "... is Jupiter" when the fact says "... is Mars").
    if key:
        key_is_num = bool(re.fullmatch(r"[\d.,]+", norm(key)))
        fact_words = set(norm(fact).split())
        for cov, url, w in con:
            c = pr[(url, w)]["contradiction"]
            if c < CONTRA_MIN or features(fact, key, alts, w)["key"]:
                continue
            seen, rivals = set(), []
            for tok in re.findall(r"[A-Za-z][A-Za-z'-]+|\d[\d.,]*", w):
                nt = norm(tok)
                if not nt or nt in fact_words or nt in STOP or nt in seen or len(nt) < 2:
                    continue
                if key_is_num != bool(re.fullmatch(r"[\d.]+", nt)):
                    continue
                seen.add(nt)
                rivals.append(tok.strip(".,"))
            rivals = rivals[:8]
            if not rivals:
                continue
            i = fact.find(key)
            hyps = [fact[:i] + r + fact[i + len(key):] for r in rivals]
            ev = judge().probs([(w, h) for h in hyps])
            hit = next((r for r, e in zip(rivals, ev) if e["entailment"] >= ENTAIL_MIN), None)
            if hit:
                contradictions.append({"publisher": pub, "url": url, "window_sha256": sha256_bytes(w.encode()), "excerpt": _excerpt(w),
                                       "p_contradiction": c, "rival_answer": hit})
    return best[:3] if best else None


# D43 (21 Nov 2026): national curriculum bodies share ONE vote between them. Oak (England), NCERT/NROER (India), Eduscol
# (France), MOE (Singapore) and the like restate the same school canon, so two of them agreeing is not two independent
# publishers agreeing. Exact rule: each family gives at most one vote; a family supported by a non-curriculum source votes
# freely; families supported ONLY by curriculum bodies share a single vote between them. This can only make the three-family
# rule stricter, never looser. (A first version joined groups transitively, which wrongly merged, say, the NHS and a French
# ministry just because Oak and Eduscol were both present; that version was replaced before any run used it.)
CURRICULUM_CORPORA = {"uk_oak"}          # add each new curriculum body here when its corpus is built (fr_eduscol, in_nroer, ...)


def independent_votes(supports: list[dict]) -> list[str]:
    from .sources3.corpora import PUBLISHER as _PUB
    cur_pubs = {_PUB[c] for c in CURRICULUM_CORPORA if c in _PUB}
    noncur, curonly = set(), set()
    for s in supports:
        (curonly if s["publisher"] in cur_pubs else noncur).add(s["family"])
    curonly -= noncur
    votes = sorted(noncur)
    if curonly:
        votes.append("national curriculum bodies (" + ", ".join(sorted(curonly)) + ")")
    return votes


def verify_fact(raw: str, ox: OpenStaxIndex, enabled: set[str]) -> dict:
    """Ask every enabled publisher; count supporting FAMILIES (strict independence). Verified = 3+ families, no contradiction.
    Local dated snapshots are read first (no request limits). Live Wikipedia is optional and, unless VIDYA_WIKIPEDIA_ALL=1,
    is asked only when it can change the outcome."""
    from .sources3.corpora import FAMILY, PUBLISHER
    fact, key, alts = parse_fact(raw)
    q = query_for(fact, key)
    supports, contradictions, checked = [], [], {}
    NEAR.clear()

    def add(pub, fam, best):
        if best:
            supports.append({"publisher": pub, "family": fam, "url": best[0], "coverage": round(best[2], 3),
                             "window_sha256": sha256_bytes(best[1].encode()), "excerpt": _excerpt(best[1])})

    def families():
        return {x["family"] for x in supports}

    for name in LOCAL_ORDER:                                                              # 1. local snapshots
        if name not in enabled:
            continue
        c = corpus(name)
        if not c.ready:
            checked[PUBLISHER[name]] = "error: snapshot not built (python -m vidya.sources3.corpora)"
            continue
        docs = {}
        for k in ([key] + alts if key else []):
            if k and not re.fullmatch(r"[\d.]+", k):
                for u, t in c.lookup(k, 8):
                    docs[u] = t
        for u, t in c.search(q, 6):
            docs.setdefault(u, t)
        checked[PUBLISHER[name]] = f"{len(docs)} documents"
        add(PUBLISHER[name], FAMILY[name], _scan(fact, key, alts, PUBLISHER[name], docs.items(), contradictions))
    for code in ("openstax", "nasa", "medlineplus", "loc", "wikipedia"):                  # 2. textbooks index and live publishers
        if code not in enabled:
            continue
        pub, fam = ONLINE_NAME[code], FAMILY_OF[code]
        try:
            if code == "wikipedia":
                if not WIKIPEDIA_ALL and (fam in families() or len(families()) != 2):
                    checked[pub] = "not asked: cannot change the outcome"
                    continue
                docs = src_wikipedia(q, n=0, key=key)
                best = _scan(fact, key, alts, pub, docs, contradictions)
                if not best:
                    docs = docs + [d for d in src_wikipedia(q, n=2, key=None) if d[0] not in {u for u, _ in docs}]
                    best = _scan(fact, key, alts, pub, docs, contradictions)
                checked[pub] = f"{len(docs)} documents"
                add(pub, fam, best)
                continue
            docs = {"openstax": lambda: ox.search(q, 6), "nasa": lambda: src_nasa(q),
                    "medlineplus": lambda: src_medlineplus(q), "loc": lambda: src_loc(q)}[code]()
        except Exception as ex:
            checked[pub] = f"error: {ex}"
            continue
        checked[pub] = f"{len(docs)} documents"
        add(pub, fam, _scan(fact, key, alts, pub, docs, contradictions))
    fams = families()
    orgs = {x["publisher"] for x in supports}
    # a contradiction from a publisher that ALSO supports the fact is a sentence about a special case, not a disagreement
    contradictions = [c for c in contradictions if c["publisher"] not in orgs]
    votes = independent_votes(supports)                   # D43: curriculum bodies share one vote
    status = "verified" if len(votes) >= 3 and not contradictions else ("conflict" if contradictions else "held")
    if status == "verified" and G4_CIRCULAR and circular(fact, key):
        status = "held"                                   # G4: circular facts go to a human reviewer
    now = datetime.now(timezone.utc)
    return {"fact": fact, "status": status, "publishers_supporting": sorted(fams), "n_publishers": len(fams),
            "organisations_supporting": sorted(orgs), "n_organisations": len(orgs), "independence_rule": "strict families (D14) + curriculum bodies share one vote (D43)",
            "independent_votes": votes, "n_independent_votes": len(votes),
            "supports": supports, "contradictions": contradictions[:3], "checked": checked,
            "near": {pub: {**v, "family": (FAMILY.get(next((k for k, n in PUBLISHER.items() if n == pub), ""), None) or
                                           next((FAMILY_OF[c] for c, n in ONLINE_NAME.items() if n == pub), pub))}
                     for pub, v in NEAR.items() if v},
            "checked_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "recheck": RECHECK_POLICY}


def _get_json(url: str):
    """JSON from a URL; a cached body that is not JSON (for example a throttling page) is dropped and fetched once more."""
    for attempt in (0, 1):
        try:
            return json.loads(_get(url))
        except json.JSONDecodeError:
            f = CACHE / (sha256_bytes(url.encode())[:24] + ".bin")
            if f.exists():
                f.unlink()
            if attempt:
                raise
            time.sleep(8)


# ------------------------------------------------------------------ planted false facts (validation of the checker on real sources)
SWAPS = {"oxygen": "nitrogen", "Jupiter": "Mars", "Mercury": "Neptune", "Nile": "Amazon", "Pacific": "Indian", "Asia": "Europe",
         "photosynthesis": "digestion", "chlorophyll": "haemoglobin", "evaporation": "freezing", "condensation": "erosion",
         "arteries": "nerves", "veins": "bones", "Gutenberg": "Galileo", "Britain": "Japan", "magma": "granite", "lava": "sand",
         "protons": "photons", "producers": "predators", "bacteria": "minerals", "gravity": "magnetism"}


def plant_cross(raw: str, other_keys: list[str], rng) -> str | None:
    """A second, larger family of false facts: replace the key answer with the key answer of another fact in the same subject."""
    fact, key, _ = parse_fact(raw)
    if not key or re.fullmatch(r"[\d.]+", key):
        return None
    cands = sorted({k for k in other_keys if k.lower() != key.lower() and not re.fullmatch(r"[\d.]+", k)
                    and k.lower() not in fact.lower() and key.lower() not in k.lower() and k.lower() not in key.lower()})
    if not cands:
        return None
    return GAP.sub(lambda m: "[[" + rng.choice(cands) + "]]", raw, count=1)


def plant_false(raw: str, rng) -> str | None:
    fact, key, _ = parse_fact(raw)
    if key and key in SWAPS:
        return raw.replace(f"[[{key}", f"[[{SWAPS[key]}", 1).split("|")[0] + ("]]" + raw.split("]]", 1)[1] if "|" in raw else "")
    nums = re.findall(r"\d+", fact)
    if nums:
        n = nums[0]
        return raw.replace(n, str(int(n) + (1 if int(n) < 10 else 7)), 1)
    return None


def run(fact_rows: list[dict], enabled=DEFAULT_ENABLED, out_dir: Path | None = None) -> dict:
    ox = OpenStaxIndex()
    results = []
    for i, r in enumerate(fact_rows):
        res = verify_fact(r["raw"], ox, set(enabled))
        results.append({**r, **res})
        if (i + 1) % 20 == 0:
            print(f"  verified {i + 1}/{len(fact_rows)}", flush=True)
            if MATCH_MODE == "meaning":
                from .nli import judge, judge2, judge3
                judge().save(); judge2().save(); judge3().save()
    if MATCH_MODE == "meaning":
        from .nli import judge, judge2, judge3
        judge().save(); judge2().save(); judge3().save()
    if out_dir:
        write_json(out_dir / "fact_verification.json", results)
    return {"results": results, "openstax_modules_indexed": len(ox.docs)}
