# NT219 · Tuần 9 · T30.2: So trước/sau đối sách hiding mô phỏng (M1)

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo. Bằng chứng là [`experiments/logs/ml/m1_auc.csv`](../../experiments/logs/ml/m1_auc.csv), [`m1_t.csv`](../../experiments/logs/ml/m1_t.csv) và [`m1.json`](../../experiments/logs/ml/m1.json), được sinh bởi [`src/run_m1.py`](../../src/run_m1.py).

Đây là đối sách **mô phỏng** bằng dịch cửa sổ trên development, không phải phép đo một thiết bị chống rò rỉ thật. Cùng trace và cùng ngân sách được dùng cho các trường hợp. `final_test` chưa được đọc (`final_test_read: false`). Config SHA-256 là `5c63f192aa35e8d5e8a17442a67a3adec9c2e0998232dda538ca77100fbd2e9d`.

## Welch trên dữ liệu dịch

| Trường hợp | D | `max |t|` | Mẫu đạt Holm |
|---|---:|---:|---:|
| Gốc | 0 | 47,432 tại mẫu 492 | 112 |
| Dịch, chưa căn chỉnh | 50 | 1,672 tại mẫu 447 | 0 |
| Dịch, chưa căn chỉnh | 100 | 1,563 tại mẫu 453 | 0 |
| Dịch rồi căn chỉnh | 50 | 47,426 tại mẫu 481 | 109 |
| Dịch rồi căn chỉnh | 100 | 47,464 tại mẫu 475 | 105 |

## ROC-AUC validation theo seed

| D | Trường hợp | Logistic Regression | CNN `cnn_head` seed 0; 1; 2 | CNN trung bình |
|---:|---|---:|---:|---:|
| 50 | Mô hình cũ, đánh giá trace dịch | 0,51203 | 0,51260; 0,50675; 0,51857 | 0,51264 |
| 50 | Huấn luyện lại trên trace dịch | 0,54640 | 0,50380; 0,63006; 0,62782 | 0,58723 |
| 50 | Căn chỉnh rồi huấn luyện lại | 0,67223 | 0,72596; 0,72530; 0,72394 | 0,72507 |
| 100 | Mô hình cũ, đánh giá trace dịch | 0,50139 | 0,50231; 0,50752; 0,50327 | 0,50437 |
| 100 | Huấn luyện lại trên trace dịch | 0,53342 | 0,50716; 0,62888; 0,50864 | 0,54823 |
| 100 | Căn chỉnh rồi huấn luyện lại | 0,67228 | 0,71480; 0,71203; 0,70998 | 0,71227 |

Khi không căn chỉnh, dịch làm tín hiệu bậc một biến mất trong Welch và CNN gần mức ngẫu nhiên ở mô hình cũ. Căn chỉnh lại khôi phục cả dấu Welch và hiệu năng validation. Kết quả chỉ mô tả đối sách mô phỏng M1, không được viết thành bằng chứng rằng thiết bị thật đã được bảo vệ.

## Chạy lại

```bash
python -m src.run_m1 configs/ml_v1.json experiments/logs/ml
```
