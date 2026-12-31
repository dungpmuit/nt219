#!/usr/bin/env python3
"""T39.1 (bản trên validation): sinh lại bảng, hình từ log, đối chiếu với bản đã commit và ghi SHA-256.

Dùng:  python -m src.make_package
Chạy trong một bản sao tạm của experiments/logs nên không ghi đè log gốc. Không đọc dữ liệu hay final test.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

from src.data.dev import ROOT, sha256
from src.evaluate import fast_auc

# Chỉ các tệp xác định; chi_phi.csv chứa thời gian đo nên mỗi lần một khác.
CHECK = ["ml/so_sanh.csv", "ml/so_sanh_cap.csv", "e3/t29.1_auc.csv", "e3/t29.1_pairs.csv"]


def check_final(logs):
    """Tính lại ROC-AUC trung bình seed của T36 từ điểm đã lưu."""
    z = np.load(logs / "final/scores.npz")
    for line in (logs / "final/t36_tong_hop.csv").read_text(encoding="utf-8").splitlines()[1:]:
        m, auc = line.split(",")[:2]
        got = np.mean([fast_auc(z["y"], z[f"{m}_seed{s}"]) for s in range(3)])
        if round(float(got), 4) != float(auc):
            return False
    return True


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
    if not check_final(logs):
        bad.append("final/t36_tong_hop.csv")
    print("final/t36_tong_hop.csv", "KHÁC" if "final/t36_tong_hop.csv" in bad else "khớp")
    files = subprocess.run(["git", "ls-files", "-z", "experiments/logs", "configs", "data/manifests"], cwd=ROOT,
                           check=True, capture_output=True).stdout.decode().split("\0")
    (out / "SHA256SUMS").write_text("".join(f"{sha256(ROOT / f)}  {f}\n" for f in files if f), encoding="utf-8", newline="\n")
    print(sum(map(bool, files)), "tệp trong SHA256SUMS")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
