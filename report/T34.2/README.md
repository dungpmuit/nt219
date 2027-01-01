# NT219 · Tuần 10 · T34.2: Đối chiếu E5b với ASCAD_desync50/100 chính thức

Phạm Minh Dũng phụ trách, Nguyễn Tuấn Kiệt duyệt chéo.
Script tái lập: [`src/make_t34_2.py`](../../src/make_t34_2.py).
Log tổng hợp: [`experiments/logs/ml/t34.2_summary.json`](../../experiments/logs/ml/t34.2_summary.json).
Điểm validation đã lưu: [`experiments/logs/ml/t34_2_scores.npz`](../../experiments/logs/ml/t34_2_scores.npz).

Dùng checkpoint E3 `cnn_head_seed0.pt` (SHA-256 `88947940…`) và `logreg_seed0.npz` trên tập validation `9.992` trace (cân bằng).

Phần đầu là so sánh trên development validation. Kết quả đối chiếu final test được bổ sung ở cuối sau lượt chạy khóa ngày 31/12/2026.

---

## Nguồn dữ liệu

| Nguồn | File | Độ dịch | Ghi chú |
|---|---|---|---|
| Nhóm tự dịch (T34.1) | `run_robust.py` + `roi800_dev.npz` | D ∈ {0,10,25,50,100} | Dịch ngẫu nhiên `[0, D−1]`, không cuộn vòng |
| ASCAD_desync50 chính thức | `data/raw/ASCAD_desync50.h5` | D ∈ `[0, 49]` | Metadata `desync` xác nhận range `[0, 49]` |
| ASCAD_desync100 chính thức | `data/raw/ASCAD_desync100.h5` | D ∈ `[0, 99]` | Metadata `desync` xác nhận range `[0, 99]` |

---

## ROC-AUC validation — CNN `cnn_head` seed 0

| Nguồn | D=0 (gốc) | D=50 | D=100 |
|---|---:|---:|---:|
| Nhóm tự dịch (T34.1, E2 seed 0, `e5_thu.csv`) | 0,75599 | 0,50577 ± 0,00884 | 0,50704 ± 0,00750 |
| ASCAD_desync50/100 chính thức (E3 seed 0, `t34_2_scores.npz`) | 0,75767 | **0,51126** | **0,50557** |
| **Chênh lệch (chính thức − tự dịch)** | — | **+0,00549 (+0,62 SD)** | **−0,00147 (−0,20 SD)** |

## ROC-AUC validation — Logistic Regression seed 0 (E2)

| Nguồn | D=0 (gốc) | D=50 | D=100 |
|---|---:|---:|---:|
| Nhóm tự dịch (T34.1, `e5_thu.csv`) | 0,67484 | 0,50351 ± 0,00691 | 0,50520 ± 0,01100 |
| ASCAD_desync50/100 chính thức (`t34_2_scores.npz`) | 0,67483 | **0,51204** | **0,50139** |
| **Chênh lệch (chính thức − tự dịch)** | — | **+0,00853 (+1,23 SD)** | **−0,00381 (−0,35 SD)** |

---

## Phân tích

Cả hai nguồn đều cho kết quả cùng hướng và **đều nằm quanh mức ngẫu nhiên `0,50–0,51`**:

- **CNN seed 0**: chênh lệch giữa bản chính thức và tự dịch là `+0,00549` (`+0,62 SD`) ở D = 50 và `−0,00147` (`−0,20 SD`) ở D = 100.
- **Logistic Regression seed 0**: chênh lệch là `+0,00853` (`+1,23 SD`) ở D = 50 và `−0,00381` (`−0,35 SD`) ở D = 100. Mức chênh ở D = 50 lớn hơn 0 nhưng vẫn trong phạm vi dao động của 3 seed dịch (`n = 3`) và hai bản desync có seed dịch riêng.
- Nguyên nhân khả dĩ của độ lệch nhỏ:
  - Phân phối độ dịch đều `[0, D−1]` giống nhau nhưng seed sinh độ dịch cụ thể khác nhau.
  - ASCAD_desync áp dụng dịch cho toàn bộ trace trong file gốc, còn nhóm tự dịch chỉ áp dụng lên validation từ `roi800_dev.npz`.
  - Với CNN, bảng tự dịch dùng checkpoint E2 seed 0 còn bảng desync chính thức dùng checkpoint E3 seed 0 (cùng siêu tham số).

**Kết luận**: kết quả E5b tự dịch nhất quán với hai bản `ASCAD_desync50/100` chính thức ở mức `0,50–0,51` ROC-AUC — sự suy giảm khi lệch thời gian là hành vi chung của mô hình đồng bộ, không phải artifact riêng của script mô phỏng.

---

## Lưu ý về desync chính thức

Theo tài liệu ASCAD, desync nằm trong khoảng `[0, D−1]`. Metadata trong `ASCAD_desync50.h5` xác nhận `[0, 49]` và `ASCAD_desync100.h5` xác nhận `[0, 99]`.

---

## Chạy lại

```bash
# Kiểm tra lại từ điểm validation đã lưu (không cần file H5)
python -m src.make_t34_2 --from-saved

# Tính lại từ ASCAD_desync50.h5 và ASCAD_desync100.h5 (chỉ đọc validation)
python -m src.make_t34_2
```

---

## Đối chiếu trên final test (31/12/2026)

| D | Logistic Regression | MLP nông | 1D-CNN E3 |
|---|---:|---:|---:|
| 0 | 0,6759 [0,6656; 0,6864] | 0,7408 [0,7314; 0,7503] | 0,7501 [0,7413; 0,7594] |
| 50 | 0,4944 [0,4826; 0,5058] | 0,5022 [0,4913; 0,5127] | 0,5050 [0,4967; 0,5127] |
| 100 | 0,4900 [0,4786; 0,5015] | 0,5002 [0,4891; 0,5108] | 0,5072 [0,4995; 0,5148] |

Với desync chính thức, cả ba mô hình về quanh `0,5`. Phần tự dịch trên final test chưa có nên chưa so được hai cách tạo dịch trên tập này.
