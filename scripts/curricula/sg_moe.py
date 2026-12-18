# Vidya Open: topic order of two Singapore MOE syllabuses, in Vidya Open's own words (plan 6e, decision D37)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""The Ministry of Education, Singapore, reserves all rights in its syllabuses. So this file holds the ORDER of topics only
(year, topic), described in our own words. No syllabus text, table or code is copied (D37)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MATHS = """
Sec 1|2|0541|Prime numbers and prime factors; highest common factor and lowest common multiple; squares, cubes and their roots
Sec 1|2|0541|Negative numbers, integers, rational and real numbers; ordering on the number line; rounding and estimating
Sec 1|2|0541|Ratios in simplest form and ratio problems
Sec 1|2|0541|Percentages: one quantity as a percentage of another, percentage change, reverse percentages
Sec 1|2|0541|Rate and speed; average speed; converting units of speed
Sec 1|2|0541|Letters for numbers; evaluating and simplifying linear expressions; the nth term of a pattern
Sec 1|2|0541|Coordinates; linear functions and their graphs; gradient of a straight line
Sec 1|2|0541|Linear equations in one unknown, including simple fraction equations; forming equations from problems
Sec 1|2|0541|Types of angles; angles with parallel lines; properties of triangles, quadrilaterals and regular polygons; angle sum of a polygon; constructions
Sec 1|2|0541|Area of parallelograms and trapeziums; volume and surface area of prisms and cylinders
Sec 1|2|0542|Collecting data; tables, bar graphs, pictograms, line graphs and pie charts; misleading diagrams
Sec 2|2|0541|Map scales; direct and inverse proportion
Sec 2|2|0541|Expanding brackets; changing the subject of a formula; factorising quadratic expressions; algebraic fractions
Sec 2|2|0541|Quadratic functions and their graphs: turning points and symmetry
Sec 2|2|0541|Simple inequalities; simultaneous linear equations; quadratic equations solved by factorising
Sec 2|2|0541|Congruent and similar figures; enlargement and reduction
Sec 2|2|0541|Pythagoras' theorem; sine, cosine and tangent in right-angled triangles
Sec 2|2|0541|Volume and surface area of pyramids, cones and spheres
Sec 2|2|0542|Dot diagrams, histograms, stem-and-leaf diagrams; mean, median and mode; mean of grouped data
Sec 2|2|0542|Probability of single events
Sec 3/4|3|0541|Standard form; positive, negative, zero and fractional indices; laws of indices
Sec 3/4|3|0541|Sketching quadratic graphs; graphs of power and exponential functions; gradient of a curve from a tangent
Sec 3/4|3|0541|Quadratic equations by formula, completing the square and graphs; fraction equations; linear inequalities
Sec 3/4|3|0541|Sets: union, intersection, complement, subsets and Venn diagrams
Sec 3/4|3|0541|Matrices: showing data, multiplying by a number, adding, subtracting and multiplying matrices
Sec 3/4|3|0541|Scale drawings; perpendicular and angle bisectors; tests for congruent and similar triangles; area and volume ratios of similar shapes
Sec 3/4|3|0541|Circle properties: chords, tangents and angle properties
Sec 3/4|3|0541|Sine and cosine of obtuse angles; sine rule and cosine rule; area of a triangle; bearings and problems in three dimensions
Sec 3/4|3|0541|Arc length, sector area and segment area; radians
Sec 3/4|3|0541|Coordinate geometry: gradient, length of a line segment, equation of a straight line
Sec 3/4|3|0541|Vectors in two dimensions: column vectors, magnitude, adding, subtracting and multiplying by a number
Sec 3/4|3|0542|Quartiles and percentiles; range, interquartile range and standard deviation; cumulative frequency and box-and-whisker plots
Sec 3/4|3|0542|Probability of combined events; possibility and tree diagrams; adding and multiplying probabilities
"""
SCIENCE = """
P3|1|0511|Living and non-living things; sorting living things into groups
P3|1|0531|Materials and their properties
P3|1|0511|Life cycles of plants and animals
P3|1|0533|Magnets and what they do
P4|1|0531|Matter: solids, liquids and gases
P4|1|0511|The human digestive system
P4|1|0511|Parts of a plant and what each part does
P4|1|0533|Light: sources, shadows and seeing
P4|1|0533|Heat and temperature; how heat moves
P5|1|0511|Reproduction in plants and animals
P5|1|0532|Water: changes of state and the water cycle
P5|1|0511|The human respiratory and circulatory systems
P5|1|0511|How plants transport water and food
P5|1|0533|Electrical circuits and conductors
P6|1|0533|Forces: friction, gravity and the force of a spring
P6|1|0521|Living things and their environment: food chains, food webs, adaptations and human impact
P6|1|0511|Photosynthesis and energy from the Sun
P6|1|0533|Forms of energy and energy conversion
"""


def rows(block: str) -> list[dict]:
    out = []
    for n, line in enumerate(block.strip().splitlines(), 1):
        year, lv, field, topic = line.split("|")
        out.append({"order": n, "grade": year, "isced_level": int(lv), "field": field, "topic": topic})
    return out


def main() -> None:
    common = {"country": "SG", "publisher": "Ministry of Education, Singapore",
              "licence": "All rights reserved by MOE. Only the order of topics is used, described in Vidya Open's own words; no text, table or code is copied (D37).",
              "status": "exploratory (plan 6e, E4)",
              "written_by": "AI assistant (Claude, by Anthropic) under the project lead's direction; not yet reviewed by a teacher"}
    docs = {"sg_moe_secondary_maths": ("Singapore: G3 Mathematics, Secondary 1 to 4 (2020 syllabus)", MATHS,
                                       "https://www.moe.gov.sg/media/files/secondary/fsbb/syllabus/d415c25d-cf29-4b05-83da-9713f38edd14.pdf",
                                       "38a5069a9b33b28a4a1bfcb1552e7f811e3609d7a15cb31975ecb1eaa80bc13f"),
            "sg_moe_primary_science": ("Singapore: Primary Science, Primary 3 to 6 (2023 syllabus)", SCIENCE,
                                       "https://www.moe.gov.sg/media/files/primary/syllabus/ba3562d3-5b31-4459-8693-45cde7b97273.pdf",
                                       "0556023ceb55fe80de75ae044011b8c77ea7ea494a1873d2b224a9b2b8083ab0")}
    for key, (name, block, url, sha) in docs.items():
        out = {"curriculum": name, **common, "source_document": {"url": url, "sha256": sha, "retrieved_utc": "2026-12-18T00:50Z"}, "topics": rows(block)}
        (ROOT / "data" / "curricula" / f"{key}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
        print(key, len(out["topics"]), "topics")


if __name__ == "__main__":
    main()
