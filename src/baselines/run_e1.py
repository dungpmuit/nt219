#!/usr/bin/env python3
"""E1: kiểm định Welch từng mẫu trên development, đối chứng G2, G3 và kiểm tra ổn định hai nửa.

Dùng:  python -m src.baselines.run_e1 configs/e1.json experiments/logs/e1
Mọi tham số nằm trong config đã khóa trước khi chạy. Không đọc final test.
"""
import sys
import time
from pathlib import Path

import h5py  # noqa: F401
import numpy as np
from scipy import stats

from src.baselines.welch import balanced, holm, regions, welch
from src.data.dev import check_inputs, load_config, load_dev
from src.plotstyle import AQUA, BLUE, INK, MUTED, ORANGE, plt, save
from src.runlog import env, now, write_csv, write_json


def analyse(X, y, idx, cfg):
    t, df, p = welch(X[idx], y[idx])
    sig, p_adj = holm(p, cfg["alpha"])
    k = int(np.abs(t).argmax())
    return {"t": t, "df": df, "p": p, "p_adj": p_adj, "sig": sig, "summary": {
        "n_A": int((y[idx] == 0).sum()), "n_B": int((y[idx] == 1).sum()), "max_abs_t": float(abs(t[k])),
        "t_at_max": float(t[k]), "sample_at_max": k, "p_adj_min": float(p_adj.min()), "holm_points": int(sig.sum()),
        "holm_regions": regions(sig), "points_abs_t_over_tvla": int((np.abs(t) > cfg["tvla_reference_t"]).sum())}}


def permuted_max_t(X, y, idx, n_perm, rng, alpha):
    """max|t| và số điểm Holm khi xáo nhãn cân bằng, tính theo lô bằng tổng và tổng bình phương."""
    Z = X[idx].astype(np.float64)
    Z -= Z.mean(0)
    S1, S2, n, n1 = Z.sum(0), (Z ** 2).sum(0), len(idx), int(y[idx].sum())
    Zf, Z2f = Z.astype(np.float32), (Z ** 2).astype(np.float32)
    maxt, hits, first = np.empty(n_perm), np.empty(n_perm, int), None
    for s in range(0, n_perm, 50):
        L = np.stack([rng.permutation(y[idx]) for _ in range(min(50, n_perm - s))]).astype(np.float32)
        b1, b2 = (L @ Zf).astype(np.float64), (L @ Z2f).astype(np.float64)
        n0 = n - n1
        mb, ma = b1 / n1, (S1 - b1) / n0
        vb, va = (b2 / n1 - mb ** 2) / (n1 - 1), ((S2 - b2) / n0 - ma ** 2) / (n0 - 1)
        t = (mb - ma) / np.sqrt(va + vb)
        df = (va + vb) ** 2 / (va ** 2 / (n0 - 1) + vb ** 2 / (n1 - 1))
        p = 2 * stats.t.sf(np.abs(t), df)
        maxt[s:s + len(L)] = np.abs(t).max(1)
        hits[s:s + len(L)] = [holm(q, alpha)[0].sum() for q in p]
        if first is None:
            first = t[0]
    return maxt, hits, first


