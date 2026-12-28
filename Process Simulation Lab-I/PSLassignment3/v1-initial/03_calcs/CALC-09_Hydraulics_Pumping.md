# CALC-09 — Hydraulics, Pressure Drop and Pumping

**Status:** DRAFT (P09), 2026-11-21. Computed with `03_calcs/calc09_engine.py`. **Layout, lengths, elevations and fitting counts are [ASSUMED-ILLUSTRATIVE] (A-086).** See the isometric sketch `figures/P09_isometric.png`. Preliminary academic calculation, not a piping design.
**Gate note:** The P08 decisions were not returned with this prompt. Defaults remain: N₂ cushion (base), a project-specific basis for the 300 °C tanks, and foundation cooling for Alt-1/2 (P11).

## 1 Basis

| Item | Basis | Source / label |
|---|---|---|
| Flows | ṁ_ch = Q̇_ch/Δh_store; ṁ_dis = (Q̇_dis/η_dis)/Δh_store. Cases: min = 0.30×normal (DBP-23 turndown), max = 1.25×normal (A-087 design margin, also covering falling outlet temperature late in discharge) | CALC-07 |
| Pipe | ASME B36.10M Sch 40 carbon steel, ε_r = 0.045 mm | dims standard (VERIFY, OI-25); A-045 |
| Velocity limits | Pump suction ≤ 1.0 m/s; discharge/other ≤ 2.5 m/s (DBP-25). Consistent with boiler-feed suction 0.5–1.0 and discharge 1.5–2.5 m/s (SRC-50), and well below the Hydraulic Institute 4.5 m/s discharge maximum (SRC-51) | sourced |
| Friction | Laminar 64/Re; turbulent Colebrook (Newton, |Δx|<1e-12) with Haaland compared; 2300–4000 Churchill, flagged | EQ-H03…H06 |
| Minor losses | 3-K method K = K₁/Re + K_i(1 + K_d/D_in^0.3). Elbow 90° flanged r/D=1 (800, 0.091, 4.0); gate (300, 0.037, 3.9); swing check (1500, 0.46, 4.0); tee run (200, 0.091, 4.0); tee branch K = 2.0; entrance 0.5; exit 1.0 | SRC-48/49; entrance/exit A-091. Published K vary ±25–50 % (HI, SRC-52) → U-14 |
| Equipment | HX-D storage side 0.5 bar at normal flow ∝ Q² (A-088, P11 to compute); strainer 0.1 bar at normal ∝ Q² (A-093); diffuser/distributor K = 2.0 on nozzle velocity (A-092); Alt-2 module headers 0.2 bar (A-095) | assumed |
| Packed bed (Alt-1) | Ergun EQ-H11, φ = 0.25 (SRC-06), d = Sauter mean of a 2:1 (mass) 19 mm/2 mm mix = 4.96 mm × sphericity 0.65 (A-098) = 3.2 mm | validity flag OI-28 |
| Pumps | η_p = 0.60 (A-094), η_motor = 0.90 (A-094), sizing margin SF = 1.15 on shaft power (A-094), TDH margin +10 % at max flow (A-090), IEC standard motor ratings (A-099). NPSH3 = 3.0 m (A-097, no vendor curve). NPSH margin per ANSI/HI 9.6.1-2017: ratio ≥ 1.3 (boiler-feed AOR, applied to hot water) and ≥ 1.0 m minimum (chemical-process AOR), whichever is larger | SRC-53 |
| Pump location | **Discharge pumps sit on the cold leg (after HX-D)**: lower vapour pressure, viscosity favourable, seals at 150–160 °C instead of 210–300 °C. Alt-1 charge pump P-101 draws from the tank bottom (cold end). Field-side pumps are outside the boundary; charge circuits report the differential needed at S-101/S-102 | design choice |

## 2 Line list and size selection (3 candidates; selected = smallest meeting the velocity limit at max flow)

