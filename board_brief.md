# TORODO DATA SCIENCE TASK 4
## Difference-in-Differences Programme Evaluation

**Programme:** Dhoopkiran Mini-Grids  
**Evaluation period:** April 2025 – November 2026  
**Evaluation method:** Difference-in-Differences (DiD)

### 1. Executive Summary

This evaluation examined whether the Dhoopkiran Mini-Grids programme was associated with increased electricity consumption across participating villages.

The dataset covered 60 villages, including 18 programme villages, 4 waitlisted villages and 38 villages that did not apply.

The actual-start-date DiD model estimated an increase of approximately **127.44 kWh per village per week**, equivalent to approximately **6.74%** of the programme villages' pre-programme baseline.

However, placebo testing identified a statistically significant effect before the actual programme began. This raises concerns about the parallel-trends assumption and limits the strength of causal conclusions.

### 2. Data and Methodology

The analysis included:

- Removal of six duplicate records.
- Cleaning and conversion of weekly dates.
- Calculation of electricity consumption per connection and per village.
- Merging electricity records with village characteristics.
- Difference-in-Differences estimation.
- Two-way fixed effects modelling.
- Event-study analysis.
- Spillover and waitlist comparisons.
- Permutation and placebo tests.
- Outlier sensitivity analysis.
- Estimated financial impact calculations.

The evaluation also considered late programme starts, linked billing units and possible spillover effects.

### 3. Main Findings

| Indicator | Estimated result |
|---|---:|
| Programme villages | 18 |
| Comparison villages | 42 |
| Electricity effect | +127.44 kWh/village/week |
| Percentage impact | +6.74% |
| Standard error | 22.43 kWh |
| 95% confidence interval | 83.47–171.41 kWh |
| Model p-value | Approximately 0.0000000134 |

The estimated effect is positive and statistically significant under the fitted model. Statistical significance alone, however, does not establish causation.

### 4. Estimated Financial Impact

Using the supplied financial assumptions:

- Customer tariff: Rs. 18 per kWh.
- Company net margin: Rs. 8 per additional kWh.
- Customer gross additional earnings: Rs. 48 per additional kWh.

| Financial measure | Per village/week | 18 villages/week |
|---|---:|---:|
| Company net margin | Rs. 1,019.49 | Rs. 18,350.89 |
| Customer gross additional earnings | Rs. 6,116.96 | Rs. 110,105.33 |
| Customer electricity bill | Rs. 2,293.86 | Rs. 41,289.50 |

These figures are scenario estimates derived from the estimated electricity effect. Customer earnings are not directly measured income, and the estimates should not be interpreted as verified financial outcomes.

### 5. Robustness and Diagnostic Checks

The analysis produced several useful findings:

1. Excluding three spillover villages did not materially change the initial per-connection estimate.
2. Comparing programme villages with waitlisted villages also produced a positive estimate.
3. One unusually high V-19 electricity observation was identified and excluded only in the sensitivity dataset.
4. Several pre-programme event-study coefficients were statistically significant.
5. The village-level placebo test estimated an effect of +139.15 kWh per village per week, with a p-value of 0.0021.

The significant placebo result is a major warning: differences between programme and comparison villages existed even before the programme started.

### 6. Limitations

- Programme village selection was not random.
- Programme villages may have differed from comparison villages before implementation.
- The parallel-trends assumption is questionable.
- Only four villages were waitlisted.
- Seasonal factors, tariff changes and monsoon conditions may influence electricity consumption.
- Spillovers may affect comparison villages.
- One extreme V-19 observation requires verification against original billing records.
- Combining V-04 and V-11 requires careful validation of their metering periods.
- Customer earnings were estimated using an assumption rather than directly measured.

### 7. Recommendation for 2027

**Recommend a phased and carefully evaluated expansion rather than an unconditional full-scale rollout based on the current causal estimate.**

The company should:

1. Expand in phases while monitoring programme performance.
2. Use transparent and preferably randomized allocation among eligible villages where operationally feasible.
3. If randomization is not feasible, select comparison villages with similar pre-programme characteristics and electricity trends.
4. Collect consistent weekly billing and connection data.
5. Track customer appliance usage and actual additional income.
6. Monitor seasonal patterns, tariff changes and spillover effects.
7. Commission an independent evaluation after sufficient follow-up data are collected.

### 8. Final Conclusion

The analysis identifies a positive association between programme participation and electricity consumption. The estimated increase is approximately 127.44 kWh per village per week, or 6.74% relative to the pre-programme baseline.

However, the significant pre-programme placebo effect and evidence of different pre-treatment trends prevent a strong causal conclusion.

The recommended decision is to continue with a phased 2027 programme, strengthen monitoring and improve the evaluation design before making a larger investment decision.

**Overall assessment: Positive observed results, but causal evidence remains inconclusive.**