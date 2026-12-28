# NT219 · Tuần 5 · T20.2: Kiểm tra rò dữ liệu giữa các tập

Phạm Minh Dũng phụ trách, Nguyễn Tuấn Kiệt duyệt chéo. Log: [t20.2-data-leak.json](../../experiments/logs/t20.2-data-leak.json).

## Kết quả

5/5 phép kiểm tra đạt.

| Kiểm tra | Kết quả | Đạt |
|---|---|---|
| Số trace_id trùng train và val | 0 | Có |
| Giá trị plaintext[2] chung train và val | 256/256 | Có (bình thường với fixed-key) |
| Từ khóa cấm trong pipeline.py | 0 | Có |
| ID trùng nội bộ train | 0 | Có |
| ID trùng nội bộ val | 0 | Có |

## Kết luận

Train và val tách bỉt, pipeline không nhận plaintext, khóa, mask hay nhãn làm input. Không phát hiện rò dữ liệu giữa các tập.

## Giới hạn

- Phép kiểm tra plaintext[2] chỉ so giá trị trên hai tập, chưa kiểm tra cặp plaintext–trace trùng hoàn toàn.
- Không kiểm tra trùng nội dung trace byte giữa train và val.

## Chạy lại

    python -m src.qc.check_data_leak configs/e1.json experiments/logs/t20.2-data-leak.json