| Case | Tag | NPS | v at max flow (m/s) | Friction gradient (bar/100 m) | Meets limit |
|---|---|---|---|---|---|
| Base | L-101 | 3 | 2.796 | 1.0873 | no |
| Base | L-101 | 4 | 1.623 | 0.2905 | yes |
| Base | L-101 | 5 | 1.033 | 0.0985 | yes |
| Base | L-102 | 2 | 1.541 | 0.6732 | yes |
| Base | L-102 | 2.5 | 1.080 | 0.2944 | yes |
| Base | L-102 | 3 | 0.699 | 0.1086 | yes |
| Base | L-103 | 2 | 1.432 | 0.4781 | yes |
| Base | L-103 | 2.5 | 1.004 | 0.2006 | yes |
| Base | L-103 | 3 | 0.649 | 0.0701 | yes |
| Base | L-104 | 3 | 2.598 | 0.8782 | no |
| Base | L-104 | 4 | 1.508 | 0.2284 | yes |
| Base | L-104 | 5 | 0.960 | 0.0757 | yes |
| Base | L-201 | 3 | 2.371 | 0.8937 | yes |
| Base | L-201 | 4 | 1.377 | 0.2477 | yes |
| Base | L-201 | 5 | 0.876 | 0.0869 | yes |
| Base | L-202 | 3 | 2.203 | 0.8850 | no |
| Base | L-202 | 4 | 1.279 | 0.2449 | no |
| Base | L-202 | 5 | 0.814 | 0.0856 | yes |
| Base | L-203 | 3 | 2.203 | 0.9669 | yes |
| Base | L-203 | 4 | 1.279 | 0.2738 | yes |
| Base | L-203 | 5 | 0.814 | 0.0977 | yes |
| Base | R-401 | 2 | 1.166 | 0.2920 | yes |
| Base | R-401 | 2.5 | 0.817 | 0.1213 | yes |
| Alt-1 | L-101 | 3 | 2.409 | 0.7909 | yes |
| Alt-1 | L-101 | 4 | 1.399 | 0.2142 | yes |
| Alt-1 | L-101 | 5 | 0.890 | 0.0736 | yes |
| Alt-1 | L-102 | 4 | 1.237 | 0.2934 | no |
| Alt-1 | L-102 | 5 | 0.787 | 0.1066 | yes |
| Alt-1 | L-102 | 6 | 0.545 | 0.0473 | yes |
| Alt-1 | L-103 | 3 | 2.130 | 0.7599 | yes |
| Alt-1 | L-103 | 4 | 1.237 | 0.2100 | yes |
| Alt-1 | L-103 | 5 | 0.787 | 0.0732 | yes |
| Alt-1 | L-201 | 3 | 2.043 | 0.5760 | yes |
| Alt-1 | L-201 | 4 | 1.186 | 0.1573 | yes |
| Alt-1 | L-201 | 5 | 0.755 | 0.0545 | yes |
| Alt-1 | L-202 | 4 | 1.049 | 0.1858 | no |
| Alt-1 | L-202 | 5 | 0.668 | 0.0662 | yes |
| Alt-1 | L-202 | 6 | 0.462 | 0.0289 | yes |
| Alt-1 | L-203 | 3 | 1.807 | 0.7339 | yes |
| Alt-1 | L-203 | 4 | 1.049 | 0.2122 | yes |
| Alt-1 | L-203 | 5 | 0.668 | 0.0768 | yes |
| Alt-1 | R-401 | 2 | 0.956 | 0.2658 | yes |
| Alt-1 | R-401 | 2.5 | 0.670 | 0.1157 | yes |
| Alt-2 | L-101 | 3 | 2.409 | 0.7909 | yes |
| Alt-2 | L-101 | 4 | 1.399 | 0.2142 | yes |
| Alt-2 | L-101 | 5 | 0.890 | 0.0736 | yes |
| Alt-2 | L-102 | 3 | 2.130 | 0.6598 | yes |
| Alt-2 | L-102 | 4 | 1.237 | 0.1781 | yes |
| Alt-2 | L-102 | 5 | 0.787 | 0.0609 | yes |
| Alt-2 | L-201 | 3 | 2.043 | 0.5553 | yes |
| Alt-2 | L-201 | 4 | 1.186 | 0.1499 | yes |
| Alt-2 | L-201 | 5 | 0.755 | 0.0514 | yes |
| Alt-2 | L-202 | 4 | 1.049 | 0.2193 | no |
| Alt-2 | L-202 | 5 | 0.668 | 0.0792 | yes |
| Alt-2 | L-202 | 6 | 0.462 | 0.0349 | yes |
| Alt-2 | L-203 | 3 | 1.807 | 0.6497 | yes |
| Alt-2 | L-203 | 4 | 1.049 | 0.1841 | yes |
| Alt-2 | L-203 | 5 | 0.668 | 0.0655 | yes |
| Alt-2 | R-401 | 2 | 0.956 | 0.2658 | yes |
| Alt-2 | R-401 | 2.5 | 0.670 | 0.1157 | yes |

Line list: `03_calcs/Line_List.csv`. Branch lines carry 1/N of the flow (base: N = 4 vessels in parallel). Drain lines (vessel bottom drains → blowdown cooler; oil drains → drain tank) are intermittent, gravity or pressure-driven, and are listed in P11 but not calculated.

## 3 Segment results — every segment, every flow case (normal temperatures)

### Base

