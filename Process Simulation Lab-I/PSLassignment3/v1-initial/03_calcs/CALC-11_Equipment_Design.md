# CALC-11 — Equipment Selection, Discharge Heat Exchangers and Auxiliaries

**Project:** ENERGY-025 · **Phase:** P11 · **Status:** DRAFT (preliminary, academic screening) · **Engine:** `calc11_engine.py` (design), `calc11_datasheets.py` (datasheets, register), `04_drawings/p11_drawings.py` (drawings, instrument index, tag check). Python stands in for hand calculation and the later MATLAB `equipment_sizing.m`. Nothing was run in MATLAB.

Labels: [CALCULATED] model output; [ASSUMED-ILLUSTRATIVE] A-numbers; [SOURCED] SRC-numbers. No vendor model numbers (SR-8). No code compliance is claimed (SR-6).

## 1 Equipment list and datasheets

28 datasheets cover every major item of the three configurations (`03_calcs/Datasheets/DS_*.md`, also `Datasheets_P11.xlsx`, one sheet each). Each has the 25 fields formed by the union of assignment §11.28–42 and Project §10 (tag/service, type, sparing, phase, capacity and turndown, normal/min/max flow, normal/design T and P, MOC, dimensions, duty/area, ΔP and head, power, insulation basis, corrosion/fouling allowance, nozzles, instrumentation, utilities, relief/safeguards, footprint, maintenance access, standard to verify, assumptions/margins, equations and calc references, normal/upset checks). `01_registers/Equipment_Register.csv` links every tag to its datasheet, calc and drawing.

| Case | Datasheets |
|---|---|
| Base | TK-101A–D (Pressurised hot-water storage vessels); E-201 (Discharge heat exchanger (HX-D)); P-201A/B (Discharge circulation pumps); E-701 (Cushion vent condenser (measure M4)); S-201A/B (Pump suction strainers); PK-601 (N₂ pressurisation package (cushion)); PK-704 (Treated make-up water package); SC-701 / X-703 (Sampling cooler and drain/waste route); VLV-Base (Valve schedule (actuated, control, check, manual major)); PSV-Base (Relief devices (preliminary list)); INS/HT-Base (Insulation and heat-tracing schedule) |
| Alt-1 | TK-201 (Thermocline storage tank (T66 + quartzite/sand)); E-201 (Discharge heat exchanger (HX-D), oil/water); P-201A/B (Discharge circulation pumps (oil)); P-101A/B (Charge return pumps (oil)); E-701/V-701/FA-701 (Blanket vent system (oil-vapour condenser, knock-out pot, flame arrester)); TK-703/P-703 (Oil drain / first-fill tank and transfer pump); INS/HT-Alt-1 (Insulation, heat tracing and N₂ blanket); VLV/PSV-Alt-1 (Valve and relief schedule (oil system)); S-101A/B, S-201A/B (Pump suction strainers (oil)) |
| Alt-2 | E-201 (Discharge heat exchanger (HX-D), oil/water); P-201A/B (Discharge circulation pumps (oil)); TK-703/P-703 (Oil drain / first-fill tank and transfer pump); TES-301A–D (Concrete storage modules with T66 tube register); TK-302 (T66 expansion tank); INS/HT-Alt-2 (Insulation, heat tracing and N₂ blanket); VLV/PSV-Alt-2 (Valve and relief schedule (oil system)); S-201A/B (Pump suction strainers (oil)) |

**Items assessed and not required.** *Drain/melt tank:* no freezing medium in any case (water, T66 with 11 °C pumpability), so no melt tank is needed. The oil cases need a drain/first-fill tank TK-703 (drain-back for outages, CALC-08 §5). *Ventilation (A§11.18):* all equipment is outdoors. Motors and VFDs dissipate ≈2–9 kWh/day (CALC-10 L-701d), so MCC-room ventilation is an electrical-design item (P13). *Waste treatment (A§11.19):* no continuous effluent. Base sampling (10 kg/day) and the inspection drains go via SC-701/X-703. Oil drains and degraded oil go to TK-703 and licensed disposal (P13).

## 2 Discharge heat exchanger E-201 (all cases)

