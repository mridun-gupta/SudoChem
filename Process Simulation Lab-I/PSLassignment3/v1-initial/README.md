# PSL Assignment 3, first submission: thermal storage vessel and pressure drop

MATLAB/Octave model of ENERGY-025. It compares pressurised hot water storage (150 to 210 °C) with a thermocline tank and concrete modules. The resubmission studies a different design, a two-tank molten salt store.

## In this folder

- [Administration](00_admin): design basis, [limitations](00_admin/Limitations.md), audits and handoff notes
- [Registers](01_registers): assumptions, equations, equipment and open issues
- [Data](02_data): property data
- [Calculations](03_calcs): hand calculations
- [Drawings](04_drawings): diagrams
- [Model](05_matlab): see its [README](05_matlab/README.md)
- [Tests](06_tests): test and validation reports
- [Report](07_report): the report
- [Presentation](08_presentation): slides
- [Python migration](09_python_migration): notes on a Python version

## Status

A preliminary academic model. It was checked against its own equations and benchmarks, but not validated against plant data, code-compliant or certified.

`MANIFEST.txt` and `SHA256SUMS.txt` describe the package as built. Chat links, generated test runs and system files were removed for publication, so some entries no longer match.

See also the [assignment overview](../README.md) and the [resubmission](../v2-resubmission/README.md).
