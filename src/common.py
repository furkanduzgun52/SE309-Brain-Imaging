"""Üye 1 - ortak yardımcılar (OASIS-1 / OASIS-2)."""
import glob, os
import numpy as np, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, roc_auc_score, ConfusionMatrixDisplay)
import matplotlib.pyplot as plt

SEED = 42
# Existing repo uses CDR > 0; this threshold is equivalent for the observed values (0, 0.5, 1, 2).
CDR_THRESHOLD = 0.5
NUM_FEATS = ["Age", "Education", "SES", "MMSE", "eTIV", "nWBV", "ASF"]
CAT_FEATS = ["Sex"]
FEATS = CAT_FEATS + NUM_FEATS
DROP_FROM_X = ["CDR", "dementia_label", "Subject_ID", "MRI_ID", "Group", "Visit", "MR Delay", "Delay", "Hand"]


# Repo kökünü notebooks/ içinden ya da kökten çalıştırmaya göre bul (project.ipynb ile aynı mantık)
BASE_DIR = os.path.abspath("..") if os.path.basename(os.getcwd()) == "notebooks" else os.path.abspath(".")
DATA_DIR = os.path.join(BASE_DIR, "data")
OUT_DIR = os.path.join(BASE_DIR, "outputs")
os.makedirs(OUT_DIR, exist_ok=True)


def find_oasis_files():
    """data/ içinde hash'li adlı OASIS dosyalarını glob ile bulur (project.ipynb ile tutarlı)."""
    o1 = sorted(glob.glob(os.path.join(DATA_DIR, "oasis_cross-sectional*.xlsx")))
    o2 = sorted(glob.glob(os.path.join(DATA_DIR, "oasis_longitudinal*.xlsx")))
    assert len(o1) == 1 and len(o2) == 1, (
        f"{DATA_DIR} içinde 1 OASIS-1 ve 1 OASIS-2 xlsx bekleniyordu. "
        "OASIS DUA'yı kabul edip dosyaları data/ klasörüne koyun.")
    return o1[0], o2[0]


def make_label(cdr):
    return (cdr >= CDR_THRESHOLD).astype(int)


def load_oasis1(path):
    df = pd.read_excel(path) if str(path).endswith("xlsx") else pd.read_csv(path)
    df = df.rename(columns={"ID": "MRI_ID", "M/F": "Sex", "Educ": "Education"})
    df["Subject_ID"] = df["MRI_ID"].str.replace(r"_MR\d+$", "", regex=True)
    return df


def load_oasis2(path):
    df = pd.read_excel(path) if str(path).endswith("xlsx") else pd.read_csv(path)
    df = df.rename(columns={"Subject ID": "Subject_ID", "MRI ID": "MRI_ID", "M/F": "Sex", "EDUC": "Education"})
    return df


def add_label(df):
    df = df.copy()
    df["dementia_label"] = np.where(df["CDR"].notna(), make_label(df["CDR"]), np.nan)
    return df


def make_pipeline(model):
    pre = ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())]), NUM_FEATS),
        ("cat", Pipeline([("imp", SimpleImputer(strategy="most_frequent")),
                          ("oh", OneHotEncoder(handle_unknown="ignore", drop="if_binary"))]), CAT_FEATS),
    ])
    return Pipeline([("pre", pre), ("clf", model)])


def get_models(balanced=False):
    cw = "balanced" if balanced else None
    return {
        "LogisticRegression": LogisticRegression(max_iter=1000, random_state=SEED, class_weight=cw),
        "DecisionTree": DecisionTreeClassifier(max_depth=3 if balanced else 4, min_samples_leaf=5, random_state=SEED, class_weight=cw),
    }


def metrics(y_true, y_pred, y_prob):
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return {
        "Accuracy": accuracy_score(y_true, y_pred),
        "Sensitivity (recall, dementia=+)": tp / (tp + fn) if tp + fn else np.nan,
        "Specificity": tn / (tn + fp) if tn + fp else np.nan,
        "Precision": precision_score(y_true, y_pred, zero_division=0),
        "F1": f1_score(y_true, y_pred, zero_division=0),
        "ROC AUC": roc_auc_score(y_true, y_prob) if len(set(y_true)) > 1 else np.nan,
        "TP": tp, "TN": tn, "FP": fp, "FN": fn,
    }


def evaluate(models, Xtr, ytr, Xte, yte, prefix=""):
    rows, fitted = [], {}
    for name, m in models.items():
        pipe = make_pipeline(m).fit(Xtr, ytr)
        fitted[name] = pipe
        rows.append({"Model": name, **metrics(yte, pipe.predict(Xte), pipe.predict_proba(Xte)[:, 1])})
    return pd.DataFrame(rows).set_index("Model"), fitted


def plot_cms(fitted, Xte, yte, title, fname=None):
    fig, axes = plt.subplots(1, len(fitted), figsize=(5 * len(fitted), 4))
    axes = np.atleast_1d(axes)
    for ax, (name, p) in zip(axes, fitted.items()):
        ConfusionMatrixDisplay.from_predictions(yte, p.predict(Xte), display_labels=["Nondemented", "Demented"],
                                                ax=ax, colorbar=False)
        ax.set_title(f"{name}\n{title}")
    plt.tight_layout()
    if fname: plt.savefig(fname, dpi=150)
    plt.show()
