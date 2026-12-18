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


LOWER_SEC_SCIENCE = """
Sec 1-2|2|0511|How scientists work: asking questions, testing fairly, using evidence, and science in society
Sec 1-2|2|0531|Telling materials apart by physical properties such as density, strength and how well they conduct
Sec 1-2|2|0531|Elements, compounds and mixtures; solutions and suspensions
Sec 1-2|2|0531|Separating mixtures: filtering, evaporating, distilling and chromatography
Sec 1-2|2|0533|Light as rays: reflection, refraction and the colours in white light
Sec 1-2|2|0511|Cells as the basic unit of life: parts of plant and animal cells and what they do
Sec 1-2|2|0531|The particle model of matter: solids, liquids, gases and changes of state
Sec 1-2|2|0531|Atoms and molecules: protons, neutrons, electrons and simple chemical formulas
Sec 1-2|2|0533|Forces, pressure, work and the transfer of energy
Sec 1-2|2|0533|Heat: conduction, convection, radiation, and expansion and contraction
Sec 1-2|2|0531|Chemical changes: combustion, oxidation, acids and alkalis, word equations
Sec 1-2|2|0521|Ecosystems: food chains and webs, energy flow, and how living things depend on each other and their surroundings
Sec 1-2|2|0713|Electrical systems: current, voltage, resistance, series and parallel circuits, and using electricity safely
Sec 1-2|2|0511|The human digestive system: organs, enzymes and how food is broken down and absorbed
Sec 1-2|2|0511|Transport in living things: diffusion and osmosis, the blood system, and water and food transport in plants
Sec 1-2|2|0511|Human reproduction: the reproductive systems, puberty, fertilisation, and preventing infections
"""
GEOGRAPHY = """
Sec 1|2|0532|Water as a resource: where it is found, the water cycle, shortage and pollution, and managing supply
Sec 1|2|0521|Tropical rainforests and mangroves: where they grow, how they are used, their loss, and protecting them
Sec 2|2|0731|Housing in cities: shortage, informal settlements, and building homes that last
Sec 2|2|1041|Transport systems in cities: types, congestion, and planning movement that harms the environment less
"""
HISTORY = """
Sec 1|2|0222|Singapore before 1819: an early trading port and its links with the region and the wider world
Sec 1|2|0222|Singapore as a port city under British rule, 1819 to 1942: trade, migrants and daily life
Sec 2|2|0222|The Japanese occupation and the road to independence, 1942 to 1965
Sec 2|2|0222|The first years as an independent state, 1965 to the late 1970s: defence, jobs and housing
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
                                       "0556023ceb55fe80de75ae044011b8c77ea7ea494a1873d2b224a9b2b8083ab0"),
            "sg_moe_lower_secondary_science": ("Singapore: G2/G3 Lower Secondary Science, Secondary 1 and 2 (2023 syllabus)", LOWER_SEC_SCIENCE,
                                               "https://www.moe.gov.sg/media/files/secondary/syllabuses/science/b6d63789-2ad0-4630-b847-42fd380ec404.pdf",
                                               "dfaf177b1407371002a3b00633c04f09d873376f8b20170b437008cc70871106"),
            "sg_moe_lower_secondary_geography": ("Singapore: G2/G3 Lower Secondary Geography, Secondary 1 and 2 (2021 syllabus)", GEOGRAPHY,
                                                 "https://www.moe.gov.sg/media/files/secondary/syllabuses/humanities/f13ae16c-4ed8-4463-b105-fb4866ca44b8.pdf",
                                                 "4d79fd34fc4fff2bad40073264400de64675b3fae25c6e387a20d33f76edee96"),
            "sg_moe_lower_secondary_history": ("Singapore: G2/G3 Lower Secondary History, Secondary 1 and 2 (2021 syllabus)", HISTORY,
                                               "https://www.moe.gov.sg/media/files/secondary/fsbb/syllabus/c6f88ba0-afed-42dd-a2e7-6141993955e4.pdf",
                                               "d95b28805dc89513902457bfc699c235cd2198d66a0b277c45cd1347fd3a50af")}
    for key, (name, block, url, sha) in docs.items():
        out = {"curriculum": name, **common, "source_document": {"url": url, "sha256": sha, "retrieved_utc": "2026-12-18T00:50Z"}, "topics": rows(block)}
        (ROOT / "data" / "curricula" / f"{key}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
        print(key, len(out["topics"]), "topics")


if __name__ == "__main__":
    main()
