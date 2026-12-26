"""Chay known-answer test (KAT) cho AES-128 (ma hoa, che do ECB).

Dung: python test_aes_kat.py <thu_muc_chua_ECB*128.rsp> <file_log.json>

AES o day duoc dung lai tu dinh nghia (S-box tinh tu nghich dao GF(2^8) +
bien doi affine, cung cach tinh voi make_manifest.py), khong phai ban
firmware ATMega8515 cua ASCAD.
"""
import hashlib
import json
import sys
from pathlib import Path

RCON = [0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1B, 0x36]


def xtime(a):
    a <<= 1
    return (a ^ 0x11B) & 0xFF if a & 0x100 else a


def gmul(a, b):
    r = 0
    while b:
        if b & 1:
            r ^= a
        a = xtime(a)
        b >>= 1
    return r


def make_sbox():
    inv = [0] * 256
    for x in range(1, 256):
        for y in range(1, 256):
            if gmul(x, y) == 1:
                inv[x] = y
                break
    box = []
    for x in range(256):
        b = inv[x]
        s = b
        for i in range(1, 5):
            s ^= ((b << i) | (b >> (8 - i))) & 0xFF
        box.append(s ^ 0x63)
    return box


SBOX = make_sbox()
assert SBOX[0x00] == 0x63 and SBOX[0x01] == 0x7C and SBOX[0x53] == 0xED


def expand_key(key):
    w = [list(key[4 * i:4 * i + 4]) for i in range(4)]
    for i in range(4, 44):
        t = list(w[i - 1])
        if i % 4 == 0:
            t = t[1:] + t[:1]
            t = [SBOX[b] for b in t]
            t[0] ^= RCON[i // 4 - 1]
        w.append([w[i - 4][j] ^ t[j] for j in range(4)])
    return [sum(w[4 * r:4 * r + 4], []) for r in range(11)]


def encrypt_block(key, pt):
    rk = expand_key(key)
    s = [pt[i] ^ rk[0][i] for i in range(16)]
    for rnd in range(1, 11):
        s = [SBOX[b] for b in s]
        # ShiftRows (state theo cot: chi so = 4*cot + hang)
        s = [s[(4 * ((c + r) % 4)) + r] for c in range(4) for r in range(4)]
        if rnd != 10:
            out = []
            for c in range(4):
                a = s[4 * c:4 * c + 4]
                out += [
                    gmul(a[0], 2) ^ gmul(a[1], 3) ^ a[2] ^ a[3],
                    a[0] ^ gmul(a[1], 2) ^ gmul(a[2], 3) ^ a[3],
                    a[0] ^ a[1] ^ gmul(a[2], 2) ^ gmul(a[3], 3),
                    gmul(a[0], 3) ^ a[1] ^ a[2] ^ gmul(a[3], 2),
                ]
            s = out
        s = [s[i] ^ rk[rnd][i] for i in range(16)]
    return bytes(s)


# Vector trong FIPS-197 (Appendix B va C.1)
FIPS197 = [
    ("FIPS-197 App.B", "2b7e151628aed2a6abf7158809cf4f3c",
     "3243f6a8885a308d313198a2e0370734", "3925841d02dc09fbdc118597196a0b32"),
    ("FIPS-197 C.1", "000102030405060708090a0b0c0d0e0f",
     "00112233445566778899aabbccddeeff", "69c4e0d86a7b0430d8cdb78070b4c55a"),
]


def parse_encrypt(path):
    vecs, in_enc, cur = [], False, {}
    for line in Path(path).read_text().splitlines():
        line = line.strip()
        if line.startswith("["):
            in_enc = line == "[ENCRYPT]"
            continue
        if not in_enc or "=" not in line:
            continue
        k, v = [x.strip() for x in line.split("=", 1)]
        cur[k] = v
        if k == "CIPHERTEXT":
            vecs.append((cur["COUNT"], cur["KEY"], cur["PLAINTEXT"], v))
            cur = {}
    return vecs


def main(vec_dir, log_path):
    results, failures = {}, []
    names = ["name", "key", "pt", "ct"]
    groups = {"FIPS-197": FIPS197}
    files = {}
    for f in ["ECBGFSbox128", "ECBKeySbox128", "ECBVarKey128", "ECBVarTxt128"]:
        p = Path(vec_dir) / f"{f}.rsp"
        files[f] = hashlib.sha256(p.read_bytes()).hexdigest()
        groups[f] = [(f"{f}#{c}", k, pt, ct) for c, k, pt, ct in parse_encrypt(p)]
    for g, vecs in groups.items():
        ok = 0
        for name, k, pt, ct in vecs:
            got = encrypt_block(bytes.fromhex(k), bytes.fromhex(pt)).hex()
            if got == ct.lower():
                ok += 1
            else:
                failures.append({"vector": name, "key": k, "plaintext": pt,
                                 "expected": ct, "got": got})
        results[g] = {"total": len(vecs), "pass": ok}
        print(f"{g}: {ok}/{len(vecs)} {'PASS' if ok == len(vecs) else 'FAIL'}")
    total = sum(r["total"] for r in results.values())
    passed = sum(r["pass"] for r in results.values())
    log = {
        "status": "pass" if not failures else "fail",
        "algorithm": "AES-128 ECB, encrypt",
        "implementation": "reference Python (S-box tu dinh nghia), khong phai firmware ASCAD",
        "vector_source": "NIST CAVS 11.1 AESAVS (goi cryptography_vectors)",
        "vector_file_sha256": files,
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "python_version": sys.version.split()[0],
        "groups": results,
        "total": total,
        "passed": passed,
        "failures": failures[:10],
    }
    Path(log_path).write_text(json.dumps(log, indent=2) + "\n", encoding="utf-8")
    print(f"TONG: {passed}/{total} -> {log['status'].upper()}")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
