#!/usr/bin/env python3
"""Sinh manifest tầng trace cho ASCAD v1 fixed key (T06.2 / T07.1).

Dùng:  python3 make_manifest.py ASCAD.h5 [thư_mục_đầu_ra]
Cần:   numpy, h5py. Chỉ ĐỌC ASCAD.h5, không sửa file gốc.

Đầu ra (trong thư mục đầu ra):
  manifest.csv        một dòng cho mỗi trace (60.000 dòng)
  summary_counts.csv  số trace hợp lệ theo (split x nhóm A/B)
  manifest.sha256     hash của manifest.csv và ASCAD.h5
"""
import csv, hashlib, os, sys
import h5py
import numpy as np

BYTE = 2          # chỉ số byte (từ 0) = p[3] trong bài báo
BIT = 0           # LSB; đề xuất ở T08.1, chốt ở T07.1
SEED = 0          # seed chia train/val
VAL_FRAC = 0.2    # 10.000 / 50.000
GROUP_RULE = "g-v0"
SPLIT_RULE = "s-v0"
ROI_LEN = 700
R_OUT_IDX = 15    # masks[15] = r_out (bài báo: mục 16, đánh số từ 1)

def make_sbox():
    # S-box AES tính từ định nghĩa (nghịch đảo GF(2^8) + biến đổi affine)
    def mul(a, b):
        r = 0
        for _ in range(8):
            if b & 1: r ^= a
            hi = a & 0x80
            a = (a << 1) & 0xFF
            if hi: a ^= 0x1B
            b >>= 1
        return r
    inv = [0] * 256
    for x in range(1, 256):
        for y in range(1, 256):
            if mul(x, y) == 1:
                inv[x] = y; break
    box = []
    for x in range(256):
        b = inv[x]; s = b
        for i in range(1, 5):
            s ^= ((b << i) | (b >> (8 - i))) & 0xFF
        box.append(s ^ 0x63)
    return np.array(box, dtype=np.uint8)

SBOX = make_sbox()
assert SBOX[0x00] == 0x63 and SBOX[0x01] == 0x7C and SBOX[0x53] == 0xED

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def main(h5_path, out_dir="."):
    os.makedirs(out_dir, exist_ok=True)
    rows = []
    with h5py.File(h5_path, "r") as f:
        offset = 0
        groups = [("Profiling_traces", 0), ("Attack_traces", None)]
        all_keys = []
        for gname, _ in groups:
            md = f[gname]["metadata"][:]
            all_keys.append(md["key"])
        all_keys = np.concatenate(all_keys, axis=0)
        # khóa phổ biến nhất = khóa chuẩn (chiến dịch fixed key)
        uniq, cnt = np.unique(all_keys, axis=0, return_counts=True)
        ref_key = uniq[np.argmax(cnt)]

        seen = {}
        for gname, _ in groups:
            g = f[gname]
            tr, lab, md = g["traces"], g["labels"][:], g["metadata"][:]
            n = tr.shape[0]
            pt, key, masks = md["plaintext"], md["key"], md["masks"]
            desync = md["desync"].reshape(n, -1)[:, 0]
            v_plain = SBOX[pt[:, BYTE] ^ key[:, BYTE]]
            v_masked = v_plain ^ masks[:, R_OUT_IDX]
            g1 = ((v_masked >> BIT) & 1).astype(np.uint8)
            g2 = ((v_plain >> BIT) & 1).astype(np.uint8)
            for i in range(n):
                t = tr[i]
                reasons = []
                if t.shape[0] != ROI_LEN: reasons.append("sai_so_mau")
                if not np.isfinite(t.astype(np.float64)).all(): reasons.append("nan_inf")
                if t.min() == t.max(): reasons.append("trace_hang")
                if lab[i] != v_plain[i]: reasons.append("nhan_goc_khong_khop")
                if not np.array_equal(key[i], ref_key): reasons.append("khoa_khac")
                if desync[i] != 0: reasons.append("desync_khac_0")
                h = hashlib.sha1(t.tobytes()).digest()
                if h in seen: reasons.append("trung_trace_voi_" + seen[h])
                else: seen[h] = "ascad_fk_%06d" % (offset + i)
                rows.append({
                    "trace_id": "ascad_fk_%06d" % (offset + i),
                    "raw_index": offset + i,
                    "source_group": gname,
                    "source_index": i,
                    "n_samples": t.shape[0],
                    "desync": int(desync[i]),
                    "group_g1": int(g1[i]),
                    "group_g2": int(g2[i]),
                    "split": "",
                    "split_seed": SEED,
                    "session_id": "",
                    "device_id": "atmega8515_01",
                    "qc_flag": "excluded" if reasons else "ok",
                    "qc_reason": ";".join(reasons),
                })
            offset += n

    # split: Attack -> final_test; Profiling -> train/val phân tầng theo group_g1
    rng = np.random.RandomState(SEED)
    prof = [r for r in rows if r["source_group"] == "Profiling_traces"]
    for lbl in (0, 1):
        idx = [r for r in prof if r["group_g1"] == lbl]
        order = rng.permutation(len(idx))
        n_val = int(round(len(idx) * VAL_FRAC))
        for rank, j in enumerate(order):
            idx[j]["split"] = "val" if rank < n_val else "train"
    for r in rows:
        if r["source_group"] == "Attack_traces":
            r["split"] = "final_test"

    cols = list(rows[0].keys())
    mpath = os.path.join(out_dir, "manifest.csv")
    with open(mpath, "w", newline="") as fo:
        w = csv.DictWriter(fo, fieldnames=cols); w.writeheader(); w.writerows(rows)

    # kiểm đếm
    spath = os.path.join(out_dir, "summary_counts.csv")
    lines = [["split", "nhom_A(0)_hop_le", "nhom_B(1)_hop_le", "tong_hop_le", "bi_loai", "tong"]]
    for sp in ("train", "val", "final_test"):
        rs = [r for r in rows if r["split"] == sp]
        ok = [r for r in rs if r["qc_flag"] == "ok"]
        a = sum(1 for r in ok if r["group_g1"] == 0)
        b = sum(1 for r in ok if r["group_g1"] == 1)
        lines.append([sp, a, b, a + b, len(rs) - len(ok), len(rs)])
    with open(spath, "w", newline="") as fo:
        csv.writer(fo).writerows(lines)

    with open(os.path.join(out_dir, "manifest.sha256"), "w") as fo:
        fo.write("%s  manifest.csv\n%s  %s\n" % (sha256_file(mpath), sha256_file(h5_path), os.path.basename(h5_path)))

    print("Khóa chuẩn:", bytes(ref_key).hex())
    for l in lines: print("\t".join(str(x) for x in l))
    ex = {}
    for r in rows:
        for x in r["qc_reason"].split(";"):
            if x: ex[x.split("_voi_")[0]] = ex.get(x.split("_voi_")[0], 0) + 1
    print("Lý do loại:", ex if ex else "không có")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ".")
