# SE309-50 · Dementia Screening from Tabular Brain-Imaging Features

**Course:** SE309 AI and Data Science for Innovation in Health Science · Fall 2026–27  
**Topic code:** SE309-50 · **Working as:** Group (5 members)  
**Agreed extra feature(s):** Scope for a group of 5 — (1) Core + subject-wise split extension, (2) Longitudinal conversion prediction on OASIS-2, (3) External validation between OASIS-1 and OASIS-2, (4) Model reliance (MMSE ablation, sex/age subgroups, feature importance), (5) Screening model selection, ROC threshold tuning, and prevalence-adjusted precision analysis (Member 5).

> **Presentation video (English, every member presents their own part):** `PASTE-GOOGLE-DRIVE-LINK-HERE`

## Members

| Name | Student no. | GitHub username |
|---|---|---|
| Furkan Selami Düzgün | 220201815 | @furkanduzgun52 |
| Burak Emre Başar | 220201068 | @BEBasar |
| Alperen Keskin | 230201094 | @aLpwren |
| Yaman Balcı | 220201081 | @yamanbalci |
| Fatih Osman Darılmaz | 220201083 | @darilmaz-cmd |

## What the project does

We study **dementia screening** from tabular clinical, demographic and MRI brain-volume features (age, sex, education, socioeconomic status, MMSE score, eTIV, nWBV, ASF) in the public OASIS-1 and OASIS-2 cohorts. The diagnostic `CDR` score is used only to build the label (dementia = `CDR >= 0.5`, the same as `CDR > 0` for the values in these files) and is never a model input.

The intended users are clinicians or screening coordinators deciding which older adults to refer for a specialist evaluation. **It is not a diagnostic tool.**

The project has five parts:

1. **Core models:** Logistic Regression and Decision Tree with subject-wise splits.
2. **Longitudinal conversion (OASIS-2):** can the first visit predict who develops dementia later?
3. **External validation:** train on one cohort, test on the other without refitting.
4. **Model reliance:** MMSE ablation, sex/age subgroups, feature importance.
5. **Screening threshold:** model selection, threshold tuning and precision at two prevalence levels.

## Main results

All numbers come from the saved notebook outputs.

**Hold-out test sets, threshold 0.50** (`04_core_models`, `05_longitudinal`)

| Task | Model | Accuracy | Sensitivity | Specificity | ROC AUC |
|---|---|---|---|---|---|
| OASIS-1 (47 subjects) | Logistic Regression | 0.787 | 0.700 | 0.852 | 0.906 |
| OASIS-1 (47 subjects) | Decision Tree | 0.809 | 0.700 | 0.889 | 0.875 |
| OASIS-2 (76 visits) | Logistic Regression | 0.737 | 0.760 | 0.725 | 0.830 |
| OASIS-2 (76 visits) | Decision Tree | 0.645 | 0.720 | 0.608 | 0.753 |
| Conversion (22 subjects) | Logistic Regression | 0.636 | 0.500 | 0.667 | 0.708 |
| Conversion (22 subjects) | Decision Tree | 0.455 | 0.250 | 0.500 | 0.354 |

Conversion prediction is **near chance** under repeated 5x10 cross-validation (AUC 0.489 ± 0.180 for Logistic Regression, 85 subjects, 15 converters).

**Screening model** (`project.ipynb`, Logistic Regression, 94 test visits from 38 unseen subjects)

| Threshold | Sensitivity | Specificity | Accuracy | ROC AUC |
|---|---|---|---|---|
| 0.50 | 0.725 | 0.778 | 0.755 | 0.873 |
| 0.25 (chosen on training data) | 0.900 | 0.593 | 0.723 | 0.873 |

At `t = 0.25`, precision estimated from training cross-validation is 68.4% at the dataset prevalence (44.8%) but only 22.9% at a 10% population prevalence.

**External validation** (`06_external_validation`, Logistic Regression)

