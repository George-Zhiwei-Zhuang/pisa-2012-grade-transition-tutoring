# From the initial notebook to release 1.2.0

The November 26, 2026 pilot fixed the two study systems, adjacent August/September comparison, binary grade-stage definition, A/C forms, positive commercial-class hours as the primary outcome, and Fay-weighted inference. The replication keeps these definitions and uses the same December 2015 OECD student file. The project was exploratory.

## Reproduced pilot results

The package checks the one- and two-month results quoted in the initial exchange and the pilot's saved tables. These include sample counts, monthly tutoring shares, full-weight first stage, reduced form, OLS, Wald, sampling intervals, four birth-month windows, separate-slope checks, response rates, missing-answer bounds and observed covariate differences. The frozen numerical targets are stored at the precision originally reported. The primary table, monthly profiles and coverage checks are reproduced from the individual records. Leading zeros are preserved in student and school identifiers.

The Chinese notebook now reads the same portable input extract as the batch pipeline. It independently carries out the original estimation and can be rerun without downloading the international file. The complete raw reconstruction is available in the main Python entry point.

## Additional outputs

| Output | Reason |
|---|---|
| Weekly hours on the main observed sample | The original survey item is a time measure. Keeping zeros gives an interpretable unconditional quantity |
| Adjusted and unadjusted models on identical complete cases | Separates a modest change in composition from adjustment for measured characteristics |
| July/August and September/October differences | Describes local changes on each side away from the transition |
| Form-by-form routing, schools per sample, survey first-stage diagnostic | Makes the analysis sample, question coverage and relevance visible |

These additional estimates belong to the replication extension. They leave the original primary outcome and window intact. No achievement outcome, cross-system pooled effect or causal mediation model is estimated.

## Release 1.1.0

After the separate regional results had been examined, a direct Shanghai-minus-Chinese-Taipei comparison was requested. The main table reports this difference for the first stage and for each outcome's reduced form, OLS and Wald IV, using the original August/September respondents. A companion table gives participation Wald differences for each of the seven existing window and trend specifications. Cross-system p-values are two-sided and exploratory. The source extract and the original 86 pilot benchmarks are identical to release 1.0.0.

## Release 1.2.0

Figure 3 plots the Shanghai-minus-Chinese-Taipei Wald estimates introduced in release 1.1.0. Panel A shows participation across the seven window and trend specifications. Panel B reports weekly tutoring hours in the August/September window, including respondents who recorded zero hours. Each interval uses the system-specific Fay sampling variances and is pointwise. The windows overlap. The executed notebook and the results note both include the figure.
