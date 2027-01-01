# NT219 · Tuần 9 · T31.1: Phân tích lỗi và phần đóng góp phi tuyến của CNN

Phạm Minh Dũng phụ trách, Nguyễn Tuấn Kiệt duyệt chéo.
Script: [`src/make_t31_1.py`](../../src/make_t31_1.py).
Log: [`experiments/logs/ml/t31.1_error.json`](../../experiments/logs/ml/t31.1_error.json).

Phân tích dựa trên tập **validation** (`9.992` trace, cân bằng). **Final test chưa được đọc** (`final_test_read: false`). Config SHA-256 `418aa17e9f49cb613e8fea537d67576619f300905d5f954c7b00d6b3ea25dbac` (`configs/ml.json`).

---

## So sánh với mốc một mẫu (T22.1) — Seed 0

| Mô hình / Mốc | Val ROC-AUC | PR-AUC | Balanced accuracy | Chênh lệch ROC-AUC so với mẫu 492 |
|---|---:|---:|---:|---:|
| Mốc một mẫu (T22.1, mẫu 492) | 0,6106 | 0,5835 | 0,5801 | 0,0000 |
| Logistic Regression (E2, seed 0) | 0,6748 | — | 0,6257 | +0,0642 |
| Random Forest (E2, seed 0) | 0,6608 | — | 0,6182 | +0,0502 |
| MLP nông (E2, seed 0) | 0,7255 | — | 0,6647 | +0,1149 |
| **1D-CNN `cnn_head` (E2, seed 0)** | **0,7560** | — | **0,6854** | **+0,1454** |

1D-CNN `cnn_head` seed 0 cao hơn mốc một mẫu (T22.1, mẫu 492) **`+0,1454`** ROC-AUC trên validation, và cao hơn Logistic Regression `+0,0812` ở cùng seed 0.

---

## Confusion matrix — Seed 0

| Mô hình | TP | FP | TN | FN | Tỉ lệ lỗi |
|---|---:|---:|---:|---:|---:|
| Logistic Regression | 3.030 | 1.774 | 3.222 | 1.966 | 37,43% |
| Random Forest | 3.331 | 2.150 | 2.846 | 1.665 | 38,18% |
| MLP nông | 3.402 | 1.756 | 3.240 | 1.594 | 33,53% |
| **1D-CNN `cnn_head` (E2)** | **3.326** | **1.473** | **3.523** | **1.670** | **31,46%** |

CNN đạt tỉ lệ lỗi thấp nhất (`31,46%`), chủ yếu nhờ giảm FP (`1.473` so với `1.774` của LR).

---

## Độ trùng và đóng góp phi tuyến

| Chỉ số | Giá trị |
|---|---|
| Đồng thuận cả 4 mô hình | 5.846 / 9.992 (58,51%) |
| CNN đúng, 3 mô hình còn lại sai | 521 |
| CNN đúng, LR sai | 1.654 |
| CNN đúng, MLP sai | 1.061 |
| LR đúng, CNN sai | 1.057 |
| CNN và LR cùng sai | 2.086 |
| CNN sai, LR và MLP cùng đúng | 594 |

CNN đúng mà cả ba mô hình tuyến tính/nông sai **521 trace** (`5,2%` tổng validation) — đây là phần thông tin mà biểu diễn phi tuyến của CNN khai thác được nhưng các mô hình khác không học được. So sánh hai chiều: CNN đúng LR sai là `1.654` trace, LR đúng CNN sai là `1.057` trace — CNN có lợi thế thuần `597` trace so với LR (khoảng `6%` validation).

---

## Phân tích lỗi CNN (khoảng cách tới ngưỡng)

| Chỉ số | Giá trị |
|---|---:|
| Ngưỡng CNN seed 0 (`thr`) | 0,060821 |
| Số trace đoán đúng (TP + TN) | 6.849 (TP: 3.326, TN: 3.523) |
| Số trace đoán sai (FP + FN) | 3.143 (FP: 1.473, FN: 1.670) |
| Score trung bình trên TP / TN | +0,9549 / −0,8917 |
| Score trung bình trên FP / FN | +0,6190 / −0,5122 |
| `mean \|score − thr\|` (đoán đúng vs đoán sai) | **0,9241** vs **0,5660** |
| `median \|score − thr\|` (đoán đúng vs đoán sai) | **0,7910** vs **0,4438** |

**Nhận xét đã sửa:** các trace đoán sai **gần ngưỡng quyết định hơn rõ rệt** so với các trace đoán đúng (trung bình khoảng cách tới ngưỡng `0,5660` so với `0,9241`; trung vị `0,4438` so với `0,7910`). Điểm trung bình của FP (`+0,6190`) và FN (`−0,5122`) vẫn vượt ngưỡng về phía sai, nhưng độ tự tin thấp hơn rõ rệt so với TP (`+0,9549`) và TN (`−0,8917`). Điều này phù hợp với trường hợp nhiều trace lỗi có biên độ tín hiệu rò yếu hoặc bị nhiễu che khuất gần vùng bất định của bộ phân loại.

---

## Liên hệ với RQ1–RQ2

**RQ1**: CNN học được đặc trưng từ dạng sóng nguyên — tỉ lệ lỗi validation thấp hơn tất cả baseline (`31,46%`), cao hơn mốc một mẫu `+0,1454` ROC-AUC, và `521` trace CNN đúng khi cả ba baseline đều sai cho thấy CNN khai thác được thông tin phi tuyến bổ sung.

**RQ2**: Phần thông tin CNN thêm được so với LR là `1.654` trace đúng thêm, so với chi phí là `1.057` trace CNN sai mà LR đúng. Mức lợi thế này nhất quán với `ΔROC-AUC` CNN − LR đã ghi ở T29.1 (`+0,079` trên validation).

Tất cả kết luận chỉ áp dụng cho split validation và không được suy rộng sang final test trước khi có T36.1.

---

## Chạy lại

```bash
python -m src.make_t31_1 experiments/logs/ml experiments/logs/e3
```
