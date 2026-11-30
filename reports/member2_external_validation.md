# Final Report — Member 2 Section: External Validation between OASIS-1 and OASIS-2

**Author / Section Lead:** Alperen Keskin (230201094, `@aLpwren`)  
**Scope:** SE309-50 · Group of 5 — Member 2 (M2) lead: external validation between OASIS-1 and OASIS-2  
**Notebook:** [`notebooks/06_external_validation.ipynb`](../notebooks/06_external_validation.ipynb) · **Outputs:** [`outputs/external_validation/`](../outputs/external_validation/) · **Decisions:** [`member2_decision_log.md`](member2_decision_log.md)

---

## 1. Objective and design

External validation tests whether a dementia classifier learned on one OASIS cohort keeps its performance on a second cohort it has never seen. Internal hold-out scores measure performance on data from the same population as the training set; the external score measures transportability to a population collected under a different design.

| Experiment | Train (source) | Test (target) | Status |
| --- | --- | --- | --- |
| A | OASIS-1, cross-sectional | OASIS-2, baseline visit of each subject | Required |
| B | OASIS-2, baseline visit of each subject | OASIS-1, cross-sectional | Run (feasible, see Section 6) |

For each direction the same fitted model is scored twice: on a held-out 20% of its own source cohort (internal) and on the whole target cohort (external). The gap is reported as external − internal in percentage points (pp), so a negative gap means the model lost performance when transported. The positive class is dementia throughout.

## 2. Data harmonisation and cohort definition

Both cohorts are loaded with Member 1's shared functions in `src/common.py`, so all members start from identical rows. The two releases do not share a schema, so both were mapped to one set of columns before any modelling, with exactly one row per subject.

| Field | OASIS-1 | OASIS-2 | Harmonised as |
| --- | --- | --- | --- |
| Subject | `ID` such as `OAS1_0001_MR1` (session inside the ID) | `Subject ID` + `Visit` | `subject_id`, one row per subject |
| Repeat scans | 20 reliability re-scans (`_MR2`) | 2 to 5 visits per subject | Re-scans excluded; OASIS-2 first visit only |
| Education | `Educ`, level code 1 to 5 | `EDUC`, years of schooling | OASIS-1 code scale |
| SES | Hollingshead 1 to 5 | Hollingshead 1 to 5 | unchanged |
| Label source | `CDR` | `CDR` at baseline | `dementia_label` |

- **Education.** OASIS-2 years were converted to the OASIS-1 code: under 12 years = 1 (less than high school), 12 = 2 (high-school graduate), 13–15 = 3 (some college), 16 = 4 (college graduate), over 16 = 5 (beyond college). `src/common.py` keeps each release's own unit, which is correct within one cohort; the mapping is applied only in this notebook.
- **Label.** CDR ≥ 0.5 = dementia (1), CDR 0 = non-dementia (0), as in Member 1's pipeline. In OASIS-2 the baseline CDR is used.
- **Never predictors.** `CDR`, the label, all IDs and the OASIS-2 `Group` column (`Group = Converted` describes a diagnosis reached at a later visit).
- **Predictors.** Age, Sex, Education, SES, MMSE, eTIV, nWBV and ASF, identical in both directions.

| Cohort | Rows in file | Analysis set | Dementia, n (%) | Age range |
| --- | --- | --- | --- | --- |
| OASIS-1 | 436 sessions, 416 subjects | 235 subjects with a CDR rating | 100 (42.6%) | 33–96 |
| OASIS-2 | 373 visits, 150 subjects | 150 subjects, baseline visit | 65 (43.3%) | 60–96 |

The 201 OASIS-1 sessions without a CDR rating are adults aged 18–58, including all 20 reliability re-scans, so no repeat scan reaches the analysis set. Every OASIS-2 subject's first record is Visit 1.

## 3. Preprocessing, models and evaluation protocol

All preprocessing and model parameters are learned on the source training split and then frozen; on the target cohort the pipeline only predicts.

