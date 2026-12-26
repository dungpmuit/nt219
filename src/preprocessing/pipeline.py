"""Pipeline tiền xử lý. Tham số chỉ được tính trên train (fit), sau đó áp dụng nguyên trạng cho tập khác."""
import hashlib

import numpy as np


class Pipeline:
    """Các bước: scale, zscore, trace_zscore, smooth_K, mean_pool_K, crop_A_B, align_L."""

    def __init__(self, steps):
        self.steps, self.params = list(steps), {}

    def _run(self, X, fit):
        X = X.astype(np.float32)
        for i, step in enumerate(self.steps):
            name, *args = step.rsplit("_", 2) if step.startswith("crop") else step.rsplit("_", 1) if step[-1].isdigit() else [step]
            args = [int(a) for a in args]
            if name == "scale":
                X = X / 128
            elif name == "zscore":
                if fit:
                    self.params[i] = (X.mean(0), X.std(0))
                X = (X - self.params[i][0]) / self.params[i][1]
            elif name == "trace_zscore":
                X = (X - X.mean(1, keepdims=True)) / X.std(1, keepdims=True)
            elif name == "smooth":
                c = np.cumsum(np.pad(X, ((0, 0), (1, 0))), 1, dtype=np.float64)
                X = ((c[:, args[0]:] - c[:, :-args[0]]) / args[0]).astype(np.float32)
            elif name == "mean_pool":
                n = X.shape[1] // args[0] * args[0]
                X = X[:, :n].reshape(len(X), -1, args[0]).mean(2)
            elif name == "crop":
                X = X[:, args[0]:args[1]]
            elif name == "align":
                if fit:
                    self.params[i] = (self._reference(X, args[0]),)
                X = align(X, self.params[i][0], args[0])
            else:
                raise ValueError(step)
        return X

    @staticmethod
    def _reference(X, max_lag, rounds=5):
        """Trace tham chiếu: bắt đầu từ trace đầu của train rồi lấy trung bình các trace đã căn, lặp vài vòng."""
        ref = X[0]
        for _ in range(rounds):
            ref = align(X[:5000], ref, max_lag).mean(0)
        return ref

    def fit_transform(self, X):
        return self._run(X, True)

    def transform(self, X):
        return self._run(X, False)

    def sha256(self):
        h = hashlib.sha256(repr(self.steps).encode())
        for k in sorted(self.params):
            for a in self.params[k]:
                h.update(np.ascontiguousarray(a).tobytes())
        return h.hexdigest()


def lags(X, ref, max_lag):
    """Số mẫu cần dịch của từng trace để hệ số tương quan với ref lớn nhất (|lag| <= max_lag)."""
    n = X.shape[1]
    core = slice(max_lag, n - max_lag)
    m, r = n - 2 * max_lag, ref[core] - ref[core].mean()
    Z = X - X.mean(1, keepdims=True)
    cc = np.fft.irfft(np.fft.rfft(Z, 2 * n) * np.conj(np.fft.rfft(r, 2 * n)), 2 * n)[:, :2 * max_lag + 1]
    c1, c2 = (np.cumsum(np.pad(v, ((0, 0), (1, 0))), 1, dtype=np.float64) for v in (Z, Z ** 2))
    energy = (c2[:, m:] - c2[:, :-m]) - (c1[:, m:] - c1[:, :-m]) ** 2 / m
    return (cc / np.sqrt(energy)).argmax(1) - max_lag


def align(X, ref, max_lag):
    """Dịch từng trace về vị trí khớp ref nhất. Biên lặp giá trị cuối."""
    n = X.shape[1]
    return np.take_along_axis(X, np.clip(np.arange(n)[None] + lags(X, ref, max_lag)[:, None], 0, n - 1), 1)


def align_zscore(X, mean, std, max_lag):
    """Căn chỉnh theo trace trung bình của train rồi z-score. Mẫu thiếu ở biên được đặt bằng 0 (mức trung bình của train)."""
    n = X.shape[1]
    X = X.astype(np.float32)
    idx = np.arange(n)[None] + lags(X, mean, max_lag)[:, None]
    Z = (np.take_along_axis(X, np.clip(idx, 0, n - 1), 1) - mean) / std
    Z[(idx < 0) | (idx >= n)] = 0
    return Z
