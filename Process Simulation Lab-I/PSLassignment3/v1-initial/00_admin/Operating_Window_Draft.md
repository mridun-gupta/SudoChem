# Operating Window — DRAFT (ENERGY-025, P15; revised P16)

Status: **DRAFT** — set points are [ASSUMED-ILLUSTRATIVE] where marked in the alarm register; limits derive from CALC-07…CALC-14 and the P15 preliminary studies. To be confirmed by the MATLAB constraint evaluation (P20) and frozen in the benchmark cases (P16). Not a certified operating envelope.

Convention: *normal* = design point; *min/max* = edges of the recommended continuous-operation window; alarm/trip values from `Alarm_Interlock_Register.csv` are shown for orientation. The **binding constraint** is the constraint that sets that edge.

## 1. Base case (pressurised water, TK-101A–D)

| Variable | Min | Normal | Max | Binding constraint — min edge | Binding constraint — max edge | Alarm/trip |
|---|---|---|---|---|---|---|
| Hot storage temperature T_hot | 205 °C (charge-supply quality) | 210 °C | 210 °C continuous; 215 °C trip | Stratification quality / TAL-101 (205 °C) | **Subcooling ≥ 10 K (CON-04)**: T_sat at 23.2 bar(a) = 220.0 °C. At PALL 21.0 bar(a) T_sat = 214.9 °C, which equals the TAHH 215 °C trip | TAL-101 205; TAHH-101 215 |
| Cold storage temperature T_cold | 150 °C | 150 °C | 160 °C (end of charge: TAH-103 = T_cold + 20 K) | **Cold-end approach CON-12**: user return 140 °C + 10 K | Usable capacity: each +5 K on T_cold costs ≈ 8 % of E_use (∝ ΔT) — S-16 | TAH-103 |
| Delivered temperature T_S302 | 180 °C | 180–181 °C (TIC-302) | 190 °C | **Quality CON-11** (user requirement) | User-side limit TAH-302 | TAL-302 180; TALL 175; TAH 190 |
| N₂ cushion pressure | 22.4 bar(a) | 23.2 bar(a) | 24.0 bar(a) | **Subcooling**: at 22.4 bar(a) margin = 8.2 K (alarm PAL); below 21.0 bar(a) the hot zone at 210 °C has < 5 K | **Margin to PAHH 24.5 / PSV 26.0 bar(a)** (CON-16) | PAL 22.4; PALL 21.0; PAH 24.0; PAHH 24.5 |
| Vessel level (each) | 88.2 % (all-cold, design) | 88.6–93.9 % over the design cycle (CALC-10) | 95.0 % (all-hot, design limit) | **Thermal-expansion inventory** φ_min (CALC-07); LAL 85 % gives 3.2 % margin | **Minimum ullage 5 % (A-053)** | LAL 85; LALL 82; LAH 95; LAHH 96.5 |
| Discharge flow (P-201) | 2.32 kg/s (r = 0.30) | 7.72 kg/s | 9.65 kg/s (r = 1.25) | **Pump minimum stable flow ≈ 30 % BEP (A-102)**; FAL-201 2.3 kg/s opens FV-401 | **Discharge velocity 2.5 m/s at 1.25 × in L-201/L-203 (CON-07)**: 2.37 m/s (S-05) | FAL-201 2.3; FALL-201 1.5 |
| Charge flow (heat-source side) | 2.73 kg/s | 9.10 kg/s | 11.38 kg/s | Turndown 0.30 (DBP-08; stratification at low diffuser velocity, OI-35); FAL-101 2.0 kg/s = loss of charge | **Velocity in L-101/L-104 at 1.25 ×** (CON-06/07) | FAL-101 2.0; FAH-101 11.4 |
| Turndown (thermal power) | 0.6 MW_th (0.30) | 2.0 MW_th | 2.5 MW_th (1.25 ×) | Pump min flow (above); delivered T held by TIC-302 (CALC-11 §5) | Pump margin A-087 and velocity | — |
| Insulation surface temperature | — | 48 °C at 46 °C ambient | 60 °C | — | **Personnel protection CON-09** (sets 325 mm) | — |
| Ambient for operation | 2 °C | 27 °C | 49 °C | Freeze protection of water dead legs (A-085) | Surface temperature CON-09 | TAL-HT 3 °C |

## 2. Alt-1 (T66 thermocline, TK-201) and Alt-2 (concrete modules, TES-301A–D)

