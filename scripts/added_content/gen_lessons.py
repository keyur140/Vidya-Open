# Vidya Open: draft starter lessons for the empty field x level boxes with the Claude API (Message Batches, half price)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""One request per ISCED-F detailed field; the model drafts one lesson for each empty level of that field, in order.
The drafts are AI-written. Their facts stay "held" until the frozen 3-source check or a named expert review passes them,
and every draft goes through the project's checks and a blind audit before anyone sees it (plan section 6d-5).

Run on a computer that has the API key (the key is read from the environment and is never printed):
  pip install anthropic
  python gen_lessons.py pilot  --levels 0,4,5,6,7,8      one field, direct call: checks the format and estimates the cost
  python gen_lessons.py submit --levels 0,4,5,6,7,8      sends the batch (refuses if the estimate is above --max-usd)
  python gen_lessons.py status                           shows progress
  python gen_lessons.py fetch                            writes results.jsonl and summary.json when the batch has ended
  python gen_lessons.py retry                            direct calls for fields that failed the checks (with the errors shown)
Second run (school levels 1 to 3, plus the boxes for which the project's own curriculum map names learning goals):
  python gen_lessons.py pilot  --tag b --levels 1,2,3 --with-map --after results.jsonl      (then submit, status, fetch, retry with the same options)
Key: ANTHROPIC_API_KEY, or CHARTER_ANTHROPIC_KEY, or --env-file path/to/.env that holds one of them.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL = "claude-opus-5-5"
PRICE_IN, PRICE_OUT = 4.00, 20.00            # US dollars per million tokens (standard); a batch costs half
MAX_TOKENS = 32000
ICONS = ["sun", "drop", "bowl", "smile", "heart", "person", "book", "gear", "star", "box", "chat", "chart", "eye", "bulb", "hand",
         "house", "scale", "globe", "check", "coin", "minus", "tree", "leaf", "tool", "bolt", "shield", "cross", "fish", "scissors",
         "flame", "seed",
         # added 18 Dec 2026 after the icon review of the added lessons (D65): things the first set could not show
         "cloud", "car", "bus", "plane", "boat", "rock", "grains", "banknote", "music", "brush", "paw", "plug", "screen", "clock",
         "no", "warning", "battery", "roots", "thermo", "spoon", "tooth",
         # added 18 Dec 2026 after blind picture audit 792 (failed); "dot" is a neutral marker for ideas no object shows
         "dot", "spanner", "ruler", "flask", "snow", "microbe", "chart_down", "needle", "magnifier", "pill", "document", "key",
         "lock", "people", "factory", "cart", "phone", "envelope", "calendar", "bottle", "cup", "pin", "cycle", "bin", "basket",
         "window", "magnet", "atom", "dna", "brain", "bandage", "wave", "shoe", "thread", "pot", "saw", "trowel", "brick",
         "lungs", "bone", "wind", "bed", "flag",
         # added 18 Dec 2026 in the same review, so that every icon shows its own label or is the neutral "dot"
         "angry", "sad", "apple", "arch", "baby", "ball", "bath", "bell", "brake", "bread", "bubbles", "candle",
         "capacitor", "resistor", "carrot", "corn", "chain", "civic", "clay", "cloth", "column", "comb", "compass", "cow",
         "crack", "database", "dice", "door", "down", "up", "ear", "eye_closed", "flower", "fish_gills", "fish_fin",
         "fish_tail", "fish_scales", "folder", "funnel", "fusebox", "gauge", "glasses", "glove", "helmet", "hen", "sheep",
         "hook", "image", "layer_top", "layer_mid", "layer_bottom", "lemon", "log", "mic", "mountain", "muscle", "net",
         "pencil", "pipe", "pixel", "plate", "police", "postbox", "puddle", "rope", "school", "screw", "shirt",
         "shoe_upper", "shoe_sole", "shoe_heel", "shop", "shovel", "sign", "silt", "soil", "sliders", "soap", "solar",
         "speaker", "stairs", "stethoscope", "stitch_run", "stitch_back", "stitch_cross", "suitcase", "tank", "toilet",
         "tower", "trophy", "truck", "tube", "venn", "warehouse", "warp", "weft", "weave", "weighing", "weight", "wheat",
         "wheel", "wheelchair", "wire",
         # added after blind picture audit 793 (failed, 3 serious)
         "cast", "nut", "flask_strong", "sugarcube", "drop_muddy", "stripes"]
LEVELS = {0: "Early childhood, ages 3 to 5. An adult reads the lesson aloud. Sentences of at most 12 easy words. Concrete things a small child knows. The example and the activity are done with a grown-up.",
          1: "Primary, ages 6 to 11. Short clear sentences and everyday examples.",
          2: "Lower secondary, ages 11 to 14. Clear explanations with the correct basic terms.",
          3: "Upper secondary, ages 14 to 18. Correct terminology and simple quantitative reasoning where it fits.",
          4: "Post-secondary non-tertiary, age 16 and over: vocational and job training. Practical, safety first, workplace examples.",
          5: "Short-cycle tertiary, age 18 and over: technician or associate level. Applied methods and standard procedures.",
          6: "Bachelor's level, age 18 and over. A core concept of the discipline, stated precisely.",
          7: "Master's level, age 21 and over. An advanced concept or method, with its conditions and limits.",
          8: "Doctoral level, age 23 and over. A research method, a foundational result or an open research area of the field, stated precisely."}
GAP = re.compile(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]")

SYSTEM = """You write starter lessons for Vidya Open, a free offline learning app used around the world, also by people with little schooling and by readers of machine-translated text. Each lesson fills one box: one UNESCO ISCED-F 2013 detailed field at one ISCED 2011 level.

You are given one field, the lessons it already has, and the levels that are empty. Write exactly one lesson for each empty level you are asked for, in ascending level order. Within the field the lessons must form a sensible progression, each on a different topic, and none may repeat the topic of an existing lesson.

Rules for every lesson
- Original wording in plain British English (colour, practise as a verb, metre). Short sentences. No idioms, no brand names, no living people, no country-specific rules unless the lesson says which country. Metric units. Examples that make sense anywhere in the world.
- Everything must be correct, mainstream and stable. Write nothing disputed, nothing that changes from year to year, and no number you are not sure of. If a claim holds only under a condition, state the condition.
- Write for the level you are given. The level descriptions come with the request.
- title: at most 45 characters, sentence case. id: snake_case made from the title, at most 40 characters, letters, digits and underscores only.
- body: exactly 2 paragraphs, each 2 or 3 sentences.
- example: a question, exactly 2 short steps, and a short answer. If it has a calculation, the calculation must be right.
- facts: exactly 2. Each fact is ONE short standard textbook sentence that several independent mainstream textbooks or encyclopaedias would state in nearly the same way. Mark exactly one key term in each fact as [[term]]; accepted alternative answers go after a bar, [[term|other spelling|synonym]]. The key term is 1 to 3 words. The sentence must still point to one clear answer when the key term is replaced by a blank, and the key term must not appear anywhere else in that sentence. The two facts have different key terms.
- glossary: exactly 3 terms with short definitions. Lower case unless a proper noun. A definition must not contain its own term. The three terms are different from each other.
- activity: one safe thing to do at home or at work without special equipment. For levels 0 and 1 it is done with a grown-up.
- mcq: one question, the correct answer, the index (0 or 1) of the fact it tests, and exactly 3 wrong options. The correct answer should be the key term of that fact, or contain a main word of that fact. Each wrong option is plausible but clearly wrong, and has one sentence that says what that option really is or why it is wrong. No option repeats another.
- picture: kind "flow" (three steps in order, joined by arrows) or "parts" (three parts side by side); exactly 3 items, each with an icon from the allowed list and a label of at most 14 characters; and a caption in lower case that says what the picture shows.
- easy: the lesson in 1 or 2 very short sentences of everyday words. deep: 1 or 2 sentences with more detail for a curious learner.
- objectives: exactly 2, each starting with a verb. mistake: one common misconception written as a full sentence that starts with "Some people think" or "Some people", and fix: the correct idea in one sentence. summary: one sentence.
- Safety: no medical doses, no instructions that could cause harm, no legal or financial advice. Where it fits, say to ask a qualified person.

Allowed icons: """ + ", ".join(ICONS) + """

Return JSON only, in the given schema: {"field": "<code>", "lessons": [ ... ]}.

Two finished lessons in the same schema, as a guide to style and length:
"""

EXAMPLES = [
    {"level": 0, "id": "daily_routines", "title": "Daily routines",
     "body": ["A routine is a set of things we do in the same order every day. In the morning we wake up, wash, get dressed and eat breakfast.",
              "Routines help us feel safe because we know what comes next. A good bedtime routine helps us sleep well."],
     "example": {"q": "What comes after waking up and washing?", "steps": ["Think about the morning order.", "Wake up, wash, then get dressed."], "a": "Getting dressed"},
     "facts": ["A set of things done in the same order every day is called a [[routine]].", "The first meal of the day is called [[breakfast]]."],
     "glossary": [{"term": "routine", "definition": "Things you do in the same order every day."}, {"term": "morning", "definition": "The first part of the day."},
                  {"term": "bedtime", "definition": "The time when you go to sleep."}],
     "activity": "Draw three pictures of your morning and put them in order with a grown-up.",
     "mcq": {"q": "What do we call things we do in the same order every day?", "correct": "a routine", "fact": 0,
             "wrong": [{"option": "a holiday", "why": "A holiday is a special day off, not an everyday order."}, {"option": "a game", "why": "A game is for play; it is not the order of our day."},
                       {"option": "a story", "why": "A story is something we read or tell."}]},
     "picture": {"kind": "flow", "items": [{"icon": "sun", "label": "Wake up"}, {"icon": "drop", "label": "Wash"}, {"icon": "bowl", "label": "Breakfast"}], "caption": "a morning routine in order"},
     "easy": "A routine is what we do every day, in the same order.", "deep": "Regular routines give young children a sense of security and help them learn to manage time.",
     "objectives": ["Say what a routine is.", "Put the steps of a morning in order."],
     "mistake": {"mistake": "Some people think routines are only for grown-ups.", "fix": "Children have routines too, like getting ready for bed."},
     "summary": "A routine is a set of things we do in the same order every day."},
    {"level": 6, "id": "mass_energy_balances", "title": "Mass and energy balances",
     "body": ["Chemical engineers design processes that turn raw materials into useful products. Their first tool is the balance: what goes in must come out or build up.",
              "The law of conservation of mass says that mass is neither created nor destroyed in a chemical reaction. At steady state, input equals output."],
     "example": {"q": "100 kg/h of feed enters a dryer and 30 kg/h of water leaves as vapour. How much dried product leaves?", "steps": ["At steady state, input = output.", "100 − 30 = 70 kg/h."], "a": "70 kg/h"},
     "facts": ["The law stating that mass is neither created nor destroyed is the law of [[conservation]] of mass.",
               "The law stating that energy cannot be created or destroyed is the first law of [[thermodynamics]]."],
     "glossary": [{"term": "steady state", "definition": "When conditions do not change with time."}, {"term": "feed", "definition": "The material entering a process."},
                  {"term": "yield", "definition": "The amount of product obtained."}],
     "activity": "Weigh a wet sponge, let it dry, weigh it again. The difference is the mass of water that left.",
     "mcq": {"q": "The law stating that mass is neither created nor destroyed is the law of what of mass?", "correct": "conservation", "fact": 0,
             "wrong": [{"option": "acceleration", "why": "Acceleration is the rate of change of velocity."}, {"option": "attraction", "why": "Attraction is a pull between objects."},
                       {"option": "evaporation", "why": "Evaporation is a liquid turning into a gas."}]},
     "picture": {"kind": "flow", "items": [{"icon": "box", "label": "Input"}, {"icon": "gear", "label": "Process"}, {"icon": "check", "label": "Output"}], "caption": "input equals output at steady state"},
     "easy": "What goes into a process must come out.",
     "deep": "With reaction, element balances and the stoichiometric equation are used; energy balances add enthalpy terms for heating, cooling and reaction.",
     "objectives": ["Write a mass balance.", "Apply conservation of energy."],
     "mistake": {"mistake": "Some people forget outputs such as waste or heat.", "fix": "Account for every input and output."},
     "summary": "Mass and energy are conserved: what goes in equals what comes out plus what is stored."},
]

_S = {"type": "string"}


def _obj(props: dict) -> dict:
    return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}