1. **Split.** Identical to Member 1: the 235 OASIS-1 subjects are split 80/20, stratified on the label, seed 42 (188 training, 47 internal test). For Experiment B the 150 OASIS-2 baseline subjects are split the same way (120 training, 30 internal test). One row per subject makes both splits subject-wise; disjointness is asserted in code.
2. **Preprocessing.** Member 1's `make_pipeline` from `src/common.py`: median imputation and standardisation for numeric predictors, most-frequent imputation and one-hot encoding for Sex, all inside a scikit-learn `Pipeline`.
3. **Models.** ZeroR (`DummyClassifier(strategy="most_frequent")`) plus Member 1's core models from `get_models()`: Logistic Regression (L2, C = 1, `max_iter` = 1000) and Decision Tree (`max_depth` = 4, `min_samples_leaf` = 5). Nothing is re-tuned, so the models validated externally are exactly the team's core models.
4. **Consistency check.** The internal OASIS-1 results reproduce Member 1's saved `outputs/core_results.csv` on all six metrics for both models.
5. **Testing.** The same fitted pipeline scores the internal hold-out and the entire target cohort. The code asserts that the imputation medians equal the source-training medians and that the serialised model is byte-for-byte unchanged after predicting on the target.
6. **Threshold.** 0.5, the default decision rule of the core models, in both directions; never tuned on a test or target set.
7. **Metrics.** Accuracy, sensitivity, specificity, precision, F1 and ROC AUC (positive class = dementia), with TP, TN, FP and FN reported.
8. **Uncertainty.** Stratified 10-fold CV on the source training split gives fold variability (mean ± SD). 95% CIs come from 2,000 bootstrap resamples of each test set; the CI of each gap uses independent resamples of the internal and external sets.

Supporting analyses: dataset-shift measures, sensitivity by CDR level, calibration-in-the-large, false positives by age band, and a robustness run of Experiment A with OASIS-1 restricted to age ≥ 60 (the OASIS-2 age range).

## 4. Dataset shift between the cohorts

The cohorts are close: prevalence is almost identical (42.6% vs 43.3%) and a classifier trained to tell them apart from the eight predictors reaches only ROC AUC 0.593 ± 0.082 (10-fold CV). The real differences are age range, brain volume, sex mix and dementia severity.

| Characteristic | OASIS-1 (n = 235) | OASIS-2 baseline (n = 150) | SMD |
| --- | --- | --- | --- |
| Age, mean ± SD (range) | 72.3 ± 12.1 (33–96) | 75.4 ± 7.5 (60–96) | −0.31 |
| nWBV, mean ± SD | 0.749 ± 0.048 | 0.736 ± 0.037 | +0.31 |
| Female | 66.4% | 58.7% | +0.16 |
| MMSE, mean ± SD | 27.1 ± 3.7 | 27.6 ± 3.0 | −0.15 |
| eTIV, mean ± SD | 1459 ± 160 | 1474 ± 175 | −0.09 |
| ASF, mean ± SD | 1.217 ± 0.129 | 1.206 ± 0.138 | +0.08 |
| Education code, median [IQR] | 3 [2–4] | 3 [2–4] | −0.06 |
| SES, median [IQR]; missing | 2 [2–3]; 8.1% | 2 [2–3]; 5.3% | 0.00 |
| Dementia prevalence | 42.6% | 43.3% | −0.02 |
| Dementia cases that are very mild (CDR 0.5) | 70% (70 of 100) | 80% (52 of 65) | – |

SMD = (OASIS-1 mean − OASIS-2 mean) / pooled SD; |SMD| > 0.1 is treated as a meaningful imbalance.

![Predictor distributions by cohort and class](../outputs/external_validation/ev_01_feature_shift.png)

*Figure 1. Predictor distributions by cohort (blue OASIS-1, orange OASIS-2 baseline) and class.*

- **Cohort and age.** OASIS-1's labelled set includes 37 subjects aged 33–59, all non-demented, with no counterpart in OASIS-2. Age and nWBV, which falls with age, are the largest imbalances (KS p = 0.014 and 0.001).
- **Prevalence.** Practically identical; ZeroR's accuracy moves by less than 1 pp in either direction.
- **Severity.** 80% of OASIS-2 cases are very mild (CDR 0.5) against 70% in OASIS-1, and OASIS-2 has no CDR 2 case.
- **Education and SES.** After mapping, the distributions match (SMD −0.06 and 0.00). Without it the same column would hold codes 1–5 in one cohort and 6–23 years in the other.
- **Missing data.** Only SES has gaps (8.1% vs 5.3%), filled with the source-training median.
- **Separability.** Sex, nWBV and MMSE carry most of the domain classifier's signal; restricting OASIS-1 to age ≥ 60 lowers its AUC to 0.568 ± 0.065.

## 5. Experiment A: OASIS-1 → OASIS-2

Trained on OASIS-1, both core models kept their performance on OASIS-2: ROC AUC fell by about 3 pp, the threshold-based metrics stayed level or improved, and no gap's 95% CI excludes zero.

