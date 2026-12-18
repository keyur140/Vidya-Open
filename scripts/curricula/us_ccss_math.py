# Vidya Open: topic map of the US Common Core State Standards for Mathematics, in Vidya Open's own words (plan 6e, decision D37)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""One line per cluster: the official cluster code and a short description of the topic in our own words.
No standard text is copied. The set of codes is checked against the publisher's own sitemap list."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NOTICE = "© Copyright 2010. National Governors Association Center for Best Practices and Council of Chief State School Officers. All rights reserved."
T = """
K.CC.A|Saying the numbers in order to 100 and writing the numbers 0 to 20
K.CC.B|Counting things to find how many
K.CC.C|Saying which of two groups or numbers is bigger
K.OA.A|First adding and taking away with numbers up to 10
K.NBT.A|The numbers 11 to 19 as ten and some more ones
K.MD.A|Describing and comparing length, weight and size
K.MD.B|Sorting things into groups and counting each group
K.G.A|Naming flat and solid shapes and saying where they are
K.G.B|Comparing, drawing and building shapes
1.OA.A|Word problems with adding and subtracting up to 20
1.OA.B|How adding and subtracting are linked; changing the order when adding
1.OA.C|Adding and subtracting within 20
1.OA.D|The equals sign and finding a missing number
1.NBT.A|Counting, reading and writing numbers to 120
1.NBT.B|Tens and ones in two-digit numbers; comparing them
1.NBT.C|Adding and subtracting within 100 using tens and ones
1.MD.A|Ordering lengths and measuring with equal units
1.MD.B|Telling the time in hours and half-hours
1.MD.C|Sorting data into up to three groups and reading it
1.G.A|Properties of shapes; halves and quarters of a shape
2.OA.A|One-step and two-step word problems within 100
2.OA.B|Quick recall of adding and subtracting within 20
2.OA.C|Odd and even numbers; equal groups and arrays as a start to multiplying
2.NBT.A|Hundreds, tens and ones; counting and comparing numbers to 1000
2.NBT.B|Adding and subtracting within 1000
2.MD.A|Measuring and estimating lengths in standard units
2.MD.B|Adding and subtracting lengths; the number line
2.MD.C|Telling the time to five minutes; counting money
2.MD.D|Picture graphs, bar graphs and line plots
2.G.A|Drawing shapes; splitting shapes into halves, thirds and quarters
3.OA.A|What multiplying and dividing mean; word problems within 100
3.OA.B|Properties of multiplication and its link to division
3.OA.C|Times tables and division facts within 100
3.OA.D|Two-step problems with all four operations; number patterns
3.NBT.A|Rounding to the nearest 10 or 100; adding and subtracting within 1000
3.NF.A|Fractions as numbers: unit fractions, the number line, equal fractions, comparing
3.MD.A|Time to the minute; measuring liquid volume and mass
3.MD.B|Scaled picture graphs and bar graphs; line plots with halves and quarters
3.MD.C|Area: counting unit squares and multiplying side lengths
3.MD.D|Perimeter of polygons
3.G.A|Sorting shapes by their properties; equal parts of a shape as unit fractions
4.OA.A|Multi-step word problems; comparing by multiplying
4.OA.B|Factors, multiples, prime and composite numbers
4.OA.C|Making and describing number and shape patterns
4.NBT.A|Place value in large whole numbers; comparing and rounding
4.NBT.B|Written methods for the four operations with larger whole numbers
4.NF.A|Equivalent fractions and ordering fractions
4.NF.B|Adding and subtracting fractions with the same denominator; a fraction times a whole number
4.NF.C|Tenths and hundredths as decimals; comparing decimals
4.MD.A|Changing bigger units to smaller units; area and perimeter of rectangles
4.MD.B|Line plots with fractions of a unit
4.MD.C|Angles: what they are, measuring and drawing them
4.G.A|Lines, angles, classifying shapes, lines of symmetry
5.OA.A|Writing and reading number expressions with brackets
5.OA.B|Two number patterns and how they are related
5.NBT.A|Place value with decimals to thousandths; powers of 10; rounding decimals
5.NBT.B|Operations with large whole numbers and with decimals to hundredths
5.NF.A|Adding and subtracting fractions with different denominators
5.NF.B|Multiplying fractions; dividing with unit fractions
5.MD.A|Converting between units in the same system
5.MD.B|Line plots with fractions used to solve problems
5.MD.C|Volume: unit cubes and the volume of a cuboid
5.G.A|Plotting points on a coordinate grid (first quadrant)
5.G.B|Classifying flat shapes into groups by their properties
6.RP.A|Ratios, unit rates and percentages
6.NS.A|Dividing a fraction by a fraction
6.NS.B|Fluent long division and decimal arithmetic; common factors and multiples
6.NS.C|Negative numbers, the number line, absolute value, four quadrants
6.EE.A|Powers and algebraic expressions; equivalent expressions
6.EE.B|One-step equations and inequalities with one unknown
6.EE.C|Dependent and independent variables in tables, graphs and equations
6.G.A|Area of triangles and polygons; nets and surface area; volume with fraction sides
6.SP.A|What a statistical question is; centre, spread and shape of data
6.SP.B|Dot plots, histograms, box plots; mean, median and measures of spread
7.RP.A|Proportional relationships, the constant of proportionality, percentage problems
7.NS.A|The four operations with positive and negative rational numbers
7.EE.A|Expanding, factorising and simplifying linear expressions
7.EE.B|Multi-step problems; two-step equations and inequalities
7.G.A|Scale drawings; drawing triangles from given conditions; slicing solids
7.G.B|Circle area and circumference; angle facts; area, surface area and volume
7.SP.A|Random samples and what they tell us about a population
7.SP.B|Comparing two populations informally
7.SP.C|Probability of simple and compound events; probability models
8.NS.A|Irrational numbers and estimating them with rational numbers
8.EE.A|Integer powers, square and cube roots, scientific notation
8.EE.B|Proportional relationships, slope and the equation of a line
8.EE.C|Linear equations in one unknown; pairs of simultaneous linear equations
8.F.A|What a function is; comparing functions; linear and non-linear functions
8.F.B|Using functions to model how two quantities are related
8.G.A|Rotations, reflections, translations, enlargements; congruence and similarity; angles in triangles and parallel lines
8.G.B|Pythagoras' theorem and its uses
8.G.C|Volume of cylinders, cones and spheres
8.SP.A|Scatter plots, lines of best fit and two-way tables
HSN-RN.A|Powers with fraction exponents
HSN-RN.B|Sums and products of rational and irrational numbers
HSN-Q.A|Units, quantities and suitable accuracy in problem solving
HSN-CN.A|Arithmetic with complex numbers
HSN-CN.B|Complex numbers on the complex plane, rectangular and polar form
HSN-CN.C|Complex solutions of quadratic equations; polynomial identities with complex numbers
HSN-VM.A|Vectors: magnitude, direction and components
HSN-VM.B|Adding and subtracting vectors; multiplying a vector by a number
HSN-VM.C|Matrices: operations, determinants, inverses and uses
HSA-SSE.A|Reading the structure of algebraic expressions
HSA-SSE.B|Rewriting expressions: factorising, completing the square, geometric series
HSA-APR.A|Adding, subtracting and multiplying polynomials
HSA-APR.B|Zeros and factors of polynomials; the remainder theorem
HSA-APR.C|Polynomial identities and the binomial theorem
HSA-APR.D|Rewriting and operating with rational expressions
HSA-CED.A|Writing equations and inequalities that describe a situation
HSA-REI.A|Explaining each step in solving an equation; rational and radical equations
HSA-REI.B|Linear equations and inequalities; quadratic equations in one unknown
HSA-REI.C|Systems of equations, including with matrices
HSA-REI.D|Solving equations and inequalities with graphs
HSF-IF.A|Functions, domain and range, function notation, sequences as functions
HSF-IF.B|Reading key features of functions in context; average rate of change
HSF-IF.C|Graphing and comparing functions given in different forms
HSF-BF.A|Building a function for a relationship; arithmetic and geometric sequences
HSF-BF.B|Transforming graphs; inverse functions; logarithms as inverses
HSF-LE.A|Linear, quadratic and exponential models compared; solving exponential equations
HSF-LE.B|What the parameters of a linear or exponential function mean in context
HSF-TF.A|Radians, the unit circle and trigonometric functions for all angles
HSF-TF.B|Modelling periodic behaviour; inverse trigonometric functions
HSF-TF.C|Trigonometric identities
HSG-CO.A|Transformations in the plane and precise definitions
HSG-CO.B|Congruence explained by rigid motions; triangle congruence
HSG-CO.C|Proving theorems about lines, angles, triangles and parallelograms
HSG-CO.D|Geometric constructions with compass and straight edge
HSG-SRT.A|Similarity explained by enlargements
HSG-SRT.B|Proving theorems with similar triangles
HSG-SRT.C|Trigonometric ratios in right-angled triangles
HSG-SRT.D|Sine rule, cosine rule and the area of a general triangle
HSG-C.A|Circle theorems: angles, radii, chords, tangents
HSG-C.B|Arc length and area of a sector; radians
HSG-GPE.A|Equations of circles, parabolas, ellipses and hyperbolas
HSG-GPE.B|Coordinate proofs; slopes of parallel and perpendicular lines; distances
HSG-GMD.A|Volume formulas for cylinders, pyramids, cones and spheres, with reasons
HSG-GMD.B|Cross-sections of solids and solids made by rotation
HSG-MG.A|Using geometry to model real objects, density and design problems
HSS-ID.A|Describing one-variable data: plots, centre, spread, the normal distribution
HSS-ID.B|Two-variable data: two-way tables, scatter plots and fitted functions
HSS-ID.C|Slope, intercept and correlation of a linear model; correlation is not causation
HSS-IC.A|Random processes and what statistics can say about a population
HSS-IC.B|Surveys, experiments and observational studies; margin of error; significance by simulation
HSS-CP.A|Independence and conditional probability
HSS-CP.B|Addition and multiplication rules; permutations and combinations
HSS-MD.A|Random variables and expected value
HSS-MD.B|Using probability to judge decisions
"""
ISCED = {"K": 0, "1": 1, "2": 1, "3": 1, "4": 1, "5": 1, "6": 2, "7": 2, "8": 2}