LESSON = _obj({"level": {"type": "integer"}, "id": _S, "title": _S, "body": {"type": "array", "items": _S},
               "example": _obj({"q": _S, "steps": {"type": "array", "items": _S}, "a": _S}),
               "facts": {"type": "array", "items": _S},
               "glossary": {"type": "array", "items": _obj({"term": _S, "definition": _S})},
               "activity": _S,
               "mcq": _obj({"q": _S, "correct": _S, "fact": {"type": "integer"}, "wrong": {"type": "array", "items": _obj({"option": _S, "why": _S})}}),
               "picture": _obj({"kind": {"type": "string", "enum": ["flow", "parts"]},
                                "items": {"type": "array", "items": _obj({"icon": {"type": "string", "enum": ICONS}, "label": _S})}, "caption": _S}),
               "easy": _S, "deep": _S, "objectives": {"type": "array", "items": _S},
               "mistake": _obj({"mistake": _S, "fix": _S}), "summary": _S})
SCHEMA = _obj({"field": _S, "lessons": {"type": "array", "items": LESSON}})


# ---------------------------------------------------------------- checks (the same gates as vidya/subjects/build_packs.py, plus shape)
def clean(fact: str) -> str:
    return GAP.sub(lambda m: m.group(1), fact)


def _answer_in_fact(answer: str, fact: str) -> bool:
    stop = {"a", "an", "the", "at", "least", "of", "to", "by", "and", "or", "that", "earned", "made", "rich", "in"}
    aw = {w for w in re.findall(r"[a-z0-9]+", answer.lower()) if w not in stop}
    fw = set(re.findall(r"[a-z0-9]+", fact.lower()))
    fw |= {w.rstrip("s") for w in fw}
    return bool(aw) and any(w in fw or w.rstrip("s") in fw for w in aw)


