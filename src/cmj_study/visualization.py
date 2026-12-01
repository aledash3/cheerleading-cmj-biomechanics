"""Generate publication-grade Q1 vector figures (PDF 300 DPI + PNG previews).

All figures are rendered deterministically from the English processed CSV dataset:
  - Figure 1 (`fig1_qqplots`): 2x4 normal Q-Q diagnostic grid.
  - Figure 2 (`fig2_femur_cmj`): Femoral length vs. CMJ height with 95% CI ribbon.
  - Figure 3 (`fig3_muscle_cmj`): Dual-panel thigh & calf muscle mass vs. CMJ height.
  - Figure 4 (`fig4_correlation_heatmap`): 9x9 diverging correlation heatmap with p-stars.

Usage examples:
    python -m cmj_study.visualization --formats pdf png --sync-manuscript
    cmj-figures --formats pdf png
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path
from typing import Iterable, List, Optional, Sequence

import matplotlib

matplotlib.use("Agg")  # Non-interactive backend for headless/CI reproducibility.
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

from .config import Paths
from .stats_utils import inverse_normal_cdf, pearson_correlation


# Two-tailed critical t-value for alpha=0.05, df=18 (exact for n=20 linear regression CI).
T_CRIT_95_DF18: float = 2.100922


def _apply_publication_style() -> None:
    """Configure clean, journal-compliant Matplotlib styling."""
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9.5,
            "axes.titlesize": 10.5,
            "axes.titleweight": "bold",
            "axes.labelsize": 9.5,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.linewidth": 0.9,
            "xtick.labelsize": 8.5,
            "ytick.labelsize": 8.5,
            "figure.dpi": 300,
            "savefig.dpi": 300,
            "savefig.bbox": "tight",
            "pdf.fonttype": 42,  # TrueType embedding for vector journal submission.
        }
    )


def _plot_regression_with_ci(
    ax: plt.Axes,
    x: Sequence[float],
    y: Sequence[float],
    point_color: str,
    line_color: str,
    ci_color: str,
) -> None:
    """Draw scatter observations, OLS linear fit, and shaded 95% confidence band."""
    arr_x = np.asarray(x, dtype=float)
    arr_y = np.asarray(y, dtype=float)
    n = len(arr_x)

    slope, intercept = np.polyfit(arr_x, arr_y, 1)
    pad = 0.04 * (arr_x.max() - arr_x.min())
    x_grid = np.linspace(arr_x.min() - pad, arr_x.max() + pad, 200)
    y_hat = slope * x_grid + intercept

    # Standard error of the regression estimate for the mean response curve.
    residuals = arr_y - (slope * arr_x + intercept)
    s_err = np.sqrt(np.sum(residuals**2) / (n - 2))
    x_mean = np.mean(arr_x)
    sxx = np.sum((arr_x - x_mean) ** 2)
    ci_half = T_CRIT_95_DF18 * s_err * np.sqrt(1.0 / n + (x_grid - x_mean) ** 2 / sxx)

    ax.fill_between(
        x_grid, y_hat - ci_half, y_hat + ci_half, color=ci_color, alpha=0.35, edgecolor="none", label="95% CI"
    )
    ax.plot(x_grid, y_hat, color=line_color, linewidth=1.6, label="Linear fit")
    ax.scatter(arr_x, arr_y, color=point_color, edgecolor="white", linewidth=0.7, s=55, alpha=0.9, zorder=3)


def _save_figure(fig: plt.Figure, out_dir: Path, stem: str, formats: Iterable[str]) -> List[Path]:
    """Save figure in all requested formats and close figure handle."""
    saved: List[Path] = []
    for fmt in formats:
        target = out_dir / f"{stem}.{fmt}"
        fig.savefig(target)
        saved.append(target)
    plt.close(fig)
    return saved


def plot_qq_diagnostics(df: pd.DataFrame, out_dir: Path, formats: Sequence[str]) -> List[Path]:
    """Generate Figure 1: 8-panel normal Q-Q diagnostic grid."""
    panels = [
        ("stature_m", "A) Stature (m)"),
        ("femoral_length_cm", "B) Femoral Length (cm)"),
        ("thigh_muscle_mass_inbody", "C) Thigh Muscle Mass"),
        ("calf_muscle_mass_inbody", "D) Calf Muscle Mass"),
        ("takeoff_force_n", "E) Takeoff Force (N)"),
        ("mechanical_power_w", "F) Mechanical Power (W)"),
        ("vertical_impulse_kg_m_s", "G) Vertical Impulse (kg\u00b7m/s)"),
        ("cmj_height_cm", "H) CMJ Jump Height (cm)"),
    ]
    fig, axes = plt.subplots(2, 4, figsize=(11.5, 5.4))
    n = len(df)
    theo_q = np.array([inverse_normal_cdf((i + 0.5) / n) for i in range(n)])
    z25, z75 = inverse_normal_cdf(0.25), inverse_normal_cdf(0.75)

    for ax, (col, title) in zip(axes.flat, panels):
        vals = np.sort(df[col].astype(float).to_numpy())
        q25, q75 = np.percentile(vals, [25, 75])
        slope = (q75 - q25) / (z75 - z25)
        intercept = q25 - slope * z25

        ax.plot(theo_q, slope * theo_q + intercept, color="#DC2626", linestyle="--", linewidth=1.2)
        ax.scatter(theo_q, vals, color="#1E3A8A", edgecolor="white", linewidth=0.5, s=34, zorder=3)
        ax.set_title(title, fontsize=9.2, pad=5)
        ax.set_xlabel("Theoretical Quantiles", fontsize=8)
        ax.set_ylabel("Observed Values", fontsize=8)
        ax.grid(True, linestyle=":", alpha=0.35)

    fig.tight_layout(pad=1.2)
    return _save_figure(fig, out_dir, "fig1_qqplots", formats)


def plot_femur_vs_cmj(df: pd.DataFrame, out_dir: Path, formats: Sequence[str]) -> List[Path]:
    """Generate Figure 2: Femoral length (X) vs. CMJ jump height (Y)."""
    fig, ax = plt.subplots(figsize=(6.2, 4.5))
    x = df["femoral_length_cm"]
    y = df["cmj_height_cm"]
    _plot_regression_with_ci(ax, x, y, point_color="#1D4ED8", line_color="#1E293B", ci_color="#93C5FD")
    res = pearson_correlation(x, y)

    ax.set_xlabel("Femoral Length (cm)", fontweight="bold")
    ax.set_ylabel("CMJ Jump Height (cm)", fontweight="bold")
    ax.set_title(f"Association Between Femoral Length and CMJ Height (n = {res.n})", pad=10)
    ax.grid(True, linestyle=":", alpha=0.4)
    ax.set_ylim(0, 42)
    ax.text(
        0.04,
        0.95,
        f"Pearson r = {res.r:.3f} (95% CI: [{res.ci_low:.3f}, {res.ci_high:.3f}])\n"
        f"R\u00b2 = {res.r_squared:.4f}, p = {res.p_value:.3f}",
        transform=ax.transAxes,
        va="top",
        ha="left",
        fontsize=8.8,
        bbox=dict(boxstyle="round,pad=0.4", facecolor="white", edgecolor="#CBD5E1", alpha=0.95),
    )
    ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.5)
    fig.tight_layout()
    return _save_figure(fig, out_dir, "fig2_femur_cmj", formats)


def plot_muscle_vs_cmj(df: pd.DataFrame, out_dir: Path, formats: Sequence[str]) -> List[Path]:
    """Generate Figure 3: Dual-panel thigh and calf muscle mass vs. CMJ height."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.4), sharey=True)
    y = df["cmj_height_cm"]

    # Panel A: Thigh muscle mass.
    x1 = df["thigh_muscle_mass_inbody"]
    _plot_regression_with_ci(ax1, x1, y, point_color="#0F766E", line_color="#134E4A", ci_color="#99F6E4")
    res1 = pearson_correlation(x1, y)
    ax1.set_xlabel("Thigh Muscle Mass (InBody value)", fontweight="bold")
    ax1.set_ylabel("CMJ Jump Height (cm)", fontweight="bold")
    ax1.set_title("A) Thigh Muscle Mass vs. CMJ Height", pad=8)
    ax1.set_ylim(0, 42)
    ax1.grid(True, linestyle=":", alpha=0.4)
    ax1.text(
        0.04,
        0.95,
        f"r = {res1.r:.3f} (95% CI: [{res1.ci_low:.3f}, {res1.ci_high:.3f}])\n"
        f"R\u00b2 = {res1.r_squared:.3f}, p = {res1.p_value:.3f}",
        transform=ax1.transAxes,
        va="top",
        ha="left",
        fontsize=8.4,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor="#CBD5E1", alpha=0.95),
    )

    # Panel B: Calf muscle mass.
    x2 = df["calf_muscle_mass_inbody"]
    _plot_regression_with_ci(ax2, x2, y, point_color="#7E22CE", line_color="#3B0764", ci_color="#E9D5FF")
    res2 = pearson_correlation(x2, y)
    ax2.set_xlabel("Calf Muscle Mass (InBody value)", fontweight="bold")
    ax2.set_title("B) Calf Muscle Mass vs. CMJ Height", pad=8)
    ax2.grid(True, linestyle=":", alpha=0.4)
    ax2.text(
        0.04,
        0.95,
        f"r = {res2.r:.3f} (95% CI: [{res2.ci_low:.3f}, {res2.ci_high:.3f}])\n"
        f"R\u00b2 = {res2.r_squared:.3f}, p = {res2.p_value:.3f}",
        transform=ax2.transAxes,
        va="top",
        ha="left",
        fontsize=8.4,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor="#CBD5E1", alpha=0.95),
    )
    ax2.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.3)

    fig.tight_layout(w_pad=2.0)
    return _save_figure(fig, out_dir, "fig3_muscle_cmj", formats)


