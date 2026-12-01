# Zenodo Dataset Description (Ready for Upload)

> **Instructions for Authors:** Copy and paste the structured sections below directly into the Zenodo deposit form when uploading `data/processed/cheerleaders_cmj_anthropometry.csv` and `data/processed/data_dictionary.csv`. Once Zenodo mints the DOI, replace `10.5281/zenodo.XXXXXXX` in `README.md`, `CITATION.cff`, and `manuscript/main.tex`.

---

## Title
**Lower-Limb Anthropometry, Segmental Bioelectrical Impedance Muscle Mass, and Countermovement Jump (CMJ) Performance Dataset in Competitive Ecuadorian Female Cheerleaders**

## Resource Type
Dataset

## Authors & Affiliations
1. **Katherine Mishell Jarrín Gordillo** — Master's Program in Sports and Exercise Therapy, Faculty of Health and Wellness, Pontificia Universidad Católica del Ecuador (PUCE), Quito, Ecuador. *(ORCID: `[insert ORCID]`)*
2. **Israel Santiago Vinueza Fernández** — Master's Program in Sports and Exercise Therapy, Faculty of Health and Wellness, Pontificia Universidad Católica del Ecuador (PUCE), Quito, Ecuador. *(ORCID: `[insert ORCID]`)*

## Keywords
`cheerleading`, `countermovement jump`, `vertical jump`, `femoral length`, `anthropometry`, `segmental muscle mass`, `bioelectrical impedance analysis`, `InBody`, `My Jump`, `female athletes`, `sports biomechanics`, `Ecuador`

## License
Creative Commons Attribution 4.0 International (`CC-BY-4.0`)

---

## Description (Abstract & Methodology for Zenodo)

This dataset provides anonymized, multivariate anthropometric, segmental body composition, and countermovement jump (CMJ) biomechanical measurements collected from **20 competitive adult female cheerleaders** (age range: 20--30 years; mean age: $24.10 \pm 3.68$ years; mean competitive experience: $8.30 \pm 1.53$ years) actively training at a high-performance athletic club (Club Life Sports Athletics) in Quito, Ecuador.

The dataset was collected under an observational, analytical, cross-sectional study design aimed at examining whether isolated lower-extremity skeletal proportions (femoral length) and regional lower-limb muscle mass (thigh and calf) are associated with explosive vertical jump performance.

### Data Acquisition Protocol
All measurements were obtained sequentially on a single controlled indoor testing day:
1. **Anthropometry:** Stature (m), bilateral thigh circumferences (cm), and femoral length (cm, measured with a flexible inelastic anthropometric tape from the anterior superior iliac spine [ASIS] to the lateral femoral condyle after dermatological skin marking).
2. **Body Composition:** Total body mass (kg), body mass index ($\text{kg}\cdot\text{m}^{-2}$), body fat percentage (\%), and segmental thigh and calf muscle mass evaluated barefoot via multifrequency bioelectrical impedance analysis (*InBody*) following a $\ge 2$-hour fast and removal of metallic objects.
3. **Vertical Jump Mechanics:** Countermovement jump (CMJ) height (cm), estimated takeoff force (N), mechanical power (W), mean takeoff velocity ($\text{m}\cdot\text{s}^{-1}$), and vertical impulse ($\text{kg}\cdot\text{m}\cdot\text{s}^{-1}$) recorded via validated high-speed smartphone video analysis (*My Jump*).

### Files Included in This Deposit
* `cheerleaders_cmj_anthropometry.csv`: Cleaned, UTF-8 encoded, comma-separated dataset containing 20 anonymized athlete rows and 15 variables.
* `data_dictionary.csv`: Machine-readable metadata table defining column names, data types, units, instruments, and variable roles.

---

## Variable Dictionary

| Column Name | Type | Units | Role | Description |
| :--- | :--- | :--- | :--- | :--- |
| `participant_id` | Integer | --- | Identifier | Pseudonymized athlete ID (`1`--`20`). |
| `body_mass_kg` | Float | kg | Anthropometric | Total body mass measured via InBody BIA scale. |
| `stature_m` | Float | m | Anthropometric | Standing height in meters. |
| `femoral_length_cm` | Float | cm | Predictor | Surface distance from ASIS to lateral femoral condyle. |
| `bmi_kg_m2` | Float | $\text{kg}\cdot\text{m}^{-2}$ | Anthropometric | Body mass index ($\text{mass} / \text{stature}^2$). |
| `right_thigh_circumference_cm` | Float | cm | Anthropometric | Right thigh circumference perpendicular to femoral axis. |
| `left_thigh_circumference_cm` | Float | cm | Anthropometric | Left thigh circumference perpendicular to femoral axis. |
| `thigh_muscle_mass_inbody` | Float | kg (InBody) | Predictor | Segmental thigh muscle mass from InBody output.* |
| `calf_muscle_mass_inbody` | Float | kg (InBody) | Predictor | Segmental calf muscle mass from InBody output.* |
| `body_fat_pct` | Float | \% | Body composition | Total body fat percentage from InBody BIA. |
| `takeoff_force_n` | Float | N | Outcome | Estimated mean propulsive force during CMJ takeoff (*My Jump*). |
| `mechanical_power_w` | Float | W | Outcome | Estimated mechanical power during CMJ propulsion (*My Jump*). |
| `mean_velocity_m_s` | Float | $\text{m}\cdot\text{s}^{-1}$ | Outcome | Mean takeoff velocity derived from CMJ flight time (*My Jump*). |
| `vertical_impulse_kg_m_s` | Float | $\text{kg}\cdot\text{m}\cdot\text{s}^{-1}$ | Outcome | Net vertical impulse during CMJ takeoff (*My Jump*). |
| `cmj_height_cm` | Float | cm | Primary outcome | Vertical CMJ height computed from flight time (*My Jump*). |

*\*Note on Data Transparency:* Two extreme observations are intentionally preserved unaltered in the raw dataset (Participant 5: body mass $131.0\text{ kg}$; Participant 13: CMJ height $7.67\text{ cm}$); sensitivity analyses with and without these records are provided in the companion GitHub code repository.

---

## Ethical Approval & Privacy
Approved via expedited review by the **Human Research Ethics Committee of the Pontificia Universidad Católica del Ecuador (CEISH-PUCE)** under **Protocol Code EO-115-2025, Version 2** (**Official Letter CEISH-063-2026**, approved January 27, 2026). All participants provided written informed consent. No personally identifiable information (names, dates of birth, or institutional IDs) is included.

## Related Identifiers
* **Code & Reproducibility Repository:** `https://github.com/aledash3/cheerleading-cmj-biomechanics`
* **Associated Manuscript:** `[Insert Journal DOI upon publication]`

## Suggested Citation (BibTeX)
```bibtex
@dataset{jarrin2026cheerleaders_cmj,
  author       = {Jarr{\'i}n Gordillo, Katherine Mishell and Vinueza Fern{\'a}ndez, Israel Santiago},
  title        = {{Lower-Limb Anthropometry, Segmental Bioelectrical Impedance Muscle Mass, and Countermovement Jump (CMJ) Performance Dataset in Competitive Ecuadorian Female Cheerleaders}},
  year         = 2026,
  publisher    = {Zenodo},
  version      = {1.0.0},
  doi          = {10.5281/zenodo.XXXXXXX},
  url          = {https://doi.org/10.5281/zenodo.XXXXXXX}
}
```
