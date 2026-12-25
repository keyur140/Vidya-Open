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
