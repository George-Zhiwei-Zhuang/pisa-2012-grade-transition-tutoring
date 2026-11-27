# Variables and reporting units

| Raw field | Definition | Use |
|---|---|---|
| `CNT` | Three-character OECD system identifier | Estimate QCN and TAP separately |
| `SCHOOLID`, `STIDSTD` | Anonymised school and student identifiers | Read as text with leading zeros preserved. Used with CNT for the student key and for unweighted school counts |
| `ST03Q02`, `ST03Q01` | Birth year and month | All study-system records have birth year 1996. Month takes values 1–12 |
| `ST01Q01` | International grade | Use recorded grades 7–12. Stage indicator equals one in grade 10 or above, zero in grades 7–9. Retain rare grades outside 9 and 10 |
| `QUESTID` | Student questionnaire form | Values 1, 2 and 3 denote A, B and C. Eligibility for this item is A/C. B respondents in both study systems carry code 9997 |
| `ST57Q04` | Self-reported weekly hours across all subjects in commercial out-of-school classes paid for by parents | Primary binary outcome is hours greater than zero. Secondary outcome uses reported hours, including zero. No winsorisation or imputation |
| `ST04Q01` | PISA gender item | Codes 1 and 2 give female and male. Other values are missing for the balance check and adjusted specification |
| `ESCS` | OECD index of economic, social and cultural status | Report in original PISA index units. Retain negative values. Used in covariate balance and adjustment |
| `W_FSTUWT` | Final student weight | Use for all point estimates. Group means normalise within the relevant group |
| `W_FSTR1` … `W_FSTR80` | Fay BRR student replicate weights | Within each system, form both birth-month means with the same replicate. For cross-system differences, add the two system variances |

Special ST57Q04 and ESCS codes are 9997 (not applicable), 9998 (invalid) and 9999 (missing). Numeric blanks are also treated as missing. Observed zero is a valid answer to the hours item. A different questionnaire item asks about personal tutors, including unpaid tutors. ST57Q04 measures neither the fee charged nor expenditure.

## Generated fields and contrasts

| Field or output | Coding and interpretation |
|---|---|
| `upper` | Binary outcome for the first stage, and the endogenous grade-stage indicator for IV |
| `participation` | Binary primary outcome based on a valid ST57Q04 answer |
| `hours` | Weekly hours, averaged over the full group of valid respondents including nonparticipants |
| `first_stage`, `reduced_form` | Weighted August mean minus weighted September mean of upper-stage status and tutoring, respectively |
| `ols` | Weighted mean tutoring in grade 10+ minus the weighted mean below grade 10, using exactly the main August/September sample |
| `wald_iv` | Reduced form divided by the first stage, both initially expressed on their natural scales |
| `QCN_minus_TAP` in `main_estimates.csv` | For the row's outcome and statistic, the estimate in Shanghai minus the estimate in Chinese Taipei. Counts in these rows sum both participating samples. Each system has its own grade-stage first stage |
| `p_equal_systems` | Two-sided normal p-value for a zero difference between systems. In the main table it is populated only on difference rows |
| `window_contrasts.csv` | For the named window and specification, `estimate_shanghai` and `estimate_taiwan` are local participation Wald estimates in percentage points. Their respective sample sizes and standard errors use the same suffixes. The unsuffixed estimate, standard error and interval refer to Shanghai minus Chinese Taipei |
| `first_stage_t_squared` | First-stage coefficient divided by its Fay BRR standard error, squared. A survey Wald diagnostic for one contrast |
| `_pct`, `_pp` | Levels in percent and differences in percentage points. All exported standard errors and intervals share the reported estimate's units. Balance table rows use their recorded unit for the difference and percent for the component means of binary variables |
| `n`, `schools` | Unweighted student and distinct-school counts in the stated sample. Counts in separate month groups may include the same school |

The analysis uses questionnaire outcomes throughout. Cognitive plausible values are not needed to construct these particular measures or their sampling variances.
