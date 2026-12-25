import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "atlas_full"))
import strict_map as M  # noqa: E402


def test_examples():
    assert M.fields("phet_ru_all") == (["0533", "0531", "0541", "0511", "0532"], "project")
    assert M.fields("wikipedia_en_all")[0] == "ALL"
    assert M.fields("wikipedia_en_physics")[0] == ["0533"]
    assert M.fields("pokepedia_fr_all")[0] == []
    assert M.fields("wikibooks_en_all")[0] == []
    assert M.structured("phet_ru_all") and M.structured("wikibooks_de_all") and not M.structured("ted_mul_brain")


def test_codes_are_isced():
    import json
    root = Path(__file__).resolve().parents[1]
    codes = {x["detailed"] for x in json.loads((root / "data" / "taxonomy" / "isced_f_2013.json").read_text())}
    for _, fs in M.RULES:
        assert set(fs) <= codes
    for fs in M.PROJECT.values():
        assert set(fs) <= codes


def test_sql_rows_both_forms():
    import gzip
    import sources_fetch as SF
    sql = (b"CREATE TABLE `page` (\n  `page_id` int(8) NOT NULL,\n  `page_title` varbinary(255) NOT NULL,\n  PRIMARY KEY (`page_id`)\n) ENGINE=InnoDB;\n"
           b"INSERT INTO `page` VALUES\n(1,'A;b'),\n(2,'It\\'s (x)');\nINSERT INTO `page` VALUES (3,'C'),(4,NULL);\n")
    cols, rows = SF.sql_rows(gzip.compress(sql))
    assert cols == ["page_id", "page_title"]
    assert rows == [["1", "A;b"], ["2", "It's (x)"], ["3", "C"], ["4", None]]


def test_subject_names():
    assert M.subject_fields("Humanities") == ["0222", "0223", "0232"]
    assert M.subject_fields("Half-finished books") == []
    assert M.subject_fields("Biology books") == ["0511"]
