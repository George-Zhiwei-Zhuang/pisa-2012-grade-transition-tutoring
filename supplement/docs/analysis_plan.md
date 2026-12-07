# Supplement analysis plan (v1.3.0)

Written before inspecting the newly recovered HISCED or ST57Q03/ST57Q05 results.
The supplied attachment is named v1.2.0(4).zip (the prompt says (3)); its internal release is v1.2.0.

## Fixed comparison and samples
PISA2012, birth year1996, August minus September; estimate QCN and TAP separately. All main balance-panel records are on forms A/C (QUESTID1/3), without conditioning on actual grade or ST57Q04 response. The comparison panel reproduces the legacy main analysis: forms A/C, valid birth month and grade7–12, valid ST57Q04. B/UH never enter response denominators and are never coded as zero hours. Covariate-specific valid Ns accompany each mean; do not complete-case across balance variables. HISCED tertiary is valid code5/6; other valid0–4=0; missing separate. ESCS is measured at the survey, not asserted strictly pre-treatment.

## Inference
Use W_FSTUWT and W_FSTR1..80, Fay coefficient0.5. Recompute both means and their differences under every replicate; variance = sum((theta_r-theta_full)^2)/(80*(1-0.5)^2). 95% nominal normal intervals use1.96. Same-student outcome contrasts retain covariance through joint replicate calculations. Across systems add independent survey variances, including for difference-in-differences of outcome gaps. No conditioning on PISA scores or observed school track. No inferential McCrary test from monthly birth counts.

## Mechanism predictions fixed before new outcomes
1. Commercial participation decreases more than both private tutoring and family learning: consistent with a commercial exam-preparation demand channel, also consistent with prices/supply/curriculum changes.
2. Commercial decreases and private tutoring increases: consistent with aggregate substitution toward tutoring, not proof that an individual switched.
3. Several modes decrease: consistent with broader time or out-of-school-learning demand changes.
Imprecise contrasts mean cannot distinguish; a non-significant coefficient is not no change. Private tutoring and family learning are possible outcomes, not placebos.

## Mechanism estimands
Primary sample: A/C students with valid responses to all three items, no restriction on actual grade. Each indicator equals reported hours>0; modes overlap. Report each region's August–September reduced form, each outcome's Shanghai–Taiwan gap, and commercial-minus-private and commercial-minus-family gaps within each region and across regions. Item-specific valid-sample estimates are sensitivity only. Report eligible/valid/common flow and grade10+ first stage among valid grades separately; do not select mechanism RF on grade. No new Wald required; legacy Wald stays untouched.

Exploratory multiple comparisons: report nominal95%CIs and two-sided p-values. Apply Holm correction within one prespecified family of15 common-sample contrasts: six region-specific RFs, three cross-region RF contrasts, four within-region cross-outcome contrasts and two cross-region cross-outcome contrasts. Sensitivity samples are explicitly not an additional confirmatory family.

## Parents' education feasibility gate
For each region, report August/September counts, commercial-item valid counts, and grade10+ first stages with CIs by HISCED tertiary yes/no/missing. This release is a feasibility audit, not an opportunistic heterogeneity search. For a future confirmatory test, require both birth-month cells in both observed-education groups to have at least50 valid grade and tutoring observations and each subgroup's first-stage95%CI lower bound>0.20. These are conservative planning thresholds, not formal identification guarantees. No subgroup tutoring-effect tests will be selected after looking at outcomes. A passing gate prompts a prewritten hypothesis before a subsequent analysis; a failed gate prompts hold.

## Selection and institutional interpretation
Retain legacy Taiwan response-rate contrast and binary worst-case bounds separately. Item-missingness bounds apply only inside the observed A/C sampling frame, not children omitted from sampled schools. Balance cannot remove direct relative-age channels or transition-related school exit. Verify historical2011/2012 dates, survey timing and coverage with official sources before comparing timelines. Distinguish targets, slots and realized admissions. No DID or structural parameters without new data.

## Preservation
All legacy code, extract, tables, figures, PDF and notebook remain byte-identical. Run legacy verify-only; recompute legacy tables and compare all numeric cells. All new outputs are under supplement/.
