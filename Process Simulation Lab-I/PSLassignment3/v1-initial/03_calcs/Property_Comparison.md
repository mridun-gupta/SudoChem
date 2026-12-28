# ENERGY-025 — Property Comparison and Data Quality (P05)

All values in this file are data, interpolations or software evaluations. No design calculation is made here. The sources are listed in `01_registers/Source_Register.csv` and the properties in `Property_Register.csv`.

## 1. Reference choices

| Medium | Reference | Why | Second source | Independent? |
|---|---|---|---|---|
| Water | IAPWS-95 (+ IAPWS-2008 μ, IAPWS-2011 k), evaluated at actual (T, p) | International standard; NIST uncertainties 0.001 % (ρ) and 0.1 % (cₚ) | CoolProp 8.0.0 HEOS (same EOS) | No; same EOS. Use the IF97 comparison in P22 |
| Therminol 66 | Solutia TB 7239146D table. ρ, cₚ, k interpolated linearly; μ and p_v via ln–1/T | Only primary data available | CoolProp INCOMP::T66; SRC-04 k-correlation | **No**; all derive from manufacturer data (W-04) |
| Quartzite | UniSA DSC fit for cₚ(T), 125–550 °C | Measured, peer-funded report | Literature room value 830 J/kg·K | Partly |
| Concrete | Secondary values. cₚ 1026–1181 J/kg·K (200–400 °C); k 1.5 W/m·K (1.2–2.0) | No primary dataset opened | DLR ρcₚ 2.3–2.6 MJ/m³·K | Partly; 50 % spread in k |
| Air | CoolProp pseudo-pure air at 1 atm, 0–350 °C | Evaluated EOS | Textbook tables not opened | — |

## 2. Cross-check tables

## Water: NIST WebBook (SRC-01) vs CoolProp 8.0.0 IAPWS-95 (SRC-05), 25 bar

Same EOS (IAPWS-95), so this checks the implementation, not the physics; independent agreement with IF97 still pending.

| T °C | ρ NIST | ρ CP | Δ% | cₚ NIST | cₚ CP | Δ% | μ NIST µPa·s | μ CP | Δ% | k NIST | k CP | Δ% |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 150 | 918.15 | 918.15 | +0.000 | 4.3005 | 4.3005 | +0.001 | 183.13 | 183.13 | -0.001 | 0.68239 | 0.68239 | +0.000 |
| 160 | 908.57 | 908.57 | +0.000 | 4.3286 | 4.3286 | +0.001 | 170.91 | 170.91 | -0.002 | 0.68 | 0.68000 | +0.000 |
| 180 | 888.0 | 888.00 | -0.000 | 4.3983 | 4.3983 | -0.001 | 150.76 | 150.76 | -0.001 | 0.67241 | 0.67241 | -0.000 |
| 200 | 865.38 | 865.38 | -0.000 | 4.4903 | 4.4903 | +0.001 | 134.82 | 134.82 | +0.004 | 0.6608 | 0.66080 | +0.000 |
| 210 | 853.2 | 853.20 | +0.000 | 4.5472 | 4.5472 | +0.000 | 128.02 | 128.02 | -0.001 | 0.65358 | 0.65358 | +0.000 |

Maximum |Δ| = 0.004 % → implementation agreement PASS (criterion ≤ 0.1 %).

## Therminol 66: manufacturer table (SRC-03) vs CoolProp INCOMP::T66 (SRC-05) vs European data-sheet k-correlation (SRC-04)

SRC-04 and SRC-05 are both derived from manufacturer data, so they are **not independent** (weak-evidence item W-04).

| T °C | ρ table | ρ CP | Δ% | cₚ table kJ/kg·K | cₚ CP | Δ% | μ table mPa·s | μ CP | Δ% | k table | k CP | k SRC-04 | Δ% (CP) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 160 | 914.0 | 913.7 | -0.03 | 2.050 | 2.050 | -0.01 | 1.335 | 1.259 | -5.7 | 0.1091 | 0.1092 | 0.1092 | +0.09 |
| 230 (interp.) | 863.5 | 863.1 | -0.05 | 2.301 | 2.305 | +0.16 | 0.663 | 0.639 | -3.6 | 0.1026 | 0.1027 | 0.1028 | +0.06 |
| 300 (interp.) | 808.3 | 808.4 | +0.01 | 2.572 | 2.570 | -0.09 | 0.412 | 0.420 | +1.9 | 0.0945 | 0.0946 | 0.0949 | +0.10 |

ρ, cₚ, k agree within 0.16 %. Table μ at 230/300 °C uses ln μ linear in 1/T between rows. CoolProp μ is 5.7 % below the manufacturer row at 160 °C (an exact table row), so the **manufacturer table with ln μ–1/T interpolation is the reference**; the CoolProp fit is a cross-check only and the ±6 % difference is carried into the μ uncertainty band (U-21).

