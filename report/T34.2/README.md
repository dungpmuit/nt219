# NT219 · Tuần 10 · T34.2: Đối chiếu E5b với ASCAD_desync50/100 chính thức

Phạm Minh Dũng phụ trách, Nguyễn Tuấn Kiệt duyệt chéo.
Dùng checkpoint E3 `cnn_head_seed0.pt` (SHA-256 `88947940…`) và `logreg_seed0.npz` trên tập validation 9.992 trace (cân bằng).

Phần đầu là so sánh trên development validation. Kết quả đối chiếu final test được bổ sung ở cuối sau lượt chạy khóa ngày 31/12/2026.

---

## Nguồn dữ liệu

| Nguồn | File | Độ dịch | Ghi chú |
|---|---|---|---|
| Nhóm tự dịch (T34.1) | `run_robust.py` + `roi800_dev.npz` | D ∈ {0,10,25,50,100} | Dịch ngẫu nhiên [0, D−1], không cuộn vòng |
| ASCAD_desync50 chính thức | `data/raw/ASCAD_desync50.h5` | D ∈ [0, 49] | Metadata `desync` field xác nhận range [0, 49] |
| ASCAD_desync100 chính thức | `data/raw/ASCAD_desync100.h5` | D ∈ [0, 99] | Metadata `desync` field xác nhận range [0, 99] |

---

## ROC-AUC validation — CNN `cnn_head` seed 0 (E3)

| Nguồn | D=0 (gốc) | D=50 | D=100 |
|---|---:|---:|---:|
| Nhóm tự dịch (T34.1, E2 checkpoint) | 0,75599 | 0,50577 ± 0,00857 | 0,50704 ± 0,00737 |
| ASCAD_desync50 chính thức | — | **0,51126** | — |
| ASCAD_desync100 chính thức | — | — | **0,50557** |
| **Chênh lệch (chính thức − tự dịch)** | — | **+0,00549** | **−0,00147** |

## ROC-AUC validation — Logistic Regression seed 0 (E2)

| Nguồn | D=0 (gốc) | D=50 | D=100 |
|---|---:|---:|---:|
| Nhóm tự dịch (T34.1) | 0,67484 | 0,51203 ± 0,00681 | 0,50139 ± 0,00553 |
| ASCAD_desync50 chính thức | — | **0,51204** | — |
| ASCAD_desync100 chính thức | — | — | **0,50139** |
| **Chênh lệch** | — | **+0,00001** | **0,00000** |

---

## Phân tích

Hai nguồn cho kết quả **rất gần nhau** ở cả CNN và LR:

- **LR**: chênh lệch gần như bằng 0 (≤ 0,00001) — LR là mô hình tuyến tính, không nhạy cảm đến chi tiết cách dịch được thực hiện.
- **CNN**: chênh lệch 0,00549 ở D=50 và −0,00147 ở D=100 — nằm trong khoảng ±1 độ lệch chuẩn của kết quả tự dịch. Sự khác biệt nhỏ này có thể đến từ:
  - ASCAD_desync dùng cửa sổ raw 800 mẫu và cắt 700 mẫu từ giữa, trong khi nhóm tự dịch dùng `roi800_dev.npz` (cùng nguồn nhưng có thể khác thứ tự crop).
  - Phân phối độ dịch: ASCAD_desync dùng uniform [0, D−1] giống nhóm tự dịch, nhưng seed cụ thể khác nhau.
  - ASCAD_desync áp dụng dịch cho cả Profiling_traces lẫn Attack_traces; nhóm tự dịch chỉ dịch tập validation.

**Kết luận**: kết quả E5b của nhóm tự dịch **khớp** với hai bản desync chính thức của ASCAD ở mức chấp nhận được. Mô hình CNN và LR đều sụp đổ về ~0,51 AUC khi có dịch thời gian, xác nhận rằng đây là điểm yếu chung của cả hai kiến trúc, không phải artifact của cách mô phỏng.

---

## Lưu ý về desync chính thức

Theo tài liệu ASCAD, desync nằm trong khoảng **[0, D−1]** (không phải [−D, D] hay [0, D]). Metadata trong `ASCAD_desync50.h5` xác nhận range [0, 49] và `ASCAD_desync100.h5` xác nhận [0, 99]. Nhóm tự dịch cũng dùng cùng khoảng này.

---

## Giới hạn

- So sánh này dùng **checkpoint E3** (Kiệt chạy) cho CNN và **checkpoint E2** cho LR — khác config file nhưng cùng siêu tham số.
- Ở thời điểm bản rehearsal này được tạo, chưa chạy trên Attack_traces (final test) vì T32.1 chưa được nghiệm thu chính thức.
- Phần final test được bổ sung ở mục cuối sau T33.2.

## Chạy lại

```bash
# Tạo ROI 800 mẫu (nếu chưa có)
python -m src.make_roi800 configs/ml_v1.json

# Chạy E5b rehearsal
python -m src.run_robust configs/ml_v1.json configs/e5_rehearsal.json experiments/logs/ml
```

---

## Đối chiếu trên final test (31/12/2026)

| D | Logistic Regression | MLP nông | 1D-CNN E3 |
|---|---:|---:|---:|
| 0 | 0,6759 [0,6656; 0,6864] | 0,7408 [0,7314; 0,7503] | 0,7501 [0,7413; 0,7594] |
| 50 | 0,4944 [0,4826; 0,5058] | 0,5022 [0,4913; 0,5127] | 0,5050 [0,4967; 0,5127] |
| 100 | 0,4900 [0,4786; 0,5015] | 0,5002 [0,4891; 0,5108] | 0,5072 [0,4995; 0,5148] |

Với desync chính thức, cả ba mô hình về quanh 0,5. Phần tự dịch trên final test chưa có nên chưa so được hai cách tạo dịch trên tập này.
