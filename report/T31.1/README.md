# NT219 · Tuần 9 · T31.1: Phân tích lỗi và phần đóng góp phi tuyến của CNN

Phạm Minh Dũng phụ trách, Nguyễn Tuấn Kiệt duyệt chéo.
Script: [`src/make_t31_1.py`](../../src/make_t31_1.py).
Log: [`experiments/logs/ml/t31.1_error.json`](../../experiments/logs/ml/t31.1_error.json).

Phân tích dựa trên tập **validation** (`9.992` trace, cân bằng). **Final test chưa được đọc** (`final_test_read: false`). Config SHA-256 `418aa17e9f49cb613e8fea537d67576619f300905d5f954c7b00d6b3ea25dbac` (`configs/ml.json`).

---

## Confusion matrix — Seed 0

| Mô hình | TP | FP | TN | FN | Tỉ lệ lỗi |
|---|---:|---:|---:|---:|---:|
| Logistic Regression | 3.030 | 1.774 | 3.222 | 1.966 | 37,43% |
| Random Forest | 3.331 | 2.150 | 2.846 | 1.665 | 38,18% |
| MLP nông | 3.402 | 1.756 | 3.240 | 1.594 | 33,53% |
| **1D-CNN `cnn_head` (E2)** | **3.326** | **1.473** | **3.523** | **1.670** | **31,46%** |

CNN đạt tỉ lệ lỗi thấp nhất (31,46%), chủ yếu nhờ giảm FP (1.473 so với 1.774 của LR), cho thấy CNN đặt ngưỡng quyết định tốt hơn ở vùng âm tính.

---

## Độ trùng và đóng góp phi tuyến

| Chỉ số | Giá trị |
|---|---|
| Đồng thuận cả 4 mô hình | 5.846 / 9.992 (58,5%) |
| CNN đúng, 3 mô hình còn lại sai | 521 |
| CNN đúng, LR sai | 1.654 |
| CNN đúng, MLP sai | 1.061 |
| LR đúng, CNN sai | 1.057 |
| CNN và LR cùng sai | 2.086 |
| CNN sai, LR và MLP cùng đúng | 594 |

CNN đúng mà cả ba mô hình tuyến tính/nông sai **521 trace** (5,2% tổng validation) — đây là phần thông tin mà biểu diễn phi tuyến của CNN khai thác được nhưng các mô hình khác không học được. So sánh hai chiều: CNN đúng LR sai là 1.654 trace, LR đúng CNN sai là 1.057 trace — CNN có lợi thế thuần 597 trace so với LR (khoảng 6% validation).

---

## Phân tích lỗi CNN

| Chỉ số | Giá trị |
|---|---|
| Số FP (dự đoán 1, nhãn thật 0) | 1.473 |
| Số FN (dự đoán 0, nhãn thật 1) | 1.670 |
| Score trung bình trên FP | 0,619 |
| Score trung bình trên FN | −0,512 |
| Ngưỡng CNN seed 0 | 0,060821 |

FP có score trung bình 0,619 — rõ ràng vượt ngưỡng (0,061). FN có score trung bình −0,512 — rõ ràng dưới ngưỡng. Hai cụm lỗi này không tập trung ở gần biên quyết định mà nằm ở phía đối diện xa, gợi ý đây là các trace mà tín hiệu rò rỉ yếu hoặc bị nhiễu che khuất, không phải lỗi ngưỡng.

---

## Liên hệ với RQ1–RQ2

**RQ1**: CNN học được đặc trưng từ dạng sóng nguyên — tỉ lệ lỗi validation thấp hơn tất cả baseline, và 521 trace CNN đúng khi cả baseline đều sai cho thấy CNN khai thác được thông tin phi tuyến bổ sung.

**RQ2**: Phần thông tin CNN thêm được so với kiểm định từng mẫu (LR) là 1.654 trace đúng thêm, so với chi phí là 1.057 trace CNN sai mà LR đúng. Mức lợi thế này nhất quán với ΔROC-AUC CNN − LR = 0,079 đã ghi ở T29.1.

Tất cả kết luận chỉ áp dụng cho split validation và không được suy rộng sang final test trước khi có T33.2.

---

## Chạy lại

```bash
python -m src.make_t31_1 experiments/logs/ml experiments/logs/e3
```
