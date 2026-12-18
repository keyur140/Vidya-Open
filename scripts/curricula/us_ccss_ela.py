# Vidya Open: topic map of the US Common Core State Standards for English Language Arts, in Vidya Open's own words (plan 6e, D37)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""One line per strand and grade (the publisher's own page list): the official strand code with its grade, and a short
description of what that grade works on, in our own words. No standard text is copied. The set of codes is checked against
the publisher's sitemap list. The ISCED-F field is our own nearest choice (language and literature for all strands; history
for RH; natural science for RST)."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NOTICE = "© Copyright 2010. National Governors Association Center for Best Practices and Council of Chief State School Officers. All rights reserved."
ISCED = {"K": 0, "1": 1, "2": 1, "3": 1, "4": 1, "5": 1, "6": 2, "7": 2, "8": 2, "6-8": 2, "9-10": 3, "11-12": 3}
FIELD = {"RL": "0232", "RI": "0232", "RF": "0231", "W": "0231", "SL": "0231", "L": "0231", "RH": "0222", "RST": "0511", "WHST": "0231"}
T = """
RL.K|Listening to stories and, with help, saying who is in the story, where it happens and what happens
RL.1|Retelling a story with its main message; describing characters, places and events; telling stories from information books
RL.2|Saying who, what, where, when, why and how about a story; fables and folk tales and their lesson; how characters answer a problem
RL.3|Answering questions from the text itself; the message of fables, folk tales and myths; character traits and feelings; literal and non-literal words
RL.4|Using details to explain a story; theme; describing a character, setting or event in depth; first-person and third-person narration
RL.5|Quoting a text accurately; theme and summary; comparing characters or events; figurative language; how the narrator's view shapes the story
RL.6|Giving evidence from the text; theme without personal opinion; how a plot unfolds; word meaning and tone; the narrator's point of view
RL.7|Several pieces of evidence; how theme develops; how setting shapes character and plot; rhyme and repetition; contrasting points of view
RL.8|The strongest evidence; theme and its link to character, setting and plot; dialogue and events that move a story; suspense and humour from different viewpoints
RL.9-10|Close reading with strong evidence; development of theme; complex characters; structure, order of events and pacing; works from outside the United States
RL.11-12|Reading with attention to what a text leaves uncertain; two or more themes; the author's choices of structure; satire and irony; major American works and Shakespeare
RI.K|With help, asking and answering questions about an information book; its main topic; the parts of a book
RI.1|Main topic and key details; links between people, events or ideas; headings, contents pages and glossaries
RI.2|Main topic of a text with several paragraphs; links between events or steps; captions, bold print and indexes; the author's purpose
RI.3|Main idea and supporting details; order, and cause and effect; search tools and key words; the reader's own view against the author's
RI.4|Explaining a text with details and examples; main idea and summary; how a text is organised; first-hand and second-hand accounts
RI.5|Quoting accurately; two or more main ideas; comparing how texts are organised; the same event told from several viewpoints
RI.6|Evidence from an information text; central idea and summary; how a person, event or idea is introduced; the author's purpose
RI.7|Several pieces of evidence; two or more central ideas; how people, events and ideas affect each other; how the author sets a view apart from others
RI.8|The strongest evidence; central idea and its supporting ideas; comparisons and analogies; how an author answers opposing views
RI.9-10|Strong evidence; development of a central idea; the order of points in an argument; rhetoric; important historical documents
RI.11-12|Evidence, including where a text is unsure; several central ideas; how well the structure of an argument works; founding documents and legal reasoning
RF.K|Print runs left to right; letters of the alphabet; rhymes and syllables; the sounds of letters; reading common words by sight
RF.1|Features of a sentence; long and short vowel sounds; blending sounds into words; common spelling patterns; reading aloud with accuracy
RF.2|Long and short vowels in one-syllable words; vowel teams; prefixes and suffixes; words with irregular spelling; reading fluently
RF.3|Common prefixes and suffixes; words with several syllables; irregularly spelled words; fluent reading with expression
RF.4|Using letter sounds, syllables and word parts to read unfamiliar long words; fluent reading of prose and poetry
RF.5|Reading unfamiliar words with several syllables in and out of context; fluent reading with accuracy and expression
W.K|Drawing, dictating and writing to give an opinion, tell about a topic, or tell about an event
W.1|Opinion pieces with a reason; short information texts; stories with events in order; adding details after questions from others
W.2|Opinion pieces with reasons and linking words; information texts with facts; stories with details, actions and feelings; revising and editing
W.3|Opinion pieces with organised reasons; information texts with grouped facts; narratives with dialogue; short research projects
W.4|Opinions supported by facts; information texts with headings and precise words; narratives with sensory detail; notes sorted from sources
W.5|Logically ordered opinions; information texts with linked ideas; narratives with pacing; summarising and paraphrasing sources
W.6|Arguments with clear reasons and evidence; explanatory texts; narratives; planning, revising and rewriting; judging whether a source can be trusted
W.7|Arguments that acknowledge other claims; explanatory texts with previews of what follows; narratives; quoting and citing sources in a standard format
W.8|Arguments that set a claim apart from opposing claims; explanatory texts with well-chosen facts; narratives with reflection; using search terms well
W.9-10|Arguments with claims and counterclaims treated fairly; explanatory texts on complex ideas; narratives with several plot lines; sustained research
W.11-12|Arguments that weigh the strengths and limits of claims; explanatory texts where each part builds on the last; narratives; research that joins many sources
SL.K|Taking part in talk with others; taking turns; asking for help; describing familiar people, places and things
SL.1|Following rules for discussion; building on what others say; asking questions to clear up confusion; speaking in full sentences
SL.2|Linking comments to the remarks of others; retelling key ideas from something heard; telling a story with facts and details
SL.3|Coming to discussions prepared; main ideas of something read aloud; reporting on a topic at an understandable pace
SL.4|Carrying out assigned roles in a discussion; paraphrasing what was heard; the reasons a speaker gives; formal and informal English
SL.5|Reviewing key ideas from a discussion; summarising a speaker's points; presenting an opinion with ideas in a logical order
SL.6|Setting goals for a discussion; explaining information shown in different media; separating supported from unsupported claims; presenting clearly
SL.7|Tracking progress towards discussion goals; how media make a topic clearer; judging a speaker's reasoning; presenting with emphasis on main points
SL.8|Discussion with new information from others; the motives behind information; spotting irrelevant evidence; presentations with multimedia
SL.9-10|Well-prepared discussion that moves towards agreement; judging the credibility of sources; a speaker's point of view and use of rhetoric
SL.11-12|Civil, democratic discussion; combining sources in different formats; judging a speaker's stance, premises and word choice; adapting speech to the task
L.K|Printing letters; nouns, verbs and question words; capital letters and end punctuation; sorting words; opposites
L.1|Common, proper and possessive nouns; verb tenses; adjectives and conjunctions; commas in dates and lists; clues to a word's meaning
L.2|Collective nouns; irregular plurals and past tenses; adjectives and adverbs; apostrophes; compound words; using a dictionary
L.3|Parts of speech and their jobs; subject and verb agreement; simple, compound and complex sentences; quotation marks; word families
L.4|Relative pronouns; progressive tenses; modal verbs; prepositional phrases; fixing fragments and run-on sentences; similes, metaphors and idioms
L.5|Conjunctions, prepositions and interjections; perfect tenses; commas; Greek and Latin word parts; proverbs
L.6|Pronoun case and clear pronoun reference; commas, brackets and dashes; varying sentence patterns; personification; connotation
L.7|Phrases and clauses; misplaced modifiers; commas between adjectives; choosing precise, concise words; allusions
L.8|Verbals; active and passive voice; verb moods; ellipsis and dashes; puns and irony
L.9-10|Parallel structure; kinds of phrases and clauses; semicolons and colons; following a style guide; euphemism and oxymoron
L.11-12|Usage as a matter of convention that changes over time; hyphens; varying syntax for effect; hyperbole and paradox; shades of meaning
RH.6-8|Reading history sources: evidence from primary and secondary sources; steps in a process; fact, opinion and reasoned judgement; charts, maps and photographs
RH.9-10|Reading history sources: the date and origin of information; cause and earlier events; comparing how authors treat the same topic
RH.11-12|Reading history sources: insight from details; judging explanations of events; weighing authors' differing views; combining sources into one account
RST.6-8|Reading science and technical texts: following a multi-step procedure; symbols and key terms; text compared with diagrams, models or tables
RST.9-10|Reading science and technical texts: central ideas of a complex process; relationships between key terms; turning words into tables or charts and back
RST.11-12|Reading science and technical texts: complex procedures; checking data and conclusions against other sources; combining information from several formats
WHST.6-8|Writing in history, science and technical subjects: arguments on subject content; explanatory texts and accounts of procedures; short research projects
WHST.9-10|Writing in history, science and technical subjects: precise claims with evidence; explanatory texts with subject vocabulary; sustained research with citations
WHST.11-12|Writing in history, science and technical subjects: arguments that weigh claims and counterclaims; complex explanations; research that joins many sources
"""


