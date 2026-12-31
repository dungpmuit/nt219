# NT219 · Tuần 10 · T35.1: Đánh giá trôi theo chỉ số trace

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo. Bằng chứng được tạo bởi [`src/make_t35_1.py`](../../src/make_t35_1.py), dùng [`t35.1_index_split.csv`](../../experiments/logs/ml/t35.1_index_split.csv) và [`t35.1_index_split.json`](../../experiments/logs/ml/t35.1_index_split.json). AUC mô hình được lấy từ log E5 rehearsal [`e5_thu.csv`](../../experiments/logs/ml/e5_thu.csv).

Development được chia theo chỉ số trace tại `25.000`. Mỗi chiều dùng một nửa để huấn luyện và đánh giá trên nửa cùng phía hoặc nửa còn lại. `max |t|` và số điểm Holm được tính riêng trên phần train và phần eval của mỗi chiều. `final_test` chưa được đọc (`final_test_read: false`).

## Kết quả ROC-AUC validation

| Huấn luyện | Đánh giá | Logistic Regression | MLP nông seed 0; 1; 2 |
|---|---|---:|---:|
| Nửa 1 | Nửa 1 | 0,67380 | 0,71897; 0,72047; 0,72048 |
| Nửa 1 | Nửa 2 | 0,66929 | 0,70676; 0,70691; 0,70749 |
| Nửa 2 | Nửa 2 | 0,67058 | 0,70928; 0,70815; 0,70882 |
| Nửa 2 | Nửa 1 | 0,67391 | 0,71847; 0,71962; 0,71795 |

Chênh lệch giữa đánh giá cùng nửa và nửa còn lại khoảng `0,0045` cho Logistic Regression. MLP giảm khoảng `0,012–0,013` khi chuyển sang nửa còn lại. Kết quả chưa được gọi là đánh giá qua phiên đo vì chỉ số trace chưa được xác nhận là session ID.

## Kiểm định Welch theo phần dữ liệu

| Huấn luyện | Đánh giá | Số train / eval | `max |t|` train; Holm | `max |t|` eval; Holm |
|---|---|---:|---:|---:|
| Nửa 1 | Nửa 1 | 19.963 / 5.020 | 30,4976; 85 | 14,7912; 16 |
| Nửa 1 | Nửa 2 | 19.963 / 4.972 | 30,4976; 85 | 14,5163; 19 |
| Nửa 2 | Nửa 2 | 20.007 / 4.972 | 30,0716; 70 | 14,5163; 19 |
| Nửa 2 | Nửa 1 | 20.007 / 5.020 | 30,0716; 70 | 14,7912; 16 |

Giá trị đầy đủ và từng seed được giữ trong CSV. Script ghi rõ biên chia, kích thước train/eval và không truy cập final test.

## Chạy lại

```bash
python -m src.make_t35_1 configs/ml_v1.json experiments/logs/ml
```
