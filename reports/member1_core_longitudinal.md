# Member 1 — Core Models and Longitudinal Conversion

## Outcome definition

The existing project notebook defines a dementia-positive visit as `CDR > 0`. The saved audit output for both OASIS cohorts shows the observed CDR values are `0.0`, `0.5`, `1.0`, and `2.0`. Therefore, the Member 1 pipeline's `CDR >= 0.5` rule produces the same labels on these data. This is the CDR outcome-label threshold, not a model probability cutoff.

## Method

The analysis compares Logistic Regression and Decision Tree models using age, sex, education, socioeconomic status, MMSE, estimated total intracranial volume, normalized whole-brain volume, and atlas scaling factor. `CDR` and subject/visit identifiers are excluded from model inputs. Numeric missing values are median-imputed and scaled, and categorical sex values are imputed and one-hot encoded within scikit-learn pipelines.

For OASIS-1, records with missing CDR were excluded, and one labeled scan per subject was retained before a stratified 80/20 train/test split. For OASIS-2 core classification, the split was made by subject so that no subject appears in both sets. Reported test metrics use the default classifier decision rule.

For longitudinal conversion, the cohort includes participants whose first visit is non-demented. Baseline features alone are used to predict whether any later visit is dementia-positive. Of 150 subjects, 85 met the baseline cohort definition (70 remained non-demented and 15 converted). A stratified subject-level 75/25 split yielded 63 training and 22 test subjects; balanced class weights were used to address the minority conversion class.

## Core-model test results

| Dataset / model | Accuracy | Sensitivity | Specificity | Precision | F1 | ROC AUC |
|---|---:|---:|---:|---:|---:|---:|
| OASIS-1 — Logistic Regression | 0.787 | 0.700 | 0.852 | 0.778 | 0.737 | 0.906 |
| OASIS-1 — Decision Tree | 0.809 | 0.700 | 0.889 | 0.824 | 0.757 | 0.875 |
| OASIS-2 — Logistic Regression | 0.737 | 0.760 | 0.725 | 0.576 | 0.655 | 0.830 |
| OASIS-2 — Decision Tree | 0.645 | 0.720 | 0.608 | 0.474 | 0.571 | 0.753 |

Decision Tree had the highest accuracy and F1 on the OASIS-1 hold-out set, while Logistic Regression had the higher ROC AUC. On OASIS-2, Logistic Regression outperformed Decision Tree across the reported metrics.

## Longitudinal conversion results

| Model | Accuracy | Sensitivity | Specificity | Precision | F1 | ROC AUC | TP | TN | FP | FN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Logistic Regression | 0.636 | 0.500 | 0.667 | 0.250 | 0.333 | 0.708 | 2 | 12 | 6 | 2 |
| Decision Tree | 0.455 | 0.250 | 0.500 | 0.100 | 0.143 | 0.354 | 1 | 9 | 9 | 3 |

Repeated stratified cross-validation on the full baseline cohort produced mean ROC AUC values of `0.489 ± 0.180` for Logistic Regression and `0.435 ± 0.134` for Decision Tree. These results are weak and variable; the test set contains only four conversion cases, so the apparent hold-out performance is highly uncertain.

## Interpretation and limitations

The preferred core model depends on the cohort and metric. Logistic Regression is the stronger of the two longitudinal models in these saved results, but the low cross-validation ROC AUC and small number of conversion subjects do not support reliable individual-level screening claims. OASIS-1 has CDR labels for only 235 of 436 records, and OASIS-2 longitudinal labels are based on observed follow-up visits. These models are exploratory and are not diagnostic tools. The notebook outputs are preserved from the supplied archive; this report did not rerun the notebooks.
