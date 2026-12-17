# D63: where the blank goes in a translated gap sentence.
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X. Conducted independently; not an official Brunel University London project.
from vidya.translate import gap_hit


def blank(ans_t, fact_t, ans_en="", fact_en="", prompt_en=""):
    m = gap_hit(ans_t, fact_t, ans_en, fact_en, prompt_en)
    return None if m is None else fact_t[:m.start()] + "_____" + fact_t[m.end():]


def test_short_answer_never_inside_a_word():
    assert blank("c", "Les oranges sont une bonne source de vitamine C.") == "Les oranges sont une bonne source de vitamine _____."
    assert blank("c", "Machungwa ni chanzo kizuri cha vitamini C.") == "Machungwa ni chanzo kizuri cha vitamini _____."
    assert blank("حي", "النباتات والحيوانات كائنات حية.") is None          # no safe place: the exercise is left out


def test_whole_word_preferred():
    assert blank("un", "Dans une mesure à 4/4, une noire dure un temps.") == "Dans une mesure à 4/4, une noire dure _____ temps."
    assert blank("ضرب", "په موسیقۍ کې ثابت ضربان ته ضرب ویل کېږي.") == "په موسیقۍ کې ثابت ضربان ته _____ ویل کېږي."


def test_same_place_as_english_blank():
    en_fact = "A plan for what will be taught in one lesson is a lesson plan."
    en_prompt = "Fill the gap: A plan for what will be taught in one lesson is a lesson _____."
    assert blank("योजना", "एक पाठ में क्या पढ़ाया जाएगा, इसकी योजना पाठ योजना है।", "plan", en_fact, en_prompt) == "एक पाठ में क्या पढ़ाया जाएगा, इसकी योजना पाठ _____ है।"


def test_attached_endings_and_scripts_without_spaces_still_work():
    assert blank("бит", "Одна двоичная цифра называется битом.") == "Одна двоичная цифра называется _____ом."
    assert blank("C", "橙子是维生素C的良好来源。") == "橙子是维生素_____的良好来源。"
    assert blank("20", "እጆችህን ቢያንስ ለ20 ሰከንድ መፈተግ ይኖርብሃል።") == "እጆችህን ቢያንስ ለ_____ ሰከንድ መፈተግ ይኖርብሃል።"