**Objective.** Size HX-D for 2.0 MW to the user (HTHW 140 → 180 °C, 15 bar(a), A-103) plus the casing loss (A-104). Keep the storage-side ΔP within the 0.5 bar allowance already used for the pumps (A-088, OI-34) and the user side within 0.5 bar (A-119).

**Method.**
- **EQ-X01** ΔT_lm,cf = (ΔT₁ − ΔT₂)/ln(ΔT₁/ΔT₂).
- **EQ-X03** ε-NTU for counterflow. **EQ-X05** ε for one 1-shell/2N-pass shell and for N such shells in series: ε₁ = 2{1 + C_r + √(1+C_r²)·(1+e^{−NTU₁√(1+C_r²)})/(1−e^{−NTU₁√(1+C_r²)})}⁻¹ and ε = [((1−ε₁C_r)/(1−ε₁))^N − 1]/[((1−ε₁C_r)/(1−ε₁))^N − C_r]. Source: Incropera et al., standard text, not opened in this phase.
- F = NTU_cf/NTU_N, with the design rule F ≥ 0.80. A 1-1 single-pass shell is true counterflow, so F = 1.
- **EQ-X06** tube side: Gnielinski Nu = (f/8)(Re − 1000)Pr/[1 + 12.7(f/8)^½(Pr^⅔ − 1)], with Petukhov f = (0.790 ln Re − 1.64)⁻² (valid 3×10³ ≤ Re ≤ 5×10⁶). ΔP = N_p[fL/d_i + 4]ρv²/2; the 4 velocity heads per pass for return losses are A-118.
- **EQ-X07** shell side, Kern (1950): h = 0.36(k/D_e)Re^0.55 Pr^⅓; ΔP = f G_s² D_s(N_b + 1)/(2ρD_e), with f = exp(0.576 − 0.19 ln Re). D_e = 1.10/d_o·(p² − 0.907 d_o²) is derived here from the hydraulic diameter of the triangular unit cell; Kern's printed constant is 0.917, which changes D_e by < 1 %.
- **EQ-X04** 1/U_o = 1/h_o + R_fo + d_o ln(d_o/d_i)/(2k_w) + (d_o/d_i)R_fi + d_o/(d_i h_i).

Tube 19.05 × 1.65 mm, triangular pitch 1.25 d_o, bundle fill 0.90 of the circle, shell clearance 15 mm (A-117). Fouling 0.0002 m²K/W each side (A-116). Area margin 15 % (A-115). The search covered 1-2N shells (N with F ≥ 0.80, 2 or 4 tube passes) and 1-1 counterflow shells (1–4 in series), L ∈ {2.44, 3.66, 4.88, 6.10} m and baffle spacing 0.3–1.0 D_s. It selected the fewest shells, then the smallest area, that meet the ΔP budgets and validity ranges.

| Item | Base (water/water) | Alt-1 (T66/water) | Alt-2 (T66/water) |
|---|---|---|---|
| Storage-side T in → out (°C) | 208.9 → 150 | 292.6 → 160 | 288.6 → 150 |
| User side (°C) | 140 → 180 | 140 → 180 | 140 → 180 |
| Storage / user flow (kg/s) | 7.71 / 11.53 | 6.59 / 11.53 | 6.38 / 11.53 |
| Duty Q (MW) | 2.002 | 2.003 | 2.003 |
| ΔT₁ / ΔT₂ (K) | 28.9 / 10.0 | 112.6 / 20.0 | 108.6 / 10.0 |
| ΔT_lm,cf (K) | 17.81 | 53.59 | 41.33 |
| C_r; ε | 0.679; 0.855 | 0.302; 0.869 | 0.289; 0.933 |
| NTU counterflow | 3.31 | 2.47 | 3.35 |
| F for N 1-2N shells (N = 1…4) | infeasible, 0.451, 0.842, 0.917 | infeasible, 0.914, 0.964, 0.980 | infeasible, 0.831, 0.934, 0.965 |
| **Selected arrangement** | **3 × 1-4 shells** | **2 × 1-1 counterflow shells** | **2 × 1-4 shells** |
| Tube side / shell side fluid | storage / user | user / storage | user / storage |
| Tubes per shell; L (m) | 184; 3.66 | 101; 6.1 | 276; 3.66 |
| Shell ID (mm); baffle spacing (mm) | 373; 298 | 280; 280 | 453; 204 |
| Tube v (m/s); Re_t; h_i (W/m²K) | 0.97; 89,648; 8,654 | 0.65; 54,096; 6,182 | 0.94; 79,184; 8,377 |
| Shell Re_s; h_o (W/m²K) | 41,810; 6,375 | 8,463; 966 | 6,563; 857 |
| U clean / fouled (W/m²K) | 2,968 / 1,284 | 787 / 584 | 740 / 558 |
| Sourced typical U range, SRC-54 (W/m²K) | 800–1500 (water–water) | 350–700 (light oils–water) | 350–700 (light oils–water) |
| A required / installed (m²) | 104.0 / 120.9 (+16 %) | 64.0 / 73.7 (+15 %) | 104.6 / 120.9 (+16 %) |
| ΔP tube / shell, all shells (kPa) | 41.4 / 34.2 | 4.5 / 27.9 | 27.2 / 25.7 |

