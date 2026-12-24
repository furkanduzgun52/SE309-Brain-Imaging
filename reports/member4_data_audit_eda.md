# Member 4: Data Audit, Exploratory Data Analysis (EDA) & Clinical Risk Report

**Author:** Yaman Balcı  
**Role:** M4 — Data Audit, EDA Visualizations & Report Sections (Sections 1, 7, 8)  
**Dataset:** OASIS-1 Cross-Sectional MRI Dataset (`oasis_cross-sectional-5708aa0a98d82080.xlsx`)

---

## 1. Dataset Overview & Problem Formulation

This study utilizes the **OASIS-1 Cross-Sectional MRI dataset**, comprising **436 MRI sessions from 416 subjects** across **12 attributes** with **0 duplicate rows**. The dataset integrates demographic variables (`M/F`, `Hand`, `Age`, `Educ`, `SES`), clinical cognitive assessments (`MMSE`, `CDR`), and structural neuroimaging biomarkers derived from T1-weighted MRI scans (`eTIV`, `nWBV`, `ASF`), alongside a follow-up reliability scan indicator (`Delay`).

* **Target & Problem Formulation:** The primary objective is to predict cognitive impairment status and dementia severity using the **Clinical Dementia Rating (`CDR`)** as the target variable (`0` = non-demented, `0.5` = very mild dementia, `1.0` = mild dementia, `2.0` = moderate dementia), formulated either as a binary classification task (`CDR = 0` vs. `CDR > 0`) or an ordinal/multi-class classification task, while evaluating the predictive contribution of volumetric brain biomarkers (`nWBV`, `eTIV`, `ASF`) alongside demographic covariates.
* **Feature Composition:**
  * **Identifiers & Demographics:** `ID` (436 session IDs, 416 subjects), `M/F` (binary sex), `Hand` (constant value across all 436 subjects; zero variance), `Age` (spanning ~18–96 years), `Educ` (education level, 1–5), and `SES` (socioeconomic status, 1–5).
  * **Clinical Measures:** `MMSE` (Mini-Mental State Examination score, 14–30) and `CDR` (4 distinct severity levels: 0, 0.5, 1, 2).
  * **Neuroimaging Biomarkers:** `eTIV` (Estimated Total Intracranial Volume), `nWBV` (Normalized Whole-Brain Volume), and `ASF` (Atlas Scaling Factor), all 100% complete across all 436 records.

---

## 7. Exploratory Data Analysis (EDA) & Data Audit Findings

A comprehensive data quality audit and exploratory visual inspection (`../images/eda_histograms.png`, `../images/eda_correlation.png`) revealed several structural characteristics critical to preprocessing and modeling:

| Feature | Data Type | Missing Count | Missing (%) | Unique Values | Analytical & Modeling Implication |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `ID` | `str` | 0 | 0.00% | 436 | Unique subject identifier; drop before model training. |
| `M/F` | `str` | 0 | 0.00% | 2 | Complete binary categorical feature; encode numerically. |
| `Hand` | `str` | 0 | 0.00% | 1 | Zero-variance constant (`Right`-handed only); drop as non-informative. |
| `Age` | `int64` | 0 | 0.00% | 73 | Bimodal distribution (young cohort ~18–30 vs. older cohort ~60–96). |
| `Educ` | `float64` | 201 | 46.10% | 5 | Missing exclusively in younger non-demented subjects; requires careful imputation or cohort filtering. |
| `SES` | `float64` | 220 | 50.46% | 5 | Highest clinical missingness (50.46%); skewed toward levels 1–4 with very few level 5 observations. |
| `MMSE` | `float64` | 201 | 46.10% | 17 | Left-skewed (concentrated at 27–30); strongly negatively correlated with `CDR`. |
| `CDR` | `float64` | 201 | 46.10% | 4 | Target variable; available for **235 subjects** with substantial class imbalance (`CDR = 0` dominates, `CDR = 2.0` is rare). |
| `eTIV` | `int64` | 0 | 0.00% | 312 | Normally distributed (~1100–2000 cm³); complete across all records. |
| `nWBV` | `float64` | 0 | 0.00% | 182 | Ranges ~0.64–0.90; exhibits a strong negative correlation with `Age` and positive correlation with `MMSE`. |
| `ASF` | `float64` | 0 | 0.00% | 282 | Normally distributed (~0.88–1.56); exhibits near-perfect inverse collinearity ($r \approx -0.99$) with `eTIV`. |
| `Delay` | `float64` | 416 | 95.41% | 14 | Only present for 20 reliability re-scan subjects; must be excluded from predictive modeling. |

### Visual Audit Summary
* **Figure 1 (`../images/eda_histograms.png`):** Highlights the bimodal age structure of OASIS-1 (a large young adult control group aged 18–30 alongside an older clinical cohort aged 60–96), the right-skewed class distribution of `CDR`, the left-skewed ceiling effect of `MMSE` scores (27–30), and the approximately Gaussian distributions of `eTIV` and `ASF`.
* **Figure 2 (`../images/eda_correlation.png`):** Confirms three critical relationships:
  1. **Near-Perfect Inverse Collinearity (`eTIV` vs. `ASF`, $r \approx -0.99$):** Because `ASF` is derived directly from cranial volume normalization, retaining both features introduces severe multicollinearity.
  2. **Neuroanatomical Aging (`Age` vs. `nWBV`):** Strong negative correlation reflecting age-related whole-brain atrophy.
  3. **Clinical Alignment (`CDR` vs. `MMSE` and `nWBV`):** Higher `CDR` severity aligns with lower `MMSE` scores and reduced `nWBV`.

---

## 8. Limitations, Leakage Risks & Recommendations

* **Data Leakage Prevention (`MMSE` & `Delay`):** `MMSE` is a cognitive screening score administered alongside clinical evaluation and directly reflects dementia severity (`CDR`). Including `MMSE` as an input feature when predicting `CDR` from MRI biomarkers introduces **clinical target leakage** and artificially inflates model performance; neuroimaging-only models must exclude `MMSE` (or evaluate MRI-only vs. MRI+clinical baselines separately). `Delay` (95.41% missing, present only in 20 reliability scans) must also be excluded.
* **Sample Size & Class Imbalance:** Filtering to the **235 records** with valid `CDR` labels substantially reduces sample size and leaves severe class imbalance at higher dementia stages (`CDR = 2.0` has minimal representation). Binarizing the target (`CDR = 0` vs. `CDR > 0`) or applying stratified cross-validation with class-weighted loss functions is recommended.
* **Preprocessing & Feature Selection Protocol:**
  1. Drop `ID`, `Hand` (zero variance), and `Delay` (95.41% missing).
  2. Drop `ASF` (retaining `eTIV` and `nWBV`) to eliminate near-unit collinearity ($r \approx -0.99$).
  3. Restrict supervised training to the `n = 235` labeled cohort rather than imputing missing `CDR` labels, and handle remaining `SES` missingness (~19 rows in the labeled cohort) via median/mode imputation fitted strictly inside training folds.