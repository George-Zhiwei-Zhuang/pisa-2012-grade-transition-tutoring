"""Independently verify raw OECD fields and selected weighted/BRR tables.

Run from the package root:
python supplement/scripts/audit_raw_merge_independent.py --raw-dir ../raw_oecd

This script does not import run_supplement.py or any baseline analysis function.
The independent layout source is OECD's SPSS control file. The raw archive is
read sequentially without unpacking the full international data to disk.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import re
from zipfile import ZipFile

import numpy as np
import pandas as pd

PACKAGE = Path(__file__).resolve().parents[2]
SUPPLEMENT = PACKAGE / "supplement"
KEYS = ["CNT", "SCHOOLID", "STIDSTD"]
WEIGHTS = ["W_FSTUWT"] + [f"W_FSTR{r}" for r in range(1, 81)]
ITEMS = {"commercial": "ST57Q04", "personal_tutor": "ST57Q03", "family": "ST57Q05"}
EXPECTED_ZIP_HASH = "d8144e4585dd5f78632168dbcf65b5e10b7cf5006b7625ecb06445653d567bd9"
EXPECTED_SAS_HASH = "5398869a95d69eac9e80c7d5d0ff32d4aa00488094211d8552f82df3e7c74e5f"
EXPECTED_SPSS_HASH = "50893d9daa291b24b67e2d9a940885ba10e541e8767e13206403d8ea453ec07f"
# Delivered tables use ten significant digits; effects/means are below100.
# An absolute tolerance1e-8 exceeds only the final CSV rounding unit.
CSV_ATOL = 1e-8


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def variance(vector):
    return float(np.sum((vector[1:] - vector[0]) ** 2) / 20)


def interval(vector, independent_variance=None):
    point = float(vector[0])
    se = math.sqrt(variance(vector) if independent_variance is None else independent_variance)
    p = math.erfc(abs(point / se) / math.sqrt(2)) if se else float(point == 0)
    return {"estimate": point, "se": se, "ci_low": point - 1.96 * se,
            "ci_high": point + 1.96 * se, "p_nominal": p}


def month_vector(data, column, scale=100.0):
    """Use a separate np.average call for every weight and month."""
    arms, counts = [], []
    for month in (8, 9):
        part = data.loc[(data.ST03Q01 == month) & data[column].notna()]
        counts.append(len(part))
        y = part[column].to_numpy(dtype=float)
        arms.append(np.array([np.average(y, weights=part[w].to_numpy(dtype=float))
                              for w in WEIGHTS]) * scale)
    return arms[0], arms[1], arms[0] - arms[1], counts


def check_row(observed, vectors, checks, label):
    a, s, gap, counts = vectors
    expected = {"aug_n": counts[0], "sep_n": counts[1],
                "aug_mean": float(a[0]), "sep_mean": float(s[0]), **interval(gap)}
    for field, value in expected.items():
        actual = float(observed[field])
        error = abs(actual - value)
        ok = bool(np.isclose(actual, value, rtol=0, atol=CSV_ATOL))
        checks.append({"check": label + ":" + field, "actual": actual,
                       "independent": value, "absolute_error": error, "pass": ok})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, required=True)
    args = parser.parse_args()
    archive = args.raw_dir / "INT_STU12_DEC03.zip"
    sas = args.raw_dir / "PISA2012_SAS_student.sas"
    spss = SUPPLEMENT / "sources/PISA2012_SPSS_student.txt"
    hashes = {"raw_zip": digest(archive), "sas": digest(sas), "spss": digest(spss)}
    assert hashes == {"raw_zip": EXPECTED_ZIP_HASH, "sas": EXPECTED_SAS_HASH,
                      "spss": EXPECTED_SPSS_HASH}, "Raw release/control-file hash mismatch"

    extended = pd.read_csv(SUPPLEMENT / "data/students_extended.csv.gz", dtype=str,
                           keep_default_na=False)
    legacy = pd.read_csv(PACKAGE / "data/processed/students.csv.gz", dtype=str,
                         keep_default_na=False)
    assert not extended[KEYS].eq("").any().any() and not extended.duplicated(KEYS).any()
    assert not legacy[KEYS].eq("").any().any() and not legacy.duplicated(KEYS).any()

    # Parse the official SPSS layout independently of the SAS parser used by
    # the production extractor. All columns, including all81 weights, are checked.
    layout = spss.read_text(encoding="latin-1")
    positions = {name.upper(): slice(int(first) - 1, int(last)) for name, first, last
                 in re.findall(r"(?mi)^([A-Za-z0-9_]+)\s+(\d+)\s*-\s*(\d+)\s+\(", layout)}
    selected_columns = extended.columns.to_list()
    slices = [positions[c] for c in selected_columns]
    raw_records = []
    total_raw_records = 0
    with ZipFile(archive) as source:
        with source.open("INT_STU12_DEC03.txt") as stream:
            for row in stream:
                total_raw_records += 1
                if row[positions["CNT"]] in {b"QCN", b"TAP"}:
                    raw_records.append([row[position].strip().decode("ascii") for position in slices])
    raw = pd.DataFrame(raw_records, columns=selected_columns)
    assert not raw[KEYS].eq("").any().any() and not raw.duplicated(KEYS).any()
    joint = raw.merge(extended, on=KEYS, how="outer", validate="one_to_one",
                      indicator=True, suffixes=("_raw", "_extract"))
    merge_counts = joint["_merge"].value_counts().to_dict()
    mismatches = {c: int((joint[c + "_raw"] != joint[c + "_extract"]).sum())
                  for c in selected_columns if c not in KEYS}
    assert merge_counts.get("left_only", 0) == merge_counts.get("right_only", 0) == 0
    assert sum(mismatches.values()) == 0, "Raw-to-extension field mismatch"
    legacy_join = legacy.merge(extended, on=KEYS, how="outer", validate="one_to_one",
                               indicator=True, suffixes=("_legacy", "_extract"))
    legacy_mismatch = {c: int((legacy_join[c + "_legacy"] != legacy_join[c + "_extract"]).sum())
                       for c in legacy if c not in KEYS}
    assert legacy_join["_merge"].eq("both").all() and sum(legacy_mismatch.values()) == 0

    d = pd.concat([raw[KEYS], raw.drop(columns=KEYS).apply(pd.to_numeric, errors="coerce")], axis=1)
    valid_h = d.HISCED.isin(range(7))
    assert d.HISCED.dropna().isin(range(10)).all()
    d["parent_tertiary"] = np.where(valid_h, d.HISCED.isin([5, 6]).astype(float), np.nan)
    d["hisced_missing"] = (~valid_h).astype(float)
    d["female"] = np.where(d.ST04Q01.isin([1, 2]), d.ST04Q01.eq(1).astype(float), np.nan)
    d["escs"] = d.ESCS.mask(d.ESCS.isin([9997, 9998, 9999]))
    d["upper"] = np.where(d.ST01Q01.between(7, 12), d.ST01Q01.ge(10).astype(float), np.nan)
    for label, field in ITEMS.items():
        valid = d[field].notna() & ~d[field].isin([9997, 9998, 9999]) & d[field].ge(0)
        d[label] = np.where(valid, d[field].gt(0).astype(float), np.nan)
    d["response"] = d.commercial.notna().astype(float)
    d["common"] = d[list(ITEMS)].notna().all(axis=1)

    routing = []
    for (country, form), group in d.groupby(["CNT", "QUESTID"]):
        for field in ITEMS.values():
            counts = {("blank" if pd.isna(v) else str(int(v))): int(n) for v, n in group[field].value_counts(dropna=False).items()}
            routing.append({"system": country, "form": int(form), "field": field,
                            "n": len(group), "raw_value_counts": counts})
            if form in (2, 5):
                assert group[field].eq(9997).all(), "Unexpected B/UH response"
    hisced = []
    for country, group in d.groupby("CNT"):
        hisced.append({"system": country, "n": len(group),
                       "code_counts": {str(int(v)): int(n) for v, n in group.HISCED.value_counts().items()},
                       "valid_0_to_6_n": int(group.HISCED.isin(range(7)).sum()),
                       "tertiary_5_or_6_n": int(group.HISCED.isin([5, 6]).sum()),
                       "missing_n": int(group.hisced_missing.sum())})

    base = d.loc[d.ST03Q02.eq(1996) & d.ST03Q01.isin([8, 9]) & d.QUESTID.isin([1, 3])]
    tables = SUPPLEMENT / "tables"
    checks = []
    balance = pd.read_csv(tables / "balance_full.csv")
    for _, row in balance.iterrows():
        g = base.loc[base.CNT.eq(row.system)]
        if row["sample"] == "legacy_valid_commercial":
            g = g.loc[g.commercial.notna() & g.upper.notna()]
        scale = 1.0 if row.variable == "escs" else 100.0
        check_row(row, month_vector(g, row.variable, scale), checks,
                  f"balance:{row.system}:{row['sample']}:{row.variable}")
    responses = pd.read_csv(tables / "response_rates.csv")
    for _, row in responses.iterrows():
        g = base.loc[base.CNT.eq(row.system)]
        check_row(row, month_vector(g, "response"), checks, f"response:{row.system}")

    reduced = pd.read_csv(tables / "mechanism_reduced_form.csv")
    common_rf = {}
    for _, row in reduced.iterrows():
        g = base.loc[base.CNT.eq(row.system)]
        if row["sample"] == "common_three_items":
            g = g.loc[g.common]
        vectors = month_vector(g, row.variable)
        check_row(row, vectors, checks, f"mechanism:{row.system}:{row['sample']}:{row.variable}")
        if row["sample"] == "common_three_items":
            common_rf[(row.system, row.variable)] = vectors[2]

    first = pd.read_csv(tables / "mechanism_first_stage.csv")
    for country in ("QCN", "TAP"):
        row = first.loc[first.system.eq(country) & first["sample"].eq("common_three_items")].iloc[0]
        g = base.loc[base.CNT.eq(country) & base.common]
        check_row(row, month_vector(g, "upper"), checks, f"first_stage_common:{country}")

    comparisons = {}
    for country in ("QCN", "TAP"):
        for label in ITEMS:
            comparisons[f"{country}:{label}:Aug-Sep"] = interval(common_rf[(country, label)])
        for other in ("personal_tutor", "family"):
            comparisons[f"{country}:commercial-{other}"] = interval(
                common_rf[(country, "commercial")] - common_rf[(country, other)])
    for label in ITEMS:
        sh, tw = common_rf[("QCN", label)], common_rf[("TAP", label)]
        comparisons[f"QCN-TAP:{label}"] = interval(np.array([sh[0] - tw[0]]),
                                                    variance(sh) + variance(tw))
    for other in ("personal_tutor", "family"):
        sh = common_rf[("QCN", "commercial")] - common_rf[("QCN", other)]
        tw = common_rf[("TAP", "commercial")] - common_rf[("TAP", other)]
        comparisons[f"QCN-TAP:commercial-{other}"] = interval(np.array([sh[0] - tw[0]]),
                                                               variance(sh) + variance(tw))
    contrast_table = pd.read_csv(tables / "mechanism_contrasts.csv")
    for _, row in contrast_table.iterrows():
        for field, value in comparisons[row.contrast].items():
            actual = float(row[field])
            checks.append({"check": "contrast:" + row.contrast + ":" + field,
                           "actual": actual, "independent": value,
                           "absolute_error": abs(actual - value),
                           "pass": bool(np.isclose(actual, value, rtol=0, atol=CSV_ATOL))})
    sorted_hypotheses = sorted(comparisons, key=lambda k: comparisons[k]["p_nominal"])
    previous = 0.0
    for rank, name in enumerate(sorted_hypotheses):
        corrected = min(1.0, max(previous, (15 - rank) * comparisons[name]["p_nominal"]))
        previous = corrected
        actual = float(contrast_table.loc[contrast_table.contrast.eq(name), "p_holm_15"].iloc[0])
        checks.append({"check": "holm_15:" + name, "actual": actual, "independent": corrected,
                       "absolute_error": abs(actual - corrected),
                       "pass": bool(np.isclose(actual, corrected, rtol=0, atol=CSV_ATOL))})

    covariance = pd.read_csv(tables / "mechanism_RF_covariance.csv")
    for _, row in covariance.iterrows():
        left = common_rf[(row.system, row.outcome_left)]
        right = common_rf[(row.system, row.outcome_right)]
        value = float(np.dot(left[1:] - left[0], right[1:] - right[0]) / 20)
        actual = float(row.covariance_pp2)
        checks.append({"check": f"covariance:{row.system}:{row.outcome_left}:{row.outcome_right}",
                       "actual": actual, "independent": value, "absolute_error": abs(actual - value),
                       "pass": bool(np.isclose(actual, value, rtol=0, atol=CSV_ATOL))})

    output = SUPPLEMENT / "verification/raw_merge_independent.json"
    result = {
        "audit_date": "2026-12-05", "status": "passed" if all(c["pass"] for c in checks) else "FAILED",
        "independence": "Direct raw ZIP; official SPSS layout; no production-analysis imports; per-weight np.average calculations",
        "source_sha256": hashes, "script_sha256": digest(__file__),
        "international_raw_records": total_raw_records, "selected_raw_records": len(raw),
        "raw_keys_unique": True, "extension_keys_unique": True, "legacy_keys_unique": True,
        "raw_to_extension_merge": {str(k): int(v) for k, v in merge_counts.items()},
        "matched_coverage_pct": 100.0, "columns_checked": selected_columns,
        "all_field_mismatch_counts": mismatches, "legacy_field_mismatch_counts": legacy_mismatch,
        "HISCED_rule": "valid0..6; tertiary5/6 includes vocational ISCED5B; codes7/8/9 missing",
        "HISCED_distribution": hisced, "ST57_routing_by_form": routing,
        "AC_aug_sep_grade_missing_n": int(base.upper.isna().sum()),
        "numeric_csv_absolute_tolerance": CSV_ATOL,
        "numeric_checks": len(checks), "numeric_checks_passed": sum(c["pass"] for c in checks),
        "max_absolute_numeric_error": max(c["absolute_error"] for c in checks), "checks": checks,
    }
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ["status", "international_raw_records", "selected_raw_records",
                                           "matched_coverage_pct", "numeric_checks", "numeric_checks_passed",
                                           "max_absolute_numeric_error"]}, indent=2))
    assert result["status"] == "passed", "Independent numeric audit failed; inspect JSON"


if __name__ == "__main__":
    main()