**Substitution example (base).** ε = Q/[C_min(T_h,in − T_c,in)] with C_min = C_storage = 2.002 MW / 58.9 K = 34.0 kW/K, giving ε = 0.855.

- C_r = 34.0/50.0 = 0.679.
- NTU_cf = ln[(1 − εC_r)/(1 − ε)]/(1 − C_r) = 3.307.
- A single 1-2 shell is limited to ε₁ ≤ 2/(1 + C_r + √(1 + C_r²)) = 0.693 < 0.855. It cannot reach the duty at any area: this is a **temperature cross**.
- Two shells give F = 0.45 and three give F = 0.842.
- A_req = NTU·C_min/U = 3.930 × 33,982 / 1,284 = 104.0 m².

Dimensional check: [–]·[W/K]/[W/m²K] = m² ✓.

**Interpretation.**

1. **The base HX-D needs three shells in series.** The 10 K cold-end approach (DBP-12) plus the 210/150 vs 180/140 °C windows create a temperature cross. A single TEMA E-shell cannot do the duty. A counterflow plate-type exchanger is the usual alternative, but its rating at 27 bar(g)/230 °C must be confirmed with vendors (VERIFY; no data assumed).

2. **For Alt-1, two single-pass (true counterflow) shells beat 1-2 shells.** The oil-side ΔP is low and the user water needs only a few tubes.

3. **All three designs meet the 0.5 bar storage-side budget**, which closes OI-34. The pump head actually falls: the computed storage-side ΔP (base 41 kPa; oil 26–28 kPa) is below the 50 kPa assumed in CALC-09.

4. **U agrees with the sourced typical ranges.** Base 1 284 W/m²K is inside 800–1 500. Oil cases 558–584 W/m²K are inside 350–700.

5. **Uncertainty.** Kern's method can be ±25 % or worse for baffled shells (U-37); Bell-Delaware or vendor rating is needed for detailed design.

**Normal and upset rating checks (fixed installed area, U scaled with film-coefficient flow dependence):**

| Case | Check | U (W/m²K) | Q (MW) | User out (°C) | Storage out (°C) |
|---|---|---|---|---|---|
| Base | normal (as designed, clean+fouled area margin) | 1,284 | 2.043 | 180.9 | 148.7 |
| Base | turndown 30 % (both flows 0.30×) | 868 | 0.647 | 183.2 | 145.3 |
| Base | upset: storage inlet −10 K (late discharge), storage flow 1.25× | 1,323 | 1.990 | 179.8 | 151.8 |
| Base | upset: user return +10 K (150 °C) | 1,284 | 1.747 | 185.0 | 157.4 |
| Alt-1 | normal (as designed, clean+fouled area margin) | 584 | 2.073 | 181.5 | 155.1 |
| Alt-1 | turndown 30 % (both flows 0.30×) | 333 | 0.679 | 185.3 | 142.4 |
| Alt-1 | upset: storage inlet −10 K (late discharge), storage flow 1.25× | 628 | 2.282 | 185.7 | 160.6 |
| Alt-1 | upset: user return +10 K (150 °C) | 584 | 1.937 | 188.8 | 164.1 |
| Alt-2 | normal (as designed, clean+fouled area margin) | 558 | 2.030 | 180.6 | 148.0 |
| Alt-2 | turndown 30 % (both flows 0.30×) | 320 | 0.625 | 181.7 | 144.2 |
| Alt-2 | upset: storage inlet −10 K (late discharge), storage flow 1.25× | 603 | 2.275 | 185.5 | 151.5 |
| Alt-2 | upset: user return +10 K (150 °C) | 558 | 1.893 | 187.9 | 157.4 |

