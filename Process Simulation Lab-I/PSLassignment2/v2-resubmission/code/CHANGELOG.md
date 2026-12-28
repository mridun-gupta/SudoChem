# Changelog

## 1.0.0 (15 Dec 2026)
- First release: CO2 + PEM-H2 methanol loop at chemical equilibrium (SRK, NASA-7),
  γ–φ flash (NRTL water–methanol + Henry for gases), let-down, McCabe–Thiele column, steam, cooling-water and power systems.
- Loop tear: 25 Wegstein passes, then a Powell hybrid solve to 1e-10 (about 0.1 s); every solve reports its convergence.
- Mass, element, energy, entropy and exergy balances per unit; Gouy–Stodola checked against the exergy balance.
- Control: 21-loop register, 17-alarm register, cause-and-effect matrix, 12-state sequencer with permissives, timeouts,
  ESD and reset; lumped dynamics for 7 scenarios (H2 dip, PT failure single and 2oo3, BFW loss, off-spec steam,
  PV-401 fails open, DCS comms loss). The PV-401 case showed an ESD trip within 7 min; a PIC-201 high-pressure
  override that cuts the fresh feed to 50 % was added and keeps the loop below the trip.
- Turndown runs on the design-case equipment with anti-surge spill-back and a minimum column vapour load.
- Sensitivity: 14 OAT studies, tornado, 6 × 5 pressure–temperature grid with a recommended window, constrained
  Brent optimisation of the loop pressure (penalty on violated constraints), 4000-sample Monte Carlo.
- Saturated-water properties now refuse temperatures above 0.97 Tc (a steam drum above the critical point used to
  return NaN and a complex cost); the cost correlation refuses non-finite sizes.
- PySide6 GUI (13 pages) with the offscreen layout checker.