| Model · test set | Accuracy | Sensitivity | Specificity | Precision | F1 | ROC AUC |
| --- | --- | --- | --- | --- | --- | --- |
| Logistic Regression · internal (OASIS-1, n = 47) | 0.787 | 0.700 | 0.852 | 0.778 | 0.737 | 0.906 |
| Logistic Regression · external (OASIS-2, n = 150) | 0.827 | 0.692 | 0.929 | 0.882 | 0.776 | 0.877 |
| **Logistic Regression · gap (pp)** | +3.9 | −0.8 | +7.8 | +10.5 | +3.9 | −2.8 |
| Decision Tree · internal (OASIS-1, n = 47) | 0.809 | 0.700 | 0.889 | 0.824 | 0.757 | 0.875 |
| Decision Tree · external (OASIS-2, n = 150) | 0.807 | 0.708 | 0.882 | 0.821 | 0.760 | 0.842 |
| **Decision Tree · gap (pp)** | −0.2 | +0.8 | −0.7 | −0.2 | +0.4 | −3.3 |
| ZeroR · internal / external | 0.574 / 0.567 | 0 / 0 | 1 / 1 | – | 0 / 0 | 0.5 / 0.5 |

ROC AUC gaps with 95% CI: Logistic Regression −2.8 [−13.0, +8.1], Decision Tree −3.3 [−14.3, +8.3]. All CIs are in `ev_report_table.csv`.

- **Confusion matrices on OASIS-2.** Logistic Regression: TP 45, FN 20, FP 6, TN 79. Decision Tree: TP 46, FN 19, FP 10, TN 75.
- **Against training CV.** External AUCs (0.877, 0.842) lie within one SD of the source-training CV means (0.906 ± 0.072, 0.844 ± 0.126).
- **Calibration.** Mean predicted risk on OASIS-2 was 0.420 (LR) and 0.430 (DT) against an observed prevalence of 0.433.
- **Severity.** CDR 0.5 cases were detected 33 of 52 (LR) and 34 of 52 (DT) times, against 12 of 13 at CDR 1.
- **Age-matched training.** Retraining on OASIS-1 subjects aged ≥ 60 raised external AUC to 0.888 (LR, +1.1 pp) and 0.907 (DT, +6.5 pp); the tree's operating point moved (sensitivity 0.708 → 0.877, specificity 0.882 → 0.729).

## 6. Experiment B: OASIS-2 → OASIS-1

Experiment B is feasible: the label and all eight predictors exist in both releases, and the only constraint is the 120-subject training split. Logistic Regression ranked OASIS-1 subjects almost as well as its own hold-out (AUC 0.891 → 0.881), but both models raised more false alarms: specificity fell by 10–12 pp and precision by 12–13 pp. No gap's CI excludes zero, because the internal test set holds only 30 subjects.

| Model · test set | Accuracy | Sensitivity | Specificity | Precision | F1 | ROC AUC |
| --- | --- | --- | --- | --- | --- | --- |
| Logistic Regression · internal (OASIS-2, n = 30) | 0.833 | 0.692 | 0.941 | 0.900 | 0.783 | 0.891 |
| Logistic Regression · external (OASIS-1, n = 235) | 0.809 | 0.770 | 0.837 | 0.778 | 0.774 | 0.881 |
| **Logistic Regression · gap (pp)** | −2.5 | +7.8 | −10.4 | −12.2 | −0.9 | −1.1 |
| Decision Tree · internal (OASIS-2, n = 30) | 0.867 | 0.846 | 0.882 | 0.846 | 0.846 | 0.916 |
| Decision Tree · external (OASIS-1, n = 235) | 0.783 | 0.810 | 0.763 | 0.717 | 0.761 | 0.825 |
| **Decision Tree · gap (pp)** | −8.4 | −3.6 | −11.9 | −12.9 | −8.6 | −9.1 |
| ZeroR · internal / external | 0.567 / 0.574 | 0 / 0 | 1 / 1 | – | 0 / 0 | 0.5 / 0.5 |

ROC AUC gaps with 95% CI: Logistic Regression −1.1 [−12.6, +14.8], Decision Tree −9.1 [−20.0, +5.5].

- **Confusion matrices on OASIS-1.** Logistic Regression: TP 77, FN 23, FP 22, TN 113. Decision Tree: TP 81, FN 19, FP 32, TN 103.
- **Over-prediction.** Mean predicted risk on OASIS-1 was 0.462 (LR) and 0.459 (DT) against a prevalence of 0.426; the Decision Tree flagged 48.1% of subjects.
- **Where the false alarms fall.** Logistic Regression flagged 8 of the 37 non-demented subjects under 60 (22%), more than in any older band (11–18%). False positives had lower education codes (mean 2.5 vs 3.6–3.7 for true negatives) and lower MMSE (27.6–28.3 vs 29.4).
- **Against training CV.** The Decision Tree's internal AUC (0.916) is above its training-CV mean (0.848 ± 0.099); measured against CV, its external drop is about 2 pp. Logistic Regression: CV 0.906 ± 0.077 vs external 0.881.
- **Severity.** Detection was 50 of 70 (LR) and 53 of 70 (DT) at CDR 0.5, against 25–26 of 28 at CDR 1 and 2 of 2 at CDR 2.