def plot_correlation_heatmap(df: pd.DataFrame, out_dir: Path, formats: Sequence[str]) -> List[Path]:
    """Generate Figure 4: 9x9 diverging Pearson correlation heatmap with p-value stars."""
    hm_spec = [
        ("body_mass_kg", "Body Mass"),
        ("stature_m", "Stature"),
        ("femoral_length_cm", "Femoral Length"),
        ("body_fat_pct", "Body Fat %"),
        ("thigh_muscle_mass_inbody", "Thigh Muscle"),
        ("calf_muscle_mass_inbody", "Calf Muscle"),
        ("takeoff_force_n", "Takeoff Force"),
        ("mechanical_power_w", "Mech. Power"),
        ("cmj_height_cm", "CMJ Height"),
    ]
    keys = [k for k, _ in hm_spec]
    labels = [lbl for _, lbl in hm_spec]
    k = len(keys)

    mat_r = np.eye(k)
    mat_p = np.zeros((k, k))
    for i in range(k):
        for j in range(i + 1, k):
            res = pearson_correlation(df[keys[i]], df[keys[j]])
            mat_r[i, j] = mat_r[j, i] = res.r
            mat_p[i, j] = mat_p[j, i] = res.p_value

    fig, ax = plt.subplots(figsize=(7.6, 6.4))
    cmap = LinearSegmentedColormap.from_list("q1_diverging", ["#1D4ED8", "#F8FAFC", "#B91C1C"])
    im = ax.imshow(mat_r, cmap=cmap, vmin=-1.0, vmax=1.0, aspect="equal")

    for i in range(k):
        for j in range(k):
            val = mat_r[i, j]
            p_ij = mat_p[i, j]
            star = ""
            if i != j:
                if p_ij < 0.001:
                    star = "***"
                elif p_ij < 0.01:
                    star = "**"
                elif p_ij < 0.05:
                    star = "*"
            txt_color = "white" if abs(val) > 0.58 else "#0F172A"
            text = "1.00" if i == j else (f"{val:.2f}\n{star}" if star else f"{val:.2f}")
            ax.text(
                j,
                i,
                text,
                ha="center",
                va="center",
                color=txt_color,
                fontsize=7.8,
                fontweight="bold" if (star or i == j) else "normal",
            )

    ax.set_xticks(range(k))
    ax.set_yticks(range(k))
    ax.set_xticklabels(labels, rotation=38, ha="right", fontsize=8.8)
    ax.set_yticklabels(labels, fontsize=8.8)
    ax.set_title(f"Pearson Correlation Matrix (r) of Anthropometric & CMJ Metrics (n = {len(df)})", pad=12)
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color("#94A3B8")

    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("Pearson Correlation Coefficient (r)", fontsize=8.8)
    fig.text(
        0.5,
        -0.02,
        "Significance levels (two-tailed): * p < 0.05, ** p < 0.01, *** p < 0.001.",
        ha="center",
        fontsize=8.2,
        style="italic",
        color="#334155",
    )
    fig.tight_layout()
    return _save_figure(fig, out_dir, "fig4_correlation_heatmap", formats)