def main() -> None:
    import re
    rows = []
    for line in T.strip().splitlines():
        code, topic = line.split("|")
        g = code.split(".")[0].split("-")[0]
        rows.append({"code": code, "grade": "HS" if g.startswith("HS") else g, "isced_level": ISCED.get(g, 3), "field": "0542" if ".SP." in code or code.startswith("HSS") else "0541", "topic": topic})
    sm = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    if sm and sm.exists():                                   # check the code list against the publisher's sitemap
        urls = re.findall(r"<loc>([^<]+)</loc>", sm.read_text(encoding="utf-8"))
        official = set()
        for u in urls:
            p = u.split("/Math/Content/")[1].strip("/").split("/") if "/Math/Content/" in u else []
            if len(p) >= 4:
                official.add(f"{p[0]}-{p[1]}.{p[2]}" if p[0].startswith("HS") else f"{p[0]}.{p[1]}.{p[2]}")
        mine = {r["code"] for r in rows}
        print("clusters in sitemap:", len(official), "in map:", len(mine), "missing:", sorted(official - mine), "extra:", sorted(mine - official))
        assert official == mine
    out = {"curriculum": "USA: Common Core State Standards for Mathematics", "country": "US", "publisher": "NGA Center for Best Practices and CCSSO",
           "licence": "Common Core public licence (purpose-limited); official codes used, topic descriptions are Vidya Open's own words, no standard text copied",
           "required_notice": NOTICE,
           "source_document": {"url": "https://learning.ccsso.org/wp-content/uploads/2022/11/ADA-Compliant-Math-Standards.pdf",
                               "sha256": "1dc360aa21390c2860c939f731b693295ee1537cbb2b2e3be2ccd06dcb06898c", "retrieved_utc": "2026-12-18T00:25Z"},
           "code_list_checked_against": "https://www.thecorestandards.org/sitemap.xml (2026-12-18)", "status": "exploratory (plan 6e, E4)",
           "written_by": "AI assistant (Claude, by Anthropic) under the project lead's direction; not yet reviewed by a teacher",
           "topics": rows}
    (ROOT / "data" / "curricula" / "us_ccss_math.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(rows), "topics written")


if __name__ == "__main__":
    main()
