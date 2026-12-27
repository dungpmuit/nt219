# NT219 · Tuần 5 · T19.2: Kiểm tra pipeline

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo. Bảng đầy đủ: [Google Docs T19.2](https://docs.google.com/document/d/1n29jIU9L54guyD7824xoijLLMRo6wOZKcFvFxrnLA10/edit).

Đạt 18/18 phép kiểm tra ([log](../../experiments/logs/t19.2-pipeline.json), chạy lại ngày 27/12/2026 vẫn 18/18).

- Thay toàn bộ validation không đổi SHA-256 tham số (`addf4795…`). Khớp cả train và validation thì ra SHA khác.
- Kích thước đầu ra đúng ở từng bước và không có giá trị vô hạn.
- Bước căn chỉnh tìm lại độ dịch của 50.000 trace ở ASCAD_desync50 và desync100, sai tối đa 1 mẫu.

## Chạy lại

    python -m src.qc.check_pipeline configs/ml_v1.json experiments/logs/t19.2-pipeline.json
