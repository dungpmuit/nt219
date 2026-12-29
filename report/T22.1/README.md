# NT219 · Tuần 6 · T22.1: Mốc majority, chance và ngưỡng một mẫu

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo. Log: [checks.json](../../experiments/logs/ml/checks.json).

## Kết quả trên validation (9.992 trace, cân bằng)

| Mốc | ROC-AUC | PR-AUC | Balanced accuracy |
|---|---|---|---|
| Majority | 0,5000 | 0,5000 | 0,5000 |
| Một mẫu thời gian (mẫu 492) | 0,6106 | 0,5835 | 0,5801 |

Khoảng 95% của ROC-AUC khi không có tín hiệu là [0,4887; 0,5113] (sai số chuẩn 0,00578).

Mẫu 492 được chọn trên train theo |t| lớn nhất. Ngưỡng của balanced accuracy chọn trên validation, nên con số này hơi lạc quan. Các mô hình ở T23–T27 so với hai mốc trên.

Chạy lại ngày 28/12/2026 cho cùng số liệu. Final test chưa được đọc.

## Chạy lại

    python -m src.run_checks configs/ml_v1.json experiments/logs/ml