def main() -> None:
    rows = []
    for n, line in enumerate(T.strip().splitlines(), 1):
        code, topic = line.split("|")
        strand, g = code.split(".", 1)
        rows.append({"order": n, "code": code, "grade": g, "isced_level": ISCED[g], "field": FIELD[strand], "topic": topic})
    sm = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    if sm and sm.exists():                                   # check the code list against the publisher's sitemap
        official = set()
        for strand, g in re.findall(r"/ELA-Literacy/([A-Z]+)/([0-9K-]+)/?<", sm.read_text(encoding="utf-8")):
            if strand != "CCRA":
                official.add(f"{strand}.{g}")
        mine = {r["code"] for r in rows}
        print("strand-grade pages in sitemap:", len(official), "in map:", len(mine), "missing:", sorted(official - mine), "extra:", sorted(mine - official))
        assert official == mine
    out = {"curriculum": "USA: Common Core State Standards for English Language Arts and Literacy", "country": "US",
           "publisher": "NGA Center for Best Practices and CCSSO",
           "licence": "Common Core public licence (purpose-limited); official strand codes used, topic descriptions are Vidya Open's own words, no standard text copied",
           "required_notice": NOTICE,
           "source_document": {"url": "https://learning.ccsso.org/wp-content/uploads/2022/11/ADA-Compliant-ELA-Standards.pdf",
                               "sha256": "789ceff56b51d4f60aa93cfa840e2c695fd8d54309cda0484c3b1c4611f32724", "retrieved_utc": "2026-12-18T00:26Z"},
           "code_list_checked_against": "https://www.thecorestandards.org/sitemap.xml (2026-12-18)", "status": "exploratory (plan 6e, E4)",
           "written_by": "AI assistant (Claude, by Anthropic) under the project lead's direction; not yet reviewed by a teacher",
           "topics": rows}
    (ROOT / "data" / "curricula" / "us_ccss_ela.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(rows), "topics written")


if __name__ == "__main__":
    main()
