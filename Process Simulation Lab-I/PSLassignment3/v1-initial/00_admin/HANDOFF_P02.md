# HANDOFF P02 — Problem Formulation, Boundary, Scenarios, Design-Basis Options (Phase 1)

**Date:** 2026-11-21 | **Prompt:** P02 | **Status:** COMPLETE — waiting at ⛔ GATE

## 1. What was done
- **Inputs used.** P01 outputs from the workspace: `RTM.csv` v0.1, `Discrepancy_Register.md`, `Template_Interpretation.md`, `Missing_Data_List.md`, `HANDOFF_P01.md`.
- **P01 gate decisions were not supplied** — the prompt's "User decisions" line was left as `<paste here>`. P02 therefore ran on the P01 *proposed* resolutions as provisional (DR-45).
- **Screening research (web search only; result text read, pages not opened).** Covered:
  - Indian CST/process-heat context and scale;
  - Solar Salt and thermal-oil temperature windows;
  - Rajasthan DNI and Jodhpur climate normals;
  - operating Indian industrial TES;
  - molten-salt tank heat-loss benchmarks.

  Recorded as preliminary sources SP-01 … SP-15 in `Design_Basis_Draft.md` §6. All are to be verified in P05 (SR-1).
- **Application comparison** (process heat / power block / other). Recommended **(a) industrial process heat**.
- **Boundary.** Heat-source interface S-101/S-102 to user-side product S-301/S-302. The discharge HX is inside the boundary. 14 interface/internal streams are labelled.
- **Design basis.** 34 parameters (DBP-01…34) across three candidate bases; **DB-2 recommended**.
- **Operating scenarios.** 13 scenarios (SC-01…13), each with entry/exit conditions, state variables, duration and constraints.
- **KPIs.** 23 KPIs with formulas and units; symbolic dimensional check PASS (15 rows).
- **Registers.**
  - `Assumptions.csv` created (A-001…A-032).
  - RTM updated to v0.2 (43 rows → IN PROGRESS, with evidence paths; v0.1 preserved).
  - Missing-Data disposition appended: all 50 items addressed.
  - Discrepancy updates appended (DR-18/27/28/29/30 updated; DR-45, DR-46 new).
  - `Change_Log.md` started (SR-8).
- **Automated acceptance check** (stream IDs on both diagram files, MD coverage, ≥2 bases, provenance labels, scenario coverage, KPI set and dimensional rows): all PASS.

**Not done (by instruction):** no medium/HTF/configuration choice, no equipment sizing. Temperatures are placeholders.

## 2. Files produced / updated
| Path | Status |
|---|---|
| `00_admin/Design_Basis_Draft.md` + `.csv` | new |
| `04_drawings/Boundary_Diagram.mmd` + `.svg` | new |
| `00_admin/Operating_Scenarios.md` | new |
| `00_admin/KPI_Definitions.md` | new |
| `01_registers/Assumptions.csv` | new |
| `01_registers/RTM.csv` (v0.2) + `RTM.md`; `RTM_v0.1_P01.csv` (backup) | updated |
| `00_admin/Missing_Data_List.md` | appended |
| `01_registers/Discrepancy_Register.md` | appended |
| `00_admin/Change_Log.md` | new |
| `00_admin/HANDOFF_P02.md` | this file |

## 3. Key proposals (all `[ASSUMED-ILLUSTRATIVE]` unless sourced)

| Item | Proposal |
|---|---|
| Application | (a) industrial process heat for an Indian plant |
| Site | Jodhpur, Rajasthan (alternative: Bhuj, Gujarat). Rajasthan DNI 1800–2600 kWh/m²/yr [SP-05] |
| Recommended basis DB-2 | Q̇_dis 2 MW_th × 8 h = 16 MWh_th usable; Q̇_ch ≈ 2.41 MW_th over a 7 h window; 300 cycles/yr; 25-yr life; turndown 0.30; loss ≤ 2 %/day |
| Temperature placeholders | T_min 180 °C, T_ret 140 °C, T_hot 300 °C, T_cold 200 °C (finalised in P03) |
| Design ambient | 2 / 27 / 46 °C; wind 5 m/s (verify P05) |
| Dead state | T₀ 298.15 K, P₀ 101.325 kPa |
| Bounding cases | DB-1 (0.5 MW × 6 h) and DB-3 (10 MW × 10 h) kept as scale bounds for P15 |

## 4. Technical issues raised (challenge to the brief)
1. **Solar Salt is a poor fit for process heat.** It starts solidifying at ≈238 °C (fully solid ≈223 °C) and is normally run at 290–565 °C [SP-09]. With a ~200 °C cold tank, P03 must treat it as kill-criterion-limited rather than as the default. This is where the base vs alternative comparison becomes meaningful.
2. **Thermal oils cover the window but bring their own issues.** VP-1 covers 12–400 °C [SP-10], but it boils at 257 °C, so a pressurised or inert-blanketed ullage is needed above that, and its 124 °C flash point adds fire hazard. This feeds directly into the vessel pressure classification (P§6.4) and SR-4.
3. **The solar multiple isn't a storage design variable** with the solar field outside the boundary (DR-46).

## 5. Open issues carried forward
- 23 MD items open, each with an owning phase (mainly P03/P05).
- Discrepancy decisions still pending from P01 (section 6, item 5).
- RTM.csv is still not in the Project (too large to write from the session). It is attached as a file again.

## 6. ⛔ User decisions required before P03
1. **Application:** (a) process heat [recommended] / (b) power block / (c) other.
2. **Design basis:** DB-2 [recommended] / DB-1 / DB-3 / your own values. Also confirm or edit the DBP values, especially T_min (180 °C), the operating schedule and the loss target.
3. **Site:** Jodhpur [recommended] / Bhuj / other.
4. **Charged-heat value** (TI-28/DBP-34): (a) zero [proposed] / (b) levelised solar-heat cost / (c) electricity.
5. **Carried over from P01 (still unanswered):**
   - NOT APPLICABLE approvals;
   - core template readings (TI-02/03/04/18/20/31);
   - 13-tab GUI union (DR-01);
   - DR-06, DR-07/22, DR-10, DR-12, DR-13;
   - boundary placement of the discharge HX (DR-18).
6. Accept or object to the new DR-46 (solar multiple outside the boundary).

## 7. What P03 needs
- From the Project or attached: `Design_Basis_Draft.*`, `Operating_Scenarios.md`, `KPI_Definitions.md`, `Assumptions.csv`, `RTM.csv` (attach), this handoff.
- Your decisions from section 6.
- P03 screens media/configurations for the chosen temperature window: kill criteria (freezing vs T_cold, stability vs T_hot), a weighted matrix and robustness checks. It then fixes T_hot/T_cold.