def _applies(question: str, wrong: list, fact: str) -> bool:
    m = GAP.search(fact)
    key = m.group(1).lower() if m else ""
    text = (question + " " + " ".join(w["why"] for w in wrong)).lower()
    return bool(key) and (key in text or key.rstrip("s") in text or key[:5] in text)


def check_lesson(l: dict) -> list[str]:
    e = []
    def need(cond, msg):
        if not cond:
            e.append(msg)
    txt = lambda v: isinstance(v, str) and v.strip()
    need(txt(l.get("title")) and len(l["title"]) <= 45, "title missing or over 45 characters")
    need(re.fullmatch(r"[a-z][a-z0-9_]{2,39}", l.get("id") or ""), "id must be snake_case, 3 to 40 characters")
    need(isinstance(l.get("body"), list) and len(l["body"]) == 2 and all(txt(x) for x in l["body"]), "body must have exactly 2 paragraphs")
    ex = l.get("example") or {}
    need(txt(ex.get("q")) and txt(ex.get("a")) and isinstance(ex.get("steps"), list) and len(ex["steps"]) == 2 and all(txt(x) for x in ex["steps"]),
         "example needs q, exactly 2 steps, a")
    facts = l.get("facts") or []
    need(len(facts) == 2, "exactly 2 facts")
    keys = []
    for k, f in enumerate(facts):
        gaps = GAP.findall(f or "")
        need(len(gaps) == 1, f"fact {k} must mark exactly one [[key term]]")
        if len(gaps) == 1:
            key = gaps[0][0].strip()
            keys.append(key.lower())
            need(1 <= len(key.split()) <= 3, f"fact {k}: key term must be 1 to 3 words")
            rest = GAP.sub(" ", f).lower()
            need(not re.search(r"\b" + re.escape(key.lower()) + r"\b", rest), f"fact {k}: key term also appears elsewhere in the sentence")
    need(len(set(keys)) == len(keys), "the two facts must have different key terms")
    g = l.get("glossary") or []
    need(len(g) == 3 and all(txt(x.get("term")) and txt(x.get("definition")) for x in g), "exactly 3 glossary terms with definitions")
    if len(g) == 3:
        need(len({x["term"].lower() for x in g}) == 3, "glossary terms must differ")
        need(len({x["definition"].lower() for x in g}) == 3, "glossary definitions must differ")
        for x in g:
            need(not re.search(r"\b" + re.escape(x["term"].lower()) + r"\b", x["definition"].lower()), f"definition of '{x['term']}' contains the term")
    need(txt(l.get("activity")), "activity missing")
    m = l.get("mcq") or {}
    w = m.get("wrong") or []
    need(txt(m.get("q")) and txt(m.get("correct")) and m.get("fact") in (0, 1), "mcq needs q, correct and fact 0 or 1")
    need(len(w) == 3 and all(txt(x.get("option")) and txt(x.get("why")) for x in w), "mcq needs exactly 3 wrong options, each with why")
    if len(w) == 3 and txt(m.get("correct")):
        need(len({m["correct"].lower()} | {x["option"].lower() for x in w}) == 4, "mcq options must all differ")
    if len(facts) == 2 and m.get("fact") in (0, 1) and len(w) == 3 and txt(m.get("correct")) and txt(m.get("q")):
        f = facts[m["fact"]]
        need(_answer_in_fact(m["correct"], clean(f)) or _applies(m["q"], w, f), "mcq is not grounded in its fact (correct answer shares no key word with it)")
    p = l.get("picture") or {}
    it = p.get("items") or []
    need(p.get("kind") in ("flow", "parts") and txt(p.get("caption")), "picture needs kind and caption")
    need(len(it) == 3 and all(x.get("icon") in ICONS and txt(x.get("label")) and len(x["label"]) <= 14 for x in it), "picture needs 3 items, allowed icons, labels of at most 14 characters")
    need(txt(l.get("easy")) and txt(l.get("deep")) and txt(l.get("summary")), "easy, deep and summary are needed")
    ob = l.get("objectives") or []
    need(len(ob) == 2 and all(txt(x) for x in ob), "exactly 2 objectives")
    mi = l.get("mistake") or {}
    need(txt(mi.get("mistake")) and txt(mi.get("fix")), "mistake and fix are needed")
    need(not txt(mi.get("mistake")) or mi["mistake"].startswith("Some people"), "mistake must start with 'Some people'")
    return e