| Tag | Case | ṁ (kg/s) | NPS | v (m/s) | Re | Regime / correlation | f (ref) | f (Haaland) | Δ% | ΣK | ΔP major (kPa) | ΔP minor (kPa) | ρgΔz (kPa) | μ source |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L-101 | min | 2.729 | 4 | 0.390 | 2.656e+05 | turbulent Colebrook (Haaland check) | 0.01804 | 0.01788 | -0.89 | 3.81 | 0.457 | 0.247 | 97.61 | IAPWS-95 |
| L-101 | normal | 9.098 | 4 | 1.299 | 8.852e+05 | turbulent Colebrook (Haaland check) | 0.01685 | 0.01680 | -0.29 | 3.80 | 4.742 | 2.730 | 97.61 | IAPWS-95 |
| L-101 | max | 11.373 | 4 | 1.623 | 1.106e+06 | turbulent Colebrook (Haaland check) | 0.01674 | 0.01670 | -0.21 | 3.79 | 7.357 | 4.263 | 97.61 | IAPWS-95 |
| L-102 | min | 0.682 | 2 | 0.370 | 1.294e+05 | turbulent Colebrook (Haaland check) | 0.02116 | 0.02097 | -0.90 | 2.94 | 0.235 | 0.171 | 0.00 | IAPWS-95 |
| L-102 | normal | 2.275 | 2 | 1.233 | 4.312e+05 | turbulent Colebrook (Haaland check) | 0.01969 | 0.01963 | -0.30 | 2.93 | 2.431 | 1.896 | 0.00 | IAPWS-95 |
| L-102 | max | 2.843 | 2 | 1.541 | 5.390e+05 | turbulent Colebrook (Haaland check) | 0.01954 | 0.01950 | -0.22 | 2.92 | 3.771 | 2.961 | 0.00 | IAPWS-95 |
| L-103 | min | 0.682 | 2 | 0.344 | 9.042e+04 | turbulent Colebrook (Haaland check) | 0.02192 | 0.02168 | -1.08 | 1.33 | 0.226 | 0.072 | -9.00 | IAPWS-95 |
| L-103 | normal | 2.275 | 2 | 1.145 | 3.014e+05 | turbulent Colebrook (Haaland check) | 0.01999 | 0.01990 | -0.46 | 1.31 | 2.293 | 0.790 | -9.00 | IAPWS-95 |
| L-103 | max | 2.843 | 2 | 1.432 | 3.768e+05 | turbulent Colebrook (Haaland check) | 0.01979 | 0.01972 | -0.36 | 1.31 | 3.548 | 1.233 | -9.00 | IAPWS-95 |
| L-104 | min | 2.729 | 4 | 0.362 | 1.856e+05 | turbulent Colebrook (Haaland check) | 0.01865 | 0.01845 | -1.08 | 2.14 | 0.439 | 0.129 | 0.00 | IAPWS-95 |
| L-104 | normal | 9.098 | 4 | 1.207 | 6.187e+05 | turbulent Colebrook (Haaland check) | 0.01710 | 0.01702 | -0.44 | 2.12 | 4.469 | 1.420 | 0.00 | IAPWS-95 |
| L-104 | max | 11.373 | 4 | 1.508 | 7.734e+05 | turbulent Colebrook (Haaland check) | 0.01694 | 0.01688 | -0.34 | 2.12 | 6.918 | 2.217 | 0.00 | IAPWS-95 |
| L-201 | min | 2.315 | 3 | 0.569 | 2.956e+05 | turbulent Colebrook (Haaland check) | 0.01865 | 0.01853 | -0.68 | 4.40 | 0.992 | 0.609 | -89.24 | IAPWS-95 |
| L-201 | normal | 7.717 | 3 | 1.897 | 9.854e+05 | turbulent Colebrook (Haaland check) | 0.01772 | 0.01769 | -0.16 | 4.39 | 10.471 | 6.742 | -89.24 | IAPWS-95 |
| L-201 | max | 9.646 | 3 | 2.371 | 1.232e+06 | turbulent Colebrook (Haaland check) | 0.01763 | 0.01761 | -0.09 | 4.39 | 16.279 | 10.532 | -89.24 | IAPWS-95 |
| L-202 | min | 2.315 | 5 | 0.195 | 1.256e+05 | turbulent Colebrook (Haaland check) | 0.01907 | 0.01882 | -1.32 | 0.77 | 0.013 | 0.014 | -4.50 | IAPWS-95 |
| L-202 | normal | 7.717 | 5 | 0.651 | 4.186e+05 | turbulent Colebrook (Haaland check) | 0.01686 | 0.01673 | -0.76 | 0.76 | 0.128 | 0.148 | -4.50 | IAPWS-95 |
| L-202 | max | 9.646 | 5 | 0.814 | 5.233e+05 | turbulent Colebrook (Haaland check) | 0.01661 | 0.01651 | -0.64 | 0.76 | 0.197 | 0.231 | -4.50 | IAPWS-95 |
| L-203 | min | 2.315 | 3 | 0.529 | 2.066e+05 | turbulent Colebrook (Haaland check) | 0.01915 | 0.01899 | -0.87 | 6.19 | 0.947 | 0.795 | 9.00 | IAPWS-95 |
| L-203 | normal | 7.717 | 3 | 1.763 | 6.888e+05 | turbulent Colebrook (Haaland check) | 0.01790 | 0.01785 | -0.28 | 6.17 | 9.832 | 8.802 | 9.00 | IAPWS-95 |
| L-203 | max | 9.646 | 3 | 2.203 | 8.610e+05 | turbulent Colebrook (Haaland check) | 0.01778 | 0.01775 | -0.20 | 6.17 | 15.257 | 13.749 | 9.00 | IAPWS-95 |
| R-401 | min | 2.315 | 2 | 1.166 | 3.068e+05 | turbulent Colebrook (Haaland check) | 0.01997 | 0.01988 | -0.45 | 1.31 | 3.561 | 0.819 | 0.00 | IAPWS-95 |
| R-401 | normal | 2.315 | 2 | 1.166 | 3.068e+05 | turbulent Colebrook (Haaland check) | 0.01997 | 0.01988 | -0.45 | 1.31 | 3.561 | 0.819 | 0.00 | IAPWS-95 |
| R-401 | max | 2.315 | 2 | 1.166 | 3.068e+05 | turbulent Colebrook (Haaland check) | 0.01997 | 0.01988 | -0.45 | 1.31 | 3.561 | 0.819 | 0.00 | IAPWS-95 |

### Alt-1

