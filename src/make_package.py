#!/usr/bin/env python3
"""T39.1: sinh lại bảng, hình từ log validation và final test, đối chiếu với bản đã commit và ghi SHA-256.

Dùng:  python -m src.make_package
Chạy trong một bản sao tạm của experiments/logs nên không ghi đè log gốc. Không đọc dữ liệu hay tệp trace; phần final chỉ dùng điểm đã lưu trong log.
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.data.dev import ROOT, sha256
from src.evaluate import fast_auc

# Chỉ các tệp xác định; chi_phi.csv chứa thời gian đo nên mỗi lần một khác.
CHECK = ["ml/so_sanh.csv", "ml/so_sanh_cap.csv", "e3/t29.1_auc.csv", "e3/t29.1_pairs.csv"]


def check_final(logs):
    """Tính lại ROC-AUC trung bình của T36, T33.2 và T34 từ điểm đã lưu."""
    z = np.load(logs / "final/scores.npz")

    def mean_auc(pattern):
        return round(float(np.mean([fast_auc(z["y"], z[k]) for k in z.files if re.fullmatch(pattern, k)])), 4)

    for name, pattern in (("t36_tong_hop.csv", "{0}_seed\\d"), ("e5a_nhieu.csv", "nhieu_k{0}_ns\\d_{1}_seed\\d"),
                          ("e5b_desync.csv", "desync{0}_{1}_seed\\d")):
        for line in (logs / "final" / name).read_text(encoding="utf-8").splitlines()[1:]:
            cells = line.split(",")
            key, auc = (cells[:1], cells[1]) if name == "t36_tong_hop.csv" else (cells[:2], cells[2])
            if mean_auc(pattern.format(*key)) != float(auc):
                return False
    return True


def plot_final(logs, out):
    """Vẽ lại hình độ bền trên final test từ hai bảng CSV."""
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 3), sharey=True)
    for a, name, xl in ((ax[0], "e5a_nhieu.csv", "Mức nhiễu k (lần độ lệch chuẩn)"), (ax[1], "e5b_desync.csv", "Desync tối đa D (mẫu)")):
        rows = [r.split(",") for r in (logs / "final" / name).read_text(encoding="utf-8").splitlines()[1:]]
        for m, label, mk in (("logreg", "Logistic Regression", "s"), ("mlp", "MLP nông", "^"), ("cnn_head", "1D-CNN E3", "o")):
            v = np.array([[float(r[0]), *map(float, r[2:5])] for r in rows if r[1] == m])
            a.errorbar(v[:, 0], v[:, 1], yerr=[v[:, 1] - v[:, 2], v[:, 3] - v[:, 1]], marker=mk, ms=5, lw=1.4, label=label)
        a.axhline(0.5, color="gray", lw=0.8, ls="--")
        a.set_xlabel(xl)
    ax[0].set_ylabel("ROC-AUC final test")
    ax[1].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out / "hinh3_do_ben_final.png", dpi=200)


def main():
    # Giữ đầu ra UTF-8 trên Windows để các nhãn tiếng Việt không phụ thuộc
    # vào code page của terminal (đặc biệt CP1258 không mã hóa được một số ký tự).
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    logs, out = ROOT / "experiments/logs", ROOT / "report/T39.1"
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp) / "logs"
        shutil.copytree(logs, t)
        for cmd in (["src.compare", "configs/ml_v1.json", str(t / "ml")], ["src.make_t29_1", str(t / "ml"), str(t / "e3")]):
            subprocess.run([sys.executable, "-m", *cmd], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
        bad = [f for f in CHECK if (t / f).read_text(encoding="utf-8").splitlines() != (logs / f).read_text(encoding="utf-8").splitlines()]
        out.mkdir(parents=True, exist_ok=True)
        for f in ("hinh1_so_sanh.png", "hinh2_duong_hoc.png"):
            shutil.copy(t / "ml" / f, out / f)
    for f in CHECK:
        print(f, "KHÁC" if f in bad else "khớp")
    ok = check_final(logs)
    if not ok:
        bad.append("final")
    print("final/t36, e5a, e5b", "khớp" if ok else "KHÁC")
    plot_final(logs, out)
    files = subprocess.run(["git", "ls-files", "-z", "experiments/logs", "configs", "data/manifests"], cwd=ROOT,
                           check=True, capture_output=True).stdout.decode().split("\0")
    (out / "SHA256SUMS").write_text("".join(f"{sha256(ROOT / f)}  {f}\n" for f in files if f), encoding="utf-8", newline="\n")
    print(sum(map(bool, files)), "tệp trong SHA256SUMS")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
