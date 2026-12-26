"""Chỉ số Track A theo T07.2 và khoảng tin cậy bootstrap."""
import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score, roc_curve


def best_threshold(y, s):
    """Ngưỡng cho balanced accuracy lớn nhất. Chỉ gọi trên validation."""
    fpr, tpr, thr = roc_curve(y, s)
    return float(thr[(tpr - fpr).argmax()])


def metrics(y, s, threshold):
    pred = s >= threshold
    return {"roc_auc": float(roc_auc_score(y, s)), "pr_auc": float(average_precision_score(y, s)),
            "balanced_accuracy": float((pred[y == 1].mean() + (~pred[y == 0]).mean()) / 2), "threshold": threshold,
            "n": len(y), "positive_rate": float(y.mean())}


def fast_auc(y, s):
    order = np.argsort(s, kind="stable")
    r = np.empty(len(s))
    v = s[order]
    first = np.concatenate([[True], v[1:] != v[:-1]])
    g = np.cumsum(first) - 1
    pos = np.arange(1, len(s) + 1)
    r[order] = (np.bincount(g, pos) / np.bincount(g))[g]
    n1 = y.sum()
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * (len(y) - n1))


def bootstrap(y, scores, n_boot, seed):
    """Lấy mẫu lại trace theo từng lớp. scores: dict tên -> điểm. Trả về AUC của mọi lần, dùng chung chỉ số để so cặp."""
    rng = np.random.default_rng(seed)
    parts = [np.where(y == c)[0] for c in (0, 1)]
    out = {k: np.empty(n_boot) for k in scores}
    for b in range(n_boot):
        i = np.concatenate([rng.choice(p, len(p)) for p in parts])
        for k, s in scores.items():
            out[k][b] = fast_auc(y[i], s[i])
    return out


def ci(a):
    return [float(np.quantile(a, q)) for q in (0.025, 0.975)]