At design flows every unit delivers ≥ 2.0 MW with margin. At 30 % turndown the outlet temperatures stay in band once TIC-302 trims storage flow. The 1.25 × flow margin (A-087) covers a 10 K drop in storage inlet temperature (base 1.99 MW, essentially the duty). **User return 10 K hotter (150 °C) at the same user flow:** the HX transfers 1.75 MW (base) to 1.94 MW (Alt-1) and the user outlet rises to 185–189 °C. The user then needs only ≈ 1.5 MW to reach 180 °C, so the duty is met and TIC-302 cuts storage flow. If instead the user raised its flow to keep 2.0 MW at a 150 °C return, the base would need about 1.25 × storage flow (1.995 MW at 1.25 × even with the design user flow — conservative check). That sits at the edge of the A-087 pump margin and is recorded as an operating-window constraint for P15.

## 3 Pump head update (closes OI-34 for hydraulics)

| Pump | HX-D ΔP assumed → computed (kPa) | Δp normal (kPa) CALC-09 → CALC-11 | Head (m) | Rated shaft (kW) | Motor (kW) | OK |
|---|---|---|---|---|---|---|
| Base P-201 | 50 → 41.4 | 100.1 → 91.5 | 11.1 → 10.2 | 2.97 → 2.71 | 4.0 | ✓ |
| Alt-1 P-201 | 50 → 27.9 | 83.0 → 60.9 | 9.3 → 6.8 | 2.01 → 1.46 | 3.0 | ✓ |
| Alt-2 P-201 | 50 → 25.7 | 101.3 → 77.1 | 11.3 → 8.6 | 2.48 → 1.88 | 3.0 | ✓ |

P09 pump ratings stay valid (slightly conservative). Rated shaft power = 1.25 Q × 1.25² Δp × 1.10/η_p (A-087/A-090).

## 4 Vent condensers E-701

**Base (measure M4).** The duty is the CALC-10 screening heat recovery spread over the 7 h charge: 16.8 kW average, 25.2 kW design (×1.5, A-121). Coolant: 1 kg/s slip-stream of the cold charge return, 149.7 → 155.6 °C. Gas 209.3 → 159.7 °C. LMTD = 26.0 K. U = 500 W/m²K, the lower bound of SRC-54's 'vapours with some non-condensibles – water' (500–700). A_req = 25,240/(500 × 26.02) = 1.94 m², installed 2.43 m². It condenses ≈ 200 kg steam per cycle; ≈ 16.8 kg is still vented.

**Alt-1.** Vapour 296 → 173 °C. Average duty 273 W (sensible + latent with Trouton Δh_vap, A-112); design 1 kW. The gas is ≈ 73 mol % N₂, so the film is gas-controlled: U = 20 W/m²K, from SRC-54 'gases (p = atm) – water' coolers 5–35. LMTD 47.4 K → A_req 1.05 m², installed 1.58 m². A KO pot V-701 and a flame arrester FA-701 follow (R-22).

## 5 Utility packages (base)

**PK-601 N₂.** Period-average admission rates from CALC-10 (kg/h): D1 10.41, C 0.00, H1 0.25, D2 8.04, H2 0.44. Peak 10.4 kg/h; design max(15, 1.5 × peak) = 15.6 kg/h. Booster work, isothermal 7 → 26 bar(a): W = ṅRT ln(p₂/p₁) = 504 W, so ≈ 1.0 kW at 50 % isothermal efficiency (estimate). PSA power is vendor data and was NOT AVAILABLE.

**PK-704 make-up.** 227 kg/day without E-701 → 26.8 kg/day with E-701 (residual vent steam + 10 kg sampling). A 1.0 m³ tank lasts ≈ 37 days.

## 6 Control-valve Kv (preliminary)

Kv = Q√(SG/ΔP), with Q in m³/h and ΔP in bar (IEC 60534 incompressible, non-choked). Min-flow valve FV-401 at 30 % of normal flow against 1.25 × rated head (≈ shut-off, illustrative curve):

