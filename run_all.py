"""Reproduce PISA 2012 grade-stage and parent-paid tutoring results."""
import argparse
from importlib.metadata import version
import json
from pathlib import Path
import platform
import tempfile

from src.data import ROOT, EXTRACT, read_extract, rebuild_extract, verify_extract
from src.estimation import calculate_tables
from src.presentation import CONTRAST_FIGURE, draw_figures, report
from src.verification import (check_exported_tables, check_manifest, check_system_differences,
                              check_tables, write_output_manifest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--from-oecd", action="store_true",
                        help="Fetch or verify both official files and regenerate the bundled extract.")
    action.add_argument("--verify-only", action="store_true",
                        help="Check the extract, pilot reference values and existing output checksums.")
    parser.add_argument("--raw-dir", type=Path, default=ROOT / "data/raw",
                        help="Folder for the official OECD ZIP and SAS layout.")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "output",
                        help="Destination for generated tables, figures, results PDF and audit log.")
    args = parser.parse_args()
    output = args.output_dir.resolve()
    if args.from_oecd:
        rebuild_extract(args.raw_dir)
    digest = verify_extract(EXTRACT)
    data = read_extract()
    tables = calculate_tables(data)
    comparisons = check_tables(tables)
    check_system_differences(data, tables)
    if args.verify_only:
        files = check_manifest(output, required_figure=CONTRAST_FIGURE)
        check_exported_tables(output, tables)
        print(f"Verified extract, {comparisons} pilot values, both cross-system Wald contrasts "
              f"and {files} existing output files.")
        return

    output.mkdir(parents=True, exist_ok=True)
    # Compute a complete run before publishing its files. The manifest moves last.
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".pisa-run-") as temporary:
        stage = Path(temporary)
        for subdirectory in ("tables", "figures", "logs"):
            (stage / subdirectory).mkdir()
        for name, frame in tables.items():
            frame.to_csv(stage / "tables" / f"{name}.csv", index=False,
                         float_format="%.10f", lineterminator="\n")
        draw_figures(tables, stage / "figures")
        report(tables, stage)
        log = {"release": "1.2.0",
               "input": "verified OECD archive and SAS layout" if args.from_oecd else "verified bundled extract",
               "extract_uncompressed_sha256": digest, "public_source_rows_in_extract": len(data),
               "duplicate_students": int(data.duplicated(["CNT", "SCHOOLID", "STIDSTD"]).sum()),
               "reference_values_passed": comparisons, "survey_replicates": 80, "fay": 0.5,
               "moment_equation_check": "passed for both outcomes, both systems, full and replicate weights",
               "system_difference_check": "both Wald differences and standard errors match the interacted IV "
                                          "model with 160 one-system-at-a-time perturbations",
               "python": platform.python_version(),
               "packages": {p: version(p) for p in ["numpy", "pandas", "matplotlib", "reportlab"]}}
        (stage / "logs/run.json").write_text(json.dumps(log, indent=2) + "\n", encoding="utf-8")
        write_output_manifest(stage)
        files = sorted(p for p in stage.rglob("*") if p.is_file() and p.name != "checksums.sha256")
        for path in [*files, stage / "checksums.sha256"]:
            target = output / path.relative_to(stage)
            target.parent.mkdir(parents=True, exist_ok=True)
            path.replace(target)

    print(f"{len(tables)} tables, 3 figures (PDF and PNG) and the results note written to {output}.")
    print(f"{comparisons} pilot reference values passed; {check_manifest(output, required_figure=CONTRAST_FIGURE)} files checked.")
    main_table = tables["main_estimates"]
    print(main_table.loc[(main_table.outcome == "participation") & (main_table.statistic == "wald_iv"),
                         ["system", "n", "estimate", "se", "ci_low", "ci_high", "p_equal_systems"]]
          .round(6).to_string(index=False))


if __name__ == "__main__":
    main()
