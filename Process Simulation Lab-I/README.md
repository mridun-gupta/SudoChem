# ⚙️ Process Simulation Lab-I

> **Program:** *Integrated Masters of Technology in Chemical Technology*
> **Institution:** *Institute of Chemical Technology, Mumbai – Marathwada Campus, Jalna (MarJ, in short)*
> **Semester:** *5*
> **Status:** ✅ *Completed (lab ended 07.12.2026)*

This folder documents my **Process Simulation Lab-I** work — MATLAB (`.m`) simulations of chemical-engineering unit operations and thermodynamic models, with each experiment's write-up, problem sheet, and report.

---

## 📂 Folder Structure

```
Process Simulation Lab-I/
├── 1. Agitator/                                  # Agitation & mixing
├── 2. Adiabatic Rotary Dryer/                    # Drying operations
├── 3. Fugacity Coefficient/                      # Thermodynamic fugacity
├── 4. UNIQUAC Model/                             # Activity-coefficient model
├── 5., 6. Bubble Point, Dew Point/               # VLE flash calculations
├── 7., 8. Absorber, Stripping Unit/              # Absorption & stripping
├── 9. Distillation Column/                       # Distillation simulation
├── 10., 11. VLE, LLE/                            # Vapour/liquid & liquid/liquid equilibria
├── 12., 13. ... LLE Unit, Cooling Tower/         # Multistage extraction + cooling tower
├── 14., 15. SLE, SVE/                            # Solid/liquid & solid/vapour equilibria
├── PSLassignment1/                               # Assignment 1 (v1-initial, v2-resubmission)
├── PSLassignment2/                               # Assignment 2 (v1-initial, v2-resubmission)
├── PSLassignment3/                               # Assignment 3 (v1-initial, v2-resubmission)
├── PSL1_J24IMT624/                               # End-semester assessment
└── README.md                                     # This file
```

Each experiment folder carries its MATLAB source (`.m`), generated write-up (`.md`), outputs (`.pdf`), the issued problem sheet, and the scanned report where applicable. Reference material used lives under each folder's `Sourced references/`.

## 📝 Assignments and assessment

Each assignment was submitted twice: a first MATLAB submission and a Python resubmission.

- [Assignment 1: NRTL-SRK high-pressure separation](PSLassignment1/README.md)
- [Assignment 2: green methanol synthesis](PSLassignment2/README.md)
- [Assignment 3: CSP thermal storage](PSLassignment3/README.md)
- [End-semester assessment: dew point of a four-component mixture](PSL1_J24IMT624/PSL1_J24IMT624.m)

> Some material is deliberately not published. See [what is left out, and why](#what-is-left-out-and-why).

## What is left out, and why

| Left out | Why |
| --- | --- |
| Chat links (shared AI conversations) | Anyone with a shared link can open the whole conversation, which can hold uploaded files and personal details. Not all of them were reviewed. They are working conversations, not submitted work. |
| Chat exports (prompt sequences and phase summaries) | Same reason: they record the conversations behind the work, not the work itself. |
| Full textbooks, standards and journal papers without an open licence | They are under other people's copyright, and compressing them does not change that. The Index cites them and keeps the cited pages. |
| Generated test runs and system files | They can be rebuilt or are not part of the work. |

### Change to the Git history

On 28 December 2026 the chat link file and the prompt files were also removed from **earlier commits**. Deleting a file in a new commit only hides it from the latest version; anyone could still read it in an older one.

As a result, commit IDs changed from the commit that first added Process Simulation Lab-I onwards. If you cloned this repository before that date, clone it again instead of pulling, so the removed files are not brought back.

---

> Part of [**SudoChem**](https://github.com/mridun-gupta/SudoChem) — Experimental Code Lab for Chemical Engineering

---

## 📝 License & Attribution (Read `NOTICE` for More Details)

This repository is licensed under the **GNU General Public License v3.0 (GPLv3)** and contains code authored and maintained by **Mridun Gupta**.

You are free to:
- ✅ Use, modify, and distribute the code
- ✅ Remix it for academic, personal, or research purposes

As long as you:
- 🔁 License any derivative works under **GPLv3** (keep it open-source)
- 🧾 Give **proper attribution** to the original author
- 📄 Include the original **LICENSE** file in any distribution

```
(C) 2026–2027 Mridun Gupta
 * Email: gmridun@gmail.com
 * LinkedIn: https://www.linkedin.com/in/mridungupta
 * GitHub: https://github.com/mridun-gupta
```

> See [LICENSE](../LICENSE) and [NOTICE](../NOTICE.md) for full terms.

---

— *Mridun Gupta (@mridun-gupta)*
