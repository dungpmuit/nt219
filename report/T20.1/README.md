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

Khoảng 95% null: [0,4774; 0,5226].

## Kết luận

Không phát hiện đường tắt từ metadata trace, plaintext hay desync. Phân phối plaintext[2] quay lại trong cả train và val là bình thường với ASCAD fixed-key vì 256 giá trị chia đều ở cả hai tập.

## Giới hạn

- Chỉ kiểm tra trên tập validation cân bằng; đường tắt trên tập train chưa được đánh giá.
- Chỉ xét 5 đặc trưng metadata đơn lẻ và kết hợp tuyến tính. Không loại trừ rò rỉ phi tuyến từ các đặc trưng khác.

## Chạy lại

    python -m src.qc.check_metadata_shortcut configs/e1.json experiments/logs/t20.1-metadata-shortcut.json
