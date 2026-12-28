# Changelog

## v3.0.1 (2026-12-28)

Completion of Process Simulation Lab-I.

### Added
- 13 MATLAB experiments, with notes and PDF outputs.
- Three assignments, each with a first submission (MATLAB) and a resubmission (Python):
  - [Assignment 1](https://github.com/mridun-gupta/SudoChem/blob/v3.0.1/Process%20Simulation%20Lab-I/PSLassignment1): NRTL-SRK high-pressure separation
  - [Assignment 2](https://github.com/mridun-gupta/SudoChem/blob/v3.0.1/Process%20Simulation%20Lab-I/PSLassignment2): green methanol utility integration and energy KPIs
  - [Assignment 3](https://github.com/mridun-gupta/SudoChem/blob/v3.0.1/Process%20Simulation%20Lab-I/PSLassignment3): thermal storage vessel and pressure drop
- The [PSL1 end-sem assessment](https://github.com/mridun-gupta/SudoChem/blob/v3.0.1/Process%20Simulation%20Lab-I/PSL1_J24IMT624): dew point of a four-component vapour.
- READMEs for every experiment, assignment and submission folder.

### Changed
- Assignments are organised into `v1-initial` and `v2-resubmission`.
- The Pylint workflow runs on Python 3.10 to 3.13.

### Removed or left out
- Chat links, chat exports, system files and generated test runs.
- Copyrighted textbooks, standards and papers from the resubmission Index files. See [what is left out, and why](https://github.com/mridun-gupta/SudoChem/blob/v3.0.1/Process%20Simulation%20Lab-I/README.md#what-is-left-out-and-why).

### Upgrading
Commit IDs changed from the first Process Simulation Lab-I commit onwards. Clone the repository again instead of pulling.

### Commits since v2.0.0

- feat: add Process Simulation Lab-I (Semester V, ongoing until 07.12.2026) ([74f33ee](https://github.com/mridun-gupta/SudoChem/commit/74f33eec1e69a66b491976020d9ad7b1deabc4cd))
- chore: drop PSLassignment zip archives (folder duplicates, incl. 59MB file) ([df1cfee](https://github.com/mridun-gupta/SudoChem/commit/df1cfee84d141d541ec2c71a4f0260ef46f6973a))
- chore: ignore chat links, chat exports, system and generated files ([e00051b](https://github.com/mridun-gupta/SudoChem/commit/e00051b660d93652332c07f2d09d97c59d883eb2))
- refactor: group assignments 1 and 2 as first submissions ([ef2ab1f](https://github.com/mridun-gupta/SudoChem/commit/ef2ab1ff2122544a8bb0c12689efceee5a328e8f))
- feat: add PSL assignment 3, first submission ([890d67e](https://github.com/mridun-gupta/SudoChem/commit/890d67e92e8f4cf6a42c0b9ebebcdc61c2e70a13))
- feat: add PSL assignment 1 resubmission ([01596c6](https://github.com/mridun-gupta/SudoChem/commit/01596c6816af6894144177e2fdf196dd5976c63b))
- feat: add PSL assignment 2 resubmission ([71757d0](https://github.com/mridun-gupta/SudoChem/commit/71757d02ba59404390be63db817a8e09eee6c4fd))
- feat: add PSL assignment 3 resubmission ([cba9269](https://github.com/mridun-gupta/SudoChem/commit/cba92695b5e2f6c13fdb1a3cf1b5e39793d1cca7))
- feat: add PSL1 end-sem assessment ([665538c](https://github.com/mridun-gupta/SudoChem/commit/665538c266712187bb27d8e0739d1d9b98448a6c))
- docs: close out Process Simulation Lab-I ([478850f](https://github.com/mridun-gupta/SudoChem/commit/478850f7f77783084f7255403b0aa7c1b53c2b05))
- ci: fix Pylint workflow ([b77cf6f](https://github.com/mridun-gupta/SudoChem/commit/b77cf6f82ec6a8eaffbe8d2663e5c84a33d814d6))
- chore: set version 3.0.0 for release ([4f6871b](https://github.com/mridun-gupta/SudoChem/commit/4f6871b763e477c1d48e53e7a7fcc6c636b99a9e))
- docs: add READMEs to the folders that had none ([982f29d](https://github.com/mridun-gupta/SudoChem/commit/982f29d5c7338a7380df47cc5c5924adb386d274))

## v3.0.0 (2026-12-28)

First release of the completed Process Simulation Lab-I. v3.0.1 adds the missing READMEs, this changelog and fuller release notes.

## v2.0.0 (2026-11-14)

Completion of the AIML lab.

- Revise author details and update DOI in CITATION.cff ([6188370](https://github.com/mridun-gupta/SudoChem/commit/618837017d6760dc3f0fb0220bc461ca38213d12))
- Update bug-report.md ([03c1bbe](https://github.com/mridun-gupta/SudoChem/commit/03c1bbe3458bb700561beb25137aded4cdca49df))
- Added AIML files and reorganize Mathematics files ([e919343](https://github.com/mridun-gupta/SudoChem/commit/e919343fe1e7433ed874e4389c189de63fd33abc))
- chore: standardize .github funding, templates and citation ([618a000](https://github.com/mridun-gupta/SudoChem/commit/618a0002d41572037a84900504c6456efce48991))
- fix(ci): skip pylint when no Python files exist ([432d0fb](https://github.com/mridun-gupta/SudoChem/commit/432d0fbbd5975e9fd0114fea9a256e44ad06e5fa))
- feat: complete AIML lab — Sem IV notebook set + MIC90 end-sem submission ([3e94577](https://github.com/mridun-gupta/SudoChem/commit/3e9457761182dedce9ba8336d4ac41878531f033))

## v1.0.0 (2025-10-30)

First stable release.

- Initial Commit: Files Documented & Refactored ([d2e39f5](https://github.com/mridun-gupta/SudoChem/commit/d2e39f5684e23da341b8e5d033cb604bbd705f90))
- Shifting from actions/upload-artifact@v3 to ...@v4 ([23d0002](https://github.com/mridun-gupta/SudoChem/commit/23d000298a0be22e8d6a9ca7bd9bcfc77b4a4478))
- Update bug-report.md ([d182301](https://github.com/mridun-gupta/SudoChem/commit/d182301e4d3ef637c8ee14e00bd012c399c828ca))
