# NT219 · Tuần 6 · T24.2: Sanity check cho E2

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo. Số liệu: [so_sanh.csv](../../experiments/logs/ml/so_sanh.csv), [so_sanh_cap.csv](../../experiments/logs/ml/so_sanh_cap.csv), [checks.json](../../experiments/logs/ml/checks.json).

Đây là kết quả validation đã dùng để chọn mô hình, không phải kết quả đánh giá cuối.

## E2 cùng các mốc

| Mô hình | ROC-AUC | Khoảng tin cậy 95% |
|---|---|---|
| MLP nông | 0,7341 | 0,7245–0,7437 |
| Logistic Regression | 0,6748 | 0,6644–0,6858 |
| Random Forest | 0,6611 | 0,6506–0,6714 |
| Một mẫu thời gian (T22.1) | 0,6106 | |
| Không có tín hiệu (T22.1) | 0,5 | 0,4887–0,5113 |

Khoảng tin cậy lấy bằng bootstrap 2.000 lần trên trace validation, giữ nguyên các seed.

## Chênh lệch theo cặp

| Cặp | ΔROC-AUC | Khoảng tin cậy 95% |
|---|---|---|
| MLP − Logistic Regression | 0,0593 | 0,0519 đến 0,0666 |
| Random Forest − Logistic Regression | −0,0138 | −0,0202 đến −0,0073 |
| MLP − Random Forest | 0,0731 | 0,0645 đến 0,0817 |

## Đối chứng T21

- Xáo nhãn, Logistic Regression 100 lần: trung bình 0,5001, nằm trong khoảng không có tín hiệu. Random Forest và MLP chưa chạy đối chứng này.
- Nhãn G2, Logistic Regression: 0,4863, không học được.

## Chạy lại

    python -m src.compare configs/ml_v1.json experiments/logs/ml
