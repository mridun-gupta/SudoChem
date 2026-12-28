# PSL Assignment 3 resubmission: CSP thermal storage vessel and pressure drop

This page is written around the [problem sheet](PSLassignment3.docx).

## Case studied

Direct two-tank molten-salt storage for a solar power tower, between 290 °C and 565 °C, supplying a 120 MW thermal steam generator with 8 hours of storage.

## In this folder

- [Problem sheet](PSLassignment3.docx)
- [Report (PDF)](code/report/ENERGY-025_CSP_Thermal_Storage_Engineering_Report.pdf)
- [Program](code/) and its [technical notes](code/README.md)
- [Verification records](verification/)
- [Results workbook](results.xlsx)
- [Index (public copy)](Index%20%28public%20copy%29.docx)

## Main results

- 10 252 t of solar salt in two tanks of 24.69 m diameter.
- Receiver pressure drop 7.03 bar; cold pumps 1762 kW; hot pumps 158 kW.
- Exergy efficiency 0.950; levelised cost of storage 1.52 INR/kWh thermal.

## Run it

Open `code` and double-click `run_windows.bat`. On Linux or macOS run `sh run_mac_linux.sh`. It sets up its own environment, runs the tests and the hand calculation, then opens the program. The first run downloads the Python packages.

## What was checked

- 23 unit tests, and 41 of 41 hand-calculated values match the program.
- 46 independent checks: 40 pass, 6 are comparisons that differ for stated reasons, none fail.

## Limits

- Preliminary academic design. Not for construction.
- The plant case was chosen by the author; the problem sheet names the equipment, not the plant.
- Prices, efficiencies, heat-transfer coefficients and cost constants are assumed, and are varied in the sensitivity study.
- The allowable tank stresses are provisional, because the ASME II-D table rows were not verified.
- Checks were run on Linux with Python 3.13. The Windows double-click launch and macOS were not tested when the work was prepared.
