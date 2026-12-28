# NT219 · Tuần 5 · T21.2: Đối chứng G2 bằng mô hình

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo. Log: [checks.json](../../experiments/logs/ml/checks.json), mục `G2`.

## Kết quả

Hai mô hình đã chọn cho G1 được huấn luyện lại với nhãn G2 (bit chưa mask), dùng cùng danh sách trace, tiền xử lý và siêu tham số. Mỗi mô hình chạy một seed (seed 0). Khoảng 95% khi không có tín hiệu là [0,4887; 0,5113].

| Mô hình | ROC-AUC validation với nhãn G2 |
|---|---|
| Logistic Regression | 0,4863 |
| 1D-CNN (cnn_head) | 0,6509 |

Chạy lại ngày 28/12/2026 cho 0,4863 và 0,6524.

## Cách đọc

Logistic Regression không học được G2. Giá trị 0,4863 hơi thấp hơn cận dưới, không phải tín hiệu dự đoán được nhãn. Kết quả này cùng hướng với E1, nơi G2 không có điểm nào đạt Holm.

CNN vượt khoảng ngẫu nhiên nên được báo riêng. G2 bằng G1 XOR bit tương ứng của mask r_out. Một mô hình phi tuyến có thể ghép phần rò của mask với phần rò của giá trị đã mask để suy ra G2. Vì vậy 0,6509 không cho thấy có rò bậc một của giá trị chưa mask. Đây là cách giải thích phù hợp với số liệu, nhóm chưa làm thí nghiệm tách riêng hai phần rò.

## Giới hạn

Một seed cho mỗi mô hình, chỉ trên validation. Final test chưa được đọc.

## Chạy lại

    python -m src.run_checks configs/ml_v1.json experiments/logs/ml
