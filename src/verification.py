"""Check prior reported values and released file integrity."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from .data import ROOT, REPLICATES, file_hash
from .estimation import FAY, SYSTEM_DIFFERENCE


def check_tables(tables):
    entries = json.loads((ROOT / "verification/pilot_reference.json").read_text(encoding="utf-8"))
    comparisons = 0
    for entry in entries:
        frame = tables[entry["table"]]
        for key, value in entry["select"].items():
            frame = frame.loc[frame[key] == value]
        if len(frame) != 1:
            raise ValueError(f"Reference row not uniquely resolved: {entry['select']}")
        for key, expected in entry["expected"].items():
            value = float(frame[key].iloc[0])
            rounding = 0.5 * 10**(-entry["rounded_to"]) + 1e-9
            if not np.isfinite(value) or abs(value - expected) > rounding:
                raise ValueError(f"Reference mismatch in {entry['table']}, {entry['select']}, "
                                 f"{key}: obtained {value}, expected {expected} after rounding.")
            comparisons += 1

    routing = tables["form_routing"]
    accounted = routing[["valid_n", "coded_9997", "coded_9998", "coded_9999", "blank"]].sum(axis=1)
    if not (accounted == routing.n).all():
        raise ValueError("Questionnaire routing counts do not reconcile.")
    for row in tables["response_bounds"].itertuples():
        main = tables["main_estimates"]
        rf = main.loc[(main.system == row.system) & (main.outcome == "participation")
                      & (main.statistic == "reduced_form"), "estimate"].item()
        if not row.rf_min_pp <= rf <= row.rf_max_pp:
            raise ValueError("Binary RF is outside its item-missingness bounds.")
    return comparisons


def check_system_differences(students, tables):
    """Verify both target Wald differences with a fully interacted IV fit and block Fay replicates."""
    pair = students.loc[students.month.isin([8, 9]) & students.QUESTID.isin([1, 3])
                        & students.upper.notna() & students.hours.notna()]
    shanghai = pair.CNT.eq("QCN").to_numpy(dtype=bool)
    upper = pair.upper.to_numpy(dtype=float)
    august = pair.month.eq(8).to_numpy(dtype=float)
    # Taipei is the reference system. The interaction coefficient is Shanghai minus Taipei.
    x = np.column_stack([np.ones(len(pair)), shanghai, upper, shanghai * upper])
    z = np.column_stack([np.ones(len(pair)), shanghai, august, shanghai * august])
    y = pair[["participation", "hours"]].to_numpy(dtype=float)

    def interaction(weights):
        ztw = z.T * weights
        return np.linalg.solve(ztw @ x, ztw @ y)[-1]

    full = pair.W_FSTUWT.to_numpy()
    point = interaction(full)
    squared_changes = np.zeros(2)
    for replicate in REPLICATES:
        w = pair[replicate].to_numpy()
        # Perturb one independent system at a time, holding the other at full weight.
        for perturbed in (shanghai, ~shanghai):
            change = interaction(np.where(perturbed, w, full)) - point
            squared_changes += change ** 2
    se = np.sqrt(squared_changes / (len(REPLICATES) * (1 - FAY) ** 2))

    main = tables["main_estimates"]
    wald = main.loc[(main.system == SYSTEM_DIFFERENCE) & (main.statistic == "wald_iv")].set_index("outcome")
    wald = wald.loc[["participation", "hours"]]
    units = np.array([100.0, 1.0])
    np.testing.assert_allclose(wald.estimate.to_numpy(), point * units, rtol=1e-9)
    np.testing.assert_allclose(wald.se.to_numpy(), se * units, rtol=1e-9)

    window = tables["window_contrasts"]
    adjacent = window.loc[(window.months_each_side == 1) & (window.specification == "group_means")].iloc[0]
    for field in ("estimate", "se", "ci_low", "ci_high", "p_equal_systems"):
        np.testing.assert_allclose(adjacent[field], wald.loc["participation", field], rtol=1e-9)


def write_output_manifest(output):
    output = Path(output)
    path = output / "checksums.sha256"
    files = sorted(p for p in output.rglob("*") if p.is_file() and p != path)
    lines = [f"{file_hash(p)}  {p.relative_to(output).as_posix()}" for p in files]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(files)


def check_manifest(output, *, required_figure):
    lines = (output / "checksums.sha256").read_text(encoding="utf-8").splitlines()
    required = {f"figures/{required_figure}.{ext}" for ext in ("png", "pdf")}
    listed = {line.split("  ", maxsplit=1)[1] for line in lines}
    if required - listed:
        raise ValueError(f"Missing figure in output manifest: {sorted(required - listed)}")
    for line in lines:
        digest, relpath = line.split("  ", maxsplit=1)
        path = output / relpath
        if not path.is_file() or file_hash(path) != digest:
            raise ValueError(f"Output checksum mismatch: {relpath}")
    return len(lines)


def check_exported_tables(output, tables):
    """Check that the saved CSV files match the current analysis and release schema."""
    for name, frame in tables.items():
        saved = pd.read_csv(output / "tables" / f"{name}.csv")
        pd.testing.assert_frame_equal(saved, frame.reset_index(drop=True), check_dtype=False,
                                      check_exact=False, rtol=1e-8, atol=1e-9)
