# Measurement and inference audit

Verified against original OECD PISA 2012 documentation on **2026-12-05**. The source ledger records official URLs, page/line locators, access status and SHA256 checksums; the field ledger records fixed-width positions and valid/missing codes.

## Questionnaire routing and question order

QUESTID is 1=Form A, 2=Form B, 3=Form C, 5=Form UH. ST57 appears in Form A as Q43 (printed p.33) and in Form C as Q30 (printed p.20). It is absent from Forms B and UH. The six ST57 rows concern teacher-assigned homework, guided homework, personal tutoring, commercial classes, family study and computer study, in that order. The international A/C instruments show no participation-conditioned skip before these rows. They ask for average weekly hours across all school subjects, including weekends.

| Field | Analysis label | Meaning and limit |
|---|---|---|
| ST57Q03 | Personal tutor, paid or unpaid | Working with a personal tutor; payment is not required by the wording. |
| ST57Q04 | Paid commercial classes | Out-of-school classes organised by a commercial company and paid for by parents. |
| ST57Q05 | Family study | Studying with a parent or other family member. |

All three are concurrent, potentially overlapping activities, not mutually exclusive categories. A positive valid number of hours defines participation. A cross-sectional contrast cannot establish individual switching. Tutor and family study can change after school transition, so neither is an unaffected placebo. The original international instruments were checked; this audit did not separately retrieve local Chinese translations.

## Coding and denominators

Official SAS/SPSS labels and missing declarations identify 9997 as not applicable/not administered, 9998 as invalid, and 9999 as item nonresponse for each ST57 field. Blanks/nonnumeric values are also missing. The codebook range 0–9999 includes those sentinels; it is not the substantive hours range. No additional substantive upper-hour cutoff was identified. Retain valid nonnegative hours without outcome-driven trimming. B/UH non-administration is neither refusal nor zero hours.

The main balance panel includes all August/September 1996 A/C students, without tutoring-answer or actual-grade restrictions. Each variable's mean uses its own valid denominator, and missing-rate rows use the whole panel. The original valid-ST57Q04 panel is separate. The mechanism common sample requires valid Q03/Q04/Q05 answers; each item's own valid sample is a declared sensitivity check. Report issued counts, valid counts, common-sample loss and the corresponding first stage explicitly.

HISCED is the highest reported educational category of either parent. Valid codes are 0–6; codes 7/8/9 are missing. Define tertiary education as HISCED 5 or 6: 5 includes vocational tertiary (ISCED 5B), and 6 covers ISCED 5A/6. This does not mean bachelor's degree only. Report HISCED missingness separately and do not replace it with ESCS. The family questions permit parents or parent-like guardians and refer to those with whom the student spends most time.

ESCS uses survey-reported parental education, occupation and home possessions, with an OECD imputation rule for one missing component. The published 2012 index is family background observed at survey time, not a strictly pretreatment measure. Actual school track and PISA scores are not predetermined controls.

## Fay BRR and direct contrasts

Use W_FSTUWT and all 80 W_FSTR replicate weights. Every replicate recomputes both birth-month means and their August-minus-September difference. The sampling variance is

`Var(theta) = sum_r (theta_r - theta_full)^2 / [80 * (1 - 0.5)^2] = sum_r (...)^2 / 20`.

Report nominal 95% intervals as `theta_full ± 1.96 * SE`. Within-region comparisons of commercial classes against tutor/family study must be jointly recomputed within each replicate to preserve the covariance between the same students' outcomes. For Shanghai-minus-Taiwan comparisons, add independent regional variances; do not pair the same replicate index across regions to manufacture covariance. Apply the same logic to a cross-region difference in within-student outcome contrasts. These are exploratory comparisons; compare direct contrasts and their intervals, not significance stars.

If Wald ratios are shown, recompute the first stage and ratio jointly in each replicate and report the first stage separately. Even under the additional IV assumptions, two systems can have different compliers; their Wald difference is not an institutional treatment effect.

## Acquisition and boundary of this audit

The raw `INT_STU12_DEC03.zip` and `PISA2012_SAS_student.sas` were downloaded through ordinary clicks on the public [OECD download index](https://webfs.oecd.org/pisa2022/index.html) on 2026-12-05, after direct requests returned403. No login, CAPTCHA completion or alternative data release was used. ZIP:232,840,934 bytes, SHA256 `d8144e4585dd5f78632168dbcf65b5e10b7cf5006b7625ecb06445653d567bd9`; SAS:417,998 bytes, SHA256 `5398869a95d69eac9e80c7d5d0ff32d4aa00488094211d8552f82df3e7c74e5f`. Both match the baseline manifest exactly. The official SPSS control file, all four forms, codebook and technical report were also retrieved. Numerical merge coverage and results belong to the extraction/analysis logs, not to this documentation audit.

Key documentation: [Form A](https://www.oecd.org/content/dam/oecd/en/data/datasets/pisa/pisa-2012-datasets/main-survey/questionnaires/Student%20Questionnaire%20Form%20A%20PISA%202012.pdf), [Form C](https://www.oecd.org/content/dam/oecd/en/data/datasets/pisa/pisa-2012-datasets/main-survey/questionnaires/Student%20Questionnaire%20Form%20C%20PISA%202012.pdf), [student codebook](https://www.oecd.org/content/dam/oecd/en/data/datasets/pisa/pisa-2012-datasets/main-survey/codebooks/Codebook%20for%20student%20questionnaire%20data%20file.pdf), and [technical report](https://www.oecd.org/content/dam/oecd/en/about/programmes/edu/pisa/publications/technical-report/PISA-2012-technical-report-final.pdf) (BRR pp.139–140; parental education p.307; ESCS pp.351–352; missing codes p.399).
