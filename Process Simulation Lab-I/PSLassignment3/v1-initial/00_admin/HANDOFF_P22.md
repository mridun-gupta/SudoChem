# HANDOFF — P22: Independent verification (Rev B)

| Item | Value |
|---|---|
| Phase / prompt | Phase 4, P22 (Rev B, re-executed on the full workspace). Rev A is archived in `06_tests/archive_P22a/HANDOFF_P22_P22a.md`. |
| Date | 2026-11-25 |
| Runtime | GNU Octave 8.4.0 (engine and tests); Python 3.13.18 with CoolProp 8.0.0 (independent scripts). **MATLAB NOT RUN** (not available). |
| Code state | Verified as found. **No code was changed** (instruction 6). Audited file hashes are in `06_tests/audit/P22b_src_sha256.txt`. |

## Acceptance criteria

| Criterion | Status | Evidence |
|---|---|---|
| Every verification item has a status with evidence | **Met.** 43 rows: 30 PASS, 10 FAIL, 2 NOT RUN, 1 N/A. Every evidence path was checked and exists. | `06_tests/Verification_Matrix.csv` |
| ≥ 3 cases executed | **Met.** Cases A, B and C were run through `main` (validation 60/60, 64/64, 64/64). The suite also ran the full chain for A–D, with 222/222 benchmark rows PASS. | `05_matlab/outputs/20261125_111009_A_*`, `_111222_B_*`, `_112045_C_*`; `logs/20261125_110937_regression_p19_*.csv` |
| Defect list complete | **Met** for what was inspected. 12 new P22b defects; P22a defects re-dispositioned (D22-01 closed; D22-02/05 reopened; D22-04/06/08 confirmed at line level). | `06_tests/Defect_List.csv` |

## Results in one table

| Item | Result |
|---|---|
| `run_tests('all')` | 157 tests: 155 PASS, **1 FAIL (CT-09)**, 1 NOT RUN (GT-01, MATLAB-only) |
| Independent recomputation | A: 58/58 (P22a script, rerun). A/B/C: 49 PASS / 0 FAIL (new script, including the E-201 rating and the Alt-1 circuit) |
| Engine-output trends | 7/7 PASS |
| KPI regression of fresh runs | 33/33 PASS |
| Equation audit, 96 rows | 74 consistent, 4 deviation, 5 not implemented, 2 N/A, 11 not reviewed |

## Defects for P23 (priority order; none fixed here)

1. **P22b-01 (HIGH). CT-09 pump-protection gap.**
   - The FALL-201 set point (1.5 kg/s) is below the 20 % demand flow (1.54 kg/s).
   - IL-07 only opens FV-401, which is the failed valve in this test.
   - CT-09 expects a trip that is not in the C&E matrix.
   - **Decide the intended protection, change the C&E, alarm configuration and test together, then rerun CT-01…25.**
2. **P22b-02 (MEDIUM). Storage model vs register.** The code implements a two-zone model; EQ-T01/T02/T03 are not implemented and EQ-T04 does not match its register row. Correct the register and the P23 overlay.
3. **P22b-09 (MEDIUM). Missing in code:** EQ-V09 (vacuum check), EQ-U05, EQ-S03, EQ-C02. Implement EQ-V09 or re-map these rows to the CALC documents.
4. **P22b-03 (LOW). Friction text.** Fix the "Churchill all-regime" text in the overlay and in `Case_A_inputs.json:206` (benchmark change entry). Re-attribute the +0.12 % friction difference.
5. **P22b-04/05/06.** Apply `P23_fixes.patch` (D22-04/06/08), now confirmed at `main.m:129`, `equipment_sizing.m:235` and `equipment_sizing.m:136`. Add TS-P23-01…03 and rerun the suite (about 50 min).
6. **P22b-07, 08, 10, 11, 12 (LOW/INFO).** Solver diagnostics, Alt-1/2 closure strength, Alt-2 transitional flag, status masking, and E_use naming in code.
7. **D22-07, D22-10, D22-11, D22-12 (carried).** Coverage of B/C heat loss and Case D, PRCC convergence, heat-loss head model, and validation.

## Reproduce

```
cd ENERGY025/05_matlab/tests && octave-cli --eval "addpath(pwd); run_tests('all')"                # ~50 min
cd ENERGY025/05_matlab && octave-cli --eval "ctx=START_HERE(); for c={'A','B','C'}, r=main(c{1},'Ctx',ctx); disp(r.meta.run_dir); end"
cd ENERGY025/06_tests/independent && python3 -I indep_p22b.py <runA> <runB> <runC> && python3 -I indep_caseA.py \
  && python3 -I p22b_engine_trends.py <runA> && python3 -I p22b_regression_kpi.py <runA> <runB> <runC>
python3 -I ENERGY025/06_tests/audit/make_equation_audit.py
```

## Notes for the record

- **P23 decisions that need revisiting.** P23 was carried out on the P22a findings. Its D22-05 closure and EQ-T status overlay are superseded by this revision.
- **Suite totals.** The suite total (155/157) differs from the P20 claim (136/144) because the suite now contains the P21 GUI-model tests.
