# Vidya Open: OpenAlex research topics as a topic map for ISCED level 8 (plan 6e, decision D69)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Source: OpenAlex topics (https://api.openalex.org/topics), CC0. About 4,500 research topics, each with a subfield,
field and domain (Scopus ASJC-based). They name open research areas, which is what an ISCED level 8 lesson teaches.

Rule (fixed before linking): one topic per OpenAlex topic, ISCED level 8. Field: the ISCED-F detailed field named for the
topic's OpenAlex subfield in SUB below; a subfield not named there takes the default of its OpenAlex field (FIELD).
Topic text = display name + keywords (the OpenAlex description is machine-written and not used).

Usage: python3 scripts/curricula/openalex_topics.py   (reads data/_cache/curricula_src/openalex/topics.json)
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "data" / "_cache" / "curricula_src" / "openalex" / "topics.json"
OUT = ROOT / "data" / "curricula" / "openalex_topics.json"
FIELD = {"Agricultural and Biological Sciences": "0511", "Arts and Humanities": "0222", "Biochemistry, Genetics and Molecular Biology": "0512",
         "Business, Management and Accounting": "0413", "Chemical Engineering": "0711", "Chemistry": "0531", "Computer Science": "0613",
         "Decision Sciences": "0413", "Dentistry": "0911", "Earth and Planetary Sciences": "0532", "Economics, Econometrics and Finance": "0311",
         "Energy": "0713", "Engineering": "0715", "Environmental Science": "0521", "Health Professions": "0915", "Immunology and Microbiology": "0512",
         "Materials Science": "0722", "Mathematics": "0541", "Medicine": "0912", "Neuroscience": "0511", "Nursing": "0913",
         "Pharmacology, Toxicology and Pharmaceutics": "0916", "Physics and Astronomy": "0533", "Psychology": "0313", "Social Sciences": "0314",
         "Veterinary": "0841"}
SUB = {"Agronomy and Crop Science": "0811", "Animal Science and Zoology": "0511", "Aquatic Science": "0831", "Food Science": "0721",
       "Forestry": "0821", "Horticulture": "0812", "Soil Science": "0811", "Archeology (arts and humanities)": "0222", "History": "0222",
       "Classics": "0222", "Conservation": "0222", "Museology": "0322", "History and Philosophy of Science": "0223", "Philosophy": "0223",
       "Language and Linguistics": "0232", "Literature and Literary Theory": "0232", "Music": "0215", "Religious studies": "0221",
       "Visual Arts and Performing Arts": "0213", "Accounting": "0411", "Marketing": "0414", "Tourism, Leisure and Hospitality Management": "1015",
       "Management Information Systems": "0612", "Industrial relations": "0413", "Statistics, Probability and Uncertainty": "0542",
       "Finance": "0412", "Computer Networks and Communications": "0612", "Information Systems": "0612", "Hardware and Architecture": "0714",
       "Signal Processing": "0714", "Atmospheric Science": "0532", "Renewable Energy, Sustainability and the Environment": "0713",
       "Architecture": "0731", "Building and Construction": "0732", "Civil and Structural Engineering": "0732", "Aerospace Engineering": "0716",
       "Automotive Engineering": "0716", "Ocean Engineering": "0716", "Electrical and Electronic Engineering": "0714",
       "Control and Systems Engineering": "0714", "Biomedical Engineering": "0914", "Media Technology": "0211",
       "Safety, Risk, Reliability and Quality": "1022", "Industrial and Manufacturing Engineering": "0715",
       "Environmental Engineering": "0712", "Pollution": "0712", "Waste Management and Disposal": "0712", "Water Science and Technology": "0712",
       "Ecology": "0522", "Nature and Landscape Conservation": "0522", "Health, Toxicology and Mutagenesis": "0521",
       "Pharmacy": "0916", "Medical Laboratory Technology": "0914", "Health Information Management": "0322", "Emergency Medical Services": "0912",
       "Complementary and Manual Therapy": "0917", "Complementary and alternative medicine": "0917", "Radiology, Nuclear Medicine and Imaging": "0914",
       "Geriatrics and Gerontology": "0921", "Pediatrics, Perinatology and Child Health": "0912", "Obstetrics and Gynecology": "0913",
       "Public Health, Environmental and Occupational Health": "0912", "Rehabilitation": "0915", "Pharmacology (medical)": "0916",
       "Nutrition and Dietetics": "0915", "Applied Microbiology and Biotechnology": "0512", "Microbiology": "0511", "Parasitology": "0511",
       "Ecology, Evolution, Behavior and Systematics": "0511", "Insect Science": "0511", "Plant Science": "0511",
       "Biophysics": "0512", "Geography, Planning and Development": "0731", "Urban Studies": "0731", "Law": "0421",
       "Political Science and International Relations": "0312", "Sociology and Political Science": "0314", "Public Administration": "0413",
       "Communication": "0321", "Library and Information Sciences": "0322", "Education": "0111", "Linguistics and Language": "0232",
       "Transportation": "1041", "Safety Research": "1022", "Human Factors and Ergonomics": "1022", "Demography": "0314",
       "Anthropology": "0314", "Cultural Studies": "0314", "Gender Studies": "0314", "Development": "0311", "Archeology": "0222",
       "Health": "0912", "Developmental and Educational Psychology": "0313", "Computational Theory and Mathematics": "0541",
       "Theoretical Computer Science": "0541", "Statistics and Probability": "0542", "Management Science and Operations Research": "0413",
       "Information Systems and Management": "0612", "Fuel Technology": "0711", "Catalysis": "0711"}


def main() -> None:
    raw = json.loads(SRC.read_text(encoding="utf-8"))
    topics = []
    for t in raw:
        kw = [k["display_name"] for k in (t.get("keywords") or [])][:10]
        sub, fld = t["subfield"]["display_name"], t["field"]["display_name"]
        field = SUB.get(sub, FIELD[fld])
        if sub == "Public Health, Environmental and Occupational Health":   # one OpenAlex subfield, three ISCED fields
            name = t["display_name"] + " " + " ".join(kw)
            if re.search(r"(?i)occupational|workplace|work-related|worker|ergonom|industrial hygiene", name):
                field = "1022"
            elif re.search(r"(?i)sanitation|drinking water|water supply|wastewater|waste management|solid waste", name):
                field = "1021"
        topics.append({"code": t["id"].rsplit("/", 1)[-1], "isced_level": 8, "field": field,
                       "openalex_subfield": sub, "label": t["display_name"],
                       "topic": t["display_name"] + ". " + "; ".join(kw)})
    out = {"curriculum": "OpenAlex research topics (level 8)", "country": "world", "publisher": "OurResearch (OpenAlex)", "licence": "CC0 1.0",
           "source_document": {"api": "https://api.openalex.org/topics", "retrieved_utc": "2026-12-18", "topics": len(raw)},
           "rule": __doc__.split("Rule (fixed before linking): ")[1].split("\n\nUsage")[0].replace("\n", " "),
           "status": "exploratory (plan 6e, E4)", "written_by": "machine-extracted names and keywords (CC0)",
           "topics_by_field": dict(sorted(Counter(t["field"] for t in topics).items())), "topics": topics}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(topics), "topics in", len(out["topics_by_field"]), "fields")


if __name__ == "__main__":
    main()
