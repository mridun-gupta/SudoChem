# PSL Assignment 2 resubmission: green methanol utility integration and energy KPIs

This page is written around the [problem sheet](PSLassignment2.pdf).

## Case studied

A 100 t/d methanol plant running 8000 h a year on captured CO2 and hydrogen from a PEM electrolyser, with a reactor loop at 75 bar and a distillation column.

## In this folder

- [Problem sheet](PSLassignment2.pdf)
- [Report (PDF)](code/report/ENERGY-008_Green_Methanol_Engineering_Report.pdf)
- [Program](code/) and its [technical notes](code/README.md)
- [Verification records](verification/)
- [Index (public copy)](Index%20%28public%20copy%29.docx)

## Main results

- Per tonne of methanol: 1.420 t CO2, 0.1952 t hydrogen and 10.99 MWh of electricity.
- Power-to-methanol efficiency 0.490 (LHV); exergy efficiency 0.550, with 88 % of the destruction in the electrolyser.
- Levelised cost 89.8 INR/kg, or 87.9 INR/kg for the recommended heat-integrated option.

## Run it

Open `code` and double-click `run_windows.bat`. On Linux or macOS run `sh run_mac_linux.sh`. It sets up its own environment, runs the tests and the hand calculation, then opens the program. The first run downloads the Python packages.

## What was checked

- 19 unit tests, and 50 of 50 hand-calculated values match the program.
- 54 independent checks: 42 pass, 12 are comparisons that differ for stated reasons, none fail.

## Limits

- Preliminary academic design. Not for construction.
- The plant case was chosen by the author; the problem sheet names the product, not the plant.
- Prices, efficiencies, heat-transfer coefficients and cost constants are assumed, and are varied in the sensitivity study.
- 18 of 27 references could not be opened online when the work was prepared.
- Checks were run on Linux with Python 3.13. The Windows double-click launch and macOS were not tested when the work was prepared.
