"""Dependency-light, exact statistical utilities for small-sample inference.

This module implements exact two-tailed Student-t p-values, Fisher z-transformed
95% confidence intervals for Pearson correlations, rank-based Spearman correlations,
and Acklam's rational approximation for the inverse standard normal CDF (used in
normal Q-Q plots). Avoiding mandatory heavy compiled dependencies ensures the
entire pipeline runs reliably across fresh Python environments.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class CorrelationResult:
    """Structured container for bivariate correlation metrics."""

    n: int
    r: float
    ci_low: float
    ci_high: float
    r_squared: float
    t_stat: float
    p_value: float
    magnitude: str


def interpret_hopkins_magnitude(r: float) -> str:
    """Classify correlation magnitude using Hopkins' sports-science scale."""
    abs_r = abs(r)
    if abs_r < 0.10:
        return "trivial"
    if abs_r < 0.30:
        return "small"
    if abs_r < 0.50:
        return "moderate"
    if abs_r < 0.70:
        return "large"
    if abs_r < 0.90:
        return "very_large"
    return "nearly_perfect"


def student_t_two_tailed_pvalue(t_stat: float, df: int, steps: int = 2000) -> float:
    """Compute the exact two-tailed p-value for a Student-t statistic.

    Uses composite Simpson's rule integration over [0, |t|] of the exact
    Student-t probability density function. With 2000 steps, numerical error is
    well below 1e-10 for all sample sizes relevant to clinical/sports studies.

    Args:
        t_stat: Observed Student-t test statistic.
        df: Degrees of freedom (n - 2 for bivariate correlation).
        steps: Even number of integration subintervals (default: 2000).

    Returns:
        Two-tailed p-value bounded in [0.0, 1.0].
    """
    t_abs = abs(float(t_stat))
    if t_abs == 0.0:
        return 1.0
    if df <= 0:
        raise ValueError(f"Degrees of freedom must be positive, got {df}.")

    # Normalization constant of Student's t-distribution PDF.
    coeff = math.gamma((df + 1.0) / 2.0) / (
        math.sqrt(df * math.pi) * math.gamma(df / 2.0)
    )

    # Ensure an even number of steps for composite Simpson's rule.
    n_steps = steps if steps % 2 == 0 else steps + 1
    h = t_abs / n_steps

    def pdf(x: float) -> float:
        return coeff * (1.0 + (x * x) / df) ** (-(df + 1.0) / 2.0)

    integral = pdf(0.0) + pdf(t_abs)
    for i in range(1, n_steps):
        weight = 4.0 if i % 2 == 1 else 2.0
        integral += weight * pdf(i * h)

    half_area = integral * h / 3.0
    return max(0.0, min(1.0, 1.0 - 2.0 * half_area))


def inverse_normal_cdf(p: float) -> float:
    """Compute the inverse standard normal CDF (probit) via Acklam's algorithm.

    Accurate to relative error < 1.15e-9 across (0, 1), used to construct exact
    theoretical normal quantiles for Q-Q diagnostic plots.
    """
    if not (0.0 < p < 1.0):
        raise ValueError(f"Probability p must lie strictly in (0, 1), got {p}.")

    a = [
        -3.969683028665376e01,
        2.209460984245205e02,
        -2.759285104469687e02,
        1.383577518672690e02,
        -3.066479806614716e01,
        2.506628277459239e00,
    ]
    b = [
        -5.447609879822406e01,
        1.615858368580409e02,
        -1.556989798598866e02,
        6.680131188771972e01,
        -1.328068155288572e01,
    ]
    c = [
        -7.784894002430293e-03,
        -3.223964580411365e-01,
        -2.400758277161838e00,
        -2.549732539343734e00,
        4.374664141464968e00,
        2.938163982698783e00,
    ]
    d = [
        7.784695709041462e-03,
        3.224671290700398e-01,
        2.445134137142996e00,
        3.754408661907416e00,
    ]

    p_low = 0.02425
    p_high = 1.0 - p_low

    if p < p_low:
        q = math.sqrt(-2.0 * math.log(p))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0
        )
    if p <= p_high:
        q = p - 0.5
        r = q * q
        return (
            (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5])
            * q
            / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1.0)
        )

    q = math.sqrt(-2.0 * math.log(1.0 - p))
    return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
        (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0
    )


def pearson_correlation(
    x: Sequence[float],
    y: Sequence[float],
    alpha: float = 0.05,
) -> CorrelationResult:
    """Compute Pearson's r, Fisher-z 95% CI, R^2, t-statistic, and exact p-value.

    Args:
        x: Predictor observations.
        y: Outcome observations.
        alpha: Two-tailed significance level (default 0.05 -> 95% CI).

    Returns:
        CorrelationResult dataclass with all inferential statistics.
    """
    arr_x = np.asarray(x, dtype=float)
    arr_y = np.asarray(y, dtype=float)
    if arr_x.shape != arr_y.shape:
        raise ValueError("Input vectors x and y must have identical shapes.")

    n = len(arr_x)
    if n < 4:
        raise ValueError(f"At least 4 observations are required for Fisher-z CI, got {n}.")

    r = float(np.corrcoef(arr_x, arr_y)[0, 1])
    if abs(r) >= 0.9999999:
        sign = 1.0 if r >= 0 else -1.0
        return CorrelationResult(
            n=n,
            r=sign,
            ci_low=sign,
            ci_high=sign,
            r_squared=1.0,
            t_stat=float("inf") * sign,
            p_value=0.0,
            magnitude="nearly_perfect",
        )

    # Fisher z-transformation for asymptotic confidence interval.
    z_crit = inverse_normal_cdf(1.0 - alpha / 2.0)
    z_r = 0.5 * math.log((1.0 + r) / (1.0 - r))
    se_z = 1.0 / math.sqrt(n - 3.0)
    ci_low = math.tanh(z_r - z_crit * se_z)
    ci_high = math.tanh(z_r + z_crit * se_z)

    # Exact Student-t test under H0: rho = 0.
    t_stat = r * math.sqrt((n - 2.0) / (1.0 - r * r))
    p_value = student_t_two_tailed_pvalue(t_stat, df=n - 2)

    return CorrelationResult(
        n=n,
        r=r,
        ci_low=ci_low,
        ci_high=ci_high,
        r_squared=r * r,
        t_stat=t_stat,
        p_value=p_value,
        magnitude=interpret_hopkins_magnitude(r),
    )


def spearman_correlation(
    x: Sequence[float],
    y: Sequence[float],
    alpha: float = 0.05,
) -> CorrelationResult:
    """Compute Spearman's rank correlation (rho) with average-rank tie handling."""
    rank_x = pd.Series(x, dtype=float).rank(method="average").to_numpy()
    rank_y = pd.Series(y, dtype=float).rank(method="average").to_numpy()
    return pearson_correlation(rank_x, rank_y, alpha=alpha)
