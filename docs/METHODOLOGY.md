# Statistical Methodology & Data Audit Notes

This document details the exact mathematical formulations implemented in `src/cmj_study/` and documents key data-quality findings identified during the transition from the original Master's thesis to the Q1 journal manuscript.

---

## 1. Mathematical Formulations (`stats_utils.py`)

### 1.1 Pearson Product-Moment Correlation ($r$) and Exact $p$-Value
For $n$ paired observations $(x_i, y_i)$, the sample Pearson correlation $r$ is tested under $H_0: \rho = 0$ via the exact Student-$t$ statistic with $\nu = n - 2$ degrees of freedom:

$$t = r \sqrt{\frac{n - 2}{1 - r^2}}$$

The two-tailed $p$-value is computed via composite Simpson's rule integration ($N = 2000$ subintervals, numerical accuracy $< 10^{-10}$) of the exact Student-$t$ probability density function:

$$f_\nu(x) = \frac{\Gamma\left(\frac{\nu + 1}{2}\right)}{\sqrt{\nu \pi}\,\Gamma\left(\frac{\nu}{2}\right)}\left(1 + \frac{x^2}{\nu}\right)^{-(\nu + 1)/2}$$

### 1.2 Fisher $z$-Transformed 95% Confidence Intervals
Asymptotic 95% confidence bounds for $r$ are computed via Fisher's hyperbolic arctangent transform:

$$z_r = \frac{1}{2}\ln\left(\frac{1 + r}{1 - r}\right), \qquad \text{SE}_z = \frac{1}{\sqrt{n - 3}}$$
$$\text{CI}_{95\%} = \left[\tanh(z_r - z_{0.975}\text{SE}_z),\; \tanh(z_r + z_{0.975}\text{SE}_z)\right]$$

### 1.3 Spearman's Rank Correlation ($\rho$)
To protect inference against skewness and extreme leverage observations, raw values are converted to average-tie ranks prior to computing Pearson's correlation and its corresponding two-tailed $p$-value.

### 1.4 Normal Quantile--Quantile (Q--Q) Diagnostic Plots
Theoretical standard normal quantiles $z_{(i)} = \Phi^{-1}\left(\frac{i - 0.5}{n}\right)$ are calculated via Acklam's rational approximation (relative error $< 1.15 \times 10^{-9}$), with reference lines anchored through the first ($Q_1$) and third ($Q_3$) empirical quartiles.

---

## 2. Sensitivity Power Analysis ($n = 20$)
With $n = 20$ and two-tailed $\alpha = 0.05$, the study achieves **80% statistical power** ($\beta = 0.20$) to detect large linear associations ($|r| \ge 0.58$). Small-to-moderate correlations ($|r| < 0.40$) are underpowered; consequently, non-significant findings are transparently framed as exploratory baseline evidence alongside 95% confidence intervals.

---

## 3. Data Integrity & Sensitivity Audit Log
1. **Body Mass Mean Correction:** The source thesis text (p. 36) transcribed body mass as $46.5 \pm 18.9\text{ kg}$, where $46.50\text{ kg}$ was in fact the cohort *minimum* (Participant 8). Direct recomputation from the raw spreadsheet yields the true mean of **$61.77 \pm 18.90\text{ kg}$** (median: $56.17\text{ kg}$, IQR: $11.40\text{ kg}$).
2. **Extreme Observations Audited:**
   * **Participant 5:** Body mass $131.0\text{ kg}$, BMI $43.8\text{ kg/m}^2$, femoral length $50.0\text{ cm}$, thigh muscle mass $7.40$, calf muscle mass $2.40$, CMJ height $28.03\text{ cm}$.
   * **Participant 13:** CMJ height $7.67\text{ cm}$, mean velocity $0.61\text{ m/s}$, estimated takeoff force $1604.33\text{ N}$.
   * All leave-out sensitivity scenarios ($n = 19$ without P5, $n = 19$ without P13, $n = 18$ without both) are automatically exported to `results/tables/sensitivity_analysis.csv` and confirm zero change in primary conclusions.
3. **Thesis Discussion Alignment:** The raw dataset reproduces Thesis Figure 5 identically ($r = 0.983$ thigh--calf; $r = 0.692$ and $0.683$ femur--muscle; $r = -0.102$ and $-0.156$ force--muscle), confirming that Chapter V of the original thesis had accidentally transposed rows 3 and 4 of Figure 5.
