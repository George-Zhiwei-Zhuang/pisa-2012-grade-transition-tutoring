# The grade-stage IV comparison

The question is whether students who have already reached upper secondary school participate less in parent-funded commercial classes than peers of nearly the same age who are still in lower secondary school. The primary outcome is any positive weekly time. The secondary outcome is total weekly time across the same sample, including zeros.

## Design and population

PISA samples by age. In Shanghai and Chinese Taipei, the 2012 sample spans adjacent school-entry cohorts within the 1996 birth year. A student born in August generally entered school one school year before one born in September. Delayed or advanced entry and subsequent progression can make actual grade differ from expected grade. In the August/September sample, set Z to 1 for August and 0 for September. Set D to 1 for grade 10 or above and to 0 for grades 7–9. Keep both general and vocational tracks. Responses refer to students still attending sampled schools. School fixed effects would condition on the school attended after the transition and can remove much of the relevant variation. [Anders, Jerrim and McCulloch (2016)](https://doi.org/10.1177/2332858416678841)

The baseline uses forms A and C, a valid birth month and grade, and a valid ST57Q04 answer. Both equations use the same students and final survey weight. Fit the grade-stage and tutoring equations separately in QCN and TAP before taking any cross-system difference. Each system has two birth-month support points in the main comparison. Exact birthdays are unavailable, so an infinitesimal-bandwidth RD limit is not identified by these two observations on the month scale.

## Estimation

Let the symbol Δ denote the weighted August mean minus the weighted September mean. The first stage is ΔD, and the reduced form is ΔY. The estimator is

```math
\widehat\beta_{\rm Wald}=\frac{\bar{Y}_{\rm Aug,w}-\bar{Y}_{\rm Sep,w}}
                                  {\bar{D}_{\rm Aug,w}-\bar{D}_{\rm Sep,w}}.
```

This equals a weighted 2SLS fit with an intercept, actual grade stage as the one endogenous regressor and August birth as the one excluded instrument. OLS groups these same respondents by actual stage. The pipeline independently solves the two instrument moment equations and compares the coefficient with the Wald ratio. Binary first stages and outcome differences are reported in percentage points. For weekly hours the denominator is in probability units and the resulting coefficient is in hours per week.

## Shanghai minus Chinese Taipei

For the same outcome, birth-month window and specification, let the cross-system contrast be the Shanghai estimate minus the Chinese Taipei estimate. The IV comparison subtracts two separately estimated Wald ratios. The first stages can differ between systems.

```math
\widehat{\delta}
 = \frac{\Delta Y_{\mathrm{QCN}}}{\Delta D_{\mathrm{QCN}}}
 - \frac{\Delta Y_{\mathrm{TAP}}}{\Delta D_{\mathrm{TAP}}},
\qquad
SE(\widehat{\delta})
 = \sqrt{\widehat V_{\mathrm{QCN}}+\widehat V_{\mathrm{TAP}}}.
```

Each variance comes from the 80 Fay replicates for its own system, with both parts of the ratio recalculated in each replicate. The survey samples are independent across the two systems. Replicate numbers label perturbations local to a system. The two-sided normal test uses the null that the two corresponding estimates have the same population value. Intervals use the estimated difference plus or minus 1.96 times its standard error. [OECD, *Manual for the PISA 2000 Database*, p. 46, independent samples](https://www.oecd.org/content/dam/oecd/en/publications/reports/2002/07/programme-for-international-student-assessment-pisa_g1gh2c33/9789264176201-en.pdf)

As a separate computational check, the batch script fits weighted IV with regressors for an intercept, Shanghai, grade stage and Shanghai × stage. Instruments are an intercept, Shanghai, August birth and Shanghai × August birth. The interaction coefficient recovers the signed difference in the two IV estimates for each outcome. To verify each standard error, the script re-estimates the interaction after perturbing one system at a time. It sums 160 squared deviations from the full-weight fit and divides by the within-system Fay denominator, 20.

The comparison was added after the regional results had been inspected. The p-values and confidence intervals are nominal and pointwise. The window specifications share observations. A cross-system difference can reflect differences in the students whose grade changes at the cutoff. Explaining it through exam pressure or school schedules would require data on those mechanisms.

## Causal interpretation

A local average treatment effect interpretation concerns students who would reach grade 10 under the earlier entry cohort and would remain below grade 10 under the later one. It requires the following substantive conditions.

- Conditional on the chosen finite birth-month window, the groups are comparable in their potential outcomes and potential stage assignments. Season-of-birth sorting, small maturity differences and selective school or survey participation can compromise this comparison.
- The policy moves stage in a common direction. A strong average first stage verifies relevance, while individual monotonicity requires an institutional argument.
- Assignment affects tutoring through the defined grade-stage exposure. A persistent parental response to the child's relative age, including compensatory tutoring at earlier grades, offers a direct alternative channel. A different course load, school track or exam calendar may be part of the grade-stage bundle. This design cannot isolate one of those mechanisms.
- Observed students and respondents must support the intended causal comparison. Some migrant families in Shanghai may face barriers at the transition to upper secondary school. The response bounds in this package apply only within sampled A/C recipients with a valid grade and birth month. They do not address movement out of the local school system. [Shanghai sampling context](https://www.brookings.edu/articles/lessons-from-the-pisa-shanghai-controversy/)

The reduced form remains a weighted contrast between the observed birth groups even if a grade-only exclusion restriction is disputed. A causal interpretation of the reduced form itself still needs comparable birth groups and sampling. The two local IV estimates may concern different students across systems.

## Inference and diagnostics

For each within-system statistic, compute the point estimate using the final weight and re-estimate it 80 times using W_FSTR1 through W_FSTR80. For replicate r, both numerator and denominator use weight r. With the PISA Fay factor of 0.5, the variance estimate is

```math
\widehat{V}(\hat\theta)=\frac{1}{80(1-0.5)^2}\sum_{r=1}^{80}
                         (\hat\theta_r-\hat\theta)^2.
```

All 95% intervals use the full-weight estimate plus or minus 1.96 design standard errors. They quantify sampling uncertainty conditional on the comparison. Month-level variation, possible direct effects, selection and functional-form uncertainty are separate issues. The one-coefficient squared first-stage t statistic is calculated with its survey replicate standard error. [OECD technical report](https://www.oecd.org/content/dam/oecd/en/about/programmes/edu/pisa/publications/technical-report/PISA-2012-technical-report-final.pdf) · [OECD data analysis manual](https://www.oecd.org/content/dam/oecd/en/publications/reports/2009/03/pisa-data-analysis-manual-spss-second-edition_g1gh9e4d/9789264056275-en.pdf)

| Check | Definition and scope |
|---|---|
| Wider windows | Use August / September, July–August / September–October, June–August / September–November and May–August / September–December. Wider means also increase the average age gap |
| Separate slopes | Regress D and Y separately on an intercept, early birth, month minus 8.5, and its interaction with early birth. Divide the coefficients on early birth. Equal kernel weights apply within each window before survey weighting. At least two month values per side are needed |
| Balance | Compare the female share and ESCS index in the valid-answer August/September sample, dropping missing values for the covariate under review |
| Covariate adjustment | Estimate adjusted first-stage and reduced-form coefficients on August birth using the same intercept, gender, linear ESCS and form-C dummy. Divide them. Compare against an unadjusted specification using the identical complete cases |
| Same-side contrasts | Compare July minus August and September minus October in the weighted tutoring outcome. Both sides of each comparison are in the same expected entry cohort. These are descriptive placebo checks |
| Item nonresponse | In each A/C birth group, the all-respondent binary mean lies between the weighted share observed to participate and that share plus the weighted missing fraction. Subtract the opposing endpoints across groups for worst-case bounds on the reduced form. These are endpoints for missing responses, not confidence limits |
| Weekly hours | Estimate the baseline Wald ratio with the raw ST57Q04 weekly hours outcome. It allows changes in participation and time among participants to contribute jointly |

## Closest precedent

Anders, J., Jerrim, J. and McCulloch, A. (2016). “How Much Progress Do Children in Shanghai Make Over One Academic Year? Evidence From PISA.” *AERA Open*, 2(4). They use the birth-month rule and PISA 2009/2012 in Shanghai and Chinese Taipei to study achievement. This package uses PISA 2012 and a household education-input outcome. The underlying assignment strategy has an established precedent. [Article](https://doi.org/10.1177/2332858416678841)
