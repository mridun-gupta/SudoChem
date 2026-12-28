# ENERGY-025 GUI — Manual Test Checklist (P21)

**Why this checklist exists.** The GUI (`gui/energy025_app.m`) is a programmatic `uifigure` app, so it needs MATLAB. MATLAB is not available in the P21 workspace, and GNU Octave 8.4 has no `uifigure`. The GUI smoke test GT-01 and every step below are therefore **NOT RUN** here. Please run them and record the results.

**What was run here.** The layer that produces everything the GUI shows or triggers is `gui/+guictl`. It was tested headless under Octave: `run_tests('P21')`, run `20261125_073312`, gave GM-01…GM-12 all PASS. The expected values below come from those tested functions and from the P20 Case A run `outputs/20261125_050949_A_379e86d7`.

**What the GUI is not.** GUI results are not validated results. Every tab carries the PRELIMINARY / NOT VALIDATED note (SR-6).

## 0. Record first

| Item | Value |
|---|---|
| MATLAB release (`version`) | |
| OS | |
| Tester / date | |

## 1. Automated smoke test (do this first)

```matlab
cd <root>/05_matlab
addpath(pwd); ctx = START_HERE('GUI', true);
addpath(fullfile(ctx.root, 'tests')); s = run_tests('gui');   % GT-01; takes about 3–4 min (one Case A run)
% or directly: res = gui_smoke_test();
```

- **Expected:** GS-01…GS-12 all PASS.
- **Log:** `outputs/gui_smoke/<stamp>/smoke_log.csv`.
- **Please send:** the log folder, plus `outputs/test_runs/<stamp>/summary.csv`.

## 2. Manual steps

Launch the GUI:

```matlab
app = energy025_app();
```

| # | Action | Expected result | Pass? |
|---|---|---|---|
| GT-M01 | Launch | One window with the red banner "PRELIMINARY ACADEMIC MODEL … NOT validated …". The status bar reads "Ready. Load a case …". | |
| GT-M02 | Count the tabs | 13 tabs in this order: Design basis, Streams, Operating conditions, Storage vessel, Pressure drop and hydraulics, Equipment, Material and energy balances, Entropy and exergy, Utilities, Economics, Automation, Sensitivity, Reports. | |
| GT-M03 | Select **A** in the case drop-down, then **Load case** | The status bar reads "Case A valid: 73 fields, 22 ASSUMED-ILLUSTRATIVE". The label reads "Case A (Base)". | |
| GT-M04 | Design basis tab | A table of 25 parameters with columns value, unit, provenance, source, editable, file unit. 10 rows show the **ASSUMED** badge on an amber background. design_basis.Q_dis shows **2 MW**. storage.T_charge_in shows **210 degC**, badge SOURCED. | |
| GT-M05 | Operating conditions tab | 23 parameters, 12 of them ASSUMED. A daily schedule table: D1 0–2 h dis, C 2–9 h ch, H1 9–10 h hold, D2 10–16 h dis, H2 16–24 h hold. | |
| GT-M06 | Set user.T_supply_out to 100, unit degC | The edit is rejected. The status bar shows "ERROR/REJECTED: Edit rejected by input_validation — ENERGY025:input_validation:inconsistent: User outlet 373.15 K must exceed user inlet 413.15 K." The value reverts to 180 degC. | |
| GT-M07 | Set design_basis.Q_dis value to **abc** | Rejected with "ENERGY025:guictl:badNumber". | |
| GT-M08 | Set design_basis.Q_dis to 2.2 (unit MW) | Accepted with message "design_basis.Q_dis = 2.2 MW accepted (USER) …". The badge becomes USER, the source reads "GUI edit (was 2e+06 W; DBP-03)" and the label shows [edited]. | |
| GT-M09 | Change the unit cell of Q_dis to kW and the value to 2200 | Accepted; same value as GT-M08. Then type degC in the unit cell: rejected with "ENERGY025:guictl:unitKind". | |
| GT-M10 | **Reset to case** | Q_dis is back at 2 MW with badge SOURCED; the label reads "(reset to file)". | |
| GT-M11 | **Save case…** to `case_A_test.json`, then save again with the same name | The second save writes `case_A_test_2.json` (no overwrite). **Open file…** on the first file loads it valid. | |
| GT-M12 | Load case A (unedited), then **Run / Calculate** | The lamp turns amber, then orange when finished, after about 2.5 min. The status bar shows: "Run …_A_…: COMPLETE_WITH_WARNINGS \| validation_checks PASS (60/60)"; cycle passes 1 and 2 converged with 17 steps at it_max; E-201 dP 41.412 / 41.413 kPa; E-201 fixed point change 0.0 Pa; one WARNING (concrete cp extrapolation U-10r); and the PRELIMINARY line. A new folder `outputs/<stamp>_A_379e86d7` exists. | |
| GT-M13 | Storage vessel tab | vessels **4**, diameter **3.2 m**, height **11.17 m**, gross volume **342.1 m3**, nominal capacity **18.41 MWh**. Insulation 0.325 m; case-ambient Q_loss **14.87 kW**, 1.94 %/day. A cool-down plot with two curves (min and mean ambient). | |
| GT-M14 | Pressure drop and hydraulics tab | P-201 design Δp normal **91.47 kPa**, motor **4 kW**, NPSH margin about 200 m. A separate table "Vessel / blanket pressure (SR-4)" shows the vessel operating pressure **23.20 bar_a**. A system-curve plot with three operating points. | |
| GT-M15 | Economics tab | LCOH **12.2013** (Towler LF) and **4.4747** (calibrated LF) INR/kWh_th; FCI **40.92 INR crore** (Towler). | |
| GT-M16 | Entropy and exergy tab | eta_ex (KPI) **0.8764**, Gouy-Stodola residual **2.66e-05**, and a bar chart by source. | |
| GT-M17 | Equipment tab | 4 rows (TK-101A-D, P-201A/B, E-201, E-701). Clicking a row fills the datasheet table. **Export datasheets** writes `outputs/gui_datasheets_<stamp>/datasheets/*.md`. | |
| GT-M18 | Automation tab: choose **CT-01**, **Replay** | "CT-01: PASS — expected vs actual" with 10 criteria, an events table and the state sequence. Then choose **CT-09**: the result is **FAIL**. This is the known control-design finding OI-72 and is expected. | |
| GT-M19 | Sensitivity tab: key **t_ins**, value 0.40, unit m, **Evaluate** | Status OK, LCOH_T **12.2149**, Q_loss **12297 W**, with a constraint table. Then value 0.20: status **INFEASIBLE**, with CON-09 and CON-10 shown as VIOLATED. | |
| GT-M20 | Reports tab, then **Export report…** | The validation_checks table shows 60 rows, verdict PASS. Export creates a new `outputs/gui_export_<stamp>/` with tables/, datasheets/, plotdata/ and results.json. Under MATLAB, figures/ also contains PNGs. | |
| GT-M21 | **Load run folder…** → `outputs/20261125_050949_B_ac4a08d5` | The results tabs show Case B (Alt-1) without running. Economics shows LCOH **8.0065 / 5.3984**. | |
| GT-M22 | Close the window | The window closes with no error in the command window. | |

## 3. What to report back

- The filled table above.
- `smoke_log.csv` and `summary.csv`.
- Screenshots of the Design basis tab (badges), the Storage vessel tab (plot), the Automation tab (CT-01) and the Sensitivity tab (t_ins 0.20). Save them under `07_report/figures/gui/`.
- Any error text from the status bar or the command window.

Until these are returned, the GUI status stays **NOT RUN** (OI-84).
