"""Survey-weighted estimates. Column zero is the full weight, followed by 80 Fay replicates."""

from math import erfc, sqrt

import numpy as np
import pandas as pd

from .data import SYSTEMS, WEIGHTS

FAY = 0.5
CRITICAL = 1.96
SYSTEM_DIFFERENCE = "QCN_minus_TAP"


def weighted_means(sample, columns):
    weights = sample[WEIGHTS].to_numpy(dtype=float).T
    values = sample[columns].to_numpy(dtype=float)
    totals = weights.sum(axis=1)
    if len(sample) == 0 or (totals <= 0).any() or not np.isfinite(values).all():
        raise ValueError("Estimator needs nonempty groups and observed outcomes.")
    return (weights @ values) / totals[:, None]


def fay_se(values):
    values = np.asarray(values)
    delta = values[1:] - values[0]
    return np.sqrt(np.sum(delta**2, axis=0) / (len(delta) * (1 - FAY)**2))


def describe(values, scale=1.0):
    estimate = float(values[0]) * scale
    se = float(fay_se(values)) * scale
    return {"estimate": estimate, "se": se,
            "ci_low": estimate - CRITICAL * se, "ci_high": estimate + CRITICAL * se}


def birth_window(sample, half_width):
    return sample.loc[sample.month.between(9 - half_width, 8 + half_width)]


def birth_gaps(sample, outcomes):
    early = sample.loc[sample.month <= 8]
    late = sample.loc[sample.month >= 9]
    return weighted_means(early, outcomes) - weighted_means(late, outcomes)


def ratio(reduced_form, first_stage):
    if (np.abs(first_stage) < 1e-10).any():
        raise ValueError("The full-sample or a replicate first stage is numerically zero.")
    return reduced_form / first_stage


def regression_gaps(sample, other_columns, outcomes):
    """Coefficients on early birth in WLS; covariates are identical for D and Y."""
    z = sample.month.le(8).to_numpy(dtype=float)
    design = np.column_stack([np.ones(len(sample)), z, *other_columns])
    dependent = sample[outcomes].to_numpy(dtype=float)
    coefficients = []
    for weight in sample[WEIGHTS].to_numpy(dtype=float).T:
        xtw = design.T * weight
        beta = np.linalg.solve(xtw @ design, xtw @ dependent)
        coefficients.append(beta[1])
    return np.asarray(coefficients)


def main_estimates(sample, code, rows):
    outcomes = ["participation", "hours"]
    gaps = birth_gaps(sample, ["upper", *outcomes])
    first = gaps[:, 0]
    ols = (weighted_means(sample.loc[sample.upper == 1], outcomes)
           - weighted_means(sample.loc[sample.upper == 0], outcomes))
    first_diag = (first[0] / fay_se(first))**2
    common = {"system": code, "n": len(sample), "schools": sample.SCHOOLID.nunique()}
    rows.append({**common, "outcome": "upper", "statistic": "first_stage",
                 "unit": "percentage_points", **describe(first, 100),
                 "first_stage_t_squared": first_diag})

    # Independent check against the exactly identified IV moment equations
    # for both outcomes and for every replicate, before computing intervals.
    instruments = np.column_stack([np.ones(len(sample)), sample.month.eq(8)])
    exposures = np.column_stack([np.ones(len(sample)), sample.upper])
    dependent = sample[outcomes].to_numpy(dtype=float)
    moment_iv = []
    for weight in sample[WEIGHTS].to_numpy(dtype=float).T:
        ztw = instruments.T * weight
        moment_iv.append(np.linalg.solve(ztw @ exposures, ztw @ dependent)[1])
    for k, outcome in enumerate(outcomes):
        rf = gaps[:, k + 1]
        iv = ratio(rf, first)
        np.testing.assert_allclose(iv, np.asarray(moment_iv)[:, k], rtol=1e-10, atol=1e-11)
        scale, unit = (100, "percentage_points") if outcome == "participation" else (1, "hours_per_week")
        for statistic, values in [("reduced_form", rf), ("ols", ols[:, k]), ("wald_iv", iv)]:
            rows.append({**common, "outcome": outcome, "statistic": statistic, "unit": unit,
                         **describe(values, scale), "first_stage_t_squared": np.nan})