def main(cfg_path, out):
    out = Path(out)
    started, t0 = now(), time.time()
    cfg, cfg_sha = load_config(cfg_path)
    check_inputs(cfg)
    d = load_dev(cfg)
    X, split, g1, g2 = d["X"], d["split"], d["g1"], d["g2"]
    rng = np.random.default_rng(cfg["seed"])
    idx = balanced(g1, split, rng)
    idx2 = balanced(g2, split, rng)
    write_csv(out / "e1_ids_G1.csv", ["trace_id", "split", "group"], [[d["trace_id"][i], split[i], "AB"[g1[i]]] for i in idx])

    R = {"G1": analyse(X, g1, idx, cfg), "G2": analyse(X, g2, idx2, cfg)}
    for s in ("train", "val"):
        R[f"G1_{s}"] = analyse(X, g1, idx[split[idx] == s], cfg)
    maxt, hits, t_perm = permuted_max_t(X, g1, idx, cfg["permutations"], rng, cfg["alpha"])
    exceed = int((hits > 0).sum())

    growth = []
    for name, y, pool in (("G1", g1, idx), ("G2", g2, idx2), ("G3", rng.permutation(g1), None)):
        pool = balanced(y, split, rng) if pool is None else pool
        order = {c: rng.permutation(pool[y[pool] == c]) for c in (0, 1)}  # các mức ngân sách lồng nhau
        for n in cfg["growth_per_group"] + [len(order[0])]:
            s = analyse(X, y, np.sort(np.concatenate([order[0][:n], order[1][:n]])), cfg)["summary"]
            growth.append([name, n, round(s["max_abs_t"], 4), s["sample_at_max"], s["holm_points"], s["points_abs_t_over_tvla"]])
    write_csv(out / "e1_theo_ngan_sach.csv", ["nhom", "trace_moi_nhom", "max_abs_t", "mau", "diem_holm", "diem_vuot_4_5"], growth)

    # Hai nửa rời nhau, chia theo từng tập và từng nhóm để cùng ngân sách
    parts = {"random": np.zeros(len(X), int) - 1, "index": np.zeros(len(X), int) - 1}
    for s in ("train", "val"):
        for c in (0, 1):
            q = idx[(split[idx] == s) & (g1[idx] == c)]
            h = len(q) // 2
            shuffled = rng.permutation(q)
            parts["random"][shuffled[:h]], parts["random"][shuffled[h:2 * h]] = 0, 1
            parts["index"][q[:h]], parts["index"][q[-h:]] = 0, 1
    H, stab = {}, {}
    for kind, part in parts.items():
        a, b = np.where(part == 0)[0], np.where(part == 1)[0]
        assert not np.intersect1d(a, b).size and len(a) == len(b)
        ra, rb = analyse(X, g1, a, cfg), analyse(X, g1, b, cfg)
        H[kind] = (ra, rb)
        both, either = ra["sig"] & rb["sig"], ra["sig"] | rb["sig"]
        diff = (ra["t"] - rb["t"]) / np.sqrt(2)
        stab[kind] = {"half_1": ra["summary"], "half_2": rb["summary"], "overlap": 0, "holm_points_both": int(both.sum()),
                      "holm_regions_both": regions(both), "holm_points_either": int(either.sum()),
                      "jaccard": float(both.sum() / max(1, either.sum())), "corr_of_t": float(np.corrcoef(ra["t"], rb["t"])[0, 1]),
                      "same_sign_where_both": bool((np.sign(ra["t"][both]) == np.sign(rb["t"][both])).all()),
                      "max_abs_z_of_difference": float(np.abs(diff).max()),
                      "difference_holm_points": int(holm(2 * stats.norm.sf(np.abs(diff)), cfg["alpha"])[0].sum())}
    used = np.where(parts["random"] >= 0)[0]
    write_csv(out / "e1_ids_hai_nua.csv", ["trace_id", "split", "group", "nua_ngau_nhien", "nua_theo_chi_so"],
              [[d["trace_id"][i], split[i], "AB"[g1[i]], parts["random"][i] + 1, parts["index"][i] + 1]
               for i in np.where((parts["random"] >= 0) | (parts["index"] >= 0))[0]])

    r = R["G1"]
    write_csv(out / "e1_tung_mau.csv",
              ["mau", "mau_raw", "t_G1", "df_G1", "p_G1", "p_holm_G1", "dat_holm_G1", "t_G2", "p_holm_G2", "dat_holm_G2", "t_G3_mot_lan_xao",
               "t_nua_ngau_nhien_1", "t_nua_ngau_nhien_2", "t_nua_chi_so_1", "t_nua_chi_so_2"],
              [[i, 45400 + i, f"{r['t'][i]:.6f}", f"{r['df'][i]:.1f}", f"{r['p'][i]:.6e}", f"{r['p_adj'][i]:.6e}", int(r["sig"][i]),
                f"{R['G2']['t'][i]:.6f}", f"{R['G2']['p_adj'][i]:.6e}", int(R["G2"]["sig"][i]), f"{t_perm[i]:.6f}",
                *(f"{H[k][j]['t'][i]:.6f}" for k in ("random", "index") for j in (0, 1))] for i in range(len(r["t"]))])
    write_csv(out / "e1_g3_xao_nhan.csv", ["lan", "max_abs_t", "diem_holm"], [[i, f"{m:.6f}", h] for i, (m, h) in enumerate(zip(maxt, hits))])

    write_json(out / "e1_log.json", {
        "run_id": cfg["id"], "started_at": started, "seconds": round(time.time() - t0, 1),
        "command": f"python -m src.baselines.run_e1 {cfg_path} {out}", "config": str(cfg_path), "config_sha256": cfg_sha,
        "seed": cfg["seed"], "traces_read": len(X), "final_test_read": False,
        "results": {k: v["summary"] for k, v in R.items()},
        "G3": {"permutations": cfg["permutations"], "runs_with_any_holm_point": exceed, "rate": exceed / cfg["permutations"],
               "max_abs_t_median": float(np.median(maxt)), "max_abs_t_q95": float(np.quantile(maxt, .95)), "max_abs_t_max": float(maxt.max()),
               "runs_over_tvla": int((maxt > cfg["tvla_reference_t"]).sum())},
        "stability": stab, "traces_in_halves": int(len(used)), "environment": env()})

    x = np.arange(len(r["t"]))
    fig, ax = plt.subplots(3, 1, figsize=(7.2, 6.4), sharex=True, gridspec_kw={"height_ratios": [2, 1, 1]})
    q95 = np.quantile(maxt, .95)
    for a, t, c, name in zip(ax, (r["t"], R["G2"]["t"], t_perm), (BLUE, ORANGE, AQUA),
                             ("G1, bit 0 của giá trị đã mask", "G2, cùng bit khi chưa mask", "G3, nhãn G1 xáo ngẫu nhiên (một lần xáo)")):
        a.plot(x, t, color=c, lw=1.1)
        for s in (-1, 1):
            a.axhline(s * cfg["tvla_reference_t"], color=MUTED, lw=0.8, ls="--")
        a.set(title=name, ylabel="t (B − A)")
    ax[1].set_ylim(-8, 8), ax[2].set_ylim(-8, 8)
    ax[2].set(xlabel="Mẫu trong ROI, đường đứt là mốc tham khảo |t| = 4,5", xlim=(0, 699))
    save(fig, out / "hinh1_t_theo_mau.png")

    fig, ax = plt.subplots(2, 1, figsize=(7.2, 5), sharex=True)
    for a, kind, title in zip(ax, ("random", "index"), ("Hai nửa ngẫu nhiên", "Hai nửa theo chỉ số trace")):
        a.plot(x, H[kind][0]["t"], color=BLUE, lw=1.1, label="Nửa 1")
        a.plot(x, H[kind][1]["t"], color=ORANGE, lw=1.1, ls="--", label="Nửa 2")
        for s in (-1, 1):
            a.axhline(s * cfg["tvla_reference_t"], color=MUTED, lw=0.8, ls="--")
        a.set(title=title, ylabel="t (B − A)", xlim=(0, 699))
        a.legend(ncol=2, loc="lower right", fontsize=8)
    ax[1].set_xlabel("Mẫu trong ROI")
    save(fig, out / "hinh2_on_dinh.png")

    fig, ax = plt.subplots(figsize=(6, 3.4))
    for name, c, mk in (("G1", BLUE, "o"), ("G2", ORANGE, "s"), ("G3", AQUA, "^")):
        g = [(v[1], v[2]) for v in growth if v[0] == name]
        ax.plot(*zip(*g), color=c, marker=mk, ms=5, label=name)
    ax.axhline(cfg["tvla_reference_t"], color=MUTED, lw=0.8, ls="--")
    ax.set(xscale="log", yscale="log", xlabel="Số trace mỗi nhóm", ylabel="max |t| trên 700 mẫu", title="max |t| theo ngân sách trace")
    ax.set_xticks([250, 1000, 5000, 25000], ["250", "1.000", "5.000", "25.000"])
    ax.set_yticks([2, 4.5, 10, 20, 50], ["2", "4,5", "10", "20", "50"])
    ax.minorticks_off()
    ax.legend()
    save(fig, out / "hinh3_ngan_sach.png")

    fig, ax = plt.subplots(figsize=(6, 3))
    ax.hist(maxt, bins=30, color=AQUA, edgecolor="white", lw=1)
    ax.axvline(q95, color=INK, lw=1, ls="--")
    ax.text(q95 + .03, ax.get_ylim()[1] * .9, f"phân vị 95%: {q95:.2f}".replace(".", ","), color=INK, fontsize=8)
    ax.set(xlabel="max |t| của một lần xáo nhãn", ylabel="Số lần", title=f"G3, {cfg['permutations']} lần xáo nhãn")
    save(fig, out / "hinh4_g3.png")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