def check_field(data: dict, field: str, levels: list[int], taken: set[str]) -> list[str]:
    e = []
    if data.get("field") != field:
        e.append(f"field is {data.get('field')!r}, expected {field!r}")
    ls = data.get("lessons") or []
    if [l.get("level") for l in ls] != levels:
        e.append(f"levels are {[l.get('level') for l in ls]}, expected {levels}")
    seen = set()
    for l in ls:
        for msg in check_lesson(l):
            e.append(f"level {l.get('level')} ({l.get('id')}): {msg}")
        if l.get("id") in taken or l.get("id") in seen:
            e.append(f"level {l.get('level')}: id {l.get('id')!r} is already used; choose another")
        seen.add(l.get("id"))
    return e


# ---------------------------------------------------------------- requests
def load_boxes(levels: list[int], with_map: bool = False, after: str | None = None) -> tuple[list[dict], set[str]]:
    """Boxes to write. with_map also takes every empty level for which the project's curriculum map names learning goals.
    after = an earlier results file: its lessons at other levels are shown to the model (no repeats) and their ids are taken."""
    b = json.loads((HERE / "boxes.json").read_text(encoding="utf-8"))
    earlier: dict[str, list] = {}
    if after and (HERE / after).exists():
        for line in (HERE / after).read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                try:
                    earlier[r["field"]] = json.loads(r["text"])["lessons"]
                except Exception:                              # noqa: BLE001
                    pass
    out, taken = [], set(b["existing_ids"])
    for x in b["boxes"]:
        want = [lv for lv in x["missing"] if lv in levels or (with_map and str(lv) in x.get("map", {}))]
        drafted = [l for l in earlier.get(x["field"], []) if l.get("level") not in want]
        taken |= {l.get("id") for l in drafted}
        if want:
            out.append({**x, "want": want, "drafted": [[l.get("level"), l.get("title")] for l in drafted]})
    return out, taken


