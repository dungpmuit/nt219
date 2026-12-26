"""Kiểm định t của Welch tại từng mẫu và hiệu chỉnh Holm."""
import numpy as np
from scipy import stats


def welch(X, y):
    """t (B trừ A), bậc tự do và p hai phía tại từng cột của X. y nhận 0 (A) hoặc 1 (B)."""
    a, b = X[y == 0].astype(np.float64), X[y == 1].astype(np.float64)
    va, vb = a.var(0, ddof=1) / len(a), b.var(0, ddof=1) / len(b)
    t = (b.mean(0) - a.mean(0)) / np.sqrt(va + vb)
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    return t, df, 2 * stats.t.sf(np.abs(t), df)


def holm(p, alpha):
    """Mặt nạ các giả thuyết bị bác bỏ theo Holm và p đã hiệu chỉnh."""
    m = len(p)
    order = np.argsort(p, kind="stable")
    adj = np.minimum(1, np.maximum.accumulate(p[order] * (m - np.arange(m))))
    p_adj = np.empty(m)
    p_adj[order] = adj
    return p_adj <= alpha, p_adj


def regions(mask):
    """Các đoạn liên tiếp [đầu, cuối] mà mask đúng."""
    d = np.diff(np.concatenate([[0], mask.astype(int), [0]]))
    return [[int(s), int(e - 1)] for s, e in zip(np.where(d == 1)[0], np.where(d == -1)[0])]


def balanced(y, groups, rng, n_per_group=None):
    """Chỉ số cân bằng A/B. Mặc định lấy tối đa trong từng tập con của `groups`."""
    keep = []
    for g in np.unique(groups):
        parts = [np.where((groups == g) & (y == c))[0] for c in (0, 1)]
        n = min(map(len, parts))
        keep += [rng.permutation(q)[:n] for q in parts]
    idx = np.sort(np.concatenate(keep))
    if n_per_group is not None:
        idx = np.sort(np.concatenate([rng.permutation(idx[y[idx] == c])[:n_per_group] for c in (0, 1)]))
    return idx
