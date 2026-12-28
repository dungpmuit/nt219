# NT219 · Tuần 5 · T21.1: Đối chứng xáo nhãn

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo. Log: [checks.json](../../experiments/logs/ml/checks.json), từng lần chạy: [xao_nhan.csv](../../experiments/logs/ml/xao_nhan.csv).

## Kết quả

Nhãn G1 được xáo riêng trong train (39.970 trace) và validation (9.992 trace), sau đó huấn luyện lại từ đầu. Khoảng 95% khi không có tín hiệu là [0,4887; 0,5113].

| Mô hình | Số lần | ROC-AUC trung bình | Độ lệch chuẩn | Nhỏ nhất | Lớn nhất |
|---|---|---|---|---|---|
| Logistic Regression | 100 | 0,5001 | 0,0057 | 0,4839 | 0,5115 |
| 1D-CNN (cnn_head) | 3 seed | 0,5070 | 0,0075 | 0,5013 | 0,5155 |

Trung bình của cả hai mô hình nằm trong khoảng trên, nên không thấy dấu hiệu rò ở pipeline.

Seed 2 của CNN đạt 0,5155, cao hơn cận trên. CNN lấy epoch có AUC validation cao nhất nên con số này bị đẩy lên. Trung bình AUC trên mọi epoch của ba seed là 0,4958, 0,4991 và 0,5079. Riêng seed 2 ở epoch cuối vẫn là 0,5126, hơi trên cận. Ba seed là ít để kết luận thêm.

Chạy lại ngày 28/12/2026: 100 giá trị Logistic Regression trùng khớp, ba giá trị CNN lệch không quá 0,0005.

## Giới hạn

Kiến trúc cnn_head được thêm sau khi xem kết quả validation của cấu hình CNN đầu tiên (ghi trong `configs/ml_v1.json`). Final test chưa được đọc.

## Chạy lại

    python -m src.run_checks configs/ml_v1.json experiments/logs/ml
    python -m src.qc.check_perm_epochs configs/ml_v1.json
