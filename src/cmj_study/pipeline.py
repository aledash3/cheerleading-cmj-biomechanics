"""Unified end-to-end experimental pipeline orchestrator.

Executes all reproducible research stages sequentially or selectively:
  1. `prepare`:  Translate raw Excel workbook -> validated English CSV + dictionary.
  2. `analyze`:  Run descriptive stats, Pearson/Spearman tests, and outlier sensitivity.
  3. `figures`:  Generate 300-DPI vector figures and sync PDFs to `manuscript/figures/`.

Usage examples:
    python -m cmj_study.pipeline
    python -m cmj_study.pipeline --skip-prepare
    cmj-pipeline --only analyze figures
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional

from .config import Paths
from .prepare_dataset import prepare_dataset
from .statistical_analysis import run_statistical_analysis
from .visualization import generate_all_figures


ALL_STAGES = ("prepare", "analyze", "figures")


def build_arg_parser() -> argparse.ArgumentParser:
    """Build CLI argument parser for end-to-end orchestration."""
    paths = Paths()
    parser = argparse.ArgumentParser(
        description="Run the reproducible cheerleading CMJ experimental pipeline."
    )
    parser.add_argument(
        "--excel",
        type=Path,
        default=paths.root.parent / "Datos Completos.xlsx",
        help="Path to raw Spanish Excel workbook (used only in 'prepare' stage).",
    )
    parser.add_argument(
        "--skip-prepare",
        action="store_true",
        help="Skip Excel ingestion and run directly on the existing processed English CSV.",
    )
    parser.add_argument(
        "--only",
        nargs="+",
        choices=ALL_STAGES,
        default=None,
        help="Run only the specified pipeline stages (e.g., --only analyze figures).",
    )
    parser.add_argument(
        "--formats",
        nargs="+",
        default=["pdf", "png"],
        choices=["pdf", "png", "svg"],
        help="Output formats for generated figures.",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> None:
    """CLI entry point for `cmj-pipeline`."""
    args = build_arg_parser().parse_args(argv)
    stages = list(args.only) if args.only else list(ALL_STAGES)
    if args.skip_prepare and "prepare" in stages:
        stages.remove("prepare")

    print("=" * 72)
    print("Cheerleading CMJ Biomechanics --- Reproducible Experimental Pipeline")
    print(f"Selected stages: {', '.join(stages)}")
    print("=" * 72)

    if "prepare" in stages:
        df = prepare_dataset(excel_path=args.excel)
        print(f"[1/3] Dataset prepared & verified ({df.shape[0]} rows x {df.shape[1]} cols).")

    if "analyze" in stages:
        outputs = run_statistical_analysis()
        print(f"[2/3] Statistical analysis complete ({len(outputs)} artifacts exported).")

    if "figures" in stages:
        figs = generate_all_figures(formats=args.formats, sync_manuscript=True)
        print(f"[3/3] Figures generated ({len(figs)} files) and synced to manuscript/figures/.")

    print("=" * 72)
    print("Pipeline completed successfully.")


if __name__ == "__main__":
    main()
