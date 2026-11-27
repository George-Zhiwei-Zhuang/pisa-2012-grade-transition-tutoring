# Parent-paid tutoring at the transition to upper secondary school

*Work in progress · PISA 2012 · Shanghai and Chinese Taipei (Taiwan)*

Does moving from lower to upper secondary school change how likely students are to attend commercial classes paid for by their parents? I compare students born in August and September 1996, on either side of the school-entry cut-off. Although the two groups were only a month apart in age, August-born students were much more likely to have reached grade 10 by the time they took part in PISA 2012. I use this difference in grade placement to study tutoring in each education system.

[Results note (3-page PDF)](output/PISA_2012_Grade_Transition_Tutoring_Results.pdf) · [Figure 3. Shanghai minus Chinese Taipei (PDF)](output/figures/figure_3_shanghai_minus_chinese_taipei.pdf) · [Methods and identification](docs/identification-audit.md)

## Main results

In Shanghai, 36.4% of August-born students and 58.9% of September-born students reported attending parent-paid classes. In Chinese Taipei, the corresponding figures were 23.4% and 31.6%. The Wald estimate divides the August–September difference in tutoring by the difference in the share of students who had reached grade 10.

| August and September 1996 births | Shanghai | Chinese Taipei | Shanghai minus Chinese Taipei |
|---|---:|---:|---:|
| Students with valid responses (August / September) | 342 / 324 | 328 / 310 | — |
| Share in grade 10 or above, August minus September (pp) | +63.99 | +86.34 | −22.35 |
| Tutoring participation, August minus September (pp) | −22.47 | −8.23 | −14.23 |
| Tutoring participation, grade 10+ minus grades 7–9 (OLS, pp) | −16.99 | −9.68 | −7.31 |
| Tutoring participation, Wald IV (pp) [95% CI] | −35.11 [−46.63, −23.59] | −9.54 [−16.66, −2.41] | **−25.57 [−39.12, −12.03]** |
| Weekly tutoring hours, Wald IV [95% CI] | −2.07 [−2.82, −1.31] | −1.17 [−1.80, −0.53] | **−0.90 [−1.89, +0.08]** |

Counts are unweighted. Estimates use PISA student weights. `pp` denotes percentage points. Weekly hours include students who reported zero hours. The last column uses unrounded estimates. Its confidence intervals combine the sampling variances from the two independent surveys, each estimated with 80 Fay replicate weights.

The estimated drop in participation was larger in Shanghai. The difference in weekly hours was less precise, with an interval that includes zero. I added the comparison after examining the results for each system. The two-sided *p*-values are 0.000216 for participation and 0.0726 for hours, with no adjustment for multiple comparisons.

## What the design identifies

PISA records month and year of birth. The main fuzzy regression discontinuity estimate therefore compares two adjacent birth months. The analysis includes students in grades 7–12 on both academic and vocational tracks who received questionnaire form A or C and gave a valid answer to the tutoring question (`ST57Q04`). This item asks about weekly hours in parent-paid commercial classes across all subjects. Any positive number of hours counts as participation.

For a causal interpretation, the two birth-month groups must be comparable among the students surveyed. Earlier entry must move students towards grade 10 or leave their stage unchanged, and it must affect tutoring only through the school stage they reach. Under these assumptions, the estimate applies to students who would reach grade 10 by the survey date under earlier entry and remain in a lower grade under later entry. This group may differ across systems.

A student’s relative age in class could shape a family’s tutoring decisions long before the transition. In Shanghai, some migrant families may also leave the local school system at the transition, changing who appears in the survey.

## Reproduce the analysis

The public repository contains the code and aggregate results. On a fresh clone or an extracted GitHub ZIP, use Python 3.12 and run these commands from the directory containing `run_all.py`.

```bash
python -m pip install -r requirements.txt
python run_all.py --from-oecd
```

The first run downloads the OECD international student archive (about 233 MB) and its SAS file layout, verifies both files and builds `data/processed/students.csv.gz` locally. It then writes nine CSV tables, three figures in PDF and PNG, and the results note to `output/`. If you already have the two OECD files, pass their directory with `python run_all.py --from-oecd --raw-dir "/path/to/raw"`. [OECD PISA 2012 database](https://www.oecd.org/en/data/datasets/pisa-2012-database.html)

Once the extract exists locally, `python run_all.py` reruns the analysis offline. Use `python run_all.py --verify-only` to check the extract and existing outputs against their checksums and the estimates against 86 benchmark values. The code also checks both cross-system Wald differences and their standard errors against an IV model with a region-by-grade interaction.

## Files

- [Main estimates](output/tables/main_estimates.csv) and [cross-system comparisons by birth-month window](output/tables/window_contrasts.csv).
- [Birth-month means](output/tables/birth_month.csv), [sample counts](output/tables/sample_flow.csv) and [questionnaire routing](output/tables/form_routing.csv).
- [Alternative windows](output/tables/windows.csv), [covariate adjustments](output/tables/adjusted.csv), [balance and placebo checks](output/tables/balance_placebos.csv) and [bounds for missing responses](output/tables/response_bounds.csv).
- [Analysis notebook (in Chinese)](PISA_2012_IV_Tutoring.ipynb), [variable definitions](docs/variable-dictionary.md) and [differences from the pilot analysis](docs/deviations.md).
- [OECD source files and data citation](docs/data-source-ledger.md), [tested Python environment](environment/python312-lock.txt) and [package citation, v1.2.0](CITATION.cff).
