"""Run full descriptive, correlational, and sensitivity statistical analyses.

Produces all quantitative tables reported in the manuscript:
  1. `descriptive_statistics.csv`: Mean, SD, SEM, Median, IQR, Min, Max, Range.
  2. `bivariate_correlations.csv`: Pearson r, 95% CI, R^2, exact p, and Spearman rho.
  3. `correlation_matrix_r.csv` and `correlation_matrix_p.csv`: Full 14x14 matrices.
  4. `sensitivity_analysis.csv`: Robustness checks excluding extreme observations
     (Participant 5: 131.0 kg body mass; Participant 13: 7.67 cm CMJ height).
  5. `statistical_summary.json`: Machine-readable audit summary for automated checks.

Usage examples:
    python -m cmj_study.statistical_analysis
    cmj-analyze --input data/processed/cheerleaders_cmj_anthropometry.csv
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

from .config import (
    OUTLIER_SCENARIOS,
    PRIMARY_CORRELATION_PAIRS,
    Paths,
    VARIABLE_LABELS,
)
from .stats_utils import pearson_correlation, spearman_correlation


def compute_descriptive_table(df: pd.DataFrame) -> pd.DataFrame:
    """Compute parametric and non-parametric descriptive statistics for all metrics."""
    rows: List[Dict[str, object]] = []
    for col in df.columns:
        if col == "participant_id":
            continue
        series = df[col].astype(float)
        n = len(series)
        sd = float(series.std(ddof=1))
        q1, med, q3 = np.percentile(series, [25, 50, 75])
        rows.append(
            {
                "variable": col,
                "label": VARIABLE_LABELS.get(col, col),
                "n": n,
                "mean": round(float(series.mean()), 4),
                "sd": round(sd, 4),
                "sem": round(sd / np.sqrt(n), 4),
                "median": round(float(med), 4),
                "iqr": round(float(q3 - q1), 4),
                "min": round(float(series.min()), 4),
                "max": round(float(series.max()), 4),
                "range": round(float(series.max() - series.min()), 4),
            }
        )
    return pd.DataFrame(rows)


def compute_bivariate_correlations(df: pd.DataFrame) -> pd.DataFrame:
    """Evaluate all primary morphological-to-performance hypotheses."""
    rows: List[Dict[str, object]] = []
    for pred, outcome in PRIMARY_CORRELATION_PAIRS:
        p_res = pearson_correlation(df[pred], df[outcome])
        s_res = spearman_correlation(df[pred], df[outcome])
        rows.append(
            {
                "predictor": pred,
                "outcome": outcome,
                "n": p_res.n,
                "pearson_r": round(p_res.r, 4),
                "ci95_low": round(p_res.ci_low, 4),
                "ci95_high": round(p_res.ci_high, 4),
                "r_squared": round(p_res.r_squared, 4),
                "t_statistic": round(p_res.t_stat, 4),
                "pearson_p": round(p_res.p_value, 6),
                "magnitude": p_res.magnitude,
                "spearman_rho": round(s_res.r, 4),
                "spearman_p": round(s_res.p_value, 6),
            }
        )
    return pd.DataFrame(rows)


def compute_correlation_matrices(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Compute pairwise Pearson r and exact two-tailed p-value matrices."""
    cols = [c for c in df.columns if c != "participant_id"]
    k = len(cols)
    mat_r = np.eye(k)
    mat_p = np.zeros((k, k))

    for i in range(k):
        for j in range(i + 1, k):
            res = pearson_correlation(df[cols[i]], df[cols[j]])
            mat_r[i, j] = mat_r[j, i] = res.r
            mat_p[i, j] = mat_p[j, i] = res.p_value

    return (
        pd.DataFrame(mat_r, index=cols, columns=cols).round(4),
        pd.DataFrame(mat_p, index=cols, columns=cols).round(6),
    )


