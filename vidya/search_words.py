# Vidya Open: everyday words -> lesson words, for the lesson finder (decision D27)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Learners rarely type the textbook word. This list links what people say ("how plants eat", "take away", "germs") to words
that appear in lesson titles and glossaries. The list was drafted by an AI assistant (Claude, by Anthropic) and is checked by
code: a link is kept only if every target word really appears in a lesson title or glossary, so the list can never point at
something the app does not teach. The finder only FINDS lessons; it writes nothing. English only for now."""
import json
import re

from .provenance import ROOT, sha256_file

WORDS = {
    # science
    "how plants eat": ["photosynthesis", "plants"], "plants make food": ["photosynthesis"], "plant food": ["photosynthesis"], "leaves": ["plants", "photosynthesis"],
    "sunlight": ["photosynthesis"], "rain": ["water cycle"], "clouds": ["water cycle"], "evaporate": ["evaporation", "water cycle"], "ice": ["solids liquids gases"],
    "steam": ["solids liquids gases"], "melting": ["solids liquids gases"], "freezing": ["solids liquids gases"], "boiling": ["solids liquids gases"],
    "space": ["sun planets"], "planets": ["sun planets"], "stars": ["sun planets"], "moon": ["sun planets"], "earth": ["sun planets"],
    "who eats who": ["food chains"], "predator": ["food chains"], "prey": ["food chains"], "push": ["forces motion"], "pull": ["forces motion"], "gravity": ["forces motion"],
    "speed": ["forces motion"], "where animals live": ["habitats"], "alive": ["living non-living things"], "chemicals": ["atoms elements"], "periodic table": ["atoms elements"],
    "digestion": ["enzymes"],
    # maths
    "times": ["times tables"], "multiply": ["times tables", "multiplying bigger numbers"], "multiplication": ["times tables", "multiplying bigger numbers"],
    "sharing": ["division facts"], "divide": ["division facts", "dividing bigger numbers"], "take away": ["taking away within", "subtracting"], "minus": ["subtracting", "taking away within"],
    "plus": ["adding within"], "add": ["adding within"], "sums": ["adding within"], "clock": ["telling time"], "half": ["fraction"], "quarter": ["fraction"],
    "average": ["mean median mode"], "minus numbers": ["negative numbers"], "below zero": ["negative numbers"], "bodmas": ["order operations"], "bidmas": ["order operations"],
    "pemdas": ["order operations"], "brackets": ["order operations"], "find x": ["solving linear equations"], "solve for x": ["solving linear equations"], "unknown": ["solving linear equations"],
    "slope": ["coordinates gradient"], "graph": ["coordinates gradient", "reading bar charts"], "square root": ["powers roots"], "squared": ["powers roots"], "chance": ["probability"],
    "likely": ["probability"], "dice": ["probability"], "triangle": ["pythagoras theorem", "angles"], "hypotenuse": ["pythagoras theorem"], "pi": ["circles"], "radius": ["circles"],
    "percent": ["percentages"], "discount": ["percentages"], "bigger smaller": ["more fewer"], "money maths": ["decimals", "percentages"], "length weight": ["measuring units"],
    "centimetres": ["measuring units"], "area": ["perimeter area rectangles"], "calculus": ["differentiation", "integration"], "derivative": ["differentiation"],
    "letters in maths": ["algebraic expressions"], "algebra": ["algebraic expressions", "solving linear equations"], "counting": ["counting to"], "numbers": ["first numbers", "counting to"],
    # health and care
    "germs": ["germs vaccines immune system"], "bacteria": ["germs vaccines immune system"], "virus": ["germs vaccines immune system"], "vaccine": ["germs vaccines immune system"],
    "brushing": ["caring teeth"], "toothbrush": ["caring teeth"], "dentist": ["caring teeth"], "what to eat": ["healthy eating"], "food groups": ["healthy eating"], "diet": ["healthy eating"],
    "vitamins": ["healthy eating"], "cuts": ["basic first aid"], "burns": ["basic first aid"], "bleeding": ["basic first aid"], "emergency": ["basic first aid"], "soap": ["washing hands"],
    "pulse": ["heart blood"], "tablets": ["medicine safety"], "pills": ["medicine safety"], "exercise": ["movement exercise"], "baby": ["child development"],
    # geography, history, civics
    "earthquake": ["volcanoes earthquakes"], "lava": ["volcanoes earthquakes"], "countries": ["continents oceans"], "seas": ["continents oceans"], "world map": ["continents oceans", "reading maps"],
    "compass": ["reading maps"], "directions": ["reading maps"], "hot and cold places": ["weather climate"], "seasons": ["weather climate"], "pyramids": ["ancient egypt"],
    "pharaoh": ["ancient egypt"], "books and printing": ["printing press"], "factories": ["industrial revolution"], "steam engine": ["industrial revolution"],
    "world war 2": ["second world war"], "ww2": ["second world war"], "world war two": ["second world war"], "voting": ["democracy voting"], "election": ["democracy voting"],
    "government": ["democracy voting", "rules laws"], "law": ["rules laws"], "police": ["rules laws"], "equality": ["human rights"], "freedom": ["human rights"],
    "shopping rights": ["contracts consumer rights"], "refund": ["contracts consumer rights"], "dates and years": ["timelines dates"],
    # money, business, computing
    "saving money": ["saving interest", "making budget"], "bank": ["saving interest"], "pocket money": ["making budget", "needs wants"], "spending": ["making budget"],
    "passwords": ["staying safe online"], "online safety": ["staying safe online"], "scam": ["staying safe online"], "coding": ["first steps programming"], "code": ["first steps programming"],
    "python": ["first steps programming"], "wifi": ["internet works"], "website": ["internet works"], "keyboard and mouse": ["parts computer"], "zeros and ones": ["binary numbers"],
    "step by step instructions": ["algorithms"], "job application": ["writing cv"], "resume": ["writing cv"], "get a job": ["writing cv"], "accounts": ["bookkeeping basics"],
    "selling": ["marketing"], "advertising": ["marketing"], "spreadsheet": ["office software"], "boss": ["managers"],
    # literacy, arts, everyday life
    "abc": ["alphabet"], "letters": ["alphabet", "letter sounds blending"], "reading": ["letter sounds blending", "alphabet"], "spelling": ["letter sounds blending"],
    "naming words": ["nouns verbs"], "doing words": ["nouns verbs"], "describing words": ["adjectives adverbs"], "grammar": ["nouns verbs", "writing sentences"], "full stop": ["writing sentences"],
    "essay": ["paragraphs essays"], "music": ["musical notes", "rhythm beat"], "drums": ["rhythm beat"], "drawing": ["drawing perspective"], "painting": ["colours"],
    "electricity": ["simple circuits"], "battery": ["simple circuits"], "bulb": ["simple circuits"], "cars": ["engines work"], "motor": ["engines work"], "clean water": ["water treatment"],
    "cooking safely": ["food hygiene"], "kitchen": ["food hygiene"], "hammer": ["hand tools"], "needle and thread": ["sewing basics"], "garden": ["growing seeds"], "planting": ["growing seeds"],
    "farm": ["food comes from", "animal care"], "pets": ["animal care"], "crossing the road": ["road safety"], "traffic": ["road safety"], "emotions": ["feelings friends"],
    "sad": ["feelings friends"], "fake news": ["news facts"], "remembering": ["memory learning"], "study tips": ["memory learning", "people learn"], "camera": ["taking good photos"],
}


def _tok(s):
    return [w[:-1] if len(w) > 4 and w.endswith("s") else w for w in re.findall(r"[^\W_]+", s.lower())]


def build() -> dict:
    strong = set()
    for f in sorted((ROOT / "packs").glob("*-en.json")):
        p = json.loads(f.read_text(encoding="utf-8"))
        for s in p["skills"]:
            for text in [s["title"]] + [g[0] if isinstance(g, list) else g.get("term", "") for g in s.get("glossary", [])]:
                strong.update(_tok(text))
    kept, dropped = {}, {}
    for phrase, targets in WORDS.items():
        good = [t for t in targets if all(w in strong for w in _tok(t))]
        (kept if good else dropped)[phrase] = good or targets
    out = {"about": "Everyday words linked to lesson words (decision D27). AI-drafted, code-checked: every target appears in a lesson title or glossary.",
           "language": "eng", "words": kept}
    dest = ROOT / "app" / "data" / "search_words.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
    rep = {"links_written": len(WORDS), "links_kept": len(kept), "links_dropped_no_such_lesson_word": dropped, "sha256": sha256_file(dest)}
    (ROOT / "runs" / "search").mkdir(parents=True, exist_ok=True)
    (ROOT / "runs" / "search" / "search_words.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    return rep


if __name__ == "__main__":
    r = build(); print(r["links_written"], r["links_kept"], list(r["links_dropped_no_such_lesson_word"].items())[:12])
