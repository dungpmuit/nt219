"""Huấn luyện một mô hình trên train, dùng validation để dừng sớm hoặc chọn cấu hình. Không mở final test."""
import copy
try:
    import resource  # chỉ có trên Linux/macOS
except ImportError:
    resource = None
import time

import numpy as np
import torch
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression

from src.baselines.welch import balanced
from src.data.dev import load_dev
from src.evaluate import fast_auc
from src.models import nets


def load_split(cfg, desync=None):
    """Tập cân bằng A/B như E1: 19.985 trace mỗi nhóm cho train, 4.996 cho validation."""
    d = load_dev({**cfg, **(cfg["desync"][desync] if desync else {})})
    idx = balanced(d["g1"], d["split"], np.random.default_rng(cfg["budget_seed"]))
    tr, va = (idx[d["split"][idx] == s] for s in ("train", "val"))
    assert not np.intersect1d(tr, va).size
    return {"X": d["X"], "g1": d["g1"], "g2": d["g2"], "trace_id": d["trace_id"], "tr": tr, "va": va}


def _torch_scores(model, X):
    model.eval()
    with torch.inference_mode():
        return torch.cat([model(b) for b in torch.from_numpy(X).split(2048)]).numpy().astype(np.float64)


def fit(name, params, cfg, Xtr, ytr, Xva, yva, seed):
    """Trả về (hàm chấm điểm, thông tin huấn luyện, trạng thái để lưu)."""
    t0 = time.time()
    if name == "logreg":
        try:
            m = LogisticRegression(alpha=1 / params["C"], max_iter=3000, random_state=seed)
        except TypeError:  # sklearn < 1.10 chi co C, voi C = 1/alpha
            m = LogisticRegression(C=params["C"], max_iter=3000, random_state=seed)
        m = m.fit(Xtr, ytr)
        info = {"iterations": int(m.n_iter_[0]), "converged": bool(m.n_iter_[0] < 3000), "parameters": int(m.coef_.size + 1)}
        score, state = m.decision_function, {"coef": m.coef_[0], "intercept": m.intercept_}
    elif name == "rf":
        m = RandomForestClassifier(**cfg["rf"], **params, n_jobs=-1, random_state=seed).fit(Xtr, ytr)
        info = {"parameters": int(sum(t.tree_.node_count for t in m.estimators_))}
        score, state = (lambda X: m.predict_proba(X)[:, 1]), None
    else:
        c = cfg["neural"]
        torch.manual_seed(seed)
        rng = np.random.default_rng(seed)
        width = params["hidden"] if name == "mlp" else params["filters"]
        model = getattr(nets, name)(Xtr.shape[1], width, c["dropout"])
        opt = torch.optim.AdamW(model.parameters(), lr=params["lr"], weight_decay=params["weight_decay"])
        loss_fn = torch.nn.BCEWithLogitsLoss()
        Xt, yt = torch.from_numpy(Xtr), torch.from_numpy(ytr.astype(np.float32))
        best, history = (-1, -1, None), []
        for epoch in range(c["max_epochs"]):
            model.train()
            total = 0.0
            for b in torch.from_numpy(rng.permutation(len(Xt))).split(c["batch_size"]):
                opt.zero_grad(set_to_none=True)
                loss = loss_fn(model(Xt[b]), yt[b])
                loss.backward()
                opt.step()
                total += loss.item() * len(b)
            auc = fast_auc(yva, _torch_scores(model, Xva))
            history.append([epoch, total / len(Xt), float(auc)])
            if auc > best[0]:
                best = (auc, epoch, copy.deepcopy(model.state_dict()))
            elif epoch - best[1] >= c["patience"]:
                break
        model.load_state_dict(best[2])
        info = {"parameters": nets.count(model), "best_epoch": best[1], "epochs_run": len(history), "history": history}
        score, state = (lambda X: _torch_scores(model, X)), best[2]
    info["train_seconds"] = round(time.time() - t0, 1)
    t1 = time.time()
    score(Xva)
    info["inference_us_per_trace"] = round((time.time() - t1) / len(Xva) * 1e6, 2)
    info["peak_rss_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024) if resource else None
    return score, info, state