def compute_sensitivity_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """Assess robustness of key hypotheses after excluding extreme observations."""
    key_pairs = [
        ("femoral_length_cm", "cmj_height_cm"),
        ("thigh_muscle_mass_inbody", "cmj_height_cm"),
        ("calf_muscle_mass_inbody", "cmj_height_cm"),
        ("femoral_length_cm", "thigh_muscle_mass_inbody"),
        ("femoral_length_cm", "calf_muscle_mass_inbody"),
    ]
    rows: List[Dict[str, object]] = []
    for scenario, excluded_ids in OUTLIER_SCENARIOS.items():
        subset = df[~df["participant_id"].isin(excluded_ids)]
        for pred, outcome in key_pairs:
            p_res = pearson_correlation(subset[pred], subset[outcome])
            s_res = spearman_correlation(subset[pred], subset[outcome])
            rows.append(
                {
                    "scenario": scenario,
                    "excluded_participants": ",".join(map(str, excluded_ids)) or "none",
                    "n": p_res.n,
                    "predictor": pred,
                    "outcome": outcome,
                    "pearson_r": round(p_res.r, 4),
                    "ci95_low": round(p_res.ci_low, 4),
                    "ci95_high": round(p_res.ci_high, 4),
                    "pearson_p": round(p_res.p_value, 6),
                    "spearman_rho": round(s_res.r, 4),
                    "spearman_p": round(s_res.p_value, 6),
                }
            )
    return pd.DataFrame(rows)


def run_statistical_analysis(
    input_csv: Optional[Path] = None,
    output_dir: Optional[Path] = None,
) -> Dict[str, Path]:
    """Execute all statistical tests and export CSV/JSON artifacts."""
    paths = Paths()
    input_csv = input_csv or paths.dataset_csv
    output_dir = output_dir or paths.results_tables
    output_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(input_csv)

    desc_df = compute_descriptive_table(df)
    corr_df = compute_bivariate_correlations(df)
    mat_r_df, mat_p_df = compute_correlation_matrices(df)
    sens_df = compute_sensitivity_analysis(df)

    outputs = {
        "descriptive": output_dir / "descriptive_statistics.csv",
        "bivariate": output_dir / "bivariate_correlations.csv",
        "matrix_r": output_dir / "correlation_matrix_r.csv",
        "matrix_p": output_dir / "correlation_matrix_p.csv",
        "sensitivity": output_dir / "sensitivity_analysis.csv",
        "summary_json": output_dir / "statistical_summary.json",
    }

    desc_df.to_csv(outputs["descriptive"], index=False)
    corr_df.to_csv(outputs["bivariate"], index=False)
    mat_r_df.to_csv(outputs["matrix_r"])
    mat_p_df.to_csv(outputs["matrix_p"])
    sens_df.to_csv(outputs["sensitivity"], index=False)

    # Export compact JSON summary for downstream verification and CI checks.
    summary_payload = {
        "sample_size": int(len(df)),
        "body_mass_mean_kg": float(desc_df.loc[desc_df["variable"] == "body_mass_kg", "mean"].iloc[0]),
        "cmj_height_mean_cm": float(desc_df.loc[desc_df["variable"] == "cmj_height_cm", "mean"].iloc[0]),
        "primary_hypotheses": corr_df.head(3).to_dict(orient="records"),
    }
    outputs["summary_json"].write_text(json.dumps(summary_payload, indent=2), encoding="utf-8")
    return outputs


def build_arg_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser for statistical analysis."""
    paths = Paths()
    parser = argparse.ArgumentParser(
        description="Run descriptive, correlational, and sensitivity analyses on the CMJ dataset."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=paths.dataset_csv,
        help="Path to the English processed CSV dataset.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=paths.results_tables,
        help="Directory where statistical tables will be exported.",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> None:
    """CLI entry point for `cmj-analyze`."""
    args = build_arg_parser().parse_args(argv)
    outputs = run_statistical_analysis(input_csv=args.input, output_dir=args.output_dir)
    for key, path in outputs.items():
        print(f"[OK] Generated {key:12s}: {path}")


if __name__ == "__main__":
    main()
