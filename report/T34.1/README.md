# NT219 · Tuần 10 · T34.1: E5b dịch thời gian trên development validation

Phạm Minh Dũng phụ trách, Nguyễn Tuấn Kiệt duyệt chéo.
Script: [`src/run_robust.py`](../../src/run_robust.py) — phần `dich`.
Log: [`experiments/logs/ml/e5_thu.csv`](../../experiments/logs/ml/e5_thu.csv) (cột `phep_thu='dich'`).
Config: [`configs/ml_v1.json`](../../configs/ml_v1.json), SHA-256 `5c63f192…`.

Phần đầu của báo cáo là rehearsal trên validation (development). Kết quả đối chiếu final test được bổ sung ở cuối sau lượt chạy khóa ngày 31/12/2026.

---

## Phương pháp

Dịch thời gian mô phỏng đối sách hiding: mỗi trace được dịch ngẫu nhiên trong `[0, D−1]` mẫu từ cửa sổ 800 mẫu (`data/processed/roi800_dev.npz`). Độ dịch được chọn bằng `numpy.random.default_rng(seed).integers(0, D)` cho mỗi trace.

D ∈ {0, 10, 25, 50, 100} mẫu. D = 0 dùng seed dịch 0 duy nhất; D > 0 dùng 3 seed dịch {0, 1, 2}. Ba mô hình: Logistic Regression (1 seed mô hình), MLP nông (3 seed mô hình), 1D-CNN `cnn_head` (E2 `ml_v1.json`, 3 seed mô hình).

**Không cuộn vòng dữ liệu** ở biên cửa sổ.

---

## ROC-AUC validation theo mức dịch D (đối chiếu từ `e5_thu.csv`)

### CNN `cnn_head` (E2, chỉ seed mô hình 0 vs tổng hợp cả 3 seed mô hình × 3 seed dịch)

| D | Seed dịch 0 (mô hình seed 0) | Seed dịch 1 (mô hình seed 0) | Seed dịch 2 (mô hình seed 0) | Seed mô hình 0 (mean ± SD, n=3) | Cả 3 seed mô hình × 3 seed dịch (mean ± SD, n=9) |
|---:|---:|---:|---:|---:|---:|
| 0 | 0,75599 | — | — | **0,75599** (n=1) | **0,75352 ± 0,00228** (n=3) |
| 10 | 0,51145 | 0,51798 | 0,53128 | **0,52024 ± 0,01011** | **0,56183 ± 0,03466** |
| 25 | 0,51148 | 0,50602 | 0,50128 | **0,50626 ± 0,00510** | **0,51697 ± 0,00951** |
| 50 | 0,50910 | 0,51246 | 0,49574 | **0,50577 ± 0,00884** | **0,50803 ± 0,00829** |
| 100 | 0,50358 | 0,50190 | 0,51564 | **0,50704 ± 0,00750** | **0,50439 ± 0,00637** |

Lưu ý: ở `D = 10`, kết quả CNN biến thiên mạnh giữa các seed mô hình — seed 0 đạt `0,511–0,531`, trong khi seed 1 đạt `0,593–0,606` và seed 2 đạt `0,558–0,577`.

### Logistic Regression (E2, seed mô hình 0)

| D | Seed dịch 0 | Seed dịch 1 | Seed dịch 2 | Trung bình ± SD (n=3) |
|---:|---:|---:|---:|---:|
| 0 | 0,67484 | — | — | **0,67484** (n=1) |
| 10 | 0,50900 | 0,51794 | 0,52789 | **0,51828 ± 0,00945** |
| 25 | 0,50905 | 0,50324 | 0,49796 | **0,50342 ± 0,00555** |
| 50 | 0,50560 | 0,50913 | 0,49579 | **0,50351 ± 0,00691** |
| 100 | 0,49863 | 0,49906 | 0,51790 | **0,50520 ± 0,01100** |

### MLP nông (E2, seed mô hình 0 và tổng hợp 3 seed mô hình × 3 seed dịch)

| D | Seed dịch 0 (mô hình seed 0) | Seed dịch 1 (mô hình seed 0) | Seed dịch 2 (mô hình seed 0) | Seed mô hình 0 (mean ± SD, n=3) | Cả 3 seed mô hình × 3 seed dịch (mean ± SD, n=9) |
|---:|---:|---:|---:|---:|---:|
| 0 | 0,72553 | — | — | **0,72553** (n=1) | **0,73412 ± 0,00761** (n=3) |
| 10 | 0,52694 | 0,53143 | 0,53897 | **0,53245 ± 0,00608** | **0,53819 ± 0,00753** |
| 25 | 0,51835 | 0,49855 | 0,50195 | **0,50628 ± 0,01059** | **0,50814 ± 0,00929** |
| 50 | 0,50774 | 0,50546 | 0,49550 | **0,50290 ± 0,00651** | **0,50214 ± 0,00360** |
| 100 | 0,50126 | 0,49771 | 0,51527 | **0,50475 ± 0,00928** | **0,50339 ± 0,00757** |

---

## Phân tích

- Ở **mức dịch nhỏ `D = 10`**, các mô hình **chưa** sụp hoàn toàn về 0,51 ở mọi seed: Logistic Regression đạt `0,5183`, MLP nông đạt `0,5325` (seed 0) / `0,5382` (3 seed), và CNN đạt `0,5202` (seed 0) nhưng **trung bình 3 seed là `0,5618 ± 0,0347`** do seed 1–2 vẫn giữ được một phần tín hiệu cục bộ.
- Từ **`D = 25` trở lên**, hiệu năng mới giảm mạnh về sát mức ngẫu nhiên (`0,502–0,517` tùy mô hình và seed), và ở **`D = 50, 100`** cả ba mô hình đều nằm quanh `0,502–0,508`.
- Điều này cho thấy các mô hình huấn luyện trên trace đồng bộ phụ thuộc mạnh vào **vị trí tuyệt đối** của tín hiệu rò rỉ trong cửa sổ 700 mẫu; với độ dịch nhỏ (`D = 10`), một số seed CNN/MLP vẫn chịu được một phần nhờ biên độ dịch còn gần vùng rò chính.

Đây là kết quả **rehearsal trên validation**, chưa phải đánh giá cuối. Đánh giá final test được ghi ở mục cuối sau lượt chạy khóa ngày 31/12/2026.

---

## Chạy lại

```bash
python -m src.run_robust configs/ml_v1.json configs/e5_rehearsal.json experiments/logs/ml
```

Cần `data/processed/roi800_dev.npz` (tạo theo T19.1).

---

## Kết quả trên final test (31/12/2026)

Dùng hai bản desync chính thức của ASCAD cho D = 50 và 100, mô hình E3 đã đóng băng.

| D | Logistic Regression | MLP nông | 1D-CNN E3 |
|---|---:|---:|---:|
| 0 | 0,6759 [0,6656; 0,6864] | 0,7408 [0,7314; 0,7503] | 0,7501 [0,7413; 0,7594] |
| 50 | 0,4944 [0,4826; 0,5058] | 0,5022 [0,4913; 0,5127] | 0,5050 [0,4967; 0,5127] |
| 100 | 0,4900 [0,4786; 0,5015] | 0,5002 [0,4891; 0,5108] | 0,5072 [0,4995; 0,5148] |

D = 10 và 25 chưa chạy trên final test vì cần cắt lại cửa sổ từ `ATMega8515_raw_traces.h5`, máy chạy đánh giá không có tệp này.
