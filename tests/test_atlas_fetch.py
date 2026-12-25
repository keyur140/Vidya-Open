# Study 1 (the Atlas), decision D73: the small readers around the registered download, on hand-made samples. No network.
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X. Conducted independently; not an official Brunel University London project.
import hashlib
import sys
import urllib.error
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "confirmatory"))
import study1_atlas as SA   # noqa: E402
import study1_fetch as SF   # noqa: E402

SQL = """-- MySQL dump
DROP TABLE IF EXISTS `site_stats`;
CREATE TABLE `site_stats` (
  `ss_row_id` int(10) unsigned NOT NULL,
  `ss_total_edits` bigint(20) unsigned DEFAULT NULL,
  `ss_good_articles` bigint(20) unsigned DEFAULT NULL,
  `ss_total_pages` bigint(20) unsigned DEFAULT NULL,
  `ss_users` bigint(20) unsigned DEFAULT NULL,
  `ss_active_users` bigint(20) unsigned DEFAULT NULL,
  `ss_images` bigint(20) unsigned DEFAULT NULL,
  PRIMARY KEY (`ss_row_id`)
) ENGINE=InnoDB DEFAULT CHARSET=binary;
INSERT INTO `site_stats` VALUES (1,1234567,54321,99999,1000,50,7);
"""
ROBOTS = """User-agent: MJ12bot
Disallow: /

User-agent: *
Allow: /w/api.php?action=mobileview&
Disallow: /w/
Disallow: /api/
"""


def test_the_registered_atlas_files_are_unchanged():
    """The download program and the analysis of the registered commit 7bdf0c5 (sha256 of the two files)."""
    want = {"vidya/fetch/sources.py": "c52a11c7e9f984175ab90eb5f692de849ce99eaff767030ddce135ea383b485e",
            "vidya/study/atlas.py": "39cc1b9e7903dab4092fb0cd403b6c2efeda4fc6cea99792364e847509428013"}
    for f, h in want.items():
        assert hashlib.sha256((ROOT / f).read_bytes()).hexdigest() == h, f


def test_article_counter_is_read_by_column_name():
    assert SF.parse_site_stats(SQL) == 54321
    moved = SQL.replace("  `ss_total_edits` bigint(20) unsigned DEFAULT NULL,\n", "").replace("(1,1234567,54321,", "(1,54321,")
    assert SF.parse_site_stats(moved) == 54321                      # the place in the row follows the table's own column list
    assert SF.parse_site_stats(SQL.replace(",54321,", ",NULL,")) is None
    with pytest.raises(ValueError):
        SF.parse_site_stats("no table here")
    with pytest.raises(ValueError):
        SF.parse_site_stats(SQL.replace("(1,1234567,54321,99999,1000,50,7)", "(1,2,3)"))


def test_site_lists_and_edition_codes():
    assert SF.parse_dblist("# made up\nenwiki\n\nzh_min_nanwiki # tail\n") == ["enwiki", "zh_min_nanwiki"]
    with pytest.raises(ValueError):
        SF.parse_dblist("%% all - private\n")                       # a list written as a formula is not guessed at
    assert SF.code_of("enwiki", "wiki") == "en"
    assert SF.code_of("zh_min_nanwiki", "wiki") == "zh-min-nan"
    assert SF.code_of("be_x_oldwiki", "wiki") == "be-tarask"
    assert SF.code_of("enwikibooks", "wikibooks") == "en"
    assert SF.code_of("wiki", "wiki") is None and SF.code_of("enwikibooks", "wiki") is None


def test_robots_rule(monkeypatch):
    ua = "VidyaOpen/0.1 (open-science research; https://orcid.org/0009-0008-5261-043X)"
    monkeypatch.setattr(SF, "get", lambda url, ua, timeout=90: (200, ROBOTS.encode(), {}))
    api = SF.robots_verdict("https://meta.wikimedia.org/robots.txt", "https://meta.wikimedia.org/w/api.php?action=sitematrix&format=json", ua)
    assert api["allowed_for_our_agent"] is False and api["ai_crawlers_refused_by_name"] == []
    page = SF.robots_verdict("https://dumps.wikimedia.org/robots.txt", "https://dumps.wikimedia.org/enwiki/latest/enwiki-latest-site_stats.sql.gz", ua)
    assert page["allowed_for_our_agent"] is True
    monkeypatch.setattr(SF, "get", lambda url, ua, timeout=90: (200, (ROBOTS + "\nUser-agent: GPTBot\nDisallow: /\n").encode(), {}))
    assert SF.robots_verdict("https://x.example/robots.txt", "https://x.example/a", ua)["ai_crawlers_refused_by_name"] == ["gptbot"]

    def gone(url, ua, timeout=90):
        raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
    monkeypatch.setattr(SF, "get", gone)
    assert SF.robots_verdict("https://x.example/robots.txt", "https://x.example/a", ua)["allowed_for_our_agent"] is True

    def refused(url, ua, timeout=90):
        raise urllib.error.HTTPError(url, 403, "Forbidden", {}, None)
    monkeypatch.setattr(SF, "get", refused)
    assert SF.robots_verdict("https://x.example/robots.txt", "https://x.example/a", ua)["allowed_for_our_agent"] is False


def test_comparison_of_the_two_edition_lists():
    live = [{"project": "wikipedia", "dbname": "enwiki", "url": "https://en.wikipedia.org", "closed": False},
            {"project": "wikipedia", "dbname": "swwiki", "url": "https://sw.wikipedia.org", "closed": False},
            {"project": "wikipedia", "dbname": "aawiki", "url": "https://aa.wikipedia.org", "closed": True},
            {"project": "wikipedia", "dbname": "onlylivewiki", "url": "https://onlylive.wikipedia.org", "closed": False}]
    counts = {"https://en.wikipedia.org": 100, "https://sw.wikipedia.org": 10_500}
    data = [{"project": "wikipedia", "dbname": "enwiki", "closed": False, "articles": 100},
            {"project": "wikipedia", "dbname": "swwiki", "closed": False, "articles": 9_900},
            {"project": "wikipedia", "dbname": "aawiki", "closed": True},
            {"project": "wikipedia", "dbname": "testwiki", "closed": False, "not_a_language_edition": True},
            {"project": "wikipedia", "dbname": "onlydatawiki", "closed": False, "articles": 5}]
    c = SA.compare(live, counts, data, 10_000)
    assert c["in_both"] == 3 and c["open_in_both"] == 2 and c["counts_equal"] == 1 and c["counts_different"] == 1
    assert c["only_in_the_live_list"] == ["wikipedia:onlylivewiki"] and c["only_in_the_data_file_lists"] == ["wikipedia:onlydatawiki"]
    assert [x["edition"] for x in c["on_different_sides_of_10000_articles"]] == ["wikipedia:swwiki"]
    assert c["closed_in_one_list_only"] == []