| Variable | Min | Normal | Max | Binding constraint — min edge | Binding constraint — max edge | Alarm/trip |
|---|---|---|---|---|---|---|
| Hot oil temperature T_hot | 295 °C (TAL-101 equivalent, T_hot − 5 K) | 300 °C | 300 °C continuous; trip 315 (Alt-1) / 320 °C (Alt-2) | Stratification / charge quality | **T66 thermal stability CON-05**: bulk limit 345 °C, film 375 °C (SRC-03) with ≥ 30 K bulk margin; tank design 330 °C | TAHH-101 315/320 |
| Cold oil temperature T_cold | 160 °C | 160 °C | 180 °C | **Cold-end approach CON-12** (140 + 10 K, plus HX-D cross margin) | Usable capacity f_use (S-16) | TAH-103 |
| Delivered temperature T_S302 | 180 °C | 180–181 °C | 190 °C | **Quality CON-11**; Alt-1 discharge ends when the thermocline reaches the outlet (outlet < 190 °C) | User-side limit | TAL/TALL/TAH-302 |
| Discharge flow (P-201) | 1.89 kg/s | 6.30 kg/s | 7.88 kg/s | **Pump min stable flow (A-102)**; Alt-1 NPSH margin ≥ 7 m above NPSHr (P16 hydraulics; CON-08) | **Velocity CON-07**; Alt-2 register ΔP within pump head | FAL-201 1.9 (P16, note 5); FALL-201 1.5 |
| Charge flow (P-101 Alt-1 / source side Alt-2) | 2.23 kg/s | 7.43 kg/s | 9.29 kg/s | Distributor velocity (Alt-1 thermocline integrity, OI-35) | **P-101 motor rating (11 kW) and velocity** | FAH/FAL-101 |
| Oil temperature anywhere (incl. idle lines) | 20 °C | — | — | **Pumpability CON-13**: 11 °C pour/pumpability + 9 K (A-084); cold restart at 60 °C oil raises P-201 ΔP to 131/155 kPa (CALC-09) — within head | — | TAL-HT 15; TALL-HT 12 |
| Blanket pressure | +1.0 kPa(g) | +5 kPa(g) | +6.5 kPa(g) | **Air ingress / PVRV vacuum set −0.5 kPa(g)** | **PVRV pressure set +7.5 kPa(g)** (tank design, CON-16) | PAL/PAH-201 +1.0/+6.5 |
| Oil level | ±10 % of normal swing (Alt-1); TK-302 10 % | — | 90 % (TK-302) | **NPSH / submergence CON-08** | Overflow / expansion volume | LAH/LAL-201; LALL-302 |
| Foundation interface temperature | — | ≤ 75 °C with cooling | 85 °C alarm; 95 °C trip | — | **Soil/concrete limit CON-14** (75 °C adopted D-13.3; 90 °C criterion A-077). Without cooling: 119/129 °C → cooling must run whenever the store is hot | TAH-FND 85; TAHH-FND 95 |
| Surface temperature | — | 49/49 °C at 46 °C ambient | 60 °C | — | **CON-09** (sets ≥ 300 mm; selected 375/400 mm, D-15.1) | — |

## 3. Turndown summary (all cases)

Continuous operation is recommended between **30 % and 125 % of design storage-side flow** (0.6–2.5 MW_th). Below 30 % the pump runs on minimum-flow recirculation (FV-401) and the thermocline/stratification quality is not assured (OI-35); above 125 % the discharge-line velocity limit and the pump margin (A-087) bind. Delivered temperature is held at ≥ 180 °C across the band by TIC-302 trimming storage-side flow (CALC-11 §5).

## 4. Notes and open points

1. **LAH-101 set point (DR-73, retracted in P16).** P15 compared LAH-101 = 95 % with the CALC-07 design fill limit φ_max = 0.95. The CALC-10 cycle simulation peaks at 93.9 % (gas volume 5.2 m³ per vessel), so LAH sits 1.1 % above the highest normal level and does not stand during normal charging. No change to LAH; DR-73 retracted.
2. Base subcooling at the PALL trip (21.0 bar(a)): T_sat 214.9 °C vs T_hot 210 °C — 4.9 K. The TAHH 215 °C trip is set at T_sat(PALL); this is consistent but leaves no margin if both excursions coincide. IL-04 stops charging on PALL, which removes the heat input — acceptable at screening level (HZ-02).
3. All flows/temperatures above are storage-side; user-side limits belong to the user loop (outside the boundary).
5. **FAL-201 for the Alt cases (DR-75, fixed in P16).** FAL-201 was 2.3 kg/s for every case (0.30 × the base discharge flow). Alarm and FIC-401 set points are now case-specific: 0.30 × design flow = 2.3 kg/s (Base), 1.9 kg/s (Alt-1/Alt-2).
4. Every edge listed here is to be evaluated by `validation_checks.m` as a constraint flag; P16 freezes the numeric values as benchmark expectations.
