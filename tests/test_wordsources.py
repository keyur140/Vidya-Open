"""The word-source check reads robots.txt before any page and uses the project's User-Agent (D83)."""
import ast, pathlib
S = pathlib.Path(__file__).resolve().parents[1] / "scripts/wordsources/check.py"

def test_user_agent_and_https():
    src = S.read_text()
    assert 'UA = "VidyaOpen/0.1 (open-science education research; https://orcid.org/0009-0008-5261-043X)"' in src
    mod = ast.parse(src)
    srcs = next(n for n in ast.walk(mod) if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "SOURCES")
    for t in ast.literal_eval(srcs.value):
        assert all(u.startswith("https://") for u in t[2])

def test_robots_before_read():
    src = S.read_text()
    assert src.index("ok, why = robots_ok(url)") < src.index("urllib.request.urlopen(urllib.request.Request(url")
    assert "verify" not in src.lower() or "CERT_NONE" not in src
