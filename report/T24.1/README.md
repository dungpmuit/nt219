# NT219 · Tuần 6 · T24.1: Random Forest và MLP nông

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo. Log: [rf.json](../../experiments/logs/ml/rf.json), [mlp.json](../../experiments/logs/ml/mlp.json). Lưới siêu tham số khóa trong [ml.json](../../configs/ml.json) ngày 25/12/2026.

## Kết quả trên validation, 3 seed

| Mô hình | Cấu hình chọn | ROC-AUC seed 0, 1, 2 | Trung bình ± độ lệch chuẩn | ROC-AUC train |
|---|---|---|---|---|
| Random Forest | min_samples_leaf = 5 | 0,6608; 0,6617; 0,6606 | 0,6611 ± 0,0006 | 1,0000 |
| MLP nông | hidden = 256, lr = 0,001, weight_decay = 0,01 | 0,7255; 0,7368; 0,7400 | 0,7341 ± 0,0076 | 0,7670–0,8113 |

Dùng cùng danh sách trace train và validation, cùng tiền xử lý z-score với T23.1 (SHA-256 danh sách ID trong ba log trùng nhau).

Cấu hình được chọn bằng ROC-AUC validation của seed 0, và MLP dừng sớm cũng theo validation, nên các số trên hơi lạc quan. Random Forest khớp gần hoàn toàn train nhưng kém trên validation.

Chạy lại ngày 30/12/2026 cho cùng ROC-AUC ở cả sáu lần. Final test chưa được đọc.

## Chạy lại

    python -m src.run_ml configs/ml.json rf experiments/logs/ml
    python -m src.run_ml configs/ml.json mlp experiments/logs/ml
