# Why does commercial tutoring fall more in Shanghai?

PISA 2012 | August versus September 1996 births | v1.3.0 mechanism memo

**What is estimated.** Reduced forms compare birth months separately in each region; the common A/C sample has valid answers for all three learning modes (August/September N: Shanghai 340/321, Taiwan 319/303). No actual-grade filter is imposed. Modes overlap, and personal tutors can be paid or unpaid. This cross-section cannot observe an individual switching modes.

**Evidence, in percentage points [nominal 95% CI].** Commercial participation changes by -22.75 [-29.87, -15.63] in Shanghai and -8.28 [-14.51, -2.04] in Taiwan; the direct regional contrast is -14.47 [-23.93, -5.01]. Shanghai personal tutoring also falls, -12.75 [-20.29, -5.22]; family learning is +1.74 [-5.55, 9.04]. Thus the pattern is not a decline confined to commercial classes, and imprecise estimates are not evidence of no change.

The regional contrast in **commercial minus personal tutoring** is -6.89 [-19.52, 5.73]: it cannot distinguish a commercial-specific decline from a wider change in learning outside the family. The corresponding **commercial minus family** contrast is -20.55 [-33.26, -7.84]. These are direct covariance-aware tests, not comparisons of stars. Exploratory Holm adjustment over the fixed 15-test family gives p = 0.030, 1.000, and 0.018 for these three regional contrasts, respectively.

**Simple decision rule.** Buy commercial tutoring when regular-learning benefits plus imminent-admission preparation benefits exceed money and time costs. Admission completion may reduce the preparation component. This does not estimate structural parameters.

| Explanation | Prediction | Current evidence | Still missing |
|---|---|---|---|
| Preparation ends | Commercial falls more than other modes. | Both regions compare a generally completed 2011 intake with an upcoming 2012 intake. Personal tutoring also falls in Shanghai. | Exact survey date, accepted offer, route and tutoring content for each pupil. |
| Mode substitution | Commercial falls while personal tutoring rises. | No tutor-increase pattern in point estimates; the regional commercial-minus-tutor contrast is imprecise. | A panel to observe individual moves; prices and provider supply. |
| Broad demand / time | Several learning modes fall. | Shanghai commercial and personal tutoring fall; family-learning change remains imprecise. Tutors and family are not placebos. | Time use, curriculum, regular-study demands and costs. |
| Relative age / selection | Age directly affects learning; transition changes who remains observed. | Observed covariate balance and item-response bounds do not eliminate either channel. | Follow movers, school leavers and pupils outside sampled schools. |

**Calendar check.** Shanghai's main PISA assessment was 13 April 2012; Taiwan began on 19 March and reported one month of fieldwork, with the exact end date unverified ([SH01](https://www.cnsaes.org.cn/homepage/html/SHPISA/PISA2012/10533.html); [TW01](https://www.ntsec.edu.tw/edison/pdf/3.pdf)). Both retained entrance examinations. Taiwan had earlier regional admission routes, but offered places are not actual takeup, and route shares at respondents' survey dates are unverified. The timeline supports a testable hypothesis, not a causal effect of a particular regulation.

**Measurement and selection checks.** HISCED was recovered from the original OECD file with a unique, 100% merge. Balance intervals do not prove comparability; ESCS is contemporaneous. Worst-case bounds cover missing answers inside the sampled A/C population, not missing schools or pupils outside the frame. Parent-education groups pass the stated feasibility screen; this release does not test subgroup tutoring effects.

**Best next evidence.** Prioritize a dated panel linking admission resolution to tutoring before and after transition, retaining movers and school leavers. Dated repeated cross-sections and verified regional admission changes may support a later design. No DID, school-track controls or PISA-score controls are added here.

Inference: final student weight + 80 Fay BRR replicates (Fay 0.5); joint recomputation across outcomes, independent variance addition across regions. No new Wald estimates; different first stages need not refer to the same compliers. All v1.2.0 files and main results remain unchanged. Detailed estimates, first stages, sensitivity samples and source ledger accompany this memo.