def iv_spec_record(code, sample, spec, gaps):
    first, reduced = gaps.T
    stats = describe(ratio(reduced, first), 100)
    return {"system": code, "specification": spec, "n": len(sample),
            "first_stage_pp": 100 * first[0], "first_stage_se_pp": 100 * fay_se(first),
            "reduced_form_pp": 100 * reduced[0], "reduced_form_se_pp": 100 * fay_se(reduced),
            **{f"wald_{k}_pp": v for k, v in stats.items()}}


def window_checks(valid, code, rows):
    for h in (1, 2, 3, 4):
        sample = birth_window(valid, h)
        ys = ["upper", "participation"]
        gaps = birth_gaps(sample, ys)
        rows.append({"months_each_side": h, **iv_spec_record(code, sample, "group_means", gaps)})
        if h >= 2:
            month_centered = sample.month.to_numpy() - 8.5
            early = sample.month.le(8).to_numpy(dtype=float)
            gaps = regression_gaps(sample, [month_centered, early * month_centered], ys)
            rows.append({"months_each_side": h,
                         **iv_spec_record(code, sample, "separate_linear_slopes", gaps)})


def common_sample_adjustment(pair, code, rows):
    sample = pair.dropna(subset=["female", "escs"])
    outcomes = ["upper", "participation"]
    rows.append(iv_spec_record(code, sample, "unadjusted_complete_cases", birth_gaps(sample, outcomes)))
    covariates = [sample.female.to_numpy(), sample.escs.to_numpy(), sample.QUESTID.eq(3).to_numpy()]
    adjusted = regression_gaps(sample, covariates, outcomes)
    rows.append(iv_spec_record(code, sample, "sex_ESCS_form_adjusted", adjusted))


def contrast_check(sample, code, months, column, label, scale, unit):
    left, right = [sample.loc[sample.month.eq(m)].dropna(subset=[column]) for m in months]
    m_left, m_right = [weighted_means(g, [column])[:, 0] for g in (left, right)]
    return {"system": code, "check": label, "unit": unit,
            "earlier_birth_month": months[0], "later_birth_month": months[1],
            "earlier_n": len(left), "later_n": len(right),
            "earlier_mean": m_left[0] * scale, "later_mean": m_right[0] * scale,
            **describe(m_left - m_right, scale)}


def nonresponse(issued, code):
    """Bounds on the binary RF among students issued A/C; all have a valid D."""
    pair = birth_window(issued, 1).copy()
    pair["answered"] = pair.participation.notna().astype(float)
    pair["lower"] = pair.participation.fillna(0)
    pair["upper_bound"] = pair.participation.fillna(1)
    arm = {}
    record = {"system": code}
    for month, name in [(8, "aug"), (9, "sep")]:
        sample = pair.loc[pair.month == month]
        response, lower, upper = weighted_means(sample, ["answered", "lower", "upper_bound"])[0]
        arm[month] = (lower, upper)
        record.update({f"{name}_issued_n": len(sample), f"{name}_valid_n": sample.participation.count(),
                       f"{name}_response_pct": 100 * response})
    record["rf_min_pp"] = 100 * (arm[8][0] - arm[9][1])
    record["rf_max_pp"] = 100 * (arm[8][1] - arm[9][0])
    check = contrast_check(pair, code, (8, 9), "answered", "valid_answer_A_C", 100, "percentage_points")
    return record, check


def system_contrasts(regional, keys):
    """Match like specifications and compare independent survey-system estimates."""
    fields = [*keys, "n", "estimate", "se"]
    if "schools" in regional:
        fields.append("schools")
    shanghai = regional.loc[regional.system == "QCN", fields]
    taiwan = regional.loc[regional.system == "TAP", fields]
    pairs = shanghai.merge(taiwan, on=keys, how="outer", suffixes=("_shanghai", "_taiwan"),
                           validate="one_to_one", indicator=True)
    if not pairs["_merge"].eq("both").all():
        raise ValueError("Every cross-system comparison needs a matching specification in both systems.")
    pairs = pairs.drop(columns="_merge")
    pairs["estimate"] = pairs.estimate_shanghai - pairs.estimate_taiwan
    pairs["se"] = np.hypot(pairs.se_shanghai, pairs.se_taiwan)
    if (pairs.se <= 0).any() or not np.isfinite(pairs[["estimate", "se"]].to_numpy()).all():
        raise ValueError("Cross-system inference needs finite estimates and positive combined standard errors.")
    pairs["ci_low"] = pairs.estimate - CRITICAL * pairs.se
    pairs["ci_high"] = pairs.estimate + CRITICAL * pairs.se
    pairs["p_equal_systems"] = [erfc(abs(z) / sqrt(2)) for z in pairs.estimate / pairs.se]
    return pairs