**Water, pressure effect** (NIST, 25 bar vs saturated liquid; same EOS): ρ +0.06 to +0.12 %, cₚ −0.09 to −0.15 %, μ +0.12 to +0.28 %, k +0.08 to +0.20 % over 150–210 °C. This is negligible for sizing, but properties are always evaluated at (T, p) after a phase check.

**Concrete:** k 1.2 vs 1.85 W/m·K (a 50 % spread); ρcₚ 2.3 vs 2.6 MJ/m³·K (13 %). No true two-source cross-check is possible with the data accessed, so the values go into P15 as uniform bands.

**Quartzite cₚ:** 0.918 kJ/kg·K at 160 °C, 0.957 at 230 °C and 0.995 at 300 °C (SRC-28 fit), against 0.83 at room temperature. A constant room-temperature cₚ would understate stored solid energy by ≈13 % over 160–300 °C, so a constant cₚ is not acceptable for Alt-1.

## 3. Figures

| Figure | Content |
|---|---|
| `03_calcs/figures/P05_water_props.png` | ρ, cₚ, μ, k for water at 25 bar: IAPWS-95 line vs NIST points |
| `03_calcs/figures/P05_T66_props.png` | Therminol 66 table vs CoolProp vs SRC-04 k |
| `03_calcs/figures/P05_T66_viscosity_log.png` | T66 μ on a log scale, with the 11 °C pumpability line |
| `03_calcs/figures/P05_vapour_pressures.png` | Water p_sat against the 25 bar(g) placeholder; T66 p_v against 1 atm |
| `03_calcs/figures/P05_solid_media_cp.png` | Quartzite cₚ(T), with concrete points for scale |

**Findings visible in the figures:**
1. Water p_sat crosses the 25 bar(g) (26.0 bar a) placeholder at about 227 °C. This sets a hard ceiling on the base T_hot before subcooling margin is deducted.
2. T66 p_v at 300 °C is ≈31 kPa. That is 30 % of atmospheric, so "near-atmospheric" storage must manage vapour.
3. T66 μ rises about 50× from 160 °C to 27 °C, so cold start dominates the Alt hydraulics.

## 4. Validity ranges vs operating window

| Item | Operating window | Validity | Status |
|---|---|---|---|
| Water IAPWS-95 | 140–223 °C liquid, 1–30 bar | 273.16–1273 K, ≤1000 MPa | Inside, **subject to phase check** (DR-54) |
| T66 table | 20–345 °C | −7 to 371 °C | Inside |
| CoolProp T66 | 20–345 °C | 0–380 °C | Inside |
| Quartzite cₚ fit | 160–300 °C (cold start down to ambient) | 125–550 °C | Inside for operation; **below 125 °C registered extrapolation A-041** |
| Concrete cₚ | 160–300 °C | 200–400 °C (data points) | **160–200 °C is extrapolated**; registered in U-10r |
| Air | ambient to ≈80 °C surface films (up to 350 °C internal) | 60–2000 K | Inside |

## 5. Validation-data inventory (for P23)

| Plant / test | Quantities available | Conditions | Source | Use |
|---|---|---|---|---|
| Sandia 2.3 MWh thermocline | Charge ≈2.6 MWh, discharge 2.44 MWh; thermocline profiles every 0.5 h; heat loss ≈20 kW measured vs 12 kW predicted; 6.1 m × 3.0 m tank; 23 cm fibreglass insulation | Salt 290–390 °C, ε 0.22 | SRC-06 | Alt-1 thermocline shape, heat loss (fluid differs) |
| Thermocline capacity metric | ≈69 % theoretical capacity (thermocline) vs ≈85 % (two-tank) | Model | SRC-06 | Usable-fraction band (U-11) |
| DLR/Züblin concrete module | 474 kWh at ΔT 40 K; simulation vs measurement; first-heating vapour pressure | Oil 300–400 °C, ≈50 cycles | SRC-09 | Alt-2 capacity check |
| EnergyNest Masdar | 2 × 500 kWh; DNV GL-validated capacity and efficiency (report not opened) | Oil ≤390 °C | SRC-10/11 | Alt-2 qualitative |
| Heineken Seville | 814 m³, 68.8 MWh_th, 8 × ≈100 m³ tanks, 210 °C at 25 bar, 4–6 h | Pressurised water | SRC-14/15/16 | Base energy density / usable fraction |
| Pump / ΔP pilot-loop data; packed-bed ΔP measurements | **NOT FOUND** | — | — | Verification against textbook examples only (P22) |