## 7. Discussion: what the dataset shift explains

In the required direction the core models transport well: trained on OASIS-1, they lose about 3 pp of ROC AUC on OASIS-2 and keep their sensitivity and specificity, which fits the small shift measured between the cohorts. The reverse direction is weaker, mainly through lost specificity.

![External minus internal performance in percentage points](../outputs/external_validation/ev_08_gap_heatmap.png)

*Figure 2. External − internal performance (pp) for both directions; red = loss on the external cohort. No gap's 95% CI excludes zero.*

- **Cohort difference.** OASIS-1 samples adults from age 18 up; OASIS-2 samples adults aged 60 and over. A model trained on OASIS-2 has never seen anyone under 60 and over-calls dementia in the 37 younger OASIS-1 controls. Restricting OASIS-1 to the shared age range brought the cohorts closer (domain AUC 0.593 → 0.568) and improved transport in Experiment A.
- **Class prevalence.** With 42.6% vs 43.3%, prevalence explains none of the gaps; precision changes here follow specificity. In a real screening population prevalence is far lower and precision would drop sharply (see Member 5's prevalence analysis).
- **Age and education distribution.** Age is the largest imbalance (SMD −0.31). Education matches only after mapping years to codes; in Experiment B the false positives cluster at low education codes with borderline MMSE, a pattern the OASIS-2 model treats as risk but which in OASIS-1 more often belongs to healthy people. The coarse mapping may add to this.
- **Measurement and missing data.** Both releases use the same measures and only SES is missing (8.1% vs 5.3%), so these are unlikely to drive the gaps. Severity differs: CDR 0.5 cases were detected 63–76% of the time against 89–93% at CDR 1, which caps sensitivity on a milder cohort whatever the model.
- **Sample size.** Internal test sets of 47 and 30 subjects make internal estimates noisy; the Decision Tree's 9.1 pp AUC drop in Experiment B shrinks to about 2 pp against its training-CV mean. External estimates rest on 150 and 235 subjects.

Across both directions Logistic Regression transported more stably than the Decision Tree (AUC change −2.8 and −1.1 pp against −3.3 and −9.1 pp), and the tree's operating point moved most when its training data changed. Logistic Regression is therefore the safer core model to carry from one cohort to another. Neither result supports clinical use.

## 8. Limitations

- **Education mapping is approximate.** Converting OASIS-2 years to OASIS-1 codes assumes standard US schooling milestones; any mismatch adds artificial shift to one predictor.
- **Small samples.** Experiment B trains on 120 subjects, and the internal test sets hold only 47 (A) and 30 (B) subjects. Gap CIs span roughly ±10 to ±20 pp: the study can rule out large losses but not small ones, and no gap was statistically distinguishable from zero.
- **Fixed threshold.** The 0.5 threshold was not adapted to the target cohort; this keeps the test honest, but sensitivity and precision partly reflect cohort differences rather than model quality.
- **Possible participant overlap.** Both releases were recruited through the same research centre and their IDs are not linked, so a person appearing in both cannot be ruled out.
- **Tabular features only.** Only the released summary measures (eTIV, nWBV, ASF) are used; acquisition or processing differences between releases cannot be examined.
- **Not a clinical tool.** This is an academic machine-learning study; the results do not support diagnostic use.

## 9. Reproducibility

`notebooks/06_external_validation.ipynb` imports Member 1's `src/common.py` and keeps its own settings in one configuration cell (seed 42, test share 0.20, 10 CV folds, threshold 0.5, 2,000 bootstrap resamples, label CDR ≥ 0.5). It reads the two OASIS `.xlsx` files from `data/` and writes every table (`ev_*.csv`), figure (`ev_01`–`ev_08` `.png`) and `ev_summary.json` to `outputs/external_validation/`. In Google Colab it clones the public repository to get `src/common.py` and asks for the two OASIS files if `data/` is empty; the files are not stored in the repository, as the OASIS Data Use Agreement requires.

Further figures in `outputs/external_validation/`: CDR composition (`ev_02`), internal vs external metrics with CIs (`ev_03`, `ev_04`), ROC curves (`ev_05`, `ev_06`) and external confusion matrices with TP/TN/FP/FN labels (`ev_07`).

OASIS data are used under the OASIS Data Use Agreement and cited as required by the OASIS project (Marcus et al., 2007 for OASIS-1; Marcus et al., 2010 for OASIS-2).

**External code, libraries and AI tools (this section):** pandas, NumPy, SciPy, scikit-learn and matplotlib for data handling, modelling and figures; Member 1's `src/common.py` for loading, preprocessing and the core models. Claude (Anthropic) was used to help write the notebook code and draft this section.