| Tag | Case | ṁ (kg/s) | NPS | v (m/s) | Re | Regime / correlation | f (ref) | f (Haaland) | Δ% | ΣK | ΔP major (kPa) | ΔP minor (kPa) | ρgΔz (kPa) | μ source |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L-101 | min | 2.228 | 3 | 0.578 | 8.835e+04 | turbulent Colebrook (Haaland check) | 0.02097 | 0.02070 | -1.27 | 4.10 | 1.454 | 0.553 | 66.10 | SRC-03 table |
| L-101 | normal | 7.428 | 3 | 1.927 | 2.945e+05 | turbulent Colebrook (Haaland check) | 0.01866 | 0.01853 | -0.68 | 4.04 | 14.377 | 6.069 | 66.10 | SRC-03 table |
| L-101 | max | 9.285 | 3 | 2.409 | 3.681e+05 | turbulent Colebrook (Haaland check) | 0.01841 | 0.01830 | -0.56 | 4.04 | 22.162 | 9.473 | 66.10 | SRC-03 table |
| L-102 | min | 2.228 | 5 | 0.189 | 1.658e+04 | turbulent Colebrook (Haaland check) | 0.02780 | 0.02756 | -0.86 | 1.37 | 0.021 | 0.022 | -0.90 | SRC-03 table |
| L-102 | normal | 7.428 | 5 | 0.630 | 5.526e+04 | turbulent Colebrook (Haaland check) | 0.02170 | 0.02139 | -1.40 | 1.29 | 0.184 | 0.234 | -0.90 | SRC-03 table |
| L-102 | max | 9.285 | 5 | 0.787 | 6.908e+04 | turbulent Colebrook (Haaland check) | 0.02088 | 0.02058 | -1.41 | 1.28 | 0.277 | 0.363 | -0.90 | SRC-03 table |
| L-103 | min | 2.228 | 3 | 0.511 | 2.728e+04 | turbulent Colebrook (Haaland check) | 0.02544 | 0.02512 | -1.25 | 4.41 | 1.560 | 0.527 | 0.00 | SRC-03 table |
| L-103 | normal | 7.428 | 3 | 1.704 | 9.092e+04 | turbulent Colebrook (Haaland check) | 0.02089 | 0.02063 | -1.26 | 4.24 | 14.234 | 5.624 | 0.00 | SRC-03 table |
| L-103 | max | 9.285 | 3 | 2.130 | 1.137e+05 | turbulent Colebrook (Haaland check) | 0.02032 | 0.02009 | -1.17 | 4.22 | 21.640 | 8.756 | 0.00 | SRC-03 table |
| L-201 | min | 1.890 | 3 | 0.490 | 7.494e+04 | turbulent Colebrook (Haaland check) | 0.02144 | 0.02116 | -1.31 | 2.09 | 0.535 | 0.203 | -58.18 | SRC-03 table |
| L-201 | normal | 6.301 | 3 | 1.635 | 2.498e+05 | turbulent Colebrook (Haaland check) | 0.01887 | 0.01873 | -0.77 | 2.06 | 5.231 | 2.223 | -58.18 | SRC-03 table |
| L-201 | max | 7.876 | 3 | 2.043 | 3.123e+05 | turbulent Colebrook (Haaland check) | 0.01859 | 0.01847 | -0.65 | 2.06 | 8.051 | 3.469 | -58.18 | SRC-03 table |
| L-202 | min | 1.890 | 5 | 0.160 | 1.406e+04 | turbulent Colebrook (Haaland check) | 0.02890 | 0.02869 | -0.72 | 0.89 | 0.013 | 0.010 | -4.48 | SRC-03 table |
| L-202 | normal | 6.301 | 5 | 0.534 | 4.687e+04 | turbulent Colebrook (Haaland check) | 0.02236 | 0.02205 | -1.37 | 0.80 | 0.114 | 0.104 | -4.48 | SRC-03 table |
| L-202 | max | 7.876 | 5 | 0.668 | 5.859e+04 | turbulent Colebrook (Haaland check) | 0.02147 | 0.02117 | -1.41 | 0.79 | 0.171 | 0.161 | -4.48 | SRC-03 table |
| L-203 | min | 1.890 | 3 | 0.434 | 2.314e+04 | turbulent Colebrook (Haaland check) | 0.02629 | 0.02598 | -1.18 | 4.69 | 0.580 | 0.403 | 0.90 | SRC-03 table |
| L-203 | normal | 6.301 | 3 | 1.446 | 7.712e+04 | turbulent Colebrook (Haaland check) | 0.02135 | 0.02108 | -1.31 | 4.53 | 5.235 | 4.324 | 0.90 | SRC-03 table |
| L-203 | max | 7.876 | 3 | 1.807 | 9.640e+04 | turbulent Colebrook (Haaland check) | 0.02073 | 0.02048 | -1.24 | 4.51 | 7.941 | 6.736 | 0.90 | SRC-03 table |
| R-401 | min | 1.890 | 2 | 0.956 | 3.435e+04 | turbulent Colebrook (Haaland check) | 0.02505 | 0.02473 | -1.29 | 2.38 | 2.991 | 0.995 | 0.00 | SRC-03 table |
| R-401 | normal | 1.890 | 2 | 0.956 | 3.435e+04 | turbulent Colebrook (Haaland check) | 0.02505 | 0.02473 | -1.29 | 2.38 | 2.991 | 0.995 | 0.00 | SRC-03 table |
| R-401 | max | 1.890 | 2 | 0.956 | 3.435e+04 | turbulent Colebrook (Haaland check) | 0.02505 | 0.02473 | -1.29 | 2.38 | 2.991 | 0.995 | 0.00 | SRC-03 table |

### Alt-2

