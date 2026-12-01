"""Centralized configuration, file paths, and English schema definitions.

Keeping paths, column mappings, and visual palettes in a single module avoids
magic strings scattered across scripts and ensures consistent variable naming
across CSV exports, statistical tables, and publication figures.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple


# Resolve repository root dynamically regardless of current working directory.
PACKAGE_DIR: Path = Path(__file__).resolve().parent
SRC_DIR: Path = PACKAGE_DIR.parent
PROJECT_ROOT: Path = SRC_DIR.parent


@dataclass(frozen=True)
class Paths:
    """Canonical project directory and file paths."""

    root: Path = PROJECT_ROOT
    data_processed: Path = PROJECT_ROOT / "data" / "processed"
    dataset_csv: Path = PROJECT_ROOT / "data" / "processed" / "cheerleaders_cmj_anthropometry.csv"
    data_dictionary_csv: Path = PROJECT_ROOT / "data" / "processed" / "data_dictionary.csv"
    results_tables: Path = PROJECT_ROOT / "results" / "tables"
    results_figures: Path = PROJECT_ROOT / "results" / "figures"
    manuscript_dir: Path = PROJECT_ROOT / "manuscript"
    manuscript_figures: Path = PROJECT_ROOT / "manuscript" / "figures"


# Exact mapping from the original Spanish Excel headers to clean English snake_case.
COLUMN_MAP: Dict[str, str] = {
    "Paciente": "participant_id",
    "Peso (kg)": "body_mass_kg",
    "Talla (m)": "stature_m",
    "Longitud Femoral (cm)": "femoral_length_cm",
    "IMC": "bmi_kg_m2",
    "Perímeto PD (cm)": "right_thigh_circumference_cm",  # Preserves original typo in source header
    "Perímetro PI (cm)": "left_thigh_circumference_cm",
    "%Masa muscular muslo": "thigh_muscle_mass_inbody",
    "%Masa muscular pantorrilla": "calf_muscle_mass_inbody",
    "% Grasa Corporal": "body_fat_pct",
    "Fuerza  (N)": "takeoff_force_n",  # Preserves double space in source header
    "Potencia (W)": "mechanical_power_w",
    "Velocidad media (m/s)": "mean_velocity_m_s",
    "Impulso (kg*m/s)": "vertical_impulse_kg_m_s",
    "Altura de Salto CMJ (cm)": "cmj_height_cm",
}

# Human-readable English labels used in statistical tables and publication plots.
VARIABLE_LABELS: Dict[str, str] = {
    "body_mass_kg": "Body Mass (kg)",
    "stature_m": "Stature (m)",
    "femoral_length_cm": "Femoral Length (cm)",
    "bmi_kg_m2": "BMI (kg/m²)",
    "right_thigh_circumference_cm": "Right Thigh Circumference (cm)",
    "left_thigh_circumference_cm": "Left Thigh Circumference (cm)",
    "thigh_muscle_mass_inbody": "Thigh Muscle Mass (InBody)",
    "calf_muscle_mass_inbody": "Calf Muscle Mass (InBody)",
    "body_fat_pct": "Body Fat (%)",
    "takeoff_force_n": "Takeoff Force (N)",
    "mechanical_power_w": "Mechanical Power (W)",
    "mean_velocity_m_s": "Mean Velocity (m/s)",
    "vertical_impulse_kg_m_s": "Vertical Impulse (kg·m/s)",
    "cmj_height_cm": "CMJ Jump Height (cm)",
}

# Machine-readable variable metadata exported to data/processed/data_dictionary.csv.
DATA_DICTIONARY_ROWS: List[Dict[str, str]] = [
    {
        "column_name": "participant_id",
        "data_type": "integer",
        "units": "dimensionless",
        "role": "identifier",
        "instrument": "Pseudonymized alphanumeric code (1-20)",
        "description": "Unique anonymized athlete identifier complying with CEISH-PUCE confidentiality.",
    },
    {
        "column_name": "body_mass_kg",
        "data_type": "float",
        "units": "kg",
        "role": "anthropometric",
        "instrument": "InBody multifrequency BIA scale",
        "description": "Total body mass measured barefoot in light athletic attire after >=2 h fast.",
    },
    {
        "column_name": "stature_m",
        "data_type": "float",
        "units": "m",
        "role": "anthropometric",
        "instrument": "Stadiometer",
        "description": "Standing body height measured in meters.",
    },
    {
        "column_name": "femoral_length_cm",
        "data_type": "float",
        "units": "cm",
        "role": "predictor",
        "instrument": "Flexible inelastic anthropometric tape",
        "description": "Linear distance from anterior superior iliac spine (ASIS) to lateral femoral condyle.",
    },
    {
        "column_name": "bmi_kg_m2",
        "data_type": "float",
        "units": "kg/m^2",
        "role": "anthropometric",
        "instrument": "Derived (body_mass_kg / stature_m^2)",
        "description": "Body mass index.",
    },
    {
        "column_name": "right_thigh_circumference_cm",
        "data_type": "float",
        "units": "cm",
        "role": "anthropometric",
        "instrument": "Flexible inelastic anthropometric tape",
        "description": "Right thigh circumference measured perpendicular to the longitudinal axis of the femur.",
    },
    {
        "column_name": "left_thigh_circumference_cm",
        "data_type": "float",
        "units": "cm",
        "role": "anthropometric",
        "instrument": "Flexible inelastic anthropometric tape",
        "description": "Left thigh circumference measured perpendicular to the longitudinal axis of the femur.",
    },
    {
        "column_name": "thigh_muscle_mass_inbody",
        "data_type": "float",
        "units": "kg (verify vs. % in raw InBody export)",
        "role": "predictor",
        "instrument": "InBody multifrequency BIA analyzer",
        "description": "Segmental thigh skeletal muscle mass reported from BIA output.",
    },
    {
        "column_name": "calf_muscle_mass_inbody",
        "data_type": "float",
        "units": "kg (verify vs. % in raw InBody export)",
        "role": "predictor",
        "instrument": "InBody multifrequency BIA analyzer",
        "description": "Segmental calf skeletal muscle mass reported from BIA output.",
    },
    {
        "column_name": "body_fat_pct",
        "data_type": "float",
        "units": "%",
        "role": "body_composition",
        "instrument": "InBody multifrequency BIA analyzer",
        "description": "Total body fat percentage.",
    },
    {
        "column_name": "takeoff_force_n",
        "data_type": "float",
        "units": "N",
        "role": "outcome",
        "instrument": "My Jump high-speed smartphone video app",
        "description": "Estimated mean propulsive force during countermovement jump (CMJ) takeoff.",
    },
    {
        "column_name": "mechanical_power_w",
        "data_type": "float",
        "units": "W",
        "role": "outcome",
        "instrument": "My Jump high-speed smartphone video app",
        "description": "Estimated mechanical power output during CMJ propulsion.",
    },
    {
        "column_name": "mean_velocity_m_s",
        "data_type": "float",
        "units": "m/s",
        "role": "outcome",
        "instrument": "My Jump high-speed smartphone video app",
        "description": "Mean takeoff velocity derived from CMJ flight time.",
    },
    {
        "column_name": "vertical_impulse_kg_m_s",
        "data_type": "float",
        "units": "kg*m/s",
        "role": "outcome",
        "instrument": "My Jump high-speed smartphone video app",
        "description": "Net vertical impulse applied during CMJ takeoff.",
    },
    {
        "column_name": "cmj_height_cm",
        "data_type": "float",
        "units": "cm",
        "role": "primary_outcome",
        "instrument": "My Jump high-speed smartphone video app",
        "description": "Vertical countermovement jump height calculated from flight time (h = g * t^2 / 8).",
    },
]

# Primary variable pairs evaluated in Table 3 of the manuscript.
PRIMARY_CORRELATION_PAIRS: List[Tuple[str, str]] = [
    ("femoral_length_cm", "cmj_height_cm"),
    ("thigh_muscle_mass_inbody", "cmj_height_cm"),
    ("calf_muscle_mass_inbody", "cmj_height_cm"),
    ("right_thigh_circumference_cm", "cmj_height_cm"),
    ("left_thigh_circumference_cm", "cmj_height_cm"),
    ("body_fat_pct", "cmj_height_cm"),
    ("thigh_muscle_mass_inbody", "takeoff_force_n"),
    ("calf_muscle_mass_inbody", "takeoff_force_n"),
    ("femoral_length_cm", "takeoff_force_n"),
    ("thigh_muscle_mass_inbody", "calf_muscle_mass_inbody"),
    ("femoral_length_cm", "thigh_muscle_mass_inbody"),
    ("femoral_length_cm", "calf_muscle_mass_inbody"),
]

# Participant IDs flagged in sensitivity analysis (extreme body mass and minimum CMJ).
OUTLIER_SCENARIOS: Dict[str, List[int]] = {
    "full_sample_n20": [],
    "excluding_high_bodymass_p5_n19": [5],
    "excluding_min_cmj_p13_n19": [13],
    "excluding_both_p5_and_p13_n18": [5, 13],
}
