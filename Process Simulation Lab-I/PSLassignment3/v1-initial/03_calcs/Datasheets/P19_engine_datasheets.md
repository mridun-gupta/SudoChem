# P19 engine datasheet structs (sz.datasheets) — computed by equipment_sizing.m

Run 20261125_035209, GNU Octave 8.4.0 (MATLAB NOT RUN). PRELIMINARY ACADEMIC SIZING — not code-compliant designs; no certification implied (SR-6). Values in SI (Pa(g) where marked).


## Case A (Base)


### TK-101A-D — Pressurised hot-water storage (vertical vessel, 2:1 ellipsoidal heads)

| Item | Value | Unit | Basis |
|---|---|---|---|
| Number of vessels | 4 | - | CALC-07 CB.7 minimum steel |
| Inside diameter | 3.2 | m | A-057 D <= 4.0 m |
| Shell length (T/T) | 9.5676 | m | computed |
| Overall height | 11.1676 | m | computed |
| Volume each | 85.5259 | m3 | computed |
| Gross volume (all) | 342.103 | m3 | EQ-V03 |
| Water inventory in vessels | 277047 | kg | EQ-V02 |
| Active (swing) mass | 250661 | kg | EQ-S01 |
| Fill fraction max / min | 0.95 / 0.88212 | - | all hot / all cold |
| Operating pressure (ullage) | 2.31959e+06 | Pa | p_sat(T_hot + 10 K), A-053 |
| Design pressure (top) | 2.5e+06 | Pa(g) | DBP-38 placeholder |
| Bottom design pressure | 2.60054e+06 | Pa(g) | P_d + rho g H |
| Hydrostatic share at bottom | 0.038662 | - | vessel pressure (SR-4) |
| Design temperature | 503.15 | K | A-055 |
| Shell thickness incl. CA (PRELIMINARY) | 0.0374502 | m | EQ-V10 thin-wall screening |
| Head thickness incl. CA (PRELIMINARY) | 0.0370508 | m | EQ-V10 |
| Steel mass shell+heads (all) | 138934 | kg | no nozzles/skirts |
| Insulation thickness | 0.325 | m | personnel protection, loss limit |
| Standing loss at 27 °C, 5 m/s | 14872.4 | W | CALC-08 model |
| Max surface T at 46 °C | 321.26 | K | CALC-08 |

_Note: PRELIMINARY thin-wall estimate (EQ-V10); not an ASME VIII / IS 2825 calculation; allowable stress secondary (A-047r, VERIFY)_

### P-201A/B — storage circuit pump (centrifugal (no vendor curve, SR-2))

| Item | Value | Unit | Basis |
|---|---|---|---|
| Normal flow | 7.71712 | kg/s | design flow |
| Min / max flow | 2.3151 / 9.6464 | kg/s | turndown 0.30 / 1.25 |
| Δp normal / min / max | 91465 / 11589 / 1.4071e+05 | Pa | circuit (line + equipment + static) |
| Head normal | 10.1594 | m | [] |
| Rated head (1.10 × H_max) | 17.1926 | m | A-090 |
| Rated flow | 0.0105075 | m3/s | [] |
| Shaft power at rated point | 2710.67 | W | eta_p 0.60 (A-094) |
| Installed motor (IEC) | 4000 | W | SF 1.15 x max(design, cold) |
| Electrical input at normal flow | 1423.8 | W | eta_m 0.90 |
| NPSHa minimum | 203.27 | m | NPSH3 3 m assumed (A-097) |
| Suction temperature | 423.15 | K | [] |
| Max suction / discharge velocity | 0.81401 / 2.3714 | m/s | limits 1.0 / 2.5 |

_Note: No vendor model; duty point only_

### E-201 — discharge heat exchanger (shell-and-tube)

| Item | Value | Unit | Basis |
|---|---|---|---|
| Type / shells / passes | 1-2N, N = 3, Np = 4 | - | search CALC-11 |
| Duty | 2.002e+06 | W | Q_user + casing loss |
| Tubes per shell / length | 184 / 3.66 | - / m | [] |
| Shell ID | 0.372525 | m | [] |
| Installed area | 120.911 | m2 | margin 16 % |
| U service / clean | 1284 / 2968.3 | W/(m2*K) | fouling A-116 |
| LMTD / F | 17.814 / 0.84153 | K / - | [] |
| Storage-side ΔP | 41412.5 | Pa | budget 50 kPa (A-119) |
| Tube / shell Re | 89648 / 41810 | - | Gnielinski / Kern ranges |

