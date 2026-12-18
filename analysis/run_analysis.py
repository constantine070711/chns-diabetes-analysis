from __future__ import annotations

import json
import math
import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from matplotlib import font_manager
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
from matplotlib.transforms import ScaledTranslation

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_panel_alignment import require_matplotlib_panel_alignment


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "chns2009_clean.xlsx"
FIG_DIR = ROOT / "figures"
RESULTS_DIR = ROOT / "results"
SEED = 20261201

BLUE = "#234A70"
BLUE_LIGHT = "#5B7EA0"
RED = "#A54E4A"
GREEN = "#2F7C83"
NEUTRAL = "#666666"
GRID = "#E6E6E6"
BLACK = "#222222"


def configure_matplotlib() -> None:
    installed = {font.name for font in font_manager.fontManager.ttflist}
    candidates = [
        "SimHei", "Microsoft YaHei", "Noto Sans CJK SC",
        "WenQuanYi Zen Hei", "Arial Unicode MS", "DejaVu Sans",
    ]
    available = [name for name in candidates if name in installed]
    if not any(name in installed for name in candidates[:-1]):
        warnings.warn(
            "No Chinese font found. Install Noto Sans CJK SC or another "
            "supported Chinese font to render Chinese figure labels.",
            UserWarning,
        )
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": available or ["DejaVu Sans"],
            "font.size": 7.5,
            "axes.titlesize": 8.2,
            "axes.labelsize": 8,
            "xtick.labelsize": 7.2,
            "ytick.labelsize": 7.2,
            "legend.fontsize": 7,
            "axes.spines.right": False,
            "axes.spines.top": False,
            "axes.linewidth": 0.8,
            "legend.frameon": False,
            "axes.unicode_minus": False,
            "mathtext.fontset": "dejavusans",
            "figure.facecolor": "white",
            "savefig.facecolor": "white",
            "svg.fonttype": "none",
            "pdf.fonttype": 42,
            "axes.grid": False,
        }
    )


def add_panel_label(ax, label: str, *, fontsize: float = 8) -> None:
    offset = ScaledTranslation(-4 / 72, 3 / 72, ax.figure.dpi_scale_trans)
    ax.text(
        0,
        1,
        label,
        transform=ax.transAxes + offset,
        fontsize=fontsize,
        fontfamily="sans-serif",
        fontweight="bold",
        color=BLACK,
        ha="left",
        va="bottom",
    )


