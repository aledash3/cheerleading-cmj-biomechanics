# =============================================================================
# Makefile --- Reproducible Research Automation
# Works on Linux/macOS (GNU Make) and Windows (Git Bash / WSL / Make for Windows)
# =============================================================================

UV ?= uv
EXCEL ?= ../Datos Completos.xlsx

.PHONY: help sync data analyze figures all reproduce clean

help:
	@echo "Available targets:"
	@echo "  make sync       - Create/sync reproducible environment from uv.lock"
	@echo "  make data       - Convert raw Excel workbook to validated English CSV"
	@echo "  make analyze    - Run descriptive, Pearson/Spearman, and sensitivity analyses"
	@echo "  make figures    - Generate 300-DPI vector PDF/PNG figures and sync to manuscript/"
	@echo "  make all        - Run full pipeline from raw Excel (data -> analyze -> figures)"
	@echo "  make reproduce  - Reproduce all tables & figures strictly from processed English CSV"
	@echo "  make clean      - Remove generated result tables and figures (keeps processed CSV)"

sync:
	$(UV) sync

data:
	$(UV) run cmj-prepare --excel "$(EXCEL)"

analyze:
	$(UV) run cmj-analyze

figures:
	$(UV) run cmj-figures --formats pdf png

all: data analyze figures

reproduce: analyze figures

clean:
	rm -rf results/tables/* results/figures/*
