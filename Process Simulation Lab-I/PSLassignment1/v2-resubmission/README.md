# PSL Assignment 1 resubmission: NRTL-SRK high-pressure separation

This page is written around the [problem sheet](PSLassignment1.pdf).

## Case studied

Flash separation of 500 kmol/h aqueous ethanol (methanol, ethanol, water at 0.005, 0.28, 0.715 mole fraction) in a vertical drum at 10 bar(a), with NRTL for the liquid and SRK for the vapour.

## In this folder

- [Problem sheet](PSLassignment1.pdf)
- [Report (PDF)](code/report/CPS-22_NRTL_SRK_HP_Separation_Engineering_Report.pdf)
- [Program](code/) and its [technical notes](code/README.md)
- [Verification records](verification/)
- [Index (public copy)](Index%20%28public%20copy%29.docx)

## Main results

- Drum at 162.19 °C with 80 % of the ethanol leaving in the vapour; vapour fraction 0.5639.
- Heater duty 4409 kW, condenser duty 2769 kW, drum 0.8 m by 3.6 m.
- Against 76 measured points the design model deviates 1.61 % in pressure (Raoult's law: 23.00 %).

## Run it

Open `code` and double-click `run_windows.bat`. On Linux or macOS run `python3 pre_run.py`. It sets up its own environment, runs the tests and the hand calculation, then opens the program. The first run downloads the Python packages.

## What was checked

- 17 unit tests, and 65 of 65 hand-calculated values match the program.
- One comparison fails and is left as found: methanol heating duty (+4.4 %) and vapour compressibility (+11 %) against CoolProp, because SRK cannot describe association. Methanol is 0.5 % of the feed.

## Limits

- Preliminary academic design. Not for construction.
- The plant case was chosen by the author; the problem sheet names the method, not the plant.
- Prices, efficiencies, heat-transfer coefficients and cost constants are assumed, and are varied in the sensitivity study.
- 12 of 21 references could not be opened online when the work was prepared.
- Checks were run on Linux with Python 3.13. The Windows double-click launch and macOS were not tested when the work was prepared.
