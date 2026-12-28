"""T21.1: AUC validation theo từng epoch khi CNN học nhãn xáo, để đo mức lệch do chọn epoch tốt nhất.

Dùng:  python -m src.qc.check_perm_epochs configs/ml_v1.json
Cần experiments/logs/ml/cnn_head.json từ src.run_ml.
"""
import json
import sys

import numpy as np

from src.data.dev import load_config
from src.preprocessing.pipeline import Pipeline
from src.train import fit, load_split


def main(cfg_path):
    cfg, _ = load_config(cfg_path)
    d = load_split(cfg)
    pipe = Pipeline(cfg["default_preprocessing"])
    Xtr, Xva = pipe.fit_transform(d["X"][d["tr"]]), pipe.transform(d["X"][d["va"]])
    ytr, yva = d["g1"][d["tr"]], d["g1"][d["va"]]
    with open("experiments/logs/ml/cnn_head.json", encoding="utf-8") as f:
        params = json.load(f)["chosen"]
    # Lặp đúng thứ tự xáo của src.run_checks: các lần của logreg đi trước
    rng = np.random.default_rng(0)
    for _ in range(cfg["permutation"]["logreg"]):
        rng.permutation(ytr), rng.permutation(yva)
    for seed in cfg["permutation"]["cnn_seeds"]:
        a, b = rng.permutation(ytr), rng.permutation(yva)
        h = [x[2] for x in fit("cnn_head", params, cfg, Xtr, a, Xva, b, seed)[1]["history"]]
        print(f"seed {seed}: {len(h)} epoch, tốt nhất {max(h):.4f}, cuối {h[-1]:.4f}, trung bình {np.mean(h):.4f}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
