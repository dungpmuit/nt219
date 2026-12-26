"""Khoa va kiem tra split s-v0 cua manifest ASCAD (T18.2).

Dung:
  python verify_split.py <manifest.csv> <split_s-v0.csv> <split_s-v0_dev.csv> <log.json>

Kiem tra:
  1. SHA-256 manifest.csv khop gia tri da ban giao.
  2. 60.000 trace_id duy nhat, raw_index phu du 0-59.999, qc_flag = ok.
  3. split_s-v0.csv khop cot split cua manifest, moi ID dung mot lan.
  4. train 40.000, val 10.000, final_test 10.000; ba tap khong giao nhau.
  5. final_test dung bang Attack_traces; train, val chi co Profiling_traces.
  6. Dung lai phep chia tu quy tac s-v0 (seed 0) va doi chieu tung trace.
  7. Hash danh sach ID moi tap (trace_id sap tang dan, noi bang xuong dong LF,
     khong co dong trong cuoi).
  8. split_s-v0_dev.csv (danh sach dung cho tuan 4) dung bang train + val,
     khong chua ID nao cua final_test.
Thoat 0 khi dat het, 1 khi co loi.
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

EXPECTED_MANIFEST_SHA256 = "6da2e0ee7269fe9122c2156fa922eca009b696293f5393615de2b7e0d4adcd76"
SEED = 0
VAL_FRAC = 0.2
EXPECT = {"train": 40000, "val": 10000, "final_test": 10000}


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def main(manifest_path, split_path, dev_path, log_path):
    checks, errors = {}, []

    def check(name, ok, detail=""):
        checks[name] = {"pass": bool(ok), "detail": detail}
        if not ok:
            errors.append(f"{name}: {detail}")

    raw = Path(manifest_path).read_bytes()
    msha = sha256_bytes(raw)
    check("manifest_sha256", msha == EXPECTED_MANIFEST_SHA256, msha)

    rows = list(csv.DictReader(open(manifest_path, newline="")))
    ids = [r["trace_id"] for r in rows]
    check("rows_60000", len(rows) == 60000, str(len(rows)))
    check("trace_id_unique", len(set(ids)) == 60000, f"{len(set(ids))} ID khac nhau")
    check("raw_index_full", sorted(int(r["raw_index"]) for r in rows) == list(range(60000)))
    check("qc_all_ok", all(r["qc_flag"] == "ok" for r in rows))

    sp_rows = list(csv.DictReader(open(split_path, newline="")))
    sp = {r["trace_id"]: r["split"] for r in sp_rows}
    check("split_file_rows", len(sp_rows) == 60000 and len(sp) == 60000,
          f"{len(sp_rows)} dong, {len(sp)} ID")
    check("split_file_matches_manifest",
          all(sp.get(r["trace_id"]) == r["split"] for r in rows))

    sets = {k: {r["trace_id"] for r in rows if r["split"] == k} for k in EXPECT}
    check("split_sizes", all(len(sets[k]) == n for k, n in EXPECT.items()),
          {k: len(v) for k, v in sets.items()})
    check("sets_disjoint",
          not (sets["train"] & sets["val"] or sets["train"] & sets["final_test"]
               or sets["val"] & sets["final_test"]))
    check("sets_cover_all", sets["train"] | sets["val"] | sets["final_test"] == set(ids))

    src = {r["trace_id"]: r["source_group"] for r in rows}
    check("final_test_is_attack",
          all(src[i] == "Attack_traces" for i in sets["final_test"])
          and sum(1 for r in rows if r["source_group"] == "Attack_traces") == len(sets["final_test"]))
    check("train_val_only_profiling",
          all(src[i] == "Profiling_traces" for i in sets["train"] | sets["val"]))

    dev_rows = list(csv.DictReader(open(dev_path, newline="")))
    dev = {r["trace_id"]: r["split"] for r in dev_rows}
    check("dev_file_is_train_val",
          len(dev_rows) == 50000 and set(dev) == sets["train"] | sets["val"]
          and all(sp.get(i) == s for i, s in dev.items()), f"{len(dev_rows)} dong")
    leak = len(set(dev) & sets["final_test"])
    check("dev_file_no_final_test", leak == 0, f"{leak} ID final_test")

    # Dung lai phep chia s-v0: tren trace Profiling theo thu tu dong, G1 = 0 roi G1 = 1,
    # cung mot RandomState(0), round(0.2 * so trace cua nhom) trace dau la val.
    prof = [r for r in rows if r["source_group"] == "Profiling_traces"]
    rng = np.random.RandomState(SEED)
    pred = {}
    for lbl in ("0", "1"):
        grp = [r for r in prof if r["group_g1"] == lbl]
        order = rng.permutation(len(grp))
        n_val = int(round(len(grp) * VAL_FRAC))
        for rank, j in enumerate(order):
            pred[grp[j]["trace_id"]] = "val" if rank < n_val else "train"
    mism = sum(1 for r in prof if pred[r["trace_id"]] != r["split"])
    check("rebuild_rule_s-v0", mism == 0, f"{mism}/{len(prof)} trace lech")
    check("split_seed_column", {r["split_seed"] for r in rows} == {str(SEED)})

    hashes, counts = {}, {}
    for k in EXPECT:
        lst = sorted(sets[k])
        hashes[k] = sha256_bytes("\n".join(lst).encode())
        grp = [r for r in rows if r["split"] == k]
        counts[k] = {"A_g1_0": sum(r["group_g1"] == "0" for r in grp),
                     "B_g1_1": sum(r["group_g1"] == "1" for r in grp), "total": len(grp)}

    log = {
        "status": "pass" if not errors else "fail",
        "rule": "s-v0",
        "seed": SEED,
        "manifest_sha256": msha,
        "split_file_sha256": sha256_bytes(Path(split_path).read_bytes()),
        "dev_file_sha256": sha256_bytes(Path(dev_path).read_bytes()),
        "script_sha256": sha256_bytes(Path(__file__).read_bytes()),
        "python_version": sys.version.split()[0],
        "numpy_version": np.__version__,
        "id_list_sha256": hashes,
        "counts": counts,
        "checks": checks,
        "errors": errors,
    }
    Path(log_path).write_text(json.dumps(log, indent=2, ensure_ascii=True, default=str) + "\n",
                              encoding="utf-8")
    for n, c in checks.items():
        print(("PASS " if c["pass"] else "FAIL ") + n)
    print("TONG:", log["status"].upper())
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:5]))
