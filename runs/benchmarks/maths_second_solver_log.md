# Maths second-solver log — KEYUR SHAILESHKUMAR PATEL (ORCID 0009-0008-5261-043X)

- 2026-11-25 run A: 588/2486 solved independently, 0 disagree.
- 2026-11-25 run B: 1232/2486, 0 disagree (more parsers).
- 2026-11-25 run C: 1526/2486, 0 disagree.
- 2026-11-25 run D: 1803/2486, 2 disagree. Both were second-solver bugs (it read "3/4 ÷ 9/4" left to right instead of treating a written fraction as one number). Pack answers were right. Parser fixed.
- 2026-11-25 run E: 1803/2486, 1803 agree, 0 disagree.
- 2026-11-28 run F (after the interrupted truth-table edit, no further change): 2131/2486, 2131 agree, 0 disagree.
- 2026-11-28 run G: added parsers for 3×3 determinants, radius of convergence (Σ xⁿ/kⁿ and Σ n·xⁿ/kⁿ), Taylor coefficients of 1/(1 + kx) and e^(±kx), and "How many X are in N Y?" unit questions. 2218/2486, 2218 agree, 0 disagree. Every text-only question is now solved; the 268 left all need a picture (counting, shapes, clocks, bar charts, shaded bars).
- 2026-11-28 run H: added a picture reader. It reads only the drawing's geometry (objects, panel positions, clock-hand angles, shaded parts, bar heights against grid lines), never the picture's title or aria-label. 2464/2486, 2458 agree, 6 disagree. All 6 were second-solver bugs on bar charts: it worked out the scale from rounded label positions and got values like 399/200 instead of 2. Pack answers were right. Fixed by reading each bar's top off the grid line it reaches.
- 2026-11-28 run I: also read "How many X?" from bar charts and found objects drawn without a translate. 2486/2486 solved, 2486 agree, 0 disagree (268 from pictures).
- 2026-11-28 sanity check (exploratory, not a benchmark): each of the 268 picture answers was swapped for a wrong choice or value, and the second solver flagged all 268.