def generate_all_figures(
    input_csv: Optional[Path] = None,
    output_dir: Optional[Path] = None,
    formats: Sequence[str] = ("pdf", "png"),
    sync_manuscript: bool = True,
) -> List[Path]:
    """Generate all 4 publication figures and optionally sync PDFs to `manuscript/figures/`."""
    paths = Paths()
    input_csv = input_csv or paths.dataset_csv
    output_dir = output_dir or paths.results_figures
    output_dir.mkdir(parents=True, exist_ok=True)

    _apply_publication_style()
    df = pd.read_csv(input_csv)

    generated: List[Path] = []
    generated.extend(plot_qq_diagnostics(df, output_dir, formats))
    generated.extend(plot_femur_vs_cmj(df, output_dir, formats))
    generated.extend(plot_muscle_vs_cmj(df, output_dir, formats))
    generated.extend(plot_correlation_heatmap(df, output_dir, formats))

    if sync_manuscript:
        paths.manuscript_figures.mkdir(parents=True, exist_ok=True)
        for pdf_path in generated:
            if pdf_path.suffix.lower() == ".pdf":
                shutil.copy2(pdf_path, paths.manuscript_figures / pdf_path.name)

    return generated


def build_arg_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser for figure generation."""
    paths = Paths()
    parser = argparse.ArgumentParser(
        description="Generate Q1 publication figures from the processed English CSV dataset."
    )
    parser.add_argument("--input", type=Path, default=paths.dataset_csv, help="Processed CSV path.")
    parser.add_argument("--output-dir", type=Path, default=paths.results_figures, help="Output directory.")
    parser.add_argument(
        "--formats",
        nargs="+",
        default=["pdf", "png"],
        choices=["pdf", "png", "svg"],
        help="Image formats to export (default: pdf png).",
    )
    parser.add_argument(
        "--no-sync-manuscript",
        action="store_true",
        help="Do not copy generated vector PDFs into manuscript/figures/.",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> None:
    """CLI entry point for `cmj-figures`."""
    args = build_arg_parser().parse_args(argv)
    files = generate_all_figures(
        input_csv=args.input,
        output_dir=args.output_dir,
        formats=args.formats,
        sync_manuscript=not args.no_sync_manuscript,
    )
    print(f"[OK] Generated {len(files)} figure artifacts in {args.output_dir}")


if __name__ == "__main__":
    main()