def calculate_tables(data):
    names = ["sample_flow", "form_routing", "birth_month", "main_estimates",
             "windows", "adjusted", "balance_placebos", "response_bounds"]
    output = {name: [] for name in names}
    for code in SYSTEMS:
        all_students = data.loc[data.CNT == code]
        known = all_students.dropna(subset=["upper", "month"])
        issued = known.loc[known.QUESTID.isin([1, 3])]
        valid = issued.dropna(subset=["participation"])
        pair = birth_window(valid, 1)
        for stage, group in [("all_public_records", all_students), ("known_grade_and_month", known),
                             ("forms_A_C", issued), ("valid_item_all_months", valid),
                             ("valid_item_aug_sep", pair)]:
            output["sample_flow"].append({"system": code, "stage": stage, "n": len(group),
                                          "schools": group.SCHOOLID.nunique()})
        for form, group in known.groupby("QUESTID", sort=True):
            hours = group.ST57Q04
            output["form_routing"].append({"system": code, "form_code": int(form), "n": len(group),
                                           "valid_n": group.participation.count(), "coded_9997": int((hours == 9997).sum()),
                                           "coded_9998": int((hours == 9998).sum()), "coded_9999": int((hours == 9999).sum()),
                                           "blank": int(hours.isna().sum())})
        for month, group in valid.groupby("month", sort=True):
            means = weighted_means(group, ["upper", "participation", "hours"])
            errors = fay_se(means)
            output["birth_month"].append({"system": code, "month": int(month), "n": len(group),
                                          "schools": group.SCHOOLID.nunique(),
                                          "upper_pct": 100 * means[0, 0], "upper_se_pp": 100 * errors[0],
                                          "participation_pct": 100 * means[0, 1],
                                          "participation_se_pp": 100 * errors[1],
                                          "weekly_hours": means[0, 2], "weekly_hours_se": errors[2]})
        main_estimates(pair, code, output["main_estimates"])
        window_checks(valid, code, output["windows"])
        common_sample_adjustment(pair, code, output["adjusted"])
        bounds, response = nonresponse(issued, code)
        output["response_bounds"].append(bounds)
        output["balance_placebos"].append(response)
        for col, label, scale, unit in [("female", "female", 100, "percentage_points"), ("escs", "ESCS", 1, "index_units")]:
            output["balance_placebos"].append(contrast_check(pair, code, (8, 9), col, label, scale, unit))
        for months in [(7, 8), (9, 10)]:
            output["balance_placebos"].append(contrast_check(
                valid, code, months, "participation", "same_side_tutoring", 100, "percentage_points"))
    tables = {name: pd.DataFrame(rows) for name, rows in output.items()}
    main = tables["main_estimates"]
    differences = system_contrasts(main, ["outcome", "statistic", "unit"])
    differences["system"] = SYSTEM_DIFFERENCE
    differences["n"] = differences.n_shanghai + differences.n_taiwan
    differences["schools"] = differences.schools_shanghai + differences.schools_taiwan
    export_fields = [col for col in main.columns if col != "first_stage_t_squared"]
    tables["main_estimates"] = pd.concat(
        [main, differences[[*export_fields, "p_equal_systems"]]], ignore_index=True
    )

    windows = tables["windows"].rename(columns={"wald_estimate_pp": "estimate", "wald_se_pp": "se"})
    tables["window_contrasts"] = system_contrasts(windows, ["months_each_side", "specification"])
    tables["window_contrasts"]["unit"] = "percentage_points"
    return tables