_Note: PRELIMINARY thermal-hydraulic sizing (ε-NTU, Gnielinski, Kern); not a TEMA/vendor rating (SR-6)_

### E-701 — vent condenser (double pipe (screening))

| Item | Value | Unit | Basis |
|---|---|---|---|
| Design duty | 25240.3 | W | [] |
| U (SRC-54 lower bound) | 500 | W/(m2*K) | [] |
| LMTD | 26.0175 | K | [] |
| Installed area | 2.42532 | m2 | [] |

_Note: screening_

## Case B (Alt-1)


### TK-201 — T66/quartzite thermocline storage (flat-bottom vertical tank)

| Item | Value | Unit | Basis |
|---|---|---|---|
| Diameter | 7 | m | H_bed/D closest to 1 |
| Bed height | 7.28966 | m | computed |
| Shell height | 9.16904 | m | computed |
| Bed volume (incl. margin) | 280.539 | m3 | EQ-S04 |
| Filler mass | 526010 | kg | (1-eps) rho_s V |
| Oil in tank | 99278 | kg | pores + plenums |
| Oil expansion | 14.6005 | m3 | EQ-V04 |
| Floor bearing | 164336 | Pa | A-064 limit 200 kPa |
| One-foot bottom course (SCREENING) | 0.00407834 | m | outside API 650 scope (DR-55) |
| Blanket pressure | 5000 | Pa(g) | A-067 |
| Insulation thickness | 0.375 | m | economic |
| Standing loss at 27 °C, 5 m/s | 11529.3 | W | CALC-08 model |
| Soil interface T (no cooling) | 391.897 | K | EQ-L09 |

_Note: one-foot method, SCREENING only; no applicable tank standard at 300 °C (DR-55/DR-58)_

### P-201A/B — storage circuit pump (centrifugal (no vendor curve, SR-2))

| Item | Value | Unit | Basis |
|---|---|---|---|
| Normal flow | 6.30005 | kg/s | design flow |
| Min / max flow | 1.89 / 7.8751 | kg/s | turndown 0.30 / 1.25 |
| Δp normal / min / max | 60889 / 9344.8 / 92388 | Pa | circuit (line + equipment + static) |
| Head normal | 6.79313 | m | [] |
| Rated head (1.10 × H_max) | 11.3381 | m | A-090 |
| Rated flow | 0.00861605 | m3/s | [] |
| Shaft power at rated point | 1459.36 | W | eta_p 0.60 (A-094) |
| Installed motor (IEC) | 3000 | W | SF 1.15 x max(design, cold) |
| Electrical input at normal flow | 777.214 | W | eta_m 0.90 |
| NPSHa minimum | 11.3147 | m | NPSH3 3 m assumed (A-097) |
| Suction temperature | 433.15 | K | [] |
| Max suction / discharge velocity | 0.66749 / 2.0432 | m/s | limits 1.0 / 2.5 |

_Note: No vendor model; duty point only_

### P-101A/B — storage circuit pump (centrifugal (no vendor curve, SR-2))

| Item | Value | Unit | Basis |
|---|---|---|---|
| Normal flow | 7.42738 | kg/s | design flow |
| Min / max flow | 2.2282 / 9.2842 | kg/s | turndown 0.30 / 1.25 |
| Δp normal / min / max | 4.5516e+05 / 4.2671e+05 / 4.7219e+05 | Pa | circuit (line + equipment + static) |
| Head normal | 50.781 | m | [] |
| Rated head (1.10 × H_max) | 57.9492 | m | A-090 |
| Rated flow | 0.0101578 | m3/s | [] |
| Shaft power at rated point | 8793.51 | W | eta_p 0.60 (A-094) |
| Installed motor (IEC) | 11000 | W | SF 1.15 x max(design, cold) |
| Electrical input at normal flow | 6849.58 | W | eta_m 0.90 |
| NPSHa minimum | 17.7639 | m | NPSH3 3 m assumed (A-097) |
| Suction temperature | 433.15 | K | [] |
| Max suction / discharge velocity | 0.78693 / 2.1302 | m/s | limits 1.0 / 2.5 |

_Note: No vendor model; duty point only_

### E-201 — discharge heat exchanger (shell-and-tube)