| Direction | Accuracy | Sensitivity | Specificity | ROC AUC |
|---|---|---|---|---|
| OASIS-1 → OASIS-2 (150 subjects) | 0.827 | 0.692 | 0.929 | 0.877 |
| OASIS-2 → OASIS-1 (235 subjects) | 0.809 | 0.770 | 0.837 | 0.881 |

**Model reliance** (`m3_analysis`): removing MMSE lowers Logistic Regression cross-validation AUC from 0.906 to 0.767 (OASIS-1) and from 0.908 to 0.781 (OASIS-2).

**Limitations:** the models depend heavily on MMSE, which is clinically close to CDR; the samples are small; results should not be used for diagnosis.

> **Note on the two OASIS-2 splits:** `04_core_models` uses a subject-wise 80/20 split (120 / 30 subjects, 297 / 76 visits). The screening analysis in `project.ipynb` and `m3_analysis` uses a stratified subject-wise 75/25 split (112 / 38 subjects, 279 / 94 visits). Their test numbers are therefore not directly comparable.

## How to install and run

### 1. Get the data

Accept the OASIS Data Use Agreement at https://sites.wustl.edu/oasisbrains/, download the two tabular `.xlsx` files and put them in `data/`. Keep the original names, which start with `oasis_cross-sectional` and `oasis_longitudinal`.

### 2. Run locally (VS Code or Jupyter)

```bash
git clone https://github.com/furkanduzgun52/SE309-Brain-Imaging
cd SE309-Brain-Imaging
pip install -r requirements.txt
```

Open the notebooks in `notebooks/` and choose **Run All**, in this order:

| Order | Notebook | What it does |
|---|---|---|
| 1 | `01_data_audit.ipynb` | Columns, missing values, label counts |
| 2 | `02_eda_visualizations.ipynb` | OASIS-1 histograms and correlation heatmap |
| 3 | `03_preprocessing.ipynb` | Leak-free preprocessing pipeline |
| 4 | `04_core_models.ipynb` | Core models on both cohorts |
| 5 | `05_longitudinal.ipynb` | Conversion prediction |
| 6 | `m3_analysis.ipynb` | Ablation, subgroups, feature importance |
| 7 | `06_external_validation.ipynb` | Cross-cohort testing |
| 8 | `project.ipynb` | Screening model and threshold |

### 3. Or run in Google Colab

`project.ipynb` and `06_external_validation.ipynb` run directly in Colab (**File → Open notebook → GitHub**, paste the repository URL, then **Runtime → Run all**) and ask you to upload the two data files. The other notebooks are easiest to run locally.

## Example output

![10-Fold Subject-Wise CV ROC and Threshold Trade-off](images/roc_threshold_cv.png)

*10-fold subject-wise CV (`StratifiedGroupKFold`, `n = 279` visits across `112` training subjects): Logistic Regression achieves `AUC = 0.908` (vs `ZeroR 0.500`). Lowering the screening threshold to `t = 0.25` achieves `90.0%` sensitivity (`36/40` demented visits detected) on the locked held-out test set (`n = 94` visits, `38` unseen subjects).*

## Data

| Dataset | Source (link) | Size | Licence / terms of use |
|---|---|---|---|
| OASIS-1 (Cross-Sectional) | https://sites.wustl.edu/oasisbrains/home/oasis-1/ | 436 sessions × 12 columns (235 with CDR) | OASIS Data Use Agreement (July 2025 terms, non-commercial academic use) |
| OASIS-2 (Longitudinal) | https://sites.wustl.edu/oasisbrains/home/oasis-2/ | 373 visits × 15 columns (150 subjects) | OASIS Data Use Agreement (July 2025 terms, non-commercial academic use) |

> Only public or properly released data is used. Per the OASIS Data Use Agreement, raw `.xlsx` files are not redistributed publicly in this repository (`data/*.xlsx` is gitignored); each collaborator obtains access individually from OASIS.

A short **data note** (who, why, when/where, label, missingness, impossible values, timing, consent) is in Section 2 of [`notebooks/project.ipynb`](notebooks/project.ipynb).

