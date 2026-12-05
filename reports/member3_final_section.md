# M3 Final Report Section
## MMSE Ablation, Subgroup Performance, Feature Importance, and Small Decision Tree

### 1. Scope and objective
This section reports the M3 analyses for the SE309 dementia screening project. The analyses examine the contribution of MMSE, compare model performance across sex and age subgroups, estimate feature importance, and provide a small decision tree for interpretability. OASIS-1 and OASIS-2 are analyzed separately.

### 2. Data preparation and evaluation protocol
The binary target is `dementia_label = 1` when `CDR >= 0.5`, and `0` otherwise. The predictor set contains Sex, Age, Education, SES, MMSE, eTIV, nWBV, and ASF. CDR, Group, identifiers, visit/time variables, and Hand are excluded from model inputs. Missing numeric values are median-imputed and Sex is most-frequent-imputed and one-hot encoded within each training fold; numeric predictors are standardized within the pipeline.

OASIS-1 has 235 labelled rows/subjects. It uses the stratified 80/20 split from `04_core_models.ipynb` (188 training rows and 47 held-out rows; seed 42). OASIS-2 has 373 visits from 150 subjects. It uses the same subject-wise stratified 75/25 split as `project.ipynb`: 112 training subjects (279 visits) and 38 held-out subjects (94 visits). The subject overlap is zero.

**Important evaluation safeguard:** M3 metrics below are out-of-fold estimates calculated only on the training split. OASIS-1 uses stratified 10-fold CV; OASIS-2 uses 10-fold `StratifiedGroupKFold` grouped by Subject_ID. The locked test sets are not used for M3 model selection, subgroup discovery, or feature-importance estimation. This preserves the held-out evaluation reserved in the team's Member 5 notebook.

### 3. MMSE ablation
The same Logistic Regression and Decision Tree model families were compared with and without MMSE using identical training observations and cross-validation strategy.

| Cohort | Model | Condition | N | Accuracy | Precision | Recall | F1 | ROC AUC |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OASIS-1 | Logistic Regression | With MMSE |188 | 0.835 | 0.845 | 0.750 | 0.795 | 0.906 |
| OASIS-1 | Logistic Regression | Without MMSE |188 | 0.681 | 0.643 | 0.562 | 0.600 | 0.767 |
| OASIS-1 | Decision Tree | With MMSE |188 | 0.777 | 0.744 | 0.725 | 0.734 | 0.835 |
| OASIS-1 | Decision Tree | Without MMSE |188 | 0.601 | 0.534 | 0.488 | 0.510 | 0.665 |
| OASIS-2 | Logistic Regression | With MMSE |279 | 0.828 | 0.850 | 0.756 | 0.800 | 0.908 |
| OASIS-2 | Logistic Regression | Without MMSE |279 | 0.738 | 0.718 | 0.701 | 0.709 | 0.781 |
| OASIS-2 | Decision Tree | With MMSE |279 | 0.771 | 0.774 | 0.701 | 0.736 | 0.769 |
| OASIS-2 | Decision Tree | Without MMSE |279 | 0.570 | 0.527 | 0.535 | 0.531 | 0.629 |

**Interpretation.** Removing MMSE reduced ROC AUC in both cohorts and for both model families. For Logistic Regression, ROC AUC decreased from 0.906 to 0.767 in OASIS-1 (−0.139) and from 0.908 to 0.781 in OASIS-2 (−0.127). For Decision Tree, it decreased from 0.835 to 0.665 in OASIS-1 (−0.170) and from 0.769 to 0.629 in OASIS-2 (−0.140). These results indicate that MMSE contributes substantial predictive information in these datasets. This is an association within the evaluated models and cohorts, not evidence of a causal effect.

**Clinical context.** MMSE is a cognitive screening measure and is closely related to the clinical assessment of cognitive impairment represented by CDR in these datasets. Therefore, MMSE may be expected to emerge as a highly informative predictor. This relationship helps contextualize the model results; it does not establish causation, and the model should not be interpreted as independently diagnosing dementia.

### 4. Subgroup performance
Subgroup metrics were calculated from out-of-fold predictions of the full-feature Logistic Regression model. Age was grouped into `<75` and `>=75` years.

| Cohort | Grouping | Group | N | Positive cases | Accuracy | Precision | Recall | F1 | ROC AUC |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OASIS-1 | Sex | F |123 |46 | 0.886 | 0.900 | 0.783 | 0.837 | 0.931 |
| OASIS-1 | Sex | M |65 |34 | 0.738 | 0.774 | 0.706 | 0.738 | 0.839 |
| OASIS-1 | Age group | <75 |97 |33 | 0.876 | 0.889 | 0.727 | 0.800 | 0.935 |
| OASIS-1 | Age group | >=75 |91 |47 | 0.791 | 0.818 | 0.766 | 0.791 | 0.859 |
| OASIS-2 | Sex | F |158 |55 | 0.892 | 0.913 | 0.764 | 0.832 | 0.946 |
| OASIS-2 | Sex | M |121 |72 | 0.744 | 0.806 | 0.750 | 0.777 | 0.830 |
| OASIS-2 | Age group | <75 |101 |43 | 0.792 | 0.789 | 0.698 | 0.741 | 0.882 |
| OASIS-2 | Age group | >=75 |178 |84 | 0.848 | 0.880 | 0.786 | 0.830 | 0.925 |

**Interpretation and caution.** The observed subgroup metrics vary across sex and age categories. For example, OASIS-1 recall was 0.783 for females and 0.706 for males; OASIS-2 recall was 0.764 for females and 0.750 for males. In the age comparison, OASIS-1 recall was 0.727 for participants younger than 75 and 0.766 for participants aged 75 or older; OASIS-2 recall was 0.698 and 0.786, respectively. These are exploratory training-CV estimates. Differences should not be interpreted as population-wide disparities because subgroup sizes, class composition, and cohort design can affect the estimates.

### 5. Feature importance
Permutation importance was calculated on each training-CV validation fold for Logistic Regression and aggregated across folds. The reported value is the mean decrease in ROC AUC after permuting the feature.

| Cohort | Feature | Importance mean | Importance std |
| --- | --- | --- | --- |
| OASIS-1 | MMSE | 0.3053 | 0.0574 |
| OASIS-1 | nWBV | 0.0495 | 0.0399 |
| OASIS-1 | Age | 0.0045 | 0.0132 |
| OASIS-1 | Education | 0.0035 | 0.0317 |
| OASIS-1 | eTIV | 0.0031 | 0.0147 |
| OASIS-1 | Sex | 0.0024 | 0.0049 |
| OASIS-1 | ASF | 0.0004 | 0.0127 |
| OASIS-1 | SES | -0.0020 | 0.0049 |
| OASIS-2 | MMSE | 0.2647 | 0.0745 |
| OASIS-2 | nWBV | 0.0948 | 0.0695 |
| OASIS-2 | Sex | 0.0712 | 0.0506 |
| OASIS-2 | Age | 0.0372 | 0.0396 |
| OASIS-2 | Education | 0.0333 | 0.0359 |
| OASIS-2 | ASF | 0.0237 | 0.0464 |
| OASIS-2 | SES | 0.0055 | 0.0395 |
| OASIS-2 | eTIV | -0.0053 | 0.0190 |

**Interpretation.** MMSE had the highest mean permutation importance in both cohorts (0.3053 in OASIS-1 and 0.2647 in OASIS-2). nWBV was the next most important feature in both cohorts (0.0495 and 0.0948). Sex also had positive importance in OASIS-2 (0.0712). Small or negative importance values can arise from sampling variation and correlations between predictors; they do not mean a variable is intrinsically harmful. Permutation importance is model-dependent and does not establish causation. Fold-averaged logistic-regression coefficients are provided as a complementary model-specific output in `m3_logistic_coefficients.csv`.

### 6. Small decision tree
A Decision Tree with `max_depth=3` and `min_samples_leaf=5` was evaluated using training-only out-of-fold predictions. A final tree was fitted on the complete training split only to extract readable rules and tree diagrams.

| Cohort | N | Positive cases | Accuracy | Precision | Recall | F1 | ROC AUC |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OASIS-1 |188 |80 | 0.782 | 0.775 | 0.688 | 0.728 | 0.841 |
| OASIS-2 |279 |127 | 0.774 | 0.781 | 0.701 | 0.739 | 0.781 |

The tree rules and diagrams are provided separately for OASIS-1 and OASIS-2. The tree uses standardized numeric inputs because preprocessing is part of the pipeline; its printed split thresholds are therefore standardized values, not raw clinical cutoffs. The small tree is intended to support interpretability and should not be considered a replacement for the main classifiers.

### 7. Limitations
1. OASIS-1 and OASIS-2 have different cohort designs and their metrics should not be pooled or directly treated as interchangeable.
2. OASIS-2 contains repeated visits. Subject-wise splitting and grouped CV prevent the same subject's visits from crossing train/validation or train/test boundaries, but the reported metrics are visit-level.
3. Subgroup results are exploratory and may be unstable in smaller or imbalanced groups.
4. Feature importance and coefficients describe model reliance/associations, not causal relationships.
5. This is academic screening research, not a standalone clinical diagnostic system.

### 8. Reproducibility and deliverables
The executed notebook is `notebooks/m3_analysis.ipynb`. It uses the shared `src/common.py` definitions and exports CSV tables, tree rules, and PNG figures under `outputs/m3/`. To rerun it, place the two OASIS Excel files in the repository's `data/` folder and execute the notebook from the repository root or `notebooks/` directory. Raw OASIS data files are intentionally excluded from this package and must be obtained individually under the OASIS Data Use Agreement.

### References
- Marcus, D. S., et al. (2007). Open Access Series of Imaging Studies (OASIS): Cross-Sectional MRI Data in Young, Middle Aged, Nondemented, and Demented Older Adults. *Journal of Cognitive Neuroscience*, 19(9), 1498–1507.
- Marcus, D. S., et al. (2010). Open Access Series of Imaging Studies: Longitudinal MRI Data in Nondemented and Demented Older Adults. *Journal of Cognitive Neuroscience*, 22(12), 2677–2684.
