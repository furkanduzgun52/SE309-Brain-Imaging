# Member 2 — External Validation Decision Log

**Author:** Alperen Keskin (230201094, `@aLpwren`) · Notebook: `notebooks/06_external_validation.ipynb`

| # | Decision | Reason |
|---|----------|--------|
| EV-1 | Label = 1 if CDR ≥ 0.5, 0 if CDR = 0; subjects without CDR excluded. Same rule in both cohorts (`src/common.CDR_THRESHOLD`). | Team label rule; identical target in both directions. |
| EV-2 | OASIS-2 analysis set = first visit (baseline) of each subject, one row per subject (150 subjects). | Task requires baseline records; no subject repeats in a test set. |
| EV-3 | OASIS-1 analysis set = labelled sessions, one per subject (235); the 20 reliability re-scans have no CDR and drop out. | Same as Member 1; nobody is counted twice. |
| EV-4 | OASIS-2 `EDUC` (years) mapped to the OASIS-1 `Educ` code: <12→1, 12→2, 13–15→3, 16→4, >16→5 (only in this notebook). | The releases code education differently; without mapping the feature means different things across cohorts. |
| EV-5 | OASIS-2 `Group` column never used as label or feature. | `Converted` encodes a diagnosis made at a later visit (future leakage). |
| EV-6 | Loaders, preprocessing pipeline and core models imported from `src/common.py` (LR `max_iter=1000`; DT `max_depth=4`, `min_samples_leaf=5`); no re-tuning. | The externally validated models must be exactly the team's core models. |
| EV-7 | ZeroR baseline evaluated in both directions. | Course requires ZeroR; its accuracy change isolates the effect of prevalence. |
| EV-8 | Internal test = stratified 20% hold-out of the source cohort (seed 42; identical to Member 1 for OASIS-1); external test = whole target cohort; same fitted model for both. | The gap (pp) compares like with like; internal OASIS-1 results reproduce `outputs/core_results.csv`. |
| EV-9 | Preprocessing and models fitted on the source training split only; the target cohort is predict-only (asserted in code). | Required by the task; any refit on the target would be leakage. |
| EV-10 | Threshold fixed at 0.5, never tuned on test/target data. | Default decision rule of the core models; threshold selection is Member 5's analysis. |
| EV-11 | 95% CIs by bootstrap (2,000 resamples); gap CI from independent resamples of both test sets. | Small test sets; shows which gaps are distinguishable from zero. |
| EV-12 | Experiment B (OASIS-2 → OASIS-1) is run. | Label and all predictors exist in both releases; sample size is the only limitation, reported through CIs. |
| EV-13 | Robustness: Experiment A repeated with OASIS-1 restricted to age ≥ 60. | OASIS-2 contains only adults 60+; isolates the age-range part of the shift. |
| EV-14 | Outputs written to `outputs/external_validation/` (tables, figures, `ev_summary.json`). | Keeps Member 2 files separate from Member 1's `outputs/`. |
| EV-15 | Notebook runs in Colab by cloning the public repository (for `src/common.py`) and asking for the two OASIS files if `data/` is empty. | Final submission requires Colab notebooks runnable from the README; OASIS files may not be stored in the repository. |