| Tag | Case | ṁ (kg/s) | NPS | v (m/s) | Re | Regime / correlation | f (ref) | f (Haaland) | Δ% | ΣK | ΔP major (kPa) | ΔP minor (kPa) | ρgΔz (kPa) | μ source |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L-101 | min | 2.228 | 3 | 0.578 | 8.835e+04 | turbulent Colebrook (Haaland check) | 0.02097 | 0.02070 | -1.27 | 4.10 | 1.454 | 0.553 | 19.02 | SRC-03 table |
| L-101 | normal | 7.428 | 3 | 1.927 | 2.945e+05 | turbulent Colebrook (Haaland check) | 0.01866 | 0.01853 | -0.68 | 4.04 | 14.377 | 6.069 | 19.02 | SRC-03 table |
| L-101 | max | 9.285 | 3 | 2.409 | 3.681e+05 | turbulent Colebrook (Haaland check) | 0.01841 | 0.01830 | -0.56 | 4.04 | 22.162 | 9.473 | 19.02 | SRC-03 table |
| L-102 | min | 2.228 | 3 | 0.511 | 2.728e+04 | turbulent Colebrook (Haaland check) | 0.02544 | 0.02512 | -1.25 | 2.43 | 1.560 | 0.291 | -21.51 | SRC-03 table |
| L-102 | normal | 7.428 | 3 | 1.704 | 9.092e+04 | turbulent Colebrook (Haaland check) | 0.02089 | 0.02063 | -1.26 | 2.30 | 14.234 | 3.056 | -21.51 | SRC-03 table |
| L-102 | max | 9.285 | 3 | 2.130 | 1.137e+05 | turbulent Colebrook (Haaland check) | 0.02032 | 0.02009 | -1.17 | 2.29 | 21.640 | 4.752 | -21.51 | SRC-03 table |
| L-201 | min | 1.890 | 3 | 0.490 | 7.494e+04 | turbulent Colebrook (Haaland check) | 0.02144 | 0.02116 | -1.31 | 2.31 | 0.669 | 0.225 | -11.10 | SRC-03 table |
| L-201 | normal | 6.301 | 3 | 1.635 | 2.498e+05 | turbulent Colebrook (Haaland check) | 0.01887 | 0.01873 | -0.77 | 2.27 | 6.539 | 2.448 | -11.10 | SRC-03 table |
| L-201 | max | 7.876 | 3 | 2.043 | 3.123e+05 | turbulent Colebrook (Haaland check) | 0.01859 | 0.01847 | -0.65 | 2.26 | 10.063 | 3.818 | -11.10 | SRC-03 table |
| L-202 | min | 1.890 | 5 | 0.160 | 1.406e+04 | turbulent Colebrook (Haaland check) | 0.02890 | 0.02869 | -0.72 | 1.22 | 0.013 | 0.014 | -4.48 | SRC-03 table |
| L-202 | normal | 6.301 | 5 | 0.534 | 4.687e+04 | turbulent Colebrook (Haaland check) | 0.02236 | 0.02205 | -1.37 | 1.12 | 0.114 | 0.145 | -4.48 | SRC-03 table |
| L-202 | max | 7.876 | 5 | 0.668 | 5.859e+04 | turbulent Colebrook (Haaland check) | 0.02147 | 0.02117 | -1.41 | 1.11 | 0.171 | 0.225 | -4.48 | SRC-03 table |
| L-203 | min | 1.890 | 3 | 0.434 | 2.314e+04 | turbulent Colebrook (Haaland check) | 0.02629 | 0.02598 | -1.18 | 4.46 | 0.725 | 0.383 | 17.03 | SRC-03 table |
| L-203 | normal | 6.301 | 3 | 1.446 | 7.712e+04 | turbulent Colebrook (Haaland check) | 0.02135 | 0.02108 | -1.31 | 4.25 | 6.544 | 4.060 | 17.03 | SRC-03 table |
| L-203 | max | 7.876 | 3 | 1.807 | 9.640e+04 | turbulent Colebrook (Haaland check) | 0.02073 | 0.02048 | -1.24 | 4.23 | 9.927 | 6.316 | 17.03 | SRC-03 table |
| R-401 | min | 1.890 | 2 | 0.956 | 3.435e+04 | turbulent Colebrook (Haaland check) | 0.02505 | 0.02473 | -1.29 | 2.38 | 2.991 | 0.995 | 49.30 | SRC-03 table |
| R-401 | normal | 1.890 | 2 | 0.956 | 3.435e+04 | turbulent Colebrook (Haaland check) | 0.02505 | 0.02473 | -1.29 | 2.38 | 2.991 | 0.995 | 49.30 | SRC-03 table |
| R-401 | max | 1.890 | 2 | 0.956 | 3.435e+04 | turbulent Colebrook (Haaland check) | 0.02505 | 0.02473 | -1.29 | 2.38 | 2.991 | 0.995 | 49.30 | SRC-03 table |

**Regime check:** at design temperatures 63 of 63 segment-cases are turbulent, 0 transitional and 0 laminar. Where Re ≥ 4000, Haaland agrees with Colebrook to within 1.41 % (max over all turbulent segment-cases). Validity: Colebrook 4000 ≤ Re ≤ 1e8 ✓.

## 4 Pump circuits: system ΔP, head, power, NPSH

Pump differential pressure: **Δp_pump = (p_end − p_start) + Σ line friction + Σ equipment/bed ΔP + Σ ρ·g·Δz along the flow path.** In closed loops through one vessel, p_end = p_start. Static terms then cancel except for the hot/cold density difference (thermosiphon). EQ-H12/H13.

### Base — P-201

| Item | min | normal | max |
|---|---|---|---|
| ṁ (kg/s) / Q (m³/h) | 2.32 / 9.1 | 7.72 / 30.3 | 9.65 / 37.8 |
| (a) end − start pressure (kPa) | 0.0 | 0.0 | 0.0 |
| (b) line friction (kPa) | 3.37 | 36.12 | 56.24 |
| (c) equipment/bed (kPa) | 5.43 | 60.37 | 94.33 |
| (d) static ρgΔz incl. vessel column (kPa) | 3.56 | 3.56 | 3.56 |
| **Δp_pump (kPa) / head (m)** | **12.4 / 1.37** | **100.1 / 11.11** | **154.1 / 17.12** |
| NPSHa (m); required ≥ 4.0 m | 214.4 | 206.6 | 201.8 |

