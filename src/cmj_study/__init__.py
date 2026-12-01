"""Reproducible statistical and visualization package for the cheerleading CMJ study.

This package implements data normalization, hypothesis testing, outlier sensitivity
analyses, and publication-grade figure generation for:

    "Associations Between Femoral Length, Segmental Lower-Limb Muscle Mass,
    and Countermovement Jump Performance in Competitive Ecuadorian Female
    Cheerleaders: An Exploratory Cross-Sectional Study"

Ethical approval: CEISH-PUCE (Protocol EO-115-2025, V2; Letter CEISH-063-2026).
"""

__version__ = "1.0.0"
__author__ = "Katherine Mishell Jarrín Gordillo, Israel Santiago Vinueza Fernández"

from .config import Paths, COLUMN_MAP, VARIABLE_LABELS
from .stats_utils import (
    pearson_correlation,
    spearman_correlation,
    student_t_two_tailed_pvalue,
)

__all__ = [
    "__version__",
    "Paths",
    "COLUMN_MAP",
    "VARIABLE_LABELS",
    "pearson_correlation",
    "spearman_correlation",
    "student_t_two_tailed_pvalue",
]
