# Vidya Open: taxonomy of all subjects, levels and languages
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Builds the three axes of the 'everything' grid: field x level x language.

* Fields: UNESCO ISCED-F 2013 (11 broad, 29 narrow, 80 detailed fields).
* Levels: UNESCO ISCED 2011 (levels 0-8, early childhood to doctorate).
* Languages: ISO 639-3 (all ~7,900 codes), via the open `pycountry` package.

The ISCED tables are transcribed from the UNESCO Institute for Statistics publications.
Known-answer gates (11/29/80 fields, 9 levels, >=7,800 languages) run before anything uses them.
"""
from __future__ import annotations

from pathlib import Path

from .provenance import ROOT, write_json

# ---- ISCED-F 2013 (broad -> narrow -> detailed) -------------------------------------
ISCED_F_2013 = {
    "00": ("Generic programmes and qualifications", {
        "001": ("Basic programmes and qualifications", {"0011": "Basic programmes and qualifications"}),
        "002": ("Literacy and numeracy", {"0021": "Literacy and numeracy"}),
        "003": ("Personal skills and development", {"0031": "Personal skills and development"}),
    }),
    "01": ("Education", {
        "011": ("Education", {
            "0111": "Education science",
            "0112": "Training for pre-school teachers",
            "0113": "Teacher training without subject specialisation",
            "0114": "Teacher training with subject specialisation",
        }),
    }),
    "02": ("Arts and humanities", {
        "021": ("Arts", {
            "0211": "Audio-visual techniques and media production",
            "0212": "Fashion, interior and industrial design",
            "0213": "Fine arts",
            "0214": "Handicrafts",
            "0215": "Music and performing arts",
        }),
        "022": ("Humanities (except languages)", {
            "0221": "Religion and theology",
            "0222": "History and archaeology",
            "0223": "Philosophy and ethics",
        }),
        "023": ("Languages", {
            "0231": "Language acquisition",
            "0232": "Literature and linguistics",
        }),
    }),
    "03": ("Social sciences, journalism and information", {
        "031": ("Social and behavioural sciences", {
            "0311": "Economics",
            "0312": "Political sciences and civics",
            "0313": "Psychology",
            "0314": "Sociology and cultural studies",
        }),
        "032": ("Journalism and information", {
            "0321": "Journalism and reporting",
            "0322": "Library, information and archival studies",
        }),
    }),
    "04": ("Business, administration and law", {
        "041": ("Business and administration", {
            "0411": "Accounting and taxation",
            "0412": "Finance, banking and insurance",
            "0413": "Management and administration",
            "0414": "Marketing and advertising",
            "0415": "Secretarial and office work",
            "0416": "Wholesale and retail sales",
            "0417": "Work skills",
        }),
        "042": ("Law", {"0421": "Law"}),
    }),
    "05": ("Natural sciences, mathematics and statistics", {
        "051": ("Biological and related sciences", {"0511": "Biology", "0512": "Biochemistry"}),
        "052": ("Environment", {"0521": "Environmental sciences", "0522": "Natural environments and wildlife"}),
        "053": ("Physical sciences", {"0531": "Chemistry", "0532": "Earth sciences", "0533": "Physics"}),
        "054": ("Mathematics and statistics", {"0541": "Mathematics", "0542": "Statistics"}),
    }),
    "06": ("Information and Communication Technologies (ICTs)", {
        "061": ("Information and Communication Technologies (ICTs)", {
            "0611": "Computer use",
            "0612": "Database and network design and administration",
            "0613": "Software and applications development and analysis",
        }),
    }),
    "07": ("Engineering, manufacturing and construction", {
        "071": ("Engineering and engineering trades", {
            "0711": "Chemical engineering and processes",
            "0712": "Environmental protection technology",
            "0713": "Electricity and energy",
            "0714": "Electronics and automation",
            "0715": "Mechanics and metal trades",
            "0716": "Motor vehicles, ships and aircraft",
        }),
        "072": ("Manufacturing and processing", {
            "0721": "Food processing",
            "0722": "Materials (glass, paper, plastic and wood)",
            "0723": "Textiles (clothes, footwear and leather)",
            "0724": "Mining and extraction",
        }),
        "073": ("Architecture and construction", {
            "0731": "Architecture and town planning",
            "0732": "Building and civil engineering",
        }),
    }),
    "08": ("Agriculture, forestry, fisheries and veterinary", {
        "081": ("Agriculture", {"0811": "Crop and livestock production", "0812": "Horticulture"}),
        "082": ("Forestry", {"0821": "Forestry"}),
        "083": ("Fisheries", {"0831": "Fisheries"}),
        "084": ("Veterinary", {"0841": "Veterinary"}),
    }),
    "09": ("Health and welfare", {
        "091": ("Health", {
            "0911": "Dental studies",
            "0912": "Medicine",
            "0913": "Nursing and midwifery",
            "0914": "Medical diagnostic and treatment technology",
            "0915": "Therapy and rehabilitation",
            "0916": "Pharmacy",
            "0917": "Traditional and complementary medicine and therapy",
        }),
        "092": ("Welfare", {
            "0921": "Care of the elderly and of disabled adults",
            "0922": "Child care and youth services",
            "0923": "Social work and counselling",
        }),
    }),
    "10": ("Services", {
        "101": ("Personal services", {
            "1011": "Domestic services",
            "1012": "Hair and beauty services",
            "1013": "Hotel, restaurants and catering",
            "1014": "Sports",
            "1015": "Travel, tourism and leisure",
        }),
        "102": ("Hygiene and occupational health services", {
            "1021": "Community sanitation",
            "1022": "Occupational health and safety",
        }),
        "103": ("Security services", {
            "1031": "Military and defence",
            "1032": "Protection of persons and property",
        }),
        "104": ("Transport services", {"1041": "Transport services"}),
    }),
}

# ---- ISCED 2011 levels -----------------------------------------------------------------
ISCED_2011_LEVELS = [
    {"level": 0, "name": "Early childhood education", "typical_age": "0-5",
     "sub": ["01 Early childhood educational development (under 3)", "02 Pre-primary education (3+)"]},
    {"level": 1, "name": "Primary education", "typical_age": "5-12"},
    {"level": 2, "name": "Lower secondary education", "typical_age": "11-15"},
    {"level": 3, "name": "Upper secondary education", "typical_age": "14-18"},
    {"level": 4, "name": "Post-secondary non-tertiary education", "typical_age": "17+"},
    {"level": 5, "name": "Short-cycle tertiary education", "typical_age": "18+"},
    {"level": 6, "name": "Bachelor's or equivalent level", "typical_age": "18+"},
    {"level": 7, "name": "Master's or equivalent level", "typical_age": "21+"},
    {"level": 8, "name": "Doctoral or equivalent level", "typical_age": "23+"},
]

# Languages written right-to-left by default (ISO 639-3). Used by the app to flip layout.
RTL_LANGUAGES = {
    "ara", "arb", "ary", "arz", "apc", "acm", "fas", "pes", "prs", "pus", "pbt", "pbu", "pst",
    "urd", "heb", "yid", "snd", "uig", "div", "ckb", "syr", "aii", "bal", "skr", "pnb", "glk",
    "mzn", "lrc", "bqi", "sdh", "haz", "khw", "bsk", "aeb", "ajp", "afb", "ayl", "kas", "brh",
}


def isced_fields_flat() -> list[dict]:
    rows = []
    for b, (bname, narrows) in ISCED_F_2013.items():
        for n, (nname, details) in narrows.items():
            for d, dname in details.items():
                rows.append({"broad": b, "broad_name": bname, "narrow": n, "narrow_name": nname,
                             "detailed": d, "detailed_name": dname})
    return rows


def languages_iso639_3() -> list[dict]:
    import pycountry  # open data (LGPL) shipped with ISO 639-3 tables

    out = []
    for lang in pycountry.languages:
        code = lang.alpha_3
        out.append({
            "code": code,
            "name": lang.name,
            "alpha_2": getattr(lang, "alpha_2", None),
            "scope": {"I": "individual", "M": "macrolanguage", "S": "special"}.get(getattr(lang, "scope", ""), getattr(lang, "scope", None)),
            "type": {"L": "living", "E": "extinct", "A": "ancient", "H": "historical", "C": "constructed", "S": "special"}.get(getattr(lang, "type", ""), getattr(lang, "type", None)),
            "direction": "rtl" if code in RTL_LANGUAGES else "ltr",
        })
    out.sort(key=lambda r: r["code"])
    return out


class GateFailure(RuntimeError):
    pass


def known_answer_gates(fields: list[dict], levels: list[dict], langs: list[dict]) -> dict:
    """Fail loudly if the taxonomy does not match published structural counts."""
    broad = {f["broad"] for f in fields}
    narrow = {f["narrow"] for f in fields}
    checks = {
        "isced_f_broad_is_11": len(broad) == 11,
        "isced_f_narrow_is_29": len(narrow) == 29,
        "isced_f_detailed_is_80": len(fields) == 80,
        "isced_f_codes_nested": all(f["detailed"].startswith(f["narrow"][:3]) and f["narrow"].startswith(f["broad"]) for f in fields),
        "isced_levels_0_to_8": [l["level"] for l in levels] == list(range(9)),
        "iso639_3_at_least_7800": len(langs) >= 7800,
        "iso639_3_codes_unique": len({l["code"] for l in langs}) == len(langs),
        "english_present": any(l["code"] == "eng" for l in langs),
        "dari_pashto_hindi_present": all(any(l["code"] == c for l in langs) for c in ("prs", "pus", "hin")),
        "living_languages_at_least_7000": sum(l["type"] == "living" for l in langs) >= 7000,
    }
    failed = [k for k, ok in checks.items() if not ok]
    if failed:
        raise GateFailure(f"Taxonomy known-answer gates failed: {failed}")
    return checks


def build(out_dir: Path = ROOT / "data" / "taxonomy") -> dict:
    fields = isced_fields_flat()
    langs = languages_iso639_3()
    gates = known_answer_gates(fields, ISCED_2011_LEVELS, langs)
    hashes = {
        "isced_f_2013.json": write_json(out_dir / "isced_f_2013.json", fields),
        "isced_2011_levels.json": write_json(out_dir / "isced_2011_levels.json", ISCED_2011_LEVELS),
        "languages_iso639_3.json": write_json(out_dir / "languages_iso639_3.json", langs),
    }
    summary = {
        "fields_detailed": len(fields), "levels": len(ISCED_2011_LEVELS), "languages": len(langs),
        "living_languages": sum(l["type"] == "living" for l in langs),
        "grid_cells_field_x_level_x_language": len(fields) * len(ISCED_2011_LEVELS) * len(langs),
        "gates": gates, "sha256": hashes,
    }
    write_json(out_dir / "taxonomy_summary.json", summary)
    return summary


if __name__ == "__main__":
    import json
    print(json.dumps(build(), indent=1))