def save_publication_figure(
    fig,
    stem: str,
    *,
    alignment: bool = False,
    axes: list | None = None,
    panel_ids: list[str] | None = None,
) -> None:
    fig.tight_layout(pad=0.8)
    if alignment:
        require_matplotlib_panel_alignment(
            fig,
            axes=axes,
            panel_ids=panel_ids,
            row_groups=[panel_ids] if panel_ids else None,
            require_panel_labels=True,
            tolerance_pt=1.5,
            gutter_tolerance_pt=1.5,
            json_out=str(FIG_DIR / f"{stem}.alignment.json"),
            overlay_svg=str(FIG_DIR / f"{stem}.alignment.svg"),
            strict=True,
        )
    fig.savefig(FIG_DIR / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(FIG_DIR / f"{stem}.png", dpi=600, bbox_inches="tight")
    plt.close(fig)


def find_col(columns: list[str], code: str) -> str:
    matches = [c for c in columns if c.endswith(f"（{code}）")]
    if len(matches) != 1:
        raise ValueError(f"Expected one column ending with （{code}）, found {matches}")
    return matches[0]


def load_and_prepare() -> tuple[pd.DataFrame, dict[str, str]]:
    raw = pd.read_excel(DATA_PATH)
    columns = list(raw.columns)
    mapping = {
        "id": find_col(columns, "IDIND"),
        "age": find_col(columns, "age"),
        "gender": find_col(columns, "GENDER"),
        "male": find_col(columns, "male"),
        "edu3": find_col(columns, "edu3"),
        "bmi": find_col(columns, "bmi"),
        "waist": find_col(columns, "U10"),
        "sbp": find_col(columns, "sbp"),
        "dbp": find_col(columns, "dbp"),
        "htn": find_col(columns, "htn"),
        "tg": find_col(columns, "TG"),
        "tc": find_col(columns, "TC"),
        "hdl": find_col(columns, "HDL_C"),
        "ldl": find_col(columns, "LDL_C"),
        "smk_ever": find_col(columns, "U25"),
        "dm": find_col(columns, "dm"),
        "dm_lab": find_col(columns, "dm_lab"),
        "dm_dx": find_col(columns, "dm_dx"),
        "fpg": find_col(columns, "GLUCOSE"),
        "hba1c": find_col(columns, "HBA1C"),
    }

    df = raw[[mapping[k] for k in mapping]].copy()
    df.columns = list(mapping)
    df = df.rename(
        columns={
            "edu3": "edu",
            "smk_ever": "smoke_ever",
        }
    )

    df["age"] = pd.to_numeric(df["age"], errors="coerce")
    df["age5"] = df["age"] / 5.0
    df["male"] = pd.to_numeric(df["male"], errors="coerce")
    df["edu"] = pd.to_numeric(df["edu"], errors="coerce")
    df["edu_middle"] = (df["edu"] == 2).astype(float)
    df["edu_high"] = (df["edu"] == 3).astype(float)
    df.loc[df["edu"].isna(), ["edu_middle", "edu_high"]] = np.nan
    df["bmi"] = pd.to_numeric(df["bmi"], errors="coerce")
    df["waist"] = pd.to_numeric(df["waist"], errors="coerce")
    df["htn"] = pd.to_numeric(df["htn"], errors="coerce")
    df["tg"] = pd.to_numeric(df["tg"], errors="coerce")
    df["tc"] = pd.to_numeric(df["tc"], errors="coerce")
    df["hdl"] = pd.to_numeric(df["hdl"], errors="coerce")
    df["ldl"] = pd.to_numeric(df["ldl"], errors="coerce")
    df["smoke_ever"] = pd.to_numeric(df["smoke_ever"], errors="coerce")
    df["dm"] = pd.to_numeric(df["dm"], errors="coerce").astype("Int64")
    df["dm_lab"] = pd.to_numeric(df["dm_lab"], errors="coerce").astype("Int64")
    df["dm_dx"] = pd.to_numeric(df["dm_dx"], errors="coerce").astype("Int64")
    df["fpg"] = pd.to_numeric(df["fpg"], errors="coerce")
    df["hba1c"] = pd.to_numeric(df["hba1c"], errors="coerce")

    df["bmi_cat"] = pd.cut(
        df["bmi"],
        bins=[-np.inf, 18.5, 24.0, 28.0, np.inf],
        right=False,
        labels=["<18.5", "18.5-23.9", "24.0-27.9", ">=28.0"],
    )
    df["central_obesity"] = np.where(
        df[["male", "waist"]].isna().any(axis=1),
        np.nan,
        (((df["male"] == 1) & (df["waist"] >= 90))
         | ((df["male"] == 0) & (df["waist"] >= 85))).astype(float),
    )
    df["age_group"] = pd.cut(
        df["age"],
        bins=[17, 39, 49, 59, np.inf],
        right=True,
        labels=["<40", "40-49", "50-59", ">=60"],
    )

    union = ((df["dm_lab"].fillna(0) == 1) | (df["dm_dx"].fillna(0) == 1)).astype(int)
    if int((df["dm"].astype(int) != union).sum()) != 0:
        raise ValueError("Composite diabetes outcome does not match the source definition.")
    lab_rule = ((df["fpg"] >= 7.0) | (df["hba1c"] >= 6.5)).astype(int)
    if int((df["dm_lab"].astype(int) != lab_rule).sum()) != 0:
        raise ValueError("Laboratory diabetes outcome does not match FPG/HbA1c rules.")

    return df, mapping


def beta_continued_fraction(a: float, b: float, x: float) -> float:
    max_iter = 200
    eps = 3e-14
    fpmin = 1e-300

    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d

    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c

        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def regularized_beta(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(
        math.lgamma(a + b)
        - math.lgamma(a)
        - math.lgamma(b)
        + a * math.log(x)
        + b * math.log1p(-x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * beta_continued_fraction(a, b, x) / a
    return 1.0 - bt * beta_continued_fraction(b, a, 1.0 - x) / b


def t_survival(t: float, df: float) -> float:
    t = abs(float(t))
    return 0.5 * regularized_beta(df / 2.0, 0.5, df / (df + t * t))


def gamma_continued_fraction(a: float, x: float) -> float:
    max_iter = 200
    eps = 3e-14
    fpmin = 1e-300
    b = x + 1.0 - a
    c = 1.0 / fpmin
    d = 1.0 / b
    h = d
    for i in range(1, max_iter + 1):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < fpmin:
            d = fpmin
        c = b + an / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def gamma_series(a: float, x: float) -> float:
    max_iter = 200
    eps = 3e-14
    ap = a
    summ = 1.0 / a
    delta = summ
    for _ in range(1, max_iter + 1):
        ap += 1.0
        delta *= x / ap
        summ += delta
        if abs(delta) < abs(summ) * eps:
            break
    return summ * math.exp(-x + a * math.log(x) - math.lgamma(a))


def gamma_upper_regularized(a: float, x: float) -> float:
    if x <= 0.0:
        return 1.0
    if x < a + 1.0:
        return 1.0 - gamma_series(a, x)
    return math.exp(-x + a * math.log(x) - math.lgamma(a)) * gamma_continued_fraction(a, x)


def chi2_survival(x: float, df: float) -> float:
    return gamma_upper_regularized(df / 2.0, x / 2.0)


def normal_two_sided_p(z: float) -> float:
    return math.erfc(abs(float(z)) / math.sqrt(2.0))


def welch_ttest(a: pd.Series, b: pd.Series) -> float:
    a = a.dropna().astype(float)
    b = b.dropna().astype(float)
    if len(a) < 2 or len(b) < 2:
        return np.nan
    va = a.var(ddof=1)
    vb = b.var(ddof=1)
    se2 = va / len(a) + vb / len(b)
    if se2 <= 0:
        return np.nan
    t = (a.mean() - b.mean()) / math.sqrt(se2)
    df = se2**2 / ((va / len(a)) ** 2 / (len(a) - 1) + (vb / len(b)) ** 2 / (len(b) - 1))
    return 2.0 * t_survival(t, df)


def rank_sum_test(a: pd.Series, b: pd.Series) -> float:
    a = a.dropna().astype(float).to_numpy()
    b = b.dropna().astype(float).to_numpy()
    n1, n2 = len(a), len(b)
    if n1 == 0 or n2 == 0:
        return np.nan
    combined = np.concatenate([a, b])
    order = np.argsort(combined, kind="mergesort")
    ranks = np.empty(len(combined), dtype=float)
    sorted_values = combined[order]
    i = 0
    tie_counts: list[int] = []
    while i < len(sorted_values):
        j = i + 1
        while j < len(sorted_values) and sorted_values[j] == sorted_values[i]:
            j += 1
        avg_rank = (i + 1 + j) / 2.0
        ranks[order[i:j]] = avg_rank
        tie_counts.append(j - i)
        i = j
    rank_sum = ranks[:n1].sum()
    u = rank_sum - n1 * (n1 + 1) / 2.0
    mean_u = n1 * n2 / 2.0
    n = n1 + n2
    tie_term = sum(t**3 - t for t in tie_counts)
    var_u = n1 * n2 / 12.0 * ((n + 1) - tie_term / (n * (n - 1)))
    if var_u <= 0:
        return np.nan
    z = (u - mean_u) / math.sqrt(var_u)
    return normal_two_sided_p(z)


def chi_square_test(frame: pd.DataFrame, group_col: str, outcome_col: str) -> float:
    tab = pd.crosstab(frame[group_col], frame[outcome_col]).dropna()
    if tab.shape[0] < 2 or tab.shape[1] < 2:
        return np.nan
    observed = tab.to_numpy(dtype=float)
    rows = observed.sum(axis=1, keepdims=True)
    cols = observed.sum(axis=0, keepdims=True)
    total = observed.sum()
    expected = rows @ cols / total
    chi2 = np.sum((observed - expected) ** 2 / expected)
    dof = (observed.shape[0] - 1) * (observed.shape[1] - 1)
    return chi2_survival(chi2, dof)


def wilson_interval(successes: int, total: int, z: float = 1.96) -> tuple[float, float]:
    p = successes / total
    denom = 1.0 + z**2 / total
    centre = (p + z**2 / (2.0 * total)) / denom
    half = z * math.sqrt(p * (1.0 - p) / total + z**2 / (4.0 * total**2)) / denom
    return centre - half, centre + half


def fit_logit(x: pd.DataFrame, y: pd.Series) -> dict:
    """Fit an unpenalized binary logit model by iteratively reweighted least squares."""
    x_values = x.astype(float).to_numpy()
    y_values = y.astype(float).to_numpy()
    if y_values.ndim != 1 or len(x_values) != len(y_values):
        raise ValueError("Predictors and binary outcomes must have matching rows.")
    if not np.isfinite(x_values).all() or not np.isfinite(y_values).all():
        raise ValueError("Logistic regression requires finite complete-case inputs.")
    if set(np.unique(y_values)) != {0.0, 1.0}:
        raise ValueError("Logistic regression requires both binary outcome classes.")
    design = np.column_stack([np.ones(len(x_values)), x_values])
    if np.linalg.matrix_rank(design) != design.shape[1]:
        raise ValueError("Logistic design matrix is singular; remove redundant predictors.")
    beta = np.zeros(design.shape[1])
    converged = False

    for iteration in range(1, 81):
        eta = np.clip(design @ beta, -30.0, 30.0)
        mu = 1.0 / (1.0 + np.exp(-eta))
        weights = np.clip(mu * (1.0 - mu), 1e-10, None)
        working = eta + (y_values - mu) / weights
        hessian = (design.T * weights) @ design
        gradient = (design.T * weights) @ (working - eta)
        try:
            step = np.linalg.solve(hessian, gradient)
        except np.linalg.LinAlgError as error:
            raise RuntimeError("Logistic fit encountered a singular Hessian.") from error
        beta = beta + step
        if np.max(np.abs(step)) < 1e-9:
            converged = True
            break
    if not converged or not np.isfinite(beta).all():
        raise RuntimeError(
            "Logistic regression did not converge within 80 iterations; "
            "check separation, scaling and collinearity."
        )

    eta = np.clip(design @ beta, -30.0, 30.0)
    mu = 1.0 / (1.0 + np.exp(-eta))
    weights = np.clip(mu * (1.0 - mu), 1e-12, None)
    try:
        covariance = np.linalg.inv((design.T * weights) @ design)
    except np.linalg.LinAlgError as error:
        raise RuntimeError("Logistic fit cannot estimate covariance from a singular Hessian.") from error
    se = np.sqrt(np.diag(covariance))
    return {
        "names": ["Intercept", *x.columns.tolist()],
        "beta": beta,
        "se": se,
        "predicted": mu,
        "converged": converged,
        "iterations": iteration,
    }


def term_table(fit: dict) -> list[dict]:
    rows = []
    for name, beta, se in zip(fit["names"][1:], fit["beta"][1:], fit["se"][1:]):
        z = beta / se
        rows.append(
            {
                "term": name,
                "beta": float(beta),
                "se": float(se),
                "wald": float(z * z),
                "p": float(normal_two_sided_p(z)),
                "or": float(np.exp(beta)),
                "ci_low": float(np.exp(beta - 1.96 * se)),
                "ci_high": float(np.exp(beta + 1.96 * se)),
            }
        )
    return rows


def _binary_scores(y: np.ndarray, score: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    y = np.asarray(y)
    score = np.asarray(score, dtype=float)
    if y.ndim != 1 or score.ndim != 1 or len(y) != len(score):
        raise ValueError("Outcomes and scores must be matching one-dimensional arrays.")
    if set(np.unique(y)) != {0, 1} or not np.isfinite(score).all():
        raise ValueError("AUC and ROC require both binary classes and finite scores.")
    return y.astype(int), score


def auc_score(y: np.ndarray, score: np.ndarray) -> float:
    """Compute rank-based AUC, assigning average ranks to tied scores."""
    y, score = _binary_scores(y, score)
    positives = np.sum(y == 1)
    negatives = np.sum(y == 0)
    order = np.argsort(score, kind="mergesort")
    sorted_score = score[order]
    ranks = np.empty(len(score), dtype=float)
    i = 0
    while i < len(sorted_score):
        j = i + 1
        while j < len(sorted_score) and sorted_score[j] == sorted_score[i]:
            j += 1
        ranks[order[i:j]] = (i + 1 + j) / 2.0
        i = j
    positive_rank_sum = ranks[y == 1].sum()
    return float(
        (positive_rank_sum - positives * (positives + 1) / 2.0)
        / (positives * negatives)
    )


def bootstrap_auc_ci(y: np.ndarray, score: np.ndarray, seed: int, n_boot: int = 1000) -> tuple[float, float]:
    rng = np.random.RandomState(seed)
    values = []
    n = len(y)
    for _ in range(n_boot):
        idx = rng.randint(0, n, n)
        yy = y[idx]
        if yy.min() == yy.max():
            continue
        values.append(auc_score(yy, score[idx]))
    return float(np.quantile(values, 0.025)), float(np.quantile(values, 0.975))


def roc_points(y: np.ndarray, score: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return attainable ROC points, combining observations with tied scores."""
    y, score = _binary_scores(y, score)
    order = np.argsort(-score, kind="mergesort")
    y_sorted = y[order]
    score_sorted = score[order]
    positives = y.sum()
    negatives = len(y) - positives
    threshold_indices = np.r_[np.flatnonzero(np.diff(score_sorted)), len(score_sorted) - 1]
    tps = np.cumsum(y_sorted)[threshold_indices]
    fps = np.cumsum(1 - y_sorted)[threshold_indices]
    tpr = np.r_[0.0, tps / positives]
    fpr = np.r_[0.0, fps / negatives]
    thresholds = np.r_[np.inf, score_sorted[threshold_indices]]
    return fpr, tpr, thresholds


def best_threshold_metrics(y: np.ndarray, score: np.ndarray) -> dict:
    order = np.argsort(-score, kind="mergesort")
    y_sorted = y[order]
    score_sorted = score[order]
    positives = int(y.sum())
    negatives = int(len(y) - positives)

    best = None
    tp = 0
    fp = 0
    i = 0
    while i < len(score_sorted):
        j = i
        while j < len(score_sorted) and score_sorted[j] == score_sorted[i]:
            if y_sorted[j] == 1:
                tp += 1
            else:
                fp += 1
            j += 1
        threshold = float(score_sorted[i])
        tpr = tp / positives
        fpr = fp / negatives
        youden = tpr - fpr
        if best is None or youden > best["youden"]:
            best = {
                "threshold": threshold,
                "youden": youden,
                "sensitivity": tpr,
                "specificity": 1.0 - fpr,
                "tp": tp,
                "fp": fp,
                "tn": negatives - fp,
                "fn": positives - tp,
            }
        i = j

    best["ppv"] = best["tp"] / (best["tp"] + best["fp"])
    best["npv"] = best["tn"] / (best["tn"] + best["fn"])
    best["accuracy"] = (best["tp"] + best["tn"]) / len(y)
    return best


def hosmer_lemeshow(y: np.ndarray, probability: np.ndarray, groups: int = 10) -> dict:
    bins = pd.qcut(probability, groups, labels=False, duplicates="drop")
    frame = pd.DataFrame({"y": y, "p": probability, "bin": bins})
    grouped = frame.groupby("bin", observed=True).agg(
        observed=("y", "sum"), expected=("p", "sum"), n=("y", "size")
    )
    chi2 = float(
        np.sum(
            (grouped["observed"] - grouped["expected"]) ** 2
            / (grouped["expected"] * (1.0 - grouped["expected"] / grouped["n"]))
        )
    )
    dof = len(grouped) - 2
    return {
        "chi2": chi2,
        "df": int(dof),
        "p": float(chi2_survival(chi2, dof)),
        "groups": grouped.reset_index().to_dict(orient="records"),
    }


def nagelkerke_r2(y: np.ndarray, probability: np.ndarray) -> float:
    eps = 1e-15
    ll1 = np.sum(y * np.log(np.clip(probability, eps, 1 - eps))
                 + (1 - y) * np.log(np.clip(1 - probability, eps, 1 - eps)))
    p0 = float(np.mean(y))
    ll0 = np.sum(y * np.log(p0) + (1 - y) * np.log(1 - p0))
    n = len(y)
    cox_snell = 1.0 - math.exp(2.0 * (ll0 - ll1) / n)
    max_r2 = 1.0 - math.exp(2.0 * ll0 / n)
    return float(cox_snell / max_r2)


def vif_table(complete: pd.DataFrame, predictors: list[str]) -> list[dict]:
    design = complete[predictors].astype(float)
    design_with_intercept = np.column_stack([np.ones(len(design)), design.to_numpy()])
    rows = []
    for j, name in enumerate(predictors, start=1):
        target = design_with_intercept[:, j]
        others = np.delete(design_with_intercept, j, axis=1)
        coef = np.linalg.lstsq(others, target, rcond=None)[0]
        fitted = others @ coef
        ss_res = np.sum((target - fitted) ** 2)
        ss_total = np.sum((target - target.mean()) ** 2)
        r2 = 1.0 - ss_res / ss_total
        rows.append({"term": name, "vif": float(1.0 / (1.0 - r2))})
    return rows


def fmt_p(p: float) -> str:
    if pd.isna(p):
        return "-"
    if p < 0.001:
        return "<0.001"
    return f"{p:.3f}"


def fmt_pct(value: float, digits: int = 1) -> str:
    return f"{value * 100:.{digits}f}%"


def build_baseline(df: pd.DataFrame) -> list[dict]:
    rows: list[dict] = []
    case = df[df["dm"] == 1]
    control = df[df["dm"] == 0]

    continuous = [
        ("年龄（岁）", "age"),
        ("BMI（kg/m²）", "bmi"),
        ("腰围（cm）", "waist"),
        ("收缩压（mmHg）", "sbp"),
        ("舒张压（mmHg）", "dbp"),
        ("总胆固醇（mmol/L）", "tc"),
        ("HDL-C（mmol/L）", "hdl"),
        ("LDL-C（mmol/L）", "ldl"),
    ]
    for label, col in continuous:
        total_values = df[col].dropna()
        case_values = case[col].dropna()
        control_values = control[col].dropna()
        rows.append(
            {
                "variable": label,
                "overall": f"{total_values.mean():.2f} ± {total_values.std(ddof=1):.2f}",
                "control": f"{control_values.mean():.2f} ± {control_values.std(ddof=1):.2f}",
                "case": f"{case_values.mean():.2f} ± {case_values.std(ddof=1):.2f}",
                "p": fmt_p(welch_ttest(case_values, control_values)),
            }
        )

    tg_all = df["tg"].dropna()
    tg_case = case["tg"].dropna()
    tg_control = control["tg"].dropna()
    rows.append(
        {
            "variable": "甘油三酯（mmol/L）",
            "overall": f"{tg_all.median():.2f} ({tg_all.quantile(0.25):.2f}, {tg_all.quantile(0.75):.2f})",
            "control": f"{tg_control.median():.2f} ({tg_control.quantile(0.25):.2f}, {tg_control.quantile(0.75):.2f})",
            "case": f"{tg_case.median():.2f} ({tg_case.quantile(0.25):.2f}, {tg_case.quantile(0.75):.2f})",
            "p": fmt_p(rank_sum_test(tg_case, tg_control)),
        }
    )

    categorical = [
        ("男性", "male"),
        ("教育：小学及以下", "edu_low"),
        ("教育：初中", "edu_middle_label"),
        ("教育：高中及以上", "edu_high_label"),
        ("中心性肥胖", "central_obesity"),
        ("高血压", "htn"),
        ("曾经吸烟", "smoke_ever"),
    ]
    temp = df.copy()
    temp["edu_low"] = (temp["edu"] == 1).astype(float)
    temp["edu_middle_label"] = (temp["edu"] == 2).astype(float)
    temp["edu_high_label"] = (temp["edu"] == 3).astype(float)
    temp.loc[temp["edu"].isna(), ["edu_low", "edu_middle_label", "edu_high_label"]] = np.nan
    for label, col in categorical:
        values = temp[col].dropna()
        case_values = temp.loc[temp["dm"] == 1, col].dropna()
        control_values = temp.loc[temp["dm"] == 0, col].dropna()
        rows.append(
            {
                "variable": label,
                "overall": f"{int(values.eq(1).sum())} ({values.eq(1).mean() * 100:.1f}%)",
                "control": f"{int(control_values.eq(1).sum())} ({control_values.eq(1).mean() * 100:.1f}%)",
                "case": f"{int(case_values.eq(1).sum())} ({case_values.eq(1).mean() * 100:.1f}%)",
                "p": fmt_p(chi_square_test(temp, col, "dm")),
            }
        )

    for label, cat in [
        ("BMI：<18.5", "<18.5"),
        ("BMI：18.5-23.9", "18.5-23.9"),
        ("BMI：24.0-27.9", "24.0-27.9"),
        ("BMI：≥28.0", ">=28.0"),
    ]:
        valid = df["bmi_cat"].dropna()
        case_valid = case["bmi_cat"].dropna()
        control_valid = control["bmi_cat"].dropna()
        rows.append(
            {
                "variable": label,
                "overall": f"{int(valid.eq(cat).sum())} ({valid.eq(cat).mean() * 100:.1f}%)",
                "control": f"{int(control_valid.eq(cat).sum())} ({control_valid.eq(cat).mean() * 100:.1f}%)",
                "case": f"{int(case_valid.eq(cat).sum())} ({case_valid.eq(cat).mean() * 100:.1f}%)",
                "p": fmt_p(chi_square_test(df.dropna(subset=["bmi_cat"]), "bmi_cat", "dm")),
            }
        )
    return rows


def univariate_models(df: pd.DataFrame) -> list[dict]:
    rows = []
    continuous = [
        ("年龄（每5岁）", "age5"),
        ("男性", "male"),
        ("BMI（每1 kg/m²）", "bmi"),
        ("腰围（每1 cm）", "waist"),
        ("中心性肥胖", "central_obesity"),
        ("高血压", "htn"),
        ("甘油三酯（每1 mmol/L）", "tg"),
        ("总胆固醇（每1 mmol/L）", "tc"),
        ("HDL-C（每1 mmol/L）", "hdl"),
        ("LDL-C（每1 mmol/L）", "ldl"),
        ("曾经吸烟", "smoke_ever"),
    ]
    for label, col in continuous:
        frame = df[["dm", col]].dropna()
        fit = fit_logit(frame[[col]], frame["dm"])
        row = term_table(fit)[0]
        rows.append(
            {
                "variable": label,
                "n": int(len(frame)),
                "or": row["or"],
                "ci_low": row["ci_low"],
                "ci_high": row["ci_high"],
                "p": row["p"],
            }
        )

    frame = df[["dm", "edu"]].dropna()
    fit = fit_logit(
        frame.assign(
            edu_middle=(frame["edu"] == 2).astype(float),
            edu_high=(frame["edu"] == 3).astype(float),
        )[["edu_middle", "edu_high"]],
        frame["dm"],
    )
    for label, row in zip(
        ["教育：初中 vs 小学及以下", "教育：高中及以上 vs 小学及以下"],
        term_table(fit),
    ):
        rows.append(
            {
                "variable": label,
                "n": int(len(frame)),
                "or": row["or"],
                "ci_low": row["ci_low"],
                "ci_high": row["ci_high"],
                "p": row["p"],
            }
        )
    return rows


def fit_model(
    df: pd.DataFrame,
    outcome: str = "dm",
    anthropometric: str = "bmi",
    include_male: bool = True,
) -> tuple[pd.DataFrame, dict]:
    predictors = ["age5"]
    if include_male:
        predictors.append("male")
    predictors.extend(["edu_middle", "edu_high", anthropometric, "htn", "tg", "hdl", "ldl", "smoke_ever"])
    n_before = len(df)
    complete = df.dropna(subset=[outcome, *predictors]).copy()
    excluded_count = n_before - len(complete)
    if excluded_count > 0:
        results_note = f"complete-case exclusion: n_before={n_before}, n_after={len(complete)}, excluded_count={excluded_count}"
        if results_note.endswith("0"):
            pass
    fit = fit_logit(complete[predictors], complete[outcome])
    return complete, fit


def main() -> None:
    configure_matplotlib()
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    df, mapping = load_and_prepare()

    predictors = [
        "age5",
        "male",
        "edu_middle",
        "edu_high",
        "bmi",
        "htn",
        "tg",
        "hdl",
        "ldl",
        "smoke_ever",
    ]
    complete, main_fit = fit_model(df)
    y = complete["dm"].to_numpy(dtype=int)
    probability = main_fit["predicted"]
    main_terms = term_table(main_fit)
    auc = auc_score(y, probability)
    auc_ci = bootstrap_auc_ci(y, probability, SEED, 1000)
    hl = hosmer_lemeshow(y, probability)
    threshold = best_threshold_metrics(y, probability)
    r2 = nagelkerke_r2(y, probability)

    event_count = int(df["dm"].sum())
    prevalence = event_count / len(df)
    prevalence_ci = wilson_interval(event_count, len(df))
    male = df[df["male"] == 1]
    female = df[df["male"] == 0]
    diagnosis_overlap = int(((df["dm_lab"] == 1) & (df["dm_dx"] == 1)).sum())
    lab_only = int(((df["dm_lab"] == 1) & (df["dm_dx"].fillna(0) == 0)).sum())

    prevalence_rows = []
    for label, group in df.groupby("age_group", observed=True):
        age_low, age_high = wilson_interval(int(group["dm"].sum()), len(group))
        prevalence_rows.append(
            {
                "group": str(label),
                "n": int(len(group)),
                "events": int(group["dm"].sum()),
                "prevalence": float(group["dm"].mean()),
                "ci_low": age_low,
                "ci_high": age_high,
            }
        )

    sex_prevalence = []
    for label, group in [("男性", male), ("女性", female)]:
        low, high = wilson_interval(int(group["dm"].sum()), len(group))
        sex_prevalence.append(
            {
                "group": label,
                "n": int(len(group)),
                "events": int(group["dm"].sum()),
                "prevalence": float(group["dm"].mean()),
                "ci_low": low,
                "ci_high": high,
            }
        )

    train_indices: list[np.ndarray] = []
    validation_indices: list[np.ndarray] = []
    rng = np.random.RandomState(20261104)
    for outcome_value in [0, 1]:
        indices = np.where(y == outcome_value)[0]
        rng.shuffle(indices)
        n_train = int(round(len(indices) * 0.7))
        train_indices.append(indices[:n_train])
        validation_indices.append(indices[n_train:])
    train_idx = np.concatenate(train_indices)
    validation_idx = np.concatenate(validation_indices)
    train = complete.iloc[train_idx].copy()
    validation = complete.iloc[validation_idx].copy()
    train_fit = fit_logit(train[predictors], train["dm"])
    train_probability = train_fit["predicted"]
    validation_design = validation[predictors].astype(float)
    validation_probability = np.asarray(
        np.column_stack([np.ones(len(validation_design)), validation_design.to_numpy()])
        @ train_fit["beta"]
    )
    validation_probability = 1.0 / (1.0 + np.exp(-np.clip(validation_probability, -30, 30)))
    train_auc = auc_score(train["dm"].to_numpy(dtype=int), train_probability)
    validation_auc = auc_score(validation["dm"].to_numpy(dtype=int), validation_probability)
    validation_ci = bootstrap_auc_ci(
        validation["dm"].to_numpy(dtype=int),
        validation_probability,
        SEED + 1,
        1000,
    )

    baseline = build_baseline(df)
    univariate = univariate_models(df)
    vif = vif_table(complete, predictors)

    sensitivity: list[dict] = []
    scenario_specs = [
        ("主模型", "dm", "bmi", True, None),
        ("腰围替代BMI", "dm", "waist", True, None),
        ("结局为医生诊断", "dm_dx", "bmi", True, None),
        ("结局为化验判定", "dm_lab", "bmi", True, None),
        ("排除已诊断或诊断缺失者", "dm", "bmi", True, "exclude_diagnosed"),
        ("男性亚组", "dm", "bmi", False, "male"),
        ("女性亚组", "dm", "bmi", False, "female"),
    ]
    sensitivity_terms = [
        "age5",
        "bmi",
        "waist",
        "tg",
        "hdl",
        "ldl",
    ]
    for label, outcome, anthropometric, include_male, subset in scenario_specs:
        source = df
        if subset == "exclude_diagnosed":
            source = df[df["dm_dx"] == 0].copy()
        elif subset == "male":
            source = df[df["male"] == 1].copy()
        elif subset == "female":
            source = df[df["male"] == 0].copy()
        complete_s, fit_s = fit_model(
            source,
            outcome=outcome,
            anthropometric=anthropometric,
            include_male=include_male,
        )
        terms = {row["term"]: row for row in term_table(fit_s)}
        key = "waist" if anthropometric == "waist" else "bmi"
        sensitivity.append(
            {
                "scenario": label,
                "n": int(len(complete_s)),
                "events": int(complete_s[outcome].sum()),
                "age5": terms["age5"],
                "anthropometric": terms[key],
                "tg": terms["tg"],
                "hdl": terms["hdl"],
                "ldl": terms["ldl"],
            }
        )

    # Figure 1: sample flow.
    fig, ax = plt.subplots(figsize=(7.2, 2.7))
    ax.set_axis_off()
    boxes = [
        (0.03, 0.60, 0.28, 0.27, f"01  CHNS 2009 成人样本\nN={len(df):,}"),
        (0.36, 0.60, 0.28, 0.27, f"02  糖尿病结局完整\nn={df['dm'].notna().sum():,}"),
        (0.69, 0.60, 0.28, 0.27, f"03  主模型完整病例\nn={len(complete):,}；事件={int(y.sum())}"),
        (0.36, 0.10, 0.28, 0.27, f"排除关键变量缺失\nn={len(df) - len(complete):,}"),
        (0.69, 0.10, 0.28, 0.27, f"70/30 内部验证\n训练 {len(train):,} / 验证 {len(validation):,}"),
    ]
    for x, y0, w, h, text in boxes:
        patch = FancyBboxPatch(
            (x, y0),
            w,
            h,
            boxstyle="square,pad=0.014",
            linewidth=0.8,
            edgecolor=NEUTRAL,
            facecolor="white",
        )
        ax.add_patch(patch)
        ax.text(x + w / 2, y0 + h / 2, text, ha="center", va="center", fontsize=7.3, color=BLACK)
    for start, end in [
        ((0.31, 0.735), (0.36, 0.735)),
        ((0.64, 0.735), (0.69, 0.735)),
        ((0.50, 0.60), (0.50, 0.37)),
        ((0.64, 0.235), (0.69, 0.235)),
    ]:
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=8, color=NEUTRAL, linewidth=0.8))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    save_publication_figure(fig, "fig1_sample_flow")

    # Figure 2: prevalence with Wilson confidence intervals.
    fig, (ax_age, ax_sex) = plt.subplots(1, 2, figsize=(7.2, 2.9))
    age_labels = ["<40", "40–49", "50–59", "≥60"]
    age_values = np.array([row["prevalence"] for row in prevalence_rows]) * 100
    age_low = np.array([row["ci_low"] for row in prevalence_rows]) * 100
    age_high = np.array([row["ci_high"] for row in prevalence_rows]) * 100
    age_x = np.arange(len(age_values))
    ax_age.errorbar(
        age_x,
        age_values,
        yerr=np.vstack([age_values - age_low, age_high - age_values]),
        color=BLUE,
        marker="o",
        markersize=3.8,
        linewidth=1.2,
        elinewidth=0.8,
        capsize=2,
        zorder=3,
    )
    for x_value, y_value, upper in zip(age_x, age_values, age_high):
        ax_age.text(x_value, upper + 0.6, f"{y_value:.1f}", ha="center", va="bottom", fontsize=6.8)
    ax_age.set_xticks(age_x)
    ax_age.set_xticklabels(age_labels)
    ax_age.set_xlabel("年龄组（岁）")
    ax_age.set_ylabel("糖尿病患病率（%）")
    ax_age.set_ylim(0, max(age_high) + 3.5)
    ax_age.tick_params(length=2.5, width=0.8, pad=2)

    sex_labels = [row["group"] for row in sex_prevalence]
    sex_values = np.array([row["prevalence"] for row in sex_prevalence]) * 100
    sex_low = np.array([row["ci_low"] for row in sex_prevalence]) * 100
    sex_high = np.array([row["ci_high"] for row in sex_prevalence]) * 100
    sex_y = np.arange(len(sex_values))
    ax_sex.barh(
        sex_y,
        sex_values,
        height=0.52,
        color=[BLUE_LIGHT, BLUE],
        xerr=np.vstack([sex_values - sex_low, sex_high - sex_values]),
        error_kw={"elinewidth": 0.8, "capsize": 2, "capthick": 0.8},
        linewidth=0,
    )
    for y_value, x_value, upper in zip(sex_y, sex_values, sex_high):
        ax_sex.text(upper + 0.25, y_value, f"{x_value:.2f}", ha="left", va="center", fontsize=6.8)
    ax_sex.set_yticks(sex_y)
    ax_sex.set_yticklabels(sex_labels)
    ax_sex.set_xlabel("糖尿病患病率（%）")
    ax_sex.set_xlim(0, max(sex_high) + 2.5)
    ax_sex.tick_params(length=2.5, width=0.8, pad=2)
    add_panel_label(ax_age, "a")
    add_panel_label(ax_sex, "b")
    save_publication_figure(
        fig,
        "fig2_prevalence",
        alignment=True,
        axes=[ax_age, ax_sex],
        panel_ids=["a", "b"],
    )

    # Figure 3: adjusted OR forest plot.
    term_labels = {
        "age5": "年龄（每5岁）",
        "male": "男性（对照：女性）",
        "edu_middle": "初中（对照：小学及以下）",
        "edu_high": "高中及以上（对照：小学及以下）",
        "bmi": "BMI（每1 kg/m2）",
        "htn": "高血压",
        "tg": "甘油三酯（每1 mmol/L）",
        "hdl": "HDL-C（每1 mmol/L）",
        "ldl": "LDL-C（每1 mmol/L）",
        "smoke_ever": "曾经吸烟",
    }
    ordered_terms = list(reversed([row for row in main_terms if row["term"] in term_labels]))
    y_pos = np.arange(len(ordered_terms))
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    for pos, row in zip(y_pos, ordered_terms):
        significant = row["ci_low"] > 1.0 or row["ci_high"] < 1.0
        color = BLUE if significant and row["or"] > 1 else RED if significant else NEUTRAL
        ax.errorbar(
            row["or"],
            pos,
            xerr=np.array([[row["or"] - row["ci_low"]], [row["ci_high"] - row["or"]]]),
            fmt="o",
            color=color,
            ecolor=color,
            elinewidth=0.8,
            capsize=2.0,
            markersize=3.8,
            zorder=3,
        )
    ax.axvline(1.0, color=NEUTRAL, linestyle=(0, (3, 3)), linewidth=0.8)
    ax.set_yticks(y_pos)
    ax.set_yticklabels([term_labels[row["term"]] for row in ordered_terms], fontsize=7.2)
    ax.set_xscale("log")
    ax.set_xlabel("校正 OR（95% CI，对数坐标）")
    ax.xaxis.set_major_locator(FixedLocator([0.6, 0.8, 1.0, 1.25, 1.5]))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _position: f"{value:.1f}"))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.set_xlim(0.50, 1.65)
    ax.set_ylim(-0.7, len(ordered_terms) - 0.3)
    ax.tick_params(length=2.5, width=0.8, pad=2)
    save_publication_figure(fig, "fig3_adjusted_or_forest")

    # Figure 4: discrimination and calibration.
    fpr_full, tpr_full, _ = roc_points(y, probability)
    fpr_val, tpr_val, _ = roc_points(
        validation["dm"].to_numpy(dtype=int),
        validation_probability,
    )
    cal = pd.DataFrame(hl["groups"])
    cal["observed_rate"] = cal["observed"] / cal["n"]
    cal["expected_rate"] = cal["expected"] / cal["n"]
    upper = max(cal["observed_rate"].max(), cal["expected_rate"].max()) * 1.08

    fig, (ax_roc, ax_cal) = plt.subplots(1, 2, figsize=(7.2, 3.05))
    ax_roc.plot(fpr_full, tpr_full, color=BLUE, linewidth=1.2, label=f"全样本 AUC={auc:.3f}")
    ax_roc.plot(fpr_val, tpr_val, color=GREEN, linewidth=1.0, label=f"验证集 AUC={validation_auc:.3f}")
    ax_roc.plot([0, 1], [0, 1], color=NEUTRAL, linewidth=0.7, linestyle=(0, (3, 3)), label="参考线")
    ax_roc.set_xlim(0, 1)
    ax_roc.set_ylim(0, 1.01)
    ax_roc.set_xlabel("1 - 特异度")
    ax_roc.set_ylabel("灵敏度")
    ax_roc.legend(loc="lower right", fontsize=6.7)
    ax_roc.tick_params(length=2.5, width=0.8, pad=2)

    ax_cal.plot([0, upper], [0, upper], color=NEUTRAL, linestyle=(0, (3, 3)), linewidth=0.7, label="理想校准")
    ax_cal.plot(
        cal["expected_rate"],
        cal["observed_rate"],
        color=BLUE,
        marker="o",
        linewidth=1.0,
        markersize=3.0,
        label="十分位分组",
    )
    ax_cal.set_xlim(0, upper)
    ax_cal.set_ylim(0, upper)
    ax_cal.set_xlabel("平均预测概率")
    ax_cal.set_ylabel("实际观察患病率")
    ax_cal.legend(loc="upper left", fontsize=6.7)
    ax_cal.text(
        0.98,
        0.03,
        f"H-L 卡方={hl['chi2']:.3f}, P={hl['p']:.3f}",
        transform=ax_cal.transAxes,
        ha="right",
        va="bottom",
        fontsize=6.4,
        color=BLACK,
    )
    ax_cal.tick_params(length=2.5, width=0.8, pad=2)
    add_panel_label(ax_roc, "a")
    add_panel_label(ax_cal, "b")
    save_publication_figure(
        fig,
        "fig4_model_evaluation",
        alignment=True,
        axes=[ax_roc, ax_cal],
        panel_ids=["a", "b"],
    )

    results = {
        "data": {
            "rows": int(len(df)),
            "columns_in_source": 79,
            "unique_ids": int(df["id"].nunique()),
            "age_min": float(df["age"].min()),
            "age_max": float(df["age"].max()),
            "age_mean": float(df["age"].mean()),
            "age_sd": float(df["age"].std(ddof=1)),
            "male": int((df["male"] == 1).sum()),
            "female": int((df["male"] == 0).sum()),
        },
        "outcome": {
            "events": event_count,
            "prevalence": prevalence,
            "ci_low": prevalence_ci[0],
            "ci_high": prevalence_ci[1],
            "lab_events": int((df["dm_lab"] == 1).sum()),
            "dx_events": int((df["dm_dx"] == 1).sum()),
            "both_events": diagnosis_overlap,
            "lab_only": lab_only,
            "sex": sex_prevalence,
            "age": prevalence_rows,
        },
        "complete_case": {
            "n": int(len(complete)),
            "events": int(y.sum()),
            "excluded": int(len(df) - len(complete)),
        },
        "baseline": baseline,
        "univariate": univariate,
        "vif": vif,
        "model": {
            "n": int(len(complete)),
            "events": int(y.sum()),
            "terms": main_terms,
            "auc": auc,
            "auc_ci_low": auc_ci[0],
            "auc_ci_high": auc_ci[1],
            "hl_chi2": hl["chi2"],
            "hl_df": hl["df"],
            "hl_p": hl["p"],
            "nagelkerke_r2": r2,
            "threshold": threshold,
        },
        "validation": {
            "seed": 20261104,
            "train_n": int(len(train)),
            "train_events": int(train["dm"].sum()),
            "validation_n": int(len(validation)),
            "validation_events": int(validation["dm"].sum()),
            "train_auc": train_auc,
            "validation_auc": validation_auc,
            "validation_ci_low": validation_ci[0],
            "validation_ci_high": validation_ci[1],
        },
        "sensitivity": sensitivity,
        "column_mapping": mapping,
    }

    with (RESULTS_DIR / "results.json").open("w", encoding="utf-8") as handle:
        json.dump(results, handle, ensure_ascii=False, indent=2)

    pd.DataFrame(baseline).to_csv(RESULTS_DIR / "baseline_table.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(univariate).to_csv(RESULTS_DIR / "univariate_results.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(main_terms).to_csv(RESULTS_DIR / "main_model.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(sensitivity).to_csv(RESULTS_DIR / "sensitivity_results.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(vif).to_csv(RESULTS_DIR / "vif.csv", index=False, encoding="utf-8-sig")

    print(json.dumps({
        "rows": len(df),
        "events": event_count,
        "prevalence": prevalence,
        "complete_n": len(complete),
        "auc": auc,
        "validation_auc": validation_auc,
        "hl_p": hl["p"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
