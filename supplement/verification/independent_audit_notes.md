# Independent statistical audit

The supplement passed 263 numerical and preservation checks against the final table run. The independent audit does not import `run_supplement.py` or the original estimator. It fits an intercept and an August-birth indicator by square-root-weighted least squares for the full weight and all 80 Fay replicates. The six common-sample reduced forms are then combined through a 15-row contrast matrix and two independent regional covariance blocks. This provides a separate computational route for the means, differences, standard errors, same-student covariance, cross-region comparisons, and nominal intervals.

The audit verifies the all-eligible A/C and original-valid-answer balance panels, response denominators and valid counts, common and item-specific learning-mode estimates, first stages and common-sample retention, parental-education counts and feasibility gates, and the prespecified 15-test Holm correction. The common sample contains Shanghai August/September N=340/321 and Taiwan N=319/303. Correct independent-region standard errors for commercial, personal-tutor, and family reduced-form gaps are 4.827693, 4.863998, and 5.564236 percentage points. Incorrectly matching replicate labels across regions produces different values; that error is not present in the production script.

The new extract preserves every legacy source column and student key. Every file named in the preservation manifest was also compared byte for byte against the separately extracted v1.2.0 package. The production script additionally recomputes all legacy numerical tables; it does not overwrite them. The response valid-count code now counts answers directly without requiring grade validity. All focal eligible A/C records happen to have valid grades, so this correction did not change the current results. Retention outcomes are in their own table rather than the first-stage table.

Missing parental education is sparse: Shanghai has 3/1 eligible students in August/September, Taiwan 0/5. Empty-cell differences are unestimable. The Shanghai missing-group first stage of 100 with zero computed replicate variance is a mechanical property of the tiny observed cells; it supplies no credible precision or population inference. Explicit `inference_flag` fields identify these cases, and neither missing group passes the prespecified count gate. All four observed-education groups pass the stated feasibility thresholds; this audit does not conduct subgroup tutoring-effect tests.

No substantive numerical error was identified after the response-count and table-separation clarifications. The checks do not establish the causal exclusion restriction, eliminate relative-age effects, recover youths absent from sampled schools, or make the regional institutions randomly assigned. Nominal intervals remain exploratory, and an imprecise effect must not be described as no change.

To rerun from the package root:

```bash
python supplement/verification/independent_audit.py
```

Optionally add `--baseline /path/to/separately/extracted/PISA_2012_Grade_Transition_Tutoring_v1.2.0` for the external byte-preservation check. Without that option, the separate original-package comparison is skipped while the statistical audit still runs. Results are written only to `supplement/verification/independent_audit_checks.csv` and `independent_audit_summary.json`.
