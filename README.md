# Cheerleading CMJ Biomechanics: Reproducible Research Repository

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/Code%20License-MIT-green.svg)](LICENSE)
[![Data License: CC BY 4.0](https://img.shields.io/badge/Data%20License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Zenodo DOI](https://img.shields.io/badge/Zenodo%20DOI-10.5281%2Fzenodo.XXXXXXX-blue.svg)](zenodo/DATASET_DESCRIPTION.md)

This repository contains the complete, transparent, and fully reproducible experimental pipeline, anonymized English dataset, publication-grade vector figures, and LaTeX manuscript for the study:

> **Associations Between Femoral Length, Segmental Lower-Limb Muscle Mass, and Countermovement Jump Performance in Competitive Ecuadorian Female Cheerleaders: An Exploratory Cross-Sectional Study**  
> *Katherine Mishell Jarrín Gordillo & Israel Santiago Vinueza Fernández*  
> Master's Program in Sports and Exercise Therapy, Faculty of Health and Wellness, Pontificia Universidad Católica del Ecuador (PUCE), Quito, Ecuador.

---

## 1. Scientific Overview

Competitive cheerleading imposes substantial lower-extremity ballistic propulsion and high-impact landing demands. This observational, analytical, cross-sectional study ($n = 20$ competitive female cheerleaders, aged 20--30 years) evaluates whether isolated lower-limb skeletal proportions (**femoral length**) and regional body composition (**segmental thigh and calf muscle mass** via multifrequency bioelectrical impedance analysis, *InBody*) explain inter-individual variance in **countermovement jump (CMJ)** performance assessed via validated high-speed smartphone videography (*My Jump*).

### Key Empirical Findings
* **Femoral length vs. CMJ height:** Trivial, non-significant association ($r = 0.044$, 95\% CI $[-0.407, 0.477]$, $R^2 = 0.0019$, $p = 0.855$; Spearman $\rho = -0.014$, $p = 0.954$).
* **Segmental muscle mass vs. CMJ height:** Small, non-significant associations for both thigh ($r = 0.216$, 95\% CI $[-0.250, 0.601]$, $p = 0.360$) and calf ($r = 0.239$, 95\% CI $[-0.227, 0.616]$, $p = 0.310$).
* **Internal morphological scaling:** Strong positive anatomical coherence between thigh and calf muscle mass ($r = 0.983$, $p < 0.001$) and between femoral length and regional muscle mass ($r = 0.692$ and $r = 0.683$, both $p < 0.001$).
* **Robustness:** Leave-out sensitivity analyses excluding extreme observations (Participant 5: $131.0\text{ kg}$; Participant 13: $7.67\text{ cm}$ CMJ) confirm all primary null performance conclusions ($p \ge 0.247$).

---

## 2. Repository Architecture

The project follows modern Python Research Software Engineering (`src/`-layout + `pyproject.toml`) and FAIR Open Science conventions:

```text
cheerleading-cmj-biomechanics/
├── README.md                                  # Project overview and quickstart guide
├── CITATION.cff                               # GitHub-native citation metadata
├── LICENSE                                    # Dual license: MIT (code) + CC-BY-4.0 (data)
├── Makefile                                   # Conventional automation targets (uv-backed)
├── pyproject.toml                             # PEP 621 package metadata & CLI entry points
├── uv.lock                                    # Cryptographic lockfile for bit-for-bit reproducible environments
├── data/
│   └── processed/
│       ├── cheerleaders_cmj_anthropometry.csv # Anonymized English dataset (20 rows x 15 cols, UTF-8)
│       └── data_dictionary.csv                # Machine-readable FAIR variable dictionary
├── src/
│   └── cmj_study/                             # Modular importable Python package
│       ├── __init__.py                        # Public package interface
│       ├── config.py                          # Centralized paths, column maps & schemas
│       ├── stats_utils.py                     # Exact Student-t p-values, Fisher-z CIs, Pearson & Spearman
│       ├── prepare_dataset.py                 # Raw Excel -> English CSV ingestion & cell-by-cell audit
│       ├── statistical_analysis.py            # Descriptive stats, correlations, matrices & sensitivity checks
│       ├── visualization.py                   # 300-DPI vector Q1 figure generation (PDF + PNG)
│       └── pipeline.py                        # End-to-end CLI orchestrator
├── docs/
│   ├── METHODOLOGY.md                         # Mathematical formulations, power analysis & data audit notes
│   └── REPRODUCIBILITY.md                     # Detailed multi-mode execution instructions
├── zenodo/
│   └── DATASET_DESCRIPTION.md                 # Publication-ready metadata for Zenodo archival upload
├── results/
│   ├── tables/                                # Auto-generated CSV/JSON statistical outputs
│   └── figures/                               # Auto-generated publication figures (PDF + PNG)
└── manuscript/                                # Overleaf-ready LaTeX paper (main.tex, references.bib, figures/)
```

---

## 3. Quickstart: Multiple Ways to Reproduce Everything

All results, tables, and figures in the manuscript can be reproduced deterministically from `data/processed/cheerleaders_cmj_anthropometry.csv` using any of the four workflows below (see [`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md) for OS-specific PowerShell/Bash notes):

### Option A: `uv` Managed CLI Commands (Recommended)
```bash
# Sync exact locked dependencies from uv.lock
uv sync

# Run full analysis + figure generation from the English CSV
uv run cmj-pipeline --skip-prepare

# Or run individual stages with custom flags
uv run cmj-analyze --input data/processed/cheerleaders_cmj_anthropometry.csv
uv run cmj-figures --formats pdf png
```

### Option B: Direct Python Module Execution (`uv run python -m`)
```bash
uv run python -m cmj_study.pipeline --skip-prepare
uv run python -m cmj_study.statistical_analysis
uv run python -m cmj_study.visualization --formats pdf png
```

### Option C: `Makefile` Automation
```bash
make sync          # Sync environment from uv.lock
make reproduce     # Runs analyze + figures from processed English CSV
make all           # Runs full pipeline starting from raw Excel workbook
make clean         # Cleans generated outputs in results/
```

### Option D: Selective Stage Execution
```bash
# Re-generate only vector PDF figures without touching statistical tables
uv run cmj-pipeline --only figures --formats pdf
```

---

## 4. Data Availability & Zenodo Archival

* **Processed Dataset:** [`data/processed/cheerleaders_cmj_anthropometry.csv`](data/processed/cheerleaders_cmj_anthropometry.csv)
* **Variable Dictionary:** [`data/processed/data_dictionary.csv`](data/processed/data_dictionary.csv)
* **Zenodo Submission Description:** [`zenodo/DATASET_DESCRIPTION.md`](zenodo/DATASET_DESCRIPTION.md) *(ready to paste directly into Zenodo to mint a permanent DOI)*

---

## 5. Ethical Approval

This study adhered to the Declaration of Helsinki and received expedited ethical approval from the **Human Research Ethics Committee of the Pontificia Universidad Católica del Ecuador (CEISH-PUCE)**:
* **Protocol Code:** `EO-115-2025, Version 2`
* **Official Approval Letter:** `Oficio CEISH-063-2026` (dated January 27, 2026)

All athlete records are fully pseudonymized (`participant_id` `1`--`20`) with zero personally identifiable information.

---

## 6. Citation

Please cite both the GitHub repository (see [`CITATION.cff`](CITATION.cff)) and the archived Zenodo dataset once the DOI is minted.