| Case | Q (m³/h) | ΔP (bar) | Kv | Kv selected (+25 %) |
|---|---|---|---|---|
| Base | 9.08 | 2.12 | 5.98 | 7.47 |
| Alt-1 | 7.45 | 1.75 | 5.39 | 6.73 |
| Alt-2 | 7.45 | 2.16 | 4.84 | 6.05 |

Cavitation check (base): downstream pressure ≈ 23 bar(a) ≫ p_v(150 °C) = 4.8 bar ✓. The N₂ valves PV-601A/B (≤ 15.6 kg/h) are sized by the vendor.

## 7 Drawings and tag consistency

Editable sources, with SVG and PDF exports in `04_drawings/`:
- `PFD_Base.dot`, `PFD_Alt1.dot`, `PFD_Alt2.dot` (Graphviz): boundary shown dashed, stream IDs from Stream_Register.csv, stream summary box.
- `PID_Sketch_Base.dot`: critical loop TK-101A (typical of A–D) + P-201A/B + E-201 + gas cushion, with ISA-style tags, maintenance isolation boundaries MIB-1/MIB-2, vents, drains, relief, sample points, bypass HV-201 and heat tracing.
- `Process_Flowchart.mmd` (Mermaid, §19): inputs, calculations, decisions, closure/convergence checks, alarms/interlocks, exception handling, outputs.

`04_drawings/Tag_Consistency_Check.txt` is an automatic check. Every tag on every drawing exists in Equipment_Register or Instrument_Index, every stream ID exists in Stream_Register, and every instrument tag in every datasheet exists in Instrument_Index. **Result: OVERALL PASS.**

## 8 New assumptions and sources

- A-115 HX area margin 15 % [ASSUMED-ILLUSTRATIVE]
- A-116 fouling 0.0002 m²K/W (water, T66) — TEMA tables not opened [ASSUMED-ILLUSTRATIVE]
- A-117 tube 19.05 × 1.65 mm CS, pitch 1.25 d_o triangular, bundle fill 0.90, shell clearance 15 mm [ASSUMED-ILLUSTRATIVE]
- A-118 tube-side return loss 4 velocity heads per pass [ASSUMED-ILLUSTRATIVE]
- A-119 HX ΔP budgets: storage 50 kPa (= A-088), user 50 kPa [ASSUMED-ILLUSTRATIVE]
- A-120 user-side design 16 bar(g)/230 °C [ASSUMED-ILLUSTRATIVE]
- A-121 E-701 design ×1.5 duty, ×1.25 area, coolant slip-stream 1 kg/s [ASSUMED-ILLUSTRATIVE]
- A-122 strainer aperture 0.5–1 mm [ASSUMED-ILLUSTRATIVE]
- A-123 N₂ purity ≥ 99.5 %, booster 2 × 100 %, receiver ≤ 0.9 m³ [ASSUMED-ILLUSTRATIVE]
- A-124 drain via portable cooler/temporary route (no permanent drain cooler) [ASSUMED-ILLUSTRATIVE]
- A-125 tracing: base dead legs ≈ 40 m maintain 5 °C; oil lines 4 circuits [ASSUMED-ILLUSTRATIVE]
- A-126 TK-703 10 m³ [ASSUMED-ILLUSTRATIVE]
- SRC-54: 'Typical overall heat transfer coefficients (U-values)' table, energiazero.org PDF (https://www.energiazero.org/cartelle/macchine/Typical-Heat-Transfer-Coefficients-1.pdf), accessed 2026-11-21. The document is unattributed; secondary sites attribute the same values to Coulson & Richardson Vol. 6, Table 12.1, which was **not opened**. Quality: secondary, screening only.

## 9 Limitations

Shell-side Kern method, no Bell-Delaware leakage/bypass corrections, no vibration or thermal-stress checks. Mechanical design of the exchangers, PSV sizing, line-class/flange ratings and foundation design are NOT RUN (P14 or detailed design). The drawings are Graphviz sketches, not CAD P&IDs. The Alt-case P&ID is not drawn: the base critical loop is the deliverable, and the Alt instruments are listed in the Instrument_Index.