Equipment items at normal flow: Top diffuser (exit to line), K=2 on NPS 3 nozzle: 0.19 kPa; Bottom diffuser (entry to vessel): 0.18 kPa; HX-D storage side (A-088): 50.00 kPa; Suction strainer (A-093): 10.00 kPa.

**Pump basis:** rated point Q_r = 37.8 m³/h (max case), TDH_r = 1.10 × 17.12 = **18.83 m**; P_hyd = 1.781 kW; P_shaft = P_hyd/η_p = **2.969 kW**; motor ≥ SF × P_shaft = 3.415 kW → **4.0 kW IEC frame**; electrical input at normal flow = 1.557 kW. NPSH margin ratio at max flow = 67.3 (required 1.3) → **PASS**. Sparing: **2 × 100 %** (duty/standby; A-100).

### Alt-1 — P-101

| Item | min | normal | max |
|---|---|---|---|
| ṁ (kg/s) / Q (m³/h) | 2.23 / 8.8 | 7.43 / 29.3 | 9.29 / 36.6 |
| (a) end − start pressure (kPa) | 495.0 | 495.0 | 495.0 |
| (b) line friction (kPa) | 2.13 | 20.28 | 31.04 |
| (c) equipment/bed (kPa) | 1.15 | 11.46 | 17.74 |
| (d) static ρgΔz incl. vessel column (kPa) | -71.58 | -71.58 | -71.58 |
| **Δp_pump (kPa) / head (m)** | **426.7 / 47.61** | **455.2 / 50.78** | **472.2 / 52.68** |
| NPSHa (m); required ≥ 4.0 m | 19.7 | 18.5 | 17.8 |

Equipment items at normal flow: Packed bed (downflow), Ergun: 0.57 kPa; Bottom distributor: 0.89 kPa; Suction strainer: 10.00 kPa.

**Pump basis:** rated point Q_r = 36.6 m³/h (max case), TDH_r = 1.10 × 52.68 = **57.95 m**; P_hyd = 5.277 kW; P_shaft = P_hyd/η_p = **8.794 kW**; motor ≥ SF × P_shaft = 10.114 kW → **11 kW IEC frame**; electrical input at normal flow = 6.850 kW. NPSH margin ratio at max flow = 5.9 (required 1.3) → **PASS**. Sparing: **2 × 100 %** (duty/standby; A-100).

### Alt-1 — P-201

| Item | min | normal | max |
|---|---|---|---|
| ṁ (kg/s) / Q (m³/h) | 1.89 / 7.4 | 6.30 / 24.8 | 7.88 / 31.0 |
| (a) end − start pressure (kPa) | 0.0 | 0.0 | 0.0 |
| (b) line friction (kPa) | 1.74 | 17.23 | 26.53 |
| (c) equipment/bed (kPa) | 5.67 | 61.85 | 96.50 |
| (d) static ρgΔz incl. vessel column (kPa) | 3.92 | 3.92 | 3.92 |
| **Δp_pump (kPa) / head (m)** | **11.3 / 1.26** | **83.0 / 9.26** | **127.0 / 14.16** |
| NPSHa (m); required ≥ 4.0 m | 18.7 | 11.7 | 7.5 |

Equipment items at normal flow: Bottom distributor, K=2 on NPS 4: 0.64 kPa; Packed bed, Ergun (u_s=0.190 mm/s, Re_p=1.06e+00): 0.48 kPa; Top distributor: 0.73 kPa; HX-D oil side (A-088): 50.00 kPa; Suction strainer: 10.00 kPa.

**Pump basis:** rated point Q_r = 31.0 m³/h (max case), TDH_r = 1.10 × 14.16 = **15.58 m**; P_hyd = 1.203 kW; P_shaft = P_hyd/η_p = **2.006 kW**; motor ≥ SF × P_shaft = 2.306 kW → **3.0 kW IEC frame**; electrical input at normal flow = 1.060 kW. NPSH margin ratio at max flow = 2.5 (required 1.3) → **PASS**. Sparing: **2 × 100 %** (duty/standby; A-100).

### Alt-2 — P-201

| Item | min | normal | max |
|---|---|---|---|
| ṁ (kg/s) / Q (m³/h) | 1.89 / 7.4 | 6.30 / 24.8 | 7.88 / 31.0 |
| (a) end − start pressure (kPa) | 0.0 | 0.0 | 0.0 |
| (b) line friction (kPa) | 2.03 | 19.85 | 30.52 |
| (c) equipment/bed (kPa) | 7.21 | 80.05 | 125.06 |
| (d) static ρgΔz incl. vessel column (kPa) | 1.45 | 1.45 | 1.45 |
| **Δp_pump (kPa) / head (m)** | **10.7 / 1.19** | **101.3 / 11.31** | **157.0 / 17.52** |
| NPSHa (m); required ≥ 4.0 m | 16.6 | 15.6 | 15.0 |

Equipment items at normal flow: Tube register, 1 368 tubes × 12 m, 14 mm ID (v=0.035 m/s, Re=632): 0.05 kPa; Module headers (allowance 0.2 bar, A-095): 20.00 kPa; HX-D oil side: 50.00 kPa; Suction strainer: 10.00 kPa.

