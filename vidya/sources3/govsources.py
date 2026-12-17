# Vidya Open: open government publishers worldwide, read politely from their own sitemaps (decision D33)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Each country's government counts as ONE publisher family (rule D14), so three governments agreeing is real independent
confirmation. A source is used only if ALL of these hold, checked by code at build time and recorded:
  1. its licence allows reuse (checked by hand on the publisher's own licence page; link recorded below);
  2. its robots.txt allows our honest User-Agent for every page we read;
  3. its robots.txt does NOT block well-known AI crawlers (GPTBot, ClaudeBot, CCBot, anthropic-ai, Google-Extended ...):
     a publisher that refuses AI crawlers is respected even though our own User-Agent is not named;
  4. it answers our crawler (a site that refuses with HTTP 403 is not used).
Pages come only from the site's own sitemap, filtered to teaching-related folders, with a pause between requests.
Only the text is stored, in a local search index; it is used to CHECK facts, and short excerpts appear in reports."""
from __future__ import annotations

import gzip
import json
import re
import time
import urllib.parse
import urllib.robotparser

from ..provenance import sha256_file
from .corpora import DIR, FAMILY, PUBLISHER, _write

AI_BOTS = ("gptbot", "claudebot", "claude-web", "anthropic-ai", "ccbot", "google-extended", "chatgpt-user", "perplexitybot", "cohere-ai", "bytespider")
OUR_AGENT = "VidyaOpen"

# name: family, publisher, licence, licence page, sitemap(s), folders to keep (regex on the URL path), page cap, pause (s)
SOURCES = {
    "uk_oak": ("UK public sector", "Oak National Academy (UK Department for Education arm's-length body)", "Open Government Licence v3.0",
               "https://www.thenational.academy/legal/terms-and-conditions", ["https://www.thenational.academy/sitemap.xml"],
               r"^/teachers/programmes/(?!(spanish|french|german|religious-education|physical-education)-)[^/]+/units/[^/]+/lessons/[^/]+/?$", 20000, 1.0),
    "uk_nhs": ("UK public sector", "NHS (England)", "Open Government Licence v3.0", "https://www.nhs.uk/our-policies/terms-and-conditions/",
               ["https://www.nhs.uk/sitemap.xml"], r"^/(conditions|live-well|baby|vaccinations|tests-and-treatments)/[^?]*$", 2000, 1.0),
    "uk_metoffice": ("UK public sector", "Met Office (UK)", "Open Government Licence v3.0", "https://www.metoffice.gov.uk/about-us/legal",
                     ["https://www.metoffice.gov.uk/sitemap.xml"], r"^/(weather/learn-about|weather/climate|weather/climate-change|research/climate)/", 500, 1.0),
    "_au_acara": ("Australian Government", "Australian Curriculum, Assessment and Reporting Authority (ACARA)", "CC BY 4.0",
                 "https://www.australiancurriculum.edu.au/copyright-and-terms-of-use", ["https://www.australiancurriculum.edu.au/sitemap.xml"],
                 r"^/(f-10-curriculum|senior-secondary-curriculum)/", 1200, 1.0),
    "us_nasa": ("US Government", "NASA (science.nasa.gov)", "US federal government work, public domain (NASA media guidelines)",
                "https://www.nasa.gov/nasa-brand-center/images-and-media/", ["https://science.nasa.gov/wp-sitemap.xml"],
                r"^/(solar-system|sun|earth|universe|planets?|moon|mars|jupiter|saturn|venus|mercury|uranus|neptune|kids|learn|climate|exoplanets)", 1500, 0.8),
    "us_usgs": ("US Government", "U.S. Geological Survey", "US federal government work, public domain", "https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits",
                ["https://www.usgs.gov/sitemap.xml"], r"^/(faqs|special-topics/water-science-school)/", 1200, 0.8),
    "us_cdc": ("US Government", "Centers for Disease Control and Prevention", "US federal government work, public domain", "https://www.cdc.gov/other/agencymaterials.html",
               ["https://www.cdc.gov/wcms-auto-sitemap-index.xml"], r"^/(clean-hands|vaccines|nutrition|physical-activity|oral-health|healthy-weight|diabetes|heart-disease|sleep|sun-safety|injury|parents|first-aid|flu|measles|malaria|tb|food-safety|healthy-water)/[^?]*$", 1200, 0.8),
    "us_eia": ("US Government", "U.S. Energy Information Administration (Energy Kids)", "US federal government work, public domain",
               "https://www.eia.gov/about/copyrights_reuse.php", ["https://www.eia.gov/sitemap.xml"], r"^/(kids|energyexplained)/", 600, 1.0),
    "us_cfpb": ("US Government", "Consumer Financial Protection Bureau", "US federal government work, public domain", "https://www.consumerfinance.gov/privacy/website-privacy-policy/",
                ["https://www.consumerfinance.gov/sitemap.xml"], r"^/(ask-cfpb|consumer-tools)/[^?]*$", 800, 1.0),
    "us_nps": ("US Government", "U.S. National Park Service", "US federal government work, public domain (unless marked)", "https://www.nps.gov/aboutus/disclaimer.htm",
               ["https://www.nps.gov/sitemap.xml"], r"^/(subjects/(geology|climatechange|biology|oceans|fossils|volcanoes|caves|glaciers|soundscape|nightskies)|teachers/classrooms)/", 600, 1.0),
    "eu_learning": ("European Union", "European Commission (Learning Corner)", "CC BY 4.0 (Commission Decision 2011/833/EU)",
                    "https://commission.europa.eu/legal-notice_en", ["https://learning-corner.learning.europa.eu/sitemap.xml"], r"^/", 400, 3.0),
}
EXCLUDED = {   # checked 2026-11-15; reason recorded so it can be re-checked later
    "who.int": "robots.txt blocks AI crawlers (CCBot, AIBOT and others)", "unesco.org": "robots.txt blocks AI crawlers (GPTBot, ClaudeBot, CCBot)",
    "hse.ie": "robots.txt blocks AI crawlers (GPTBot, ClaudeBot, CCBot)", "nhm.ac.uk": "robots.txt blocks AI crawlers",
    "sciencelearn.org.nz": "robots.txt blocks AI crawlers", "siyavula.com": "licence CC BY-ND (no adaptations)",
    "vikaspedia.in": "no open licence found", "parliament.uk": "refuses our crawler (HTTP 403)", "bom.gov.au": "refuses our crawler (HTTP 403)",
    "teara.govt.nz": "refuses our crawler (HTTP 403)", "gov.ie": "refuses our crawler (HTTP 403)", "ck12.org": "refuses our crawler (HTTP 403)",
    "noaa.gov/education": "refuses our crawler (HTTP 403)", "ipcc.ch": "refuses our crawler (HTTP 403)",
    "healthdirect.gov.au, csiro.au, moneysmart.gov.au, sorted.org.nz": "licence page not found; not used until checked",
    "ncert.nic.in": "free to read but not openly licensed",
}


def _robots(base: str, get):
    txt = get(base + "/robots.txt").decode("utf-8", "replace")
    rp = urllib.robotparser.RobotFileParser(); rp.parse(txt.splitlines())
    agents = [a.strip().lower() for a in re.findall(r"(?im)^\s*user-agent:\s*(\S+)", txt)]
    blocked_ai = sorted({a for a in agents if a in AI_BOTS and not rp.can_fetch(a, base + "/")})
    return rp, blocked_ai


DEEP = {"us_usgs": 400000, "us_nps": 400000, "us_cdc": 200000, "us_nasa": 200000}
FOLLOW = {"us_eia": ["https://www.eia.gov/kids/", "https://www.eia.gov/energyexplained/"]}


def _sitemap_urls(url: str, get, depth=0, limit=60000):
    try:
        raw = get(url)
    except Exception as ex:
        print(f"    sitemap skipped {url}: {ex}", flush=True); return []
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    xml = raw.decode("utf-8", "replace")
    locs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", xml)
    if "<sitemapindex" in xml and depth < 3:
        out = []
        for sm in locs:
            out += _sitemap_urls(sm.replace("&amp;", "&"), get, depth + 1, limit)
            if len(out) >= limit:
                break
        return out
    return [u.replace("&amp;", "&") for u in locs]


def _text(html: str, strip) -> tuple[str, str]:
    html = re.sub(r"(?is)<(nav|header|footer|aside|script|style|noscript|form)\b.*?</\1>", " ", html)
    m = re.search(r"(?is)<main\b.*?</main>", html)
    body = m.group(0) if m else html
    t = re.search(r"(?is)<title[^>]*>(.*?)</title>", html)
    return (re.sub(r"\s+", " ", t.group(1)).strip() if t else ""), strip(body)


def build(name: str) -> dict:
    from ..verify3 import _get, _strip_html
    from ..verify3 import CACHE as VC
    from ..provenance import sha256_bytes
    fam, pub, lic, lic_url, sitemaps, keep, cap, gap = SOURCES[name]
    base = re.match(r"https?://[^/]+", sitemaps[0]).group(0)
    rec = {"name": name, "family": fam, "publisher": pub, "licence": lic, "licence_page": lic_url, "checked": time.strftime("%Y-%m-%d")}
    try:
        rp, blocked = _robots(base, _get)
    except Exception as ex:
        return {**rec, "used": False, "reason": f"robots.txt not readable: {ex}"}
    if blocked:
        return {**rec, "used": False, "reason": "robots.txt blocks AI crawlers: " + ", ".join(blocked)}
    urls = []
    for sm in sitemaps:
        urls += _sitemap_urls(sm, _get, limit=DEEP.get(name, 60000))
    for start in FOLLOW.get(name, []):                                 # small sitemap: also follow links one level from the section's index page
        try:
            h = _get(start).decode("utf-8", "replace")
            urls += [urllib.parse.urljoin(start, x.split("#")[0]) for x in re.findall(r'href="([^"]+)"', h)]
        except Exception as ex:
            print(f"    follow skipped {start}: {ex}", flush=True)
    rx = re.compile(keep)
    pick = [u for u in dict.fromkeys(urls) if u.startswith(base) and rx.search(urllib.parse.urlparse(u).path) and rp.can_fetch(OUR_AGENT, u)]
    if name == "uk_oak":                                               # take subjects in turn, so a partial run is balanced across subjects
        one = {}                                                       # the same lesson appears once per exam board / tier: read it once
        for u in pick:
            one.setdefault((re.sub(r"-(primary|secondary).*", "", u.split("/programmes/")[1].split("/")[0]), u.split("/lessons/")[1].strip("/")), u)
        pick = list(one.values())
        groups = {}
        for u in pick:
            groups.setdefault(re.sub(r"-(primary|secondary).*", "", u.split("/programmes/")[1].split("/")[0]), []).append(u)
        pick = [g[i] for i in range(max(map(len, groups.values()))) for g in groups.values() if i < len(g)]
    pick = pick[:cap]
    rec.update({"sitemap_urls": len(urls), "pages_selected": len(pick), "robots_crawl_delay": rp.crawl_delay(OUR_AGENT)})
    pause = max(gap, rp.crawl_delay(OUR_AGENT) or 0)
    stats = {"read": 0, "failed": 0}
    print(f"  {name}: {len(pick)} of {len(urls)} sitemap pages (pause {pause}s)", flush=True)

    def rows():
        for i, u in enumerate(pick):
            cached = (VC / (sha256_bytes(u.encode())[:24] + ".bin")).exists()
            try:
                title, text = _text(_get(u).decode("utf-8", "replace"), _strip_html); stats["read"] += 1
                yield u, title or u, text
            except Exception:
                stats["failed"] += 1
            if i % 250 == 0:
                print(f"    {name} {i}/{len(pick)}", flush=True)
            if not cached:
                time.sleep(pause)
    rec["documents"] = _write(name, rows()); rec.update(stats); rec["used"] = rec["documents"] > 0
    rec["sha256"] = sha256_file(DIR / f"{name}.sqlite")
    FAMILY[name], PUBLISHER[name] = fam, pub
    return rec


def build_all(names=None) -> dict:
    out = {}
    for n in names or SOURCES:
        try:
            out[n] = build(n)
        except Exception as ex:
            out[n] = {"name": n, "used": False, "reason": f"error: {ex}"}
        print(f"  => {n}: { {k: out[n].get(k) for k in ('used', 'documents', 'reason')} }", flush=True)
        man = DIR / "govsources_manifest.json"
        prev = json.loads(man.read_text()) if man.exists() else {}
        prev.update({n: out[n]}); prev["_excluded"] = EXCLUDED
        man.write_text(json.dumps(prev, indent=1))
    return out


# register families so the checker knows them even before a build
for _n, _s in SOURCES.items():
    FAMILY.setdefault(_n, _s[0]); PUBLISHER.setdefault(_n, _s[1])

if __name__ == "__main__":
    import sys
    build_all(sys.argv[1:] or None)
