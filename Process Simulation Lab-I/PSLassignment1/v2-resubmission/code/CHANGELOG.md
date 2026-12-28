# Changelog

## 1.0.0 (15 Dec 2026)
- First release: γ–φ engine with five property models (M1–M5), flowsheet P-101 / E-101 / V-101 / E-102,
  equipment sizing, utilities, Turton screening costs, six sensitivity studies and a cost tornado.
- Validation against 76 measured ethanol–water points (Cristino et al. 2013), the thermo library and CoolProp.
- PySide6 GUI (11 pages) with offscreen layout checker (0 findings at 5 display scales).
- E-101 heating curve: the onset of boiling is located by bisection and used as a grid node, with a finer two-phase grid,
  so the preheat and boiling zones are split exactly (area 88.42 m²).
- V-101: the diameter is widened in 0.1 m steps until L/D ≤ 5 when the liquid hold-up would make the drum too tall.
- A recovery specification that no temperature between bubble and dew point can meet is reported as "unreachable".