**Pump basis:** rated point Q_r = 31.0 m³/h (max case), TDH_r = 1.10 × 17.52 = **19.27 m**; P_hyd = 1.488 kW; P_shaft = P_hyd/η_p = **2.481 kW**; motor ≥ SF × P_shaft = 2.853 kW → **3.0 kW IEC frame**; electrical input at normal flow = 1.294 kW. NPSH margin ratio at max flow = 5.0 (required 1.3) → **PASS**. Sparing: **2 × 100 %** (duty/standby; A-100).

Figure: `03_calcs/figures/P09_system_curves.png`. The pump curves are illustrative quadratics, not vendor data (SR-2).

## 5 Charge circuits — differential required at the heat-source interface (field pump outside the boundary)

| Case | Flow case | Line friction (kPa) | Equipment (kPa) | Static (kPa) | Required p(S-101) − p(S-102) or p(S-101) − p_tank (kPa) |
|---|---|---|---|---|---|
| Base | min | 1.98 | 0.05 | 0.30 | **2.33** |
| Base | normal | 20.77 | 0.51 | 0.30 | **21.59** |
| Base | max | 32.27 | 0.80 | 0.30 | **33.38** |
| Alt-1 | min | 4.14 | 0.09 | 65.21 | **69.44** |
| Alt-1 | normal | 40.72 | 1.01 | 65.21 | **106.94** |
| Alt-1 | max | 62.67 | 1.58 | 65.21 | **129.46** |
| Alt-2 | min | 3.86 | 1.82 | -2.49 | **3.19** |
| Alt-2 | normal | 37.74 | 20.05 | -2.49 | **55.30** |
| Alt-2 | max | 58.03 | 31.32 | -2.49 | **86.86** |

For Alt-1 the charge inflow discharges into an atmospheric tank, so the value is the pressure above the blanket needed at S-101. The cold return is pumped by P-101 (§4). These differentials are boundary conditions handed to the field side (outside the boundary).

## 6 Control valve authority and turndown: VFD vs throttling

Flow control on the pumped circuits. (i) **Throttling:** FCV in the pump discharge, sized for authority N = ΔP_valve/(ΔP_valve + ΔP_system,dyn) ≥ 0.33 at normal flow (A-089), with ΔP_valve,normal = max(50 kPa, 0.5 × ΔP_system,dyn). (ii) **VFD:** no control valve; speed follows the system curve. Energy at turndown (0.30 × normal) uses the illustrative pump curve H(Q) = H₀ − (H₀ − H_r)(Q/Q_r)², η(Q) = η_BEP·[2(Q/Q_r) − (Q/Q_r)²], VFD efficiency 0.95 (A-101).

| Pump | ΔP_system,dyn normal (kPa) | ΔP_valve normal (kPa) | Authority | Throttled input at turndown (kW) | VFD input at turndown (kW) | Saving |
|---|---|---|---|---|---|---|
| Base P-201 | 96.5 | 50.0 | 0.34 | 2.316 | 0.061 | 97 % |
| Alt-1 P-101 | 31.7 | 50.0 | 0.61 | 6.860 | 2.028 | 70 % |
| Alt-1 P-201 | 79.1 | 50.0 | 0.39 | 1.564 | 0.046 | 97 % |
| Alt-2 P-201 | 99.9 | 50.0 | 0.33 | 1.935 | 0.043 | 98 % |

**Minimum-flow protection:** turndown (30 %) is at the typical lower edge of continuous stable flow for small end-suction centrifugal pumps (A-102). A minimum-flow recirculation line R-401 (30 % of normal, orifice-restricted, with a flow-switch interlock) is provided on every pump. **Caveat on the saving percentages:** the VFD case keeps η_p at its BEP value and does not model the motor/VFD efficiency drop at very low load (a few % of rated power). The percentage savings are therefore **overstated**; only the direction is reliable. **Recommendation:** VFD on all pumps, with FCV omitted or kept as an isolation/backup throttle. The kW figures are small in absolute terms (≤ 7 kW), so the case rests on controllability and minimum-flow margin rather than energy.

## 7 Temperature / viscosity sensitivity (normal flow)

Each segment is re-evaluated at the low and high end of its temperature range, plus an oil cold-restart case with all oil segments at 60 °C (μ from CoolProp T66, flagged ±6 %; pump efficiency viscosity correction per HI not applied).

| Pump | Δp at T_nom (kPa) | at segment T_min | at segment T_max | Oil cold restart 60 °C | Worst case | Motor margin at worst case |
|---|---|---|---|---|---|---|
| Base P-201 | 100.1 | 97.1 | 101.0 | n/a | **T_max** | P_shaft 1.41 kW vs motor 4.0 kW → OK |
| Alt-1 P-101 | 455.2 | 455.2 | 455.1 | 461.5 | **cold restart 60 °C** | P_shaft 6.25 kW vs motor 11 kW → OK |
| Alt-1 P-201 | 83.0 | 80.0 | 83.4 | 130.8 | **cold restart 60 °C** | P_shaft 1.50 kW vs motor 3.0 kW → OK |
| Alt-2 P-201 | 101.3 | 100.6 | 101.0 | 155.3 | **cold restart 60 °C** | P_shaft 1.78 kW vs motor 3.0 kW → OK |

At cold restart the oil circuits go laminar/transitional in places. Restart is therefore done at reduced flow (VFD), with the store warming the line first. The lines are viscous-dominated below about 60 °C (CALC-08 §5).

