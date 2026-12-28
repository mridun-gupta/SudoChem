# Changelog

## 1.0.1 (16 Dec 2026)
- References [2], [8], [14]-[25] checked against the source PDFs (Abhi, 16 Dec 2026) and applied:
  Zavoico pages and 221 degC solidification / 238 degC crystallisation onset; Kearney et al. 2003 Table 2 for Hitec XL;
  API 650 11th ed. reviewed, Annex M limited to 260 degC (hot tank outside API 650, screening only); ASME II-D allowables PROVISIONAL;
  Crane TP-410 minor losses rebuilt as K = n f_T (fully turbulent f_T of each pipe); Kolb 2011 Table 26 (25 USD/kWh_th, 20-40);
  Andasol-1 as indirect storage, pump head UNVERIFIED; IEC 61511 Ed. 2.1; OSH Code 2020, MSIHC Rule 2(e), CEA 2023; Kotas App. D.
- Bug fix: Hitec XL viscosity fit returns Pa s; it was read as mPa s (1000x too low). Found by the new Kearney Table 2 check.
- New: PV-102 required Kv/Cv; validation rows V1.13-V1.16; tests for Crane K and Kearney Table 2 (23 tests).

## 1.0.0 (15 Dec 2026)
- First release: direct two-tank molten-salt storage of a 140 m solar tower, 120 MW_th steam
  generator, 8 h at full load, solar salt 290/565 °C.
- Design-day simulation (60 s steps) with a Wegstein cyclic steady state (5 iterations, residual below 1e-10); curtailment
  and unmet demand reported; mass, energy, entropy and exergy closure below 1e-11.
- Hydraulics: Darcy–Weisbach + Colebrook (Brent) for every segment, receiver panels in series, P-101 / P-201 heads,
  NPSH, PV-102 drag valve. Fixed in this release: the lift from grade to the T-201 roof nozzle downstream of PV-102 was
  missing (valve ΔP fell from 24.71 to 22.37 bar, dissipated power 931 kW).
- Tanks: API 650 one-foot method per course, cooled foundation with series resistances, roof and wall losses by Brent
  surface-temperature solves; datasheets for 10 items.
- Alternative A thermocline (Schumann 1-D, bisection on the diameter): demand is now checked on both days of the 2-day
  limit cycle, with a tolerance of two 60 s steps (2e-3 of the daily demand); the reported salt mass is the thermocline's own.
- Control: 16-loop register, 18-alarm register, cause-and-effect matrix (8 causes × 7 effects), 14-state sequencer,
  7 dynamic scenarios (cloud, P-101 trip, LT failure with 2oo3, steam-generator trip, blackout, heater failure, comms loss).
- Sensitivity: 16 OAT studies, tornado, 5 × 6 T_hot × H_liq window, constrained optimisation of pipe velocity, insulation
  and salt height, 4000-sample triangular Monte Carlo with Spearman rank correlations.
- PySide6 GUI (13 pages) with the offscreen layout checker: 0 findings in 778 views (validation table made narrower,
  input groups take one column when two do not fit, short tables refit at once on resize).
