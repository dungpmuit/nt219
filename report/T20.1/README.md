# NT219 · Tuần 5 · T20.1: Kiểm tra đường tắt từ metadata

Phạm Minh Dũng phụ trách, Nguyễn Tuấn Kiệt duyệt chéo. Log: [t20.1-metadata-shortcut.json](../../experiments/logs/t20.1-metadata-shortcut.json).

## Kết quả

Không đặc trưng nào đoán nhãn G1 vượt khoảng 95% của phân phối null trên 9.992 trace validation cân bằng (4.996 mỗi nhóm).

| Đặc trưng | ROC-AUC | Vượt CI 95% |
|---|---|---|
| Chỉ số trace | 0,5009 | Không |
| Trung bình trace | 0,5023 | Không |
| Độ lệch chuẩn trace | 0,4990 | Không |
| Plaintext byte 2 | 0,5079 | Không |
| Desync | 0,5000 | Không |
| Kết hợp cả 5 | 0,5053 | Không |

Khoảng 95% null: **[0,4887; 0,5113]**.

Công thức phương sai null: `(n0+n1+1) / (12·n0·n1)` với n0=n1=4.996 (phân phối Mann–Whitney không có hòa giá trị), nhân z₀.₀₂₅ = 1,9600.

## Kết luận

0/6 đặc trưng vượt khoảng tin cậy. Không phát hiện đường tắt từ metadata trace, plaintext hay desync.

## Giới hạn

- Chỉ kiểm tra trên tập validation cân bằng; không đánh giá đường tắt phi tuyến.
- Chỉ xét 5 đặc trưng metadata đơn lẻ và kết hợp tuyến tính.

## Chạy lại

    python -m src.qc.check_metadata_shortcut configs/e1.json experiments/logs/t20.1-metadata-shortcut.json
