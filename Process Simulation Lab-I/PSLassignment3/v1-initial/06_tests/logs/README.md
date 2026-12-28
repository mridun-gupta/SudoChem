# 06_tests/logs — test-run evidence

Every file here was written by `05_matlab/tests/run_tests.m`, or by the console capture of that run, in this workspace. The platform was **GNU Octave 8.4.0**. **No MATLAB run is recorded here.**

| File | Content |
|---|---|
| `P18_console_20261123_104751.log`, `20261123_104751_summary.csv`, `20261123_104751_regression_{A,B,C,D}.csv` | **Logged P18 run (evidence of record)**: `run_tests('P18')` on the delivered files |
| `P18_console_20261123_103027.log`, `20261123_103027_*` | First complete run, 62/62 PASS and 70/70 benchmark rows. Superseded: afterwards, five config `source` strings were corrected (wrong assumption IDs; no value changed) and the suite was rerun |
| `20261123_102959_summary.csv` | Earlier debug run `run_tests('unit')`: 13/13 PASS |
| `20261123_103003_summary.csv` | Earlier debug runs. The `run_tests('invalid input')` summary (10/10 PASS) was overwritten by the `layout` summary of a second run in the same second (28/29, L-06 FAIL on a header label). This defect in run_tests was then fixed: logs are now named by the unique run folder and are never overwritten (Change_Log P18) |
| `20261123_103015_summary.csv` | Debug `layout` run: 28/29, L-06 FAIL. The header label was fixed before the logged run |

The original run folders are kept under `05_matlab/outputs/test_runs/<stamp>/`.