| Item | Value | Unit | Basis |
|---|---|---|---|
| Type / shells / passes | 1-1, N = 2, Np = 1 | - | search CALC-11 |
| Duty | 2.003e+06 | W | Q_user + casing loss |
| Tubes per shell / length | 101 / 6.1 | - / m | [] |
| Shell ID | 0.279886 | m | [] |
| Installed area | 73.7439 | m2 | margin 15 % |
| U service / clean | 583.72 / 786.63 | W/(m2*K) | fouling A-116 |
| LMTD / F | 53.594 / 1 | K / - | [] |
| Storage-side ΔP | 27884.4 | Pa | budget 50 kPa (A-119) |
| Tube / shell Re | 54096 / 8462.7 | - | Gnielinski / Kern ranges |

_Note: PRELIMINARY thermal-hydraulic sizing (ε-NTU, Gnielinski, Kern); not a TEMA/vendor rating (SR-6)_

### E-701 — vent condenser (double pipe (screening))

| Item | Value | Unit | Basis |
|---|---|---|---|
| Design duty | 1000 | W | [] |
| U (SRC-54 lower bound) | 20 | W/(m2*K) | [] |
| LMTD | 47.4104 | K | [] |
| Installed area | 1.58193 | m2 | [] |

_Note: screening_

## Case C (Alt-1)


### TK-201 — T66/quartzite thermocline storage (flat-bottom vertical tank)

| Item | Value | Unit | Basis |
|---|---|---|---|
| Diameter | 7 | m | H_bed/D closest to 1 |
| Bed height | 7.28966 | m | computed |
| Shell height | 9.16904 | m | computed |
| Bed volume (incl. margin) | 280.539 | m3 | EQ-S04 |
| Filler mass | 526010 | kg | (1-eps) rho_s V |
| Oil in tank | 99278 | kg | pores + plenums |
| Oil expansion | 14.6005 | m3 | EQ-V04 |
| Floor bearing | 164336 | Pa | A-064 limit 200 kPa |
| One-foot bottom course (SCREENING) | 0.00407834 | m | outside API 650 scope (DR-55) |
| Blanket pressure | 5000 | Pa(g) | A-067 |
| Insulation thickness | 0.375 | m | economic |
| Standing loss at 27 °C, 5 m/s | 11529.3 | W | CALC-08 model |
| Soil interface T (no cooling) | 391.897 | K | EQ-L09 |

_Note: one-foot method, SCREENING only; no applicable tank standard at 300 °C (DR-55/DR-58)_

### P-201A/B — storage circuit pump (centrifugal (no vendor curve, SR-2))

| Item | Value | Unit | Basis |
|---|---|---|---|
| Normal flow | 6.30005 | kg/s | design flow |
| Min / max flow | 1.89 / 7.8751 | kg/s | turndown 0.30 / 1.25 |
| Δp normal / min / max | 60921 / 9347.7 / 92439 | Pa | circuit (line + equipment + static) |
| Head normal | 6.79678 | m | [] |
| Rated head (1.10 × H_max) | 11.3444 | m | A-090 |
| Rated flow | 0.00861605 | m3/s | [] |
| Shaft power at rated point | 1460.17 | W | eta_p 0.60 (A-094) |
| Installed motor (IEC) | 3000 | W | SF 1.15 x max(design, cold) |
| Electrical input at normal flow | 777.632 | W | eta_m 0.90 |
| NPSHa minimum | 11.309 | m | NPSH3 3 m assumed (A-097) |
| Suction temperature | 433.15 | K | [] |
| Max suction / discharge velocity | 0.66749 / 2.0432 | m/s | limits 1.0 / 2.5 |

_Note: No vendor model; duty point only_

### P-101A/B — storage circuit pump (centrifugal (no vendor curve, SR-2))

| Item | Value | Unit | Basis |
|---|---|---|---|
| Normal flow | 7.42738 | kg/s | design flow |
| Min / max flow | 2.2282 / 9.2842 | kg/s | turndown 0.30 / 1.25 |
| Δp normal / min / max | 4.5516e+05 / 4.2671e+05 / 4.7219e+05 | Pa | circuit (line + equipment + static) |
| Head normal | 50.781 | m | [] |
| Rated head (1.10 × H_max) | 57.9492 | m | A-090 |
| Rated flow | 0.0101578 | m3/s | [] |
| Shaft power at rated point | 8793.51 | W | eta_p 0.60 (A-094) |
| Installed motor (IEC) | 11000 | W | SF 1.15 x max(design, cold) |
| Electrical input at normal flow | 6849.58 | W | eta_m 0.90 |
| NPSHa minimum | 17.7639 | m | NPSH3 3 m assumed (A-097) |
| Suction temperature | 433.15 | K | [] |
| Max suction / discharge velocity | 0.78693 / 2.1302 | m/s | limits 1.0 / 2.5 |