def user_prompt(box: dict, errors: list[str] | None = None, previous: str | None = None) -> str:
    ex = "; ".join(f"level {lv}: {t}" for lv, t in box["existing"]) or "none"
    later = [lv for lv in box["missing"] if lv not in box["want"]]
    s = (f"Field {box['field']}: {box['name']} (narrow field: {box['narrow']}; broad field: {box['broad']}).\n"
         f"Existing lessons in this field: {ex}.\n"
         f"Write one lesson for each of these levels, in this order: {', '.join(map(str, box['want']))}.\n")
    drafted = box.get("drafted") or []
    if drafted:
        s += "New lessons already drafted for this field (keep them in mind; do not repeat their topics): " + "; ".join(f"level {lv}: {t}" for lv, t in drafted) + ".\n"
    later = [lv for lv in later if lv not in {d[0] for d in drafted}]
    if later:
        s += f"Levels {', '.join(map(str, later))} will be written later from national school curricula; leave core school topics for them.\n"
    goals = {int(k): v for k, v in (box.get("map") or {}).items() if int(k) in box["want"]}
    if goals:
        s += ("The project's own curriculum map names learning goals for some of these levels. For such a level the lesson's topic MUST be one of "
              "the listed goals that no existing lesson already teaches; use the goal as the title where it fits. Levels 4 and 5 share one list: "
              "take two different goals, the more basic one at level 4. If every listed goal is already taught, take the next natural topic.\n"
              + "\n".join(f"- level {lv}: {'; '.join(g)}" for lv, g in sorted(goals.items())) + "\n")
    other = {int(k): v for k, v in (box.get("curricula") or {}).items() if int(k) in box["want"]}
    if other:
        s += ("Topics that school curricula of other countries teach in this field at this level (orientation only, described in our own words):\n"
              + "\n".join(f"- level {lv}: {' | '.join(t)}" for lv, t in sorted(other.items())) + "\n")
    s += "Level descriptions:\n" + "\n".join(f"- level {lv}: {LEVELS[lv]}" for lv in box["want"]) + "\n"
    if box["note"]:
        s += f"Note for this field: {box['note']}\n"
    if errors:
        s += ("\nYour earlier answer failed these checks. Write the whole answer again and fix every one:\n" + "\n".join(f"- {x}" for x in errors) + "\n")
        if previous:
            s += "\nYour earlier answer:\n" + previous + "\n"
    return s