## Folder structure

```
├── README.md
├── requirements.txt
├── data/          # OASIS .xlsx files, local only (gitignored, Data Use Agreement)
├── images/        # EDA, ROC and confusion-matrix figures
├── notebooks/     # 01-06, m3_analysis, project.ipynb
├── outputs/       # result tables and figures (core, external_validation/, m3/)
├── reports/       # each member's report section and notes
└── src/common.py  # shared loading, preprocessing and modelling helpers
```

## Who did what

| Member | Contribution | Main files |
|---|---|---|
| Furkan Selami Düzgün (`@furkanduzgun52`) | **Member 1:** repository setup, data loading and preprocessing, core-model comparison, OASIS-2 longitudinal conversion | `notebooks/01`, `03`, `04`, `05`, `src/common.py`, `outputs/core_results.csv`, `outputs/longitudinal_results.csv`, `reports/member1_core_longitudinal.md` |
| Alperen Keskin (`@aLpwren`) | **Member 2:** external validation in both directions, education harmonisation, ZeroR baseline, bootstrap 95% CIs, dataset-shift analysis | `notebooks/06_external_validation.ipynb`, `outputs/external_validation/`, `reports/member2_*.md` |
| Burak Emre Başar (`@BEBasar`) | **Member 3:** MMSE ablation, subgroup performance, permutation feature importance, small decision tree | `notebooks/m3_analysis.ipynb`, `outputs/m3/`, `reports/member3_final_section.md` (and `.pdf`) |
| Yaman Balcı (`@yamanbalci`) | **Member 4:** data audit, exploratory data analysis and visualisations | `notebooks/02_eda_visualizations.ipynb`, `images/eda_histograms.png`, `images/eda_correlation.png`, `reports/member4_data_audit_eda.md` |
| Fatih Osman Darılmaz (`@darilmaz-cmd`) | **Member 5:** screening model selection (10-fold subject-wise CV vs ZeroR), threshold tuning, prevalence-adjusted precision, held-out test, initial README | `notebooks/project.ipynb`, `images/roc_threshold_cv.png`, `images/test_confusion_matrix.png`, `images/eda_distributions.png`, `reports/member5_*.md` |

Every member commits their own work from their own GitHub account.

## External code, libraries and AI tools

| What | Used for | Where |
|---|---|---|
| `pandas`, `numpy`, `openpyxl` | Loading OASIS Excel files, tabular data processing, prevalence math | `notebooks/project.ipynb` (§3–§7) |
| `scikit-learn` | Subject-wise splitting, pipelines, median imputation, scaling, classifiers, metrics | `notebooks/project.ipynb` (§5–§7) |
| `matplotlib` | EDA histograms, ROC curves, threshold trade-offs, test confusion matrices | `notebooks/project.ipynb` (§4, §7), `images/*` |
| Claude (Anthropic) | Helping write the external-validation notebook code and drafting the Member 2 report section and presentation script | `notebooks/06_external_validation.ipynb`, `reports/member2_*.md` |
| AI coding assistant (Antigravity / Gemini) | Structuring Member 5 notebook cells, debugging pipelines, drafting Member 5 report/script text verified against real outputs | `notebooks/project.ipynb`, `README.md`, `reports/member5_*.md` |
| `ChatGPT (OpenAI)` | Assisted with reviewing, improving and clarifying report explanations and documentation. | `reports/member3_final_section.md`, `reports/member3_final_section.pdf` |
| Claude (Anthropic) | README rewrite, English code comments, small reproducibility and data-privacy fixes | `README.md`, `notebooks/*`, `src/common.py` |

## Reports

- [Member 1: core models and longitudinal conversion](reports/member1_core_longitudinal.md)
- [Member 2: external validation](reports/member2_external_validation.md)
- [Member 3: model reliance](reports/member3_final_section.md)
- [Member 4: data audit and EDA](reports/member4_data_audit_eda.md)
- [Member 5: screening model and threshold](reports/member5_final_section.md)
