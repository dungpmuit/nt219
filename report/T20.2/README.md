# NT219 · Tuần 5 · T20.2: Kiểm tra rò dữ liệu giữa các tập

Phạm Minh Dũng phụ trách, Nguyễn Tuấn Kiệt duyệt chéo. Log: [t20.2-data-leak.json](../../experiments/logs/t20.2-data-leak.json).

## Kết quả

6/6 phép kiểm tra đạt.

| Kiểm tra | Kết quả | Đạt |
|---|---|---|
| Số trace_id trùng train và val | 0 | Có |
| Số trace trùng byte giữa train và val | 0 | Có |
| Số trace val có plaintext đầy đủ (16 byte) trùng trong train | 0 | Có |
| Từ khóa cấm trong pipeline.py | 0 | Có |
| ID trùng nội bộ train | 0 | Có |
| ID trùng nội bộ val | 0 | Có |

Lưu ý: 256 giá trị plaintext[2] đều xuất hiện ở cả train lẫn val — bình thường với ASCAD fixed-key vì khóa cố định dẫn đến phân phối plaintext đều nhau. Không có cặp plaintext đầy đủ nào trùng lặp.

## Kết luận

Train và val tách biệt hoàn toàn. Pipeline không nhận plaintext, khóa, mask hay nhãn làm đầu vào. Không phát hiện rò dữ liệu.

## Giới hạn

- Phép đếm trace trùng byte dùng SHA-256 trên 700 mẫu int8; va chạm hash được coi là xác suất bỏ qua được.
- Không kiểm tra phần final test.

## Chạy lại

    python -m src.qc.check_data_leak configs/e1.json experiments/logs/t20.2-data-leak.json