def params(box: dict, errors=None, previous=None) -> dict:
    system = [{"type": "text", "text": SYSTEM + json.dumps({"field": "0000", "lessons": EXAMPLES}, ensure_ascii=False), "cache_control": {"type": "ephemeral"}}]
    return dict(model=MODEL, max_tokens=MAX_TOKENS, system=system, messages=[{"role": "user", "content": user_prompt(box, errors, previous)}],
                output_config={"effort": "medium", "format": {"type": "json_schema", "schema": SCHEMA}})


def get_key(env_file: str | None) -> str:
    names = ("ANTHROPIC_API_KEY", "CHARTER_ANTHROPIC_KEY")
    for n in names:
        if os.environ.get(n):
            return os.environ[n]
    if env_file and Path(env_file).exists():
        for line in Path(env_file).read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r"\s*(?:export\s+)?([A-Z0-9_]+)\s*=\s*['\"]?([^'\"\s#]+)", line)
            if m and m.group(1) in names:
                return m.group(2)
    sys.exit("No API key found. Set ANTHROPIC_API_KEY (or CHARTER_ANTHROPIC_KEY), or pass --env-file. The key is never printed.")


def client(a):
    import anthropic
    return anthropic.Anthropic(api_key=get_key(a.env_file), base_url="https://api.anthropic.com")