## 8 SR-4 separation table (normal flow) — quantities are NOT summed except where a pump differential is explicitly built from (a)–(d)

| Case | (a) Vessel internal pressure (design / operating) | (b) Line friction ΔP (pumped circuit) | (c) Equipment/bed ΔP | (d) Static head term | Resulting pump Δp |
|---|---|---|---|---|---|
| Base | 25 bar(g) design / 23.20 bar(a) ullage; + 1.005 bar hydrostatic at bottom | 36.1 kPa | 60.4 kPa (HX 50, strainer 10, diffusers) | 3.56 kPa (thermosiphon only; closed loop) | 100.1 kPa |
| Alt-1 (P-201) | +5 kPa(g) blanket; oil column 73.4 kPa at floor | 17.2 kPa | 61.9 kPa (bed Ergun 0.482 kPa) | 3.92 kPa | 83.0 kPa |
| Alt-1 (P-101) | as above; S-102 interface 5 bar(g) (A-086) | 20.3 kPa | 11.5 kPa | -71.58 kPa | 455.2 kPa (incl. 495.0 kPa end-pressure rise) |
| Alt-2 | concrete atmospheric; register design 10 bar(g) (A-073); TK-302 +5 kPa(g) | 19.8 kPa | 80.0 kPa (register laminar) | 1.45 kPa | 101.3 kPa |

The base vessel internal pressure (≈23 bar(a)) is **not** a pump duty. In the closed discharge loop it acts on both suction and discharge and only raises NPSHa and the piping design pressure. The piping design pressure is therefore vessel pressure plus pump shut-off head, checked in §9.

## 9 Pipe wall check (screening)

- Base, NPS 3: P_d = 27.12 bar(g), t_req = P·D/[2(SE + PY)] = 0.87 mm (B31.3 form, S = 138.0 MPa secondary value as SA-516 proxy for SA-106 B, VERIFY) vs Sch 40 wall 5.49 mm less 12.5 % mill tolerance and 1.5 mm CA = 3.30 mm → OK
- Base, NPS 4: P_d = 27.12 bar(g), t_req = P·D/[2(SE + PY)] = 1.11 mm (B31.3 form, S = 138.0 MPa secondary value as SA-516 proxy for SA-106 B, VERIFY) vs Sch 40 wall 6.02 mm less 12.5 % mill tolerance and 1.5 mm CA = 3.77 mm → OK
- Base, NPS 5: P_d = 27.12 bar(g), t_req = P·D/[2(SE + PY)] = 1.38 mm (B31.3 form, S = 138.0 MPa secondary value as SA-516 proxy for SA-106 B, VERIFY) vs Sch 40 wall 6.55 mm less 12.5 % mill tolerance and 1.5 mm CA = 4.23 mm → OK
- Alt-1/Alt-2, NPS 3: P_d = 10.00 bar(g), t_req = P·D/[2(SE + PY)] = 0.34 mm (B31.3 form, S = 129.6 MPa secondary value as SA-516 proxy for SA-106 B, VERIFY) vs Sch 40 wall 5.49 mm less 12.5 % mill tolerance and 1.5 mm CA = 3.30 mm → OK
- Alt-1/Alt-2, NPS 4: P_d = 10.00 bar(g), t_req = P·D/[2(SE + PY)] = 0.44 mm (B31.3 form, S = 129.6 MPa secondary value as SA-516 proxy for SA-106 B, VERIFY) vs Sch 40 wall 6.02 mm less 12.5 % mill tolerance and 1.5 mm CA = 3.77 mm → OK
- Alt-1/Alt-2, NPS 5: P_d = 10.00 bar(g), t_req = P·D/[2(SE + PY)] = 0.54 mm (B31.3 form, S = 129.6 MPa secondary value as SA-516 proxy for SA-106 B, VERIFY) vs Sch 40 wall 6.55 mm less 12.5 % mill tolerance and 1.5 mm CA = 4.23 mm → OK

## 10 Summary for P10–P15

| Pump | Q_rated (m³/h) | TDH_rated (m) | P_shaft (kW) | Motor (kW) | Input at normal (kW) | NPSHa_min / req (m) |
|---|---|---|---|---|---|---|
| Base P-201 | 37.8 | 18.83 | 2.969 | 4.0 | 1.557 | 201.8 / 4.0 |
| Alt-1 P-101 | 36.6 | 57.95 | 8.794 | 11 | 6.850 | 17.8 / 4.0 |
| Alt-1 P-201 | 31.0 | 15.58 | 2.006 | 3.0 | 1.060 | 7.5 / 4.0 |
| Alt-2 P-201 | 31.0 | 19.27 | 2.481 | 3.0 | 1.294 | 15.0 / 4.0 |

## 11 Independent check (P09 instruction 9)

Differences: water properties from the processed P05 table at 25 bar (vs CoolProp at 23.2 bar); Swamee–Jain explicit friction (vs Colebrook); line data re-read from Line_List.csv; loop static integral written separately.

| Term | Independent (kPa) |
|---|---|
| Line friction | 36.28 |
| Equipment (diffusers, HX-D, strainer) | 60.37 |
| Static loop integral | 3.537 |

| Quantity | Independent | CALC-09 | Δ % | Result (tolerance 3 %) |
|---|---|---|---|---|
| Δp_pump normal (kPa) | 100.18 | 100.05 | +0.13 | PASS |

**Limitation:** the check shares the equipment-ΔP assumptions and layout (A-086…A-093), so it verifies the line hydraulics, property route and static integral, not the assumptions themselves.
