# Vidya Open: topic order of four NCERT (India) higher secondary syllabuses, in Vidya Open's own words (plan 6e, decision D37)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""NCERT keeps the copyright in its syllabuses and textbooks and does not allow republication. So this file holds only the
ORDER of topics (class, unit number, topic) described in our own words. No syllabus text is copied (D37).
Source: the four "revised higher secondary" syllabus documents listed on ncert.nic.in/syllabus.php, read on 18 December 2026."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "https://ncert.nic.in/pdf/syllabus/"

# class | ISCED level | ISCED-F field | unit number in the syllabus | topic in our own words
PHYSICS = """
XI|3|0533|1|What physics studies; units, measuring length, mass and time; errors and significant figures; checking formulas by dimensions
XI|3|0533|2|Motion in a straight line and in a plane: speed, velocity, acceleration, graphs of motion, vectors, projectiles and circular motion
XI|3|0533|3|Newton's laws of motion, momentum and its conservation, friction, and forces in circular motion
XI|3|0533|4|Work, kinetic and potential energy, power, conservation of energy, and collisions
XI|3|0533|5|Centre of mass, turning effect of a force, angular momentum, and rotation of rigid bodies
XI|3|0533|6|Gravity: Kepler's laws, the universal law of gravitation, how g changes, escape speed and satellites
XI|3|0533|7|Solids and fluids: stretching and elasticity, pressure, flow and viscosity, surface tension; heat, expansion and heat transfer
XI|3|0533|8|Thermodynamics: thermal equilibrium, heat, work and internal energy, the first and second laws, heat engines
XI|3|0533|9|Ideal gases and the kinetic theory: gas laws, molecular speeds and degrees of freedom
XI|3|0533|10|Oscillations and waves: simple harmonic motion, pendulums and springs, wave motion, standing waves, beats and the Doppler effect
XII|3|0533|1|Electric charges and fields, Coulomb's law, Gauss's theorem, electric potential and capacitors
XII|3|0533|2|Electric current: Ohm's law, resistance, cells, Kirchhoff's rules, bridges and the potentiometer
XII|3|0533|3|Magnetic effects of current, force on moving charges, the galvanometer, magnets and magnetic materials
XII|3|0533|4|Electromagnetic induction (Faraday and Lenz), alternating current, resonance, generators and transformers
XII|3|0533|5|Electromagnetic waves and the electromagnetic spectrum
XII|3|0533|6|Optics: reflection and refraction, lenses and optical instruments; wave optics with interference, diffraction and polarisation
XII|3|0533|7|The dual nature of matter and radiation: the photoelectric effect and matter waves
XII|3|0533|8|Atoms and nuclei: the Rutherford and Bohr models, hydrogen spectrum, radioactivity, binding energy, fission and fusion
XII|3|0714|9|Semiconductors, diodes, transistors and logic gates
XII|3|0714|10|Communication systems: how signals are sent, bandwidth, wave propagation and modulation
"""
CHEMISTRY = """
XI|3|0531|1|Basic ideas of chemistry: laws of chemical combination, atomic and molecular mass, the mole, formulas and reaction calculations
XI|3|0531|2|Structure of the atom: subatomic particles, atomic models, quantum numbers, orbitals and electron configuration
XI|3|0531|3|The periodic table and periodic trends in the properties of elements
XI|3|0531|4|Chemical bonding and the shapes of molecules: ionic and covalent bonds, VSEPR, hybridisation, molecular orbitals, hydrogen bonds
XI|3|0531|5|Gases and liquids: forces between molecules, gas laws, the ideal gas equation, real gases and properties of liquids
XI|3|0531|6|Chemical thermodynamics: heat and work, enthalpy, Hess's law, entropy and Gibbs energy
XI|3|0531|7|Equilibrium: reversible reactions, Le Chatelier's principle, acids and bases, pH, buffers and solubility product
XI|3|0531|8|Redox reactions: oxidation numbers and balancing redox equations
XI|3|0531|9|Hydrogen: its position in the table, isotopes, hydrides, water and hydrogen peroxide, hydrogen as a fuel
XI|3|0531|10|The s-block elements: alkali and alkaline earth metals and their important compounds
XI|3|0531|11|Some p-block elements: the boron and carbon groups and their compounds
XI|3|0531|12|Basics of organic chemistry: classifying and naming compounds, purification, electron effects and types of reaction
XI|3|0531|13|Hydrocarbons: alkanes, alkenes, alkynes and aromatic compounds
XI|3|0531|14|Environmental chemistry: air, water and soil pollution, ozone loss, and green chemistry
XII|3|0531|1|The solid state: crystal lattices, unit cells, packing, defects, and electrical and magnetic properties
XII|3|0531|2|Solutions: concentration, vapour pressure, Raoult's law and colligative properties
XII|3|0531|3|Electrochemistry: conductance, electrochemical cells, the Nernst equation, electrolysis, batteries and corrosion
XII|3|0531|4|Chemical kinetics: rate of reaction, order, rate constant, and the effect of temperature and catalysts
XII|3|0531|5|Surface chemistry: adsorption, catalysis, colloids and emulsions
XII|3|0531|6|How metals are extracted from their ores: concentration, reduction and refining
XII|3|0531|7|The p-block elements: nitrogen, oxygen, halogen and noble gas groups and their compounds
XII|3|0531|8|The d-block and f-block elements: transition metals, lanthanoids and actinoids
XII|3|0531|9|Coordination compounds: ligands, naming, bonding, isomerism and uses
XII|3|0531|10|Organic halogen compounds: haloalkanes and haloarenes and their reactions
XII|3|0531|11|Alcohols, phenols and ethers
XII|3|0531|12|Aldehydes, ketones and carboxylic acids
XII|3|0531|13|Organic nitrogen compounds: amines, cyanides and diazonium salts
XII|3|0512|14|Biomolecules: carbohydrates, proteins, vitamins and nucleic acids
XII|3|0531|15|Polymers: natural and synthetic, and how they are made
XII|3|0531|16|Chemistry in everyday life: medicines, chemicals in food, soaps and detergents
"""
BIOLOGY = """
XI|3|0511|1|Diversity of living things: classification, the kingdoms of life, and the main groups of plants and animals
XI|3|0511|2|Structure of plants and animals: tissues, and the form and anatomy of flowering plants and of animals
XI|3|0511|3|The cell: cell theory, organelles, biomolecules, enzymes, the cell cycle, mitosis and meiosis
XI|3|0511|4|Plant physiology: transport, mineral nutrition, photosynthesis, respiration, growth and plant hormones
XI|3|0511|5|Human physiology: digestion, breathing, circulation, excretion, movement, nerves and hormones
XII|3|0511|1|Reproduction in organisms, flowering plants and humans; reproductive health
XII|3|0511|2|Genetics and evolution: inheritance, chromosomes, DNA and gene expression, and how species change
XII|3|0511|3|Biology and human welfare: health and disease, immunity, improving food production, microbes that help people
XII|3|0512|4|Biotechnology: genetic engineering and its uses in health and farming
XII|3|0521|5|Ecology and environment: organisms and populations, ecosystems, biodiversity and its conservation, environmental issues
"""
MATHS = """
XI|3|0541|1|Sets, relations and functions; trigonometric functions and identities
XI|3|0541|2|Algebra: mathematical induction, complex numbers and quadratic equations, linear inequalities, permutations and combinations, the binomial theorem, sequences and series
XI|3|0541|3|Coordinate geometry: straight lines, conic sections, and an introduction to three dimensions
XI|3|0541|4|Calculus: limits and derivatives
XI|3|0541|5|Mathematical reasoning: statements, connectives and checking that an argument is valid
XI|3|0542|6|Statistics and probability: measures of spread, and probability of events
XII|3|0541|1|Types of relations and functions; inverse trigonometric functions
XII|3|0541|2|Algebra: matrices and determinants, and solving systems of linear equations with them
XII|3|0541|3|Calculus: continuity and differentiability, uses of derivatives, integrals and their uses, differential equations
XII|3|0541|4|Vectors and three-dimensional geometry: lines and planes in space
XII|3|0541|5|Linear programming: finding the best value under linear constraints by a graph
XII|3|0542|6|Probability: conditional probability, Bayes' theorem, random variables and the binomial distribution
"""
DOCS = {
    "in_ncert_physics_11_12": ("India: NCERT Physics, Classes XI and XII (higher secondary syllabus)", PHYSICS, "desm_s_Physics.pdf",
                               "70f65fbbe2c4d8eb89a40993fcb20be06d4502cb441837cc5f6e86e970c011d4"),
    "in_ncert_chemistry_11_12": ("India: NCERT Chemistry, Classes XI and XII (higher secondary syllabus)", CHEMISTRY, "desm_s_Chemistry.pdf",
                                 "c96e37811c274387d69c15a94ec8fcfb12ca9f993da41c345e8c0e4d41be99d0"),
    "in_ncert_biology_11_12": ("India: NCERT Biology, Classes XI and XII (higher secondary syllabus)", BIOLOGY, "desm_s_Biology.pdf",
                               "814dd9969e983dc50519cad24a30a382ce7dd6d0a7a6f68034296b8ab6855be7"),
    "in_ncert_maths_11_12": ("India: NCERT Mathematics, Classes XI and XII (higher secondary syllabus)", MATHS, "desm_s_Mathematics.pdf",
                             "97fbdef7032df017b96a51fff921c80e8c701dbf60679a5fa6441159d7956c88"),
}


def rows(block: str) -> list[dict]:
    out = []
    for n, line in enumerate(block.strip().splitlines(), 1):
        cls, lv, field, unit, topic = line.split("|")
        out.append({"order": n, "grade": f"Class {cls}", "isced_level": int(lv), "field": field, "code": f"{cls}.{unit}", "topic": topic})
    return out


def main() -> None:
    common = {"country": "IN", "publisher": "National Council of Educational Research and Training (NCERT), India",
              "licence": "Copyright NCERT; republication not allowed. Only the order of topics is used, described in Vidya Open's own "
                         "words; no syllabus text is copied. The code is the class and unit number (D37).",
              "status": "exploratory (plan 6e, E4)",
              "written_by": "AI assistant (Claude, by Anthropic) under the project lead's direction; not yet reviewed by a teacher"}
    for key, (name, block, pdf, sha) in DOCS.items():
        out = {"curriculum": name, **common, "source_document": {"url": BASE + pdf, "sha256": sha, "retrieved_utc": "2026-12-18T10:20Z"},
               "topics": rows(block)}
        (ROOT / "data" / "curricula" / f"{key}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
        print(key, len(out["topics"]), "topics")


if __name__ == "__main__":
    main()