def cost(usage: dict, batch: bool) -> float:
    i = usage.get("input_tokens", 0) + 1.25 * usage.get("cache_creation_input_tokens", 0) + 0.05 * usage.get("cache_read_input_tokens", 0)
    c = (i * PRICE_IN + usage.get("output_tokens", 0) * PRICE_OUT) / 1e6
    return c / 2 if batch else c


def usage_dict(u) -> dict:
    return {k: getattr(u, k, 0) or 0 for k in ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")}


def text_of(msg) -> str:
    return next((b.text for b in msg.content if b.type == "text"), "")


def direct(c, box, errors=None, previous=None) -> dict:
    with c.messages.stream(**params(box, errors, previous)) as stream:
        msg = stream.get_final_message()
    return {"field": box["field"], "levels": box["want"], "stop_reason": msg.stop_reason, "usage": usage_dict(msg.usage), "text": text_of(msg), "via": "direct"}


def judge(row: dict, taken: set[str]) -> list[str]:
    if row["stop_reason"] != "end_turn":
        return [f"stop_reason {row['stop_reason']}"]
    try:
        data = json.loads(row["text"])
    except Exception as ex:                                   # noqa: BLE001
        return [f"not JSON: {ex}"]
    return check_field(data, row["field"], row["levels"], taken)


TAG = ""


def fname(stem: str, ext: str) -> Path:
    return HERE / (f"{stem}_{TAG}.{ext}" if TAG else f"{stem}.{ext}")


def load_rows() -> dict:
    f = fname("results", "jsonl")
    rows = {}
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                rows[r["field"]] = r
    return rows


def save_rows(rows: dict, taken: set[str]) -> dict:
    fname("results", "jsonl").write_text("".join(json.dumps(rows[k], ensure_ascii=False) + "\n" for k in sorted(rows)), encoding="utf-8")
    bad = {k: judge(r, taken) for k, r in rows.items()}
    bad = {k: v for k, v in bad.items() if v}
    spent = sum(cost(r["usage"], r.get("via") == "batch") for r in rows.values()) + sum(x for r in rows.values() for x in r.get("earlier_usd", []))
    summary = {"model": MODEL, "fields": len(rows), "lessons_asked": sum(len(r["levels"]) for r in rows.values()),
               "fields_passing_checks": len(rows) - len(bad), "fields_failing_checks": bad,
               "tokens": {k: sum(r["usage"].get(k, 0) for r in rows.values()) for k in ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")},
               "estimated_usd": round(spent, 2)}
    fname("summary", "json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    return summary


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["pilot", "submit", "status", "fetch", "retry", "check", "show"])
    ap.add_argument("--levels", default="0,4,5,6,7,8")
    ap.add_argument("--env-file")
    ap.add_argument("--max-usd", type=float, default=30.0)
    ap.add_argument("--pilot-field", default="0712")
    ap.add_argument("--tag", default="", help="a short name for a further run; it is added to the names of the output files")
    ap.add_argument("--with-map", action="store_true", help="also write every empty level for which the curriculum map names learning goals")
    ap.add_argument("--after", help="results file of an earlier run, for example results.jsonl")
    a = ap.parse_args()
    global TAG
    TAG = a.tag
    levels = sorted(int(x) for x in a.levels.split(","))
    boxes, taken = load_boxes(levels, a.with_map, a.after)
    by = {b["field"]: b for b in boxes}
    if a.pilot_field not in by:
        a.pilot_field = sorted(by)[0]
    state_f = fname("batch_state", "json")
    state = json.loads(state_f.read_text()) if state_f.exists() else {}

    if a.cmd == "show":                                       # no key needed: print one request, to read the prompt
        print(SYSTEM[:600], "...\n\n", user_prompt(by[a.pilot_field]))
        print(len(boxes), "requests;", sum(len(b["want"]) for b in boxes), "lessons")
        return
    if a.cmd == "check":                                      # no key needed: re-run the checks on results.jsonl
        print(json.dumps(save_rows(load_rows(), taken), ensure_ascii=False, indent=1))
        return
    c = client(a)
    if a.cmd == "pilot":
        row = direct(c, by[a.pilot_field])
        errs = judge(row, taken)
        per_lesson = cost(row["usage"], True) / max(1, len(row["levels"]))
        n = sum(len(b["want"]) for b in boxes)
        state.update(pilot={"field": a.pilot_field, "errors": errs, "usage": row["usage"], "usd_direct": round(cost(row["usage"], False), 3),
                            "estimated_batch_usd": round(per_lesson * n, 2), "lessons": n})
        state_f.write_text(json.dumps(state, indent=1))
        fname("pilot_output", "json").write_text(row["text"], encoding="utf-8")
        print(json.dumps(state["pilot"], indent=1))
        print("Pilot output saved. PILOT", "PASSED" if not errs else "FAILED the checks")
    elif a.cmd == "submit":
        est = (state.get("pilot") or {}).get("estimated_batch_usd")
        if est is None:
            sys.exit("Run the pilot first.")
        if est > a.max_usd:
            sys.exit(f"Estimated cost ${est} is above the limit ${a.max_usd}. Nothing was sent.")
        if state.get("batch_id"):
            sys.exit(f"A batch was already sent: {state['batch_id']}. Use status or fetch.")
        from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
        from anthropic.types.messages.batch_create_params import Request
        reqs = [Request(custom_id=f"field-{b['field']}", params=MessageCreateParamsNonStreaming(**params(b))) for b in boxes]
        batch = c.messages.batches.create(requests=reqs)
        state.update(batch_id=batch.id, levels=levels, requests=len(reqs))
        state_f.write_text(json.dumps(state, indent=1))
        print("Batch sent:", batch.id, "requests:", len(reqs), "estimated cost: $", est)
    elif a.cmd == "status":
        b = c.messages.batches.retrieve(state["batch_id"])
        print(b.id, b.processing_status, b.request_counts)
    elif a.cmd == "fetch":
        b = c.messages.batches.retrieve(state["batch_id"])
        if b.processing_status != "ended":
            sys.exit(f"Not ended yet: {b.processing_status} {b.request_counts}")
        rows = load_rows()
        for r in c.messages.batches.results(state["batch_id"]):
            field = r.custom_id.split("-", 1)[1]
            if field in rows and rows[field].get("via") == "direct":
                continue                                      # a later retry already replaced it
            if r.result.type == "succeeded":
                m = r.result.message
                rows[field] = {"field": field, "levels": by[field]["want"], "stop_reason": m.stop_reason, "usage": usage_dict(m.usage), "text": text_of(m), "via": "batch"}
            else:
                rows[field] = {"field": field, "levels": by[field]["want"], "stop_reason": r.result.type, "usage": {}, "text": "", "via": "batch"}
        s = save_rows(rows, taken)
        print(json.dumps({k: v for k, v in s.items() if k != "fields_failing_checks"}, indent=1))
        print("Fields failing checks:", sorted(s["fields_failing_checks"]))
    elif a.cmd == "retry":
        rows = load_rows()
        for field in sorted(by):
            row = rows.get(field)
            errs = judge(row, taken) if row else ["no result"]
            if not errs:
                continue
            spent = json.loads(fname("summary", "json").read_text())["estimated_usd"] if fname("summary", "json").exists() else 0
            if spent > a.max_usd:
                sys.exit(f"Stopped: spent about ${spent}, above the limit ${a.max_usd}.")
            refused = row and row["stop_reason"] == "refusal"
            if refused:
                print(field, "was declined by the model; left for manual writing")
                continue
            new = direct(c, by[field], errs if row and row["text"] else None, row["text"] if row and row["text"] and len(row["text"]) < 60000 else None)
            new["earlier_usd"] = (row.get("earlier_usd", []) + [cost(row["usage"], row.get("via") == "batch")]) if row else []
            rows[field] = new
            s = save_rows(rows, taken)
            print(field, "retried:", "passes" if field not in s["fields_failing_checks"] else s["fields_failing_checks"][field][:3])
        s = save_rows(rows, taken)
        print("Fields still failing:", sorted(s["fields_failing_checks"]), "estimated total $", s["estimated_usd"])


if __name__ == "__main__":
    main()
