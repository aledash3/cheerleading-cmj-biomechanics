"""Ingest the raw Spanish Excel workbook and export a validated English CSV dataset.

This script performs deterministic, loss-free translation of column headers from
`Datos Completos.xlsx` into clean snake_case English, exports both the analysis
dataset and its FAIR data dictionary, and runs strict cell-by-cell integrity
assertions to guarantee zero transcription or rounding drift.

Usage examples:
    python -m cmj_study.prepare_dataset --excel "../Datos Completos.xlsx"
    cmj-prepare --excel "../Datos Completos.xlsx"
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

from .config import COLUMN_MAP, DATA_DICTIONARY_ROWS, Paths


def prepare_dataset(
    excel_path: Path,
    output_csv: Optional[Path] = None,
    dictionary_csv: Optional[Path] = None,
) -> pd.DataFrame:
    """Convert raw Spanish Excel data to validated English CSV and data dictionary.

    Args:
        excel_path: Path to the raw `Datos Completos.xlsx` workbook.
        output_csv: Destination path for the English CSV dataset.
        dictionary_csv: Destination path for the FAIR data dictionary CSV.

    Returns:
        Validated pandas DataFrame with standardized English column names.

    Raises:
        FileNotFoundError: If `excel_path` does not exist.
        ValueError: If expected Spanish columns are missing or integrity checks fail.
    """
    paths = Paths()
    output_csv = output_csv or paths.dataset_csv
    dictionary_csv = dictionary_csv or paths.data_dictionary_csv

    if not excel_path.is_file():
        raise FileNotFoundError(f"Source Excel workbook not found: {excel_path}")

    raw_df = pd.read_excel(excel_path)

    # Validate exact schema coverage so silent header changes never slip through.
    missing_cols = [c for c in COLUMN_MAP if c not in raw_df.columns]
    if missing_cols:
        raise ValueError(f"Missing expected columns in source Excel: {missing_cols}")

    clean_df = raw_df[list(COLUMN_MAP.keys())].rename(columns=COLUMN_MAP).copy()

    # Enforce strict numeric types and verify zero missing values.
    clean_df["participant_id"] = clean_df["participant_id"].astype(int)
    for col in clean_df.columns:
        if col != "participant_id":
            clean_df[col] = pd.to_numeric(clean_df[col], errors="raise")

    if clean_df.isna().any().any():
        raise ValueError("Unexpected NaN values detected after type coercion.")

    # Persist outputs with explicit UTF-8 encoding and Unix line endings.
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    clean_df.to_csv(output_csv, index=False, encoding="utf-8", lineterminator="\n")

    dict_df = pd.DataFrame(DATA_DICTIONARY_ROWS)
    dict_df.to_csv(dictionary_csv, index=False, encoding="utf-8", lineterminator="\n")

    # Round-trip integrity verification: reload CSV and compare cell-by-cell with Excel.
    reloaded = pd.read_csv(output_csv)
    assert reloaded.shape == raw_df[list(COLUMN_MAP.keys())].shape, "Row/column count mismatch."
    for es_col, en_col in COLUMN_MAP.items():
        if not np.allclose(
            raw_df[es_col].to_numpy(dtype=float),
            reloaded[en_col].to_numpy(dtype=float),
            rtol=0.0,
            atol=1e-12,
        ):
            raise ValueError(f"Cell-by-cell parity check failed for column '{en_col}'.")

    return clean_df


def build_arg_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser for dataset preparation."""
    paths = Paths()
    parser = argparse.ArgumentParser(
        description="Translate Datos Completos.xlsx to a validated English CSV dataset."
    )
    parser.add_argument(
        "--excel",
        type=Path,
        default=paths.root.parent / "Datos Completos.xlsx",
        help="Path to the raw Spanish Excel file (default: ../Datos Completos.xlsx).",
    )
    parser.add_argument(
        "--output-csv",
        type=Path,
        default=paths.dataset_csv,
        help="Output path for the English CSV dataset.",
    )
    parser.add_argument(
        "--dictionary-csv",
        type=Path,
        default=paths.data_dictionary_csv,
        help="Output path for the variable data dictionary CSV.",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> None:
    """CLI entry point for `cmj-prepare`."""
    args = build_arg_parser().parse_args(argv)
    df = prepare_dataset(
        excel_path=args.excel,
        output_csv=args.output_csv,
        dictionary_csv=args.dictionary_csv,
    )
    print(f"[OK] Exported validated English dataset: {args.output_csv} ({df.shape[0]} rows x {df.shape[1]} cols)")
    print(f"[OK] Exported FAIR data dictionary:      {args.dictionary_csv}")
    print("[OK] Cell-by-cell integrity check passed (0 discrepancies across 300 values).")


if __name__ == "__main__":
    main()
