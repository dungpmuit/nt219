# NT219 · Tuần 8 · T29.1: So sánh CNN với baseline và chi phí

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo. Bằng chứng được sinh bởi [`src/make_t29_1.py`](../../src/make_t29_1.py), với kết quả chi tiết trong [`t29.1_compare.json`](../../experiments/logs/e3/t29.1_compare.json), [`t29.1_auc.csv`](../../experiments/logs/e3/t29.1_auc.csv), [`t29.1_pairs.csv`](../../experiments/logs/e3/t29.1_pairs.csv) và [`t29.1_cost.csv`](../../experiments/logs/e3/t29.1_cost.csv).

Đây là so sánh trên **validation**, gồm `9.992` trace và cùng danh sách ID cho bốn mô hình. `final_test` chưa được đọc (`final_test_read: false`). Hash danh sách validation là `4dd8df9f19e0aadffc77aae20beda8f5ccc217d9c44eeb9c9da606a4d12a0884`. Config baseline có SHA-256 `5c63f192aa35e8d5e8a17442a67a3adec9c2e0998232dda538ca77100fbd2e9d`; config E3 có SHA-256 `d2afbeb3e9031b81d4f677ff22b083f27a8c5b40e6b7073df0be04c6c450cd69`.

## ROC-AUC theo seed

| Mô hình | Seed 0; 1; 2 | Trung bình | Độ lệch chuẩn | Nhỏ nhất | Lớn nhất |
|---|---:|---:|---:|---:|---:|
| Logistic Regression | 0,674824; 0,674824; 0,674824 | 0,674824 | 0,000000 | 0,674824 | 0,674824 |
| Random Forest | 0,660820; 0,661742; 0,660638 | 0,661067 | 0,000592 | 0,660638 | 0,661742 |
| MLP nông | 0,725529; 0,736809; 0,740025 | 0,734121 | 0,007612 | 0,725529 | 0,740025 |
| **1D-CNN `cnn_head` (E3)** | **0,757674; 0,751389; 0,752547** | **0,753870** | **0,003345** | **0,751389** | **0,757674** |

## Chênh lệch theo cặp

Khoảng tin cậy lấy bằng bootstrap phân tầng theo nhãn, `2.000` lần, seed bootstrap `0`. Mỗi lần dùng chung chỉ số lấy mẫu cho các mô hình và lấy trung bình ba seed trước khi tính chênh lệch.

| Cặp | ΔROC-AUC (CNN − baseline) | Khoảng tin cậy 95% |
|---|---:|---:|
| CNN − Logistic Regression | 0,079046 | 0,070087 đến 0,087017 |
| CNN − Random Forest | 0,092803 | 0,084271 đến 0,100877 |
| CNN − MLP nông | 0,019749 | 0,013979 đến 0,025801 |

Trên validation, khoảng tin cậy của cả ba chênh lệch đều nằm trên 0. Kết luận chỉ áp dụng cho split validation đã khóa và không thay thế đánh giá cuối.

## Chi phí ghi nhận

| Mô hình | Số tham số | Thời gian huấn luyện (s) | Suy luận (µs/trace) | Peak RSS (MB) |
|---|---:|---:|---:|---:|
| Logistic Regression | 701 | 1,4 | 1,75 | 1.000 |
| Random Forest | 2.049.044 | 176,6 | 33,39 | 1.087 |
| MLP nông | 180.225 | 39,6 | 3,39 | 1.000 |
| 1D-CNN `cnn_head` (E3, trung bình 3 seed) | 90.289 | 90,87 | 12,25 | 1.068,67 |

LR, RF và MLP được đo lại ngày 31/12/2026 trên máy Windows phát triển bằng `configs/ml_v1.json`, seed 0. Peak RSS của ba baseline lấy từ benchmark Linux đã lưu trong `experiments/logs/ml/chi_phi_huan_luyen.json`, vì lần chạy Windows không cung cấp `resource.ru_maxrss`. Chi phí CNN lấy trung bình ba seed từ log E3 ngày 30/12/2026. Vì nguồn đo và môi trường không hoàn toàn giống nhau, bảng này là báo cáo chi phí có provenance, chưa đủ để khẳng định xếp hạng tốc độ giữa mọi mô hình.

## Chạy lại

```bash
python -m src.make_t29_1 experiments/logs/ml experiments/logs/e3
```

Lệnh chỉ đọc score validation và log chi phí. Script không mở `final_test` và không ghi đè log E2/E3.

## Giới hạn

- Chênh lệch và khoảng tin cậy là kết quả validation, có thể chịu validation selection bias.
- Chi phí peak RSS của baseline và thời gian CNN đến từ provenance khác nhau như đã nêu ở trên.
- T28.1 và T28.2 thuộc phần Dũng, nên T29.1 dùng đúng các log baseline và E3 hiện có, không tự thay đổi bảng seed của Dũng.
