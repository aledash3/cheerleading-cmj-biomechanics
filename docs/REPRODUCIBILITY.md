# Reproducibility & Execution Guide

This guide documents every supported method for running the `cmj_study` experimental pipeline across Windows, macOS, and Linux.

---

## 1. Environment Setup with `uv`

This project uses [**uv**](https://docs.astral.sh/uv/) with a committed `uv.lock` file for deterministic, cross-platform dependency resolution (Python 3.10+).

```bash
# Sync the exact locked environment and install cmj_study in editable mode
uv sync
```

*(If you do not have `uv` installed yet, install it via `winget install --id=astral-sh.uv -e` on Windows or `curl -LsSf https://astral.sh/uv/install.sh | sh` on macOS/Linux.)*

---

## 2. Four Ways to Run the Pipeline

### Mode 1: `uv run` CLI Commands (`pyproject.toml` Entry Points)
```bash
# Reproduce all tables and figures from the version-controlled English CSV
uv run cmj-pipeline --skip-prepare

# Full end-to-end execution including raw Excel ingestion
uv run cmj-pipeline --excel "../Datos Completos.xlsx"

# Run individual modules with custom arguments
uv run cmj-prepare --excel "../Datos Completos.xlsx"
uv run cmj-analyze --input data/processed/cheerleaders_cmj_anthropometry.csv --output-dir results/tables
uv run cmj-figures --input data/processed/cheerleaders_cmj_anthropometry.csv --formats pdf png svg
```

### Mode 2: Python Module Execution (`python -m`)
```bash
uv run python -m cmj_study.pipeline --skip-prepare
uv run python -m cmj_study.statistical_analysis
uv run python -m cmj_study.visualization --formats pdf png
```

### Mode 3: `Makefile` Targets
```bash
make sync         # Sync environment from uv.lock
make data         # Ingest Excel -> English CSV + parity check
make analyze      # Export all CSV/JSON statistical tables
make figures      # Render 300-DPI figures & sync PDFs to manuscript/figures/
make reproduce    # Run analyze + figures directly from processed CSV
make all          # Full run from raw Excel
make clean        # Clear generated files in results/
```

### Mode 4: Programmatic Python API (e.g., inside Jupyter Notebooks)
```python
from pathlib import Path
from cmj_study.statistical_analysis import run_statistical_analysis
from cmj_study.visualization import generate_all_figures

tables = run_statistical_analysis()
figures = generate_all_figures(formats=("pdf", "png"), sync_manuscript=True)
print("Generated tables:", tables)
print("Generated figures:", figures)
```

---

## 3. Verifying Output Integrity
After running the pipeline, verify that:
1. `data/processed/cheerleaders_cmj_anthropometry.csv` contains **20 data rows + 1 header row (15 columns)** with zero `NaN` entries.
2. `results/tables/statistical_summary.json` reports `body_mass_mean_kg: 61.77` and `cmj_height_mean_cm: 23.412`.
3. All four vector PDFs (`fig1_qqplots.pdf` through `fig4_correlation_heatmap.pdf`) are synchronized in both `results/figures/` and `manuscript/figures/`.