_Note: No vendor model; duty point only_

### E-201 — discharge heat exchanger (shell-and-tube)

| Item | Value | Unit | Basis |
|---|---|---|---|
| Type / shells / passes | 1-1, N = 2, Np = 1 | - | search CALC-11 |
| Duty | 2.003e+06 | W | Q_user + casing loss |
| Tubes per shell / length | 101 / 6.1 | - / m | [] |
| Shell ID | 0.279886 | m | [] |
| Installed area | 73.7439 | m2 | margin 15 % |
| U service / clean | 583.82 / 786.81 | W/(m2*K) | fouling A-116 |
| LMTD / F | 53.571 / 1 | K / - | [] |
| Storage-side ΔP | 27917.1 | Pa | budget 50 kPa (A-119) |
| Tube / shell Re | 54096 / 8465.5 | - | Gnielinski / Kern ranges |

_Note: PRELIMINARY thermal-hydraulic sizing (ε-NTU, Gnielinski, Kern); not a TEMA/vendor rating (SR-6)_

### E-701 — vent condenser (double pipe (screening))

| Item | Value | Unit | Basis |
|---|---|---|---|
| Design duty | 1000 | W | [] |
| U (SRC-54 lower bound) | 20 | W/(m2*K) | [] |
| LMTD | 47.4163 | K | [] |
| Installed area | 1.58174 | m2 | [] |

_Note: screening_

## Case D (Alt-2)


### TES-301A-D — Concrete storage modules with T66 registers (precast modules)

| Item | Value | Unit | Basis |
|---|---|---|---|
| Modules | 4 | - | ceil(V/V_module) |
| Module volume | 69.12 | m3 | A-071 |
| Storage volume | 252.71 | m3 | computed |
| Concrete mass | 560003 | kg | computed |
| Register tube length | 15011 | m | SRC-09 density |
| Oil inventory | 6.31076 | m3 | register + loop + headers |
| Expansion tank TK-302 | 2.60955 | m3 | CALC-07 C2 |
| Insulation thickness | 0.4 | m | economic |
| Standing loss at 27 °C, 5 m/s | 10144.2 | W | CALC-08 model |

_Note: concrete cp/k screening values (U-10r)_

### P-201A/B — storage circuit pump (centrifugal (no vendor curve, SR-2))

| Item | Value | Unit | Basis |
|---|---|---|---|
| Normal flow | 6.30005 | kg/s | design flow |
| Min / max flow | 1.89 / 7.8751 | kg/s | turndown 0.30 / 1.25 |
| Δp normal / min / max | 77079 / 8510.6 / 1.1911e+05 | Pa | circuit (line + equipment + static) |
| Head normal | 8.59944 | m | [] |
| Rated head (1.10 × H_max) | 14.6178 | m | A-090 |
| Rated flow | 0.00861605 | m3/s | [] |
| Shaft power at rated point | 1881.5 | W | eta_p 0.60 (A-094) |
| Installed motor (IEC) | 3000 | W | SF 1.15 x max(design, cold) |
| Electrical input at normal flow | 983.879 | W | eta_m 0.90 |
| NPSHa minimum | 15.0192 | m | NPSH3 3 m assumed (A-097) |
| Suction temperature | 433.15 | K | [] |
| Max suction / discharge velocity | 0.66749 / 2.0432 | m/s | limits 1.0 / 2.5 |

_Note: No vendor model; duty point only_

### E-201 — discharge heat exchanger (shell-and-tube)

| Item | Value | Unit | Basis |
|---|---|---|---|
| Type / shells / passes | 1-2N, N = 2, Np = 4 | - | search CALC-11 |
| Duty | 2.003e+06 | W | Q_user + casing loss |
| Tubes per shell / length | 276 / 3.66 | - / m | [] |
| Shell ID | 0.452877 | m | [] |
| Installed area | 120.911 | m2 | margin 16 % |
| U service / clean | 557.53 / 739.8 | W/(m2*K) | fouling A-116 |
| LMTD / F | 41.328 / 0.83072 | K / - | [] |
| Storage-side ΔP | 25736.9 | Pa | budget 50 kPa (A-119) |
| Tube / shell Re | 79183 / 6563.2 | - | Gnielinski / Kern ranges |

_Note: PRELIMINARY thermal-hydraulic sizing (ε-NTU, Gnielinski, Kern); not a TEMA/vendor rating (SR-6)_
