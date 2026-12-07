# PISA 2012 Grade Transition Tutoring — v1.4.0

Add-only extension of v1.3.0: comparative education-programme diagnostics for Shanghai and Chinese Taipei. All original files, including the existing main and supplemental analyses, are preserved byte for byte. The original README, citation metadata and manifests refer to the unchanged base releases; the new module has its own manifest. No PPT changes.

- [Chinese documentation](track_diagnostic/README_zh.md)
- [Results and interpretation](track_diagnostic/results/results_zh.md)
- [Table 1: Programme composition](track_diagnostic/results/table1_track_composition.csv)
- [Table 2: Upper-secondary participation](track_diagnostic/results/table2_upper_track_tutoring.csv)
- [Table 3: Joint-probability reduced-form decomposition](track_diagnostic/results/table3_rf_decomposition.csv)

Run from this directory using the original environment/requirements:

```bash
python run_all.py --verify-only
python track_diagnostic/run_tracks.py --use-packaged-extract
# Or verify and re-extract from the exact OECD files:
python track_diagnostic/run_tracks.py --raw-dir /path/to/raw
```

Both modes recompute all estimates with the original student weight and 80 Fay BRR weights. The compact extract is derived from the official raw archive; full raw files are not duplicated in this ZIP. The decomposition is descriptive, not a causal mediation analysis. No post-transition track restriction is applied to the main estimates or decomposition.
