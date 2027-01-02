# Đối chiếu duyệt chéo trên Google Sheet

Cập nhật ngày 02/01/2027. Trong tab **Công việc**, cột **L** là `Duyệt`, cột **M** là `Trạng thái` (công thức tự động), cột **P** là `Vướng mắc`. Trong các tab task tuần, cột **N** là `Kết quả duyệt chéo`.

## Tất cả ô đã nhập — xác nhận qua CSV

| Tab | Ô thực tế | Task | Giá trị | Xác nhận |
|---|---|---|---|---|
| Task tuần 10 | N8 | T33.2 | Cần sửa | CSV 02/01/2027 |
| Task tuần 10 | N10 | T35.2 | Cần sửa | CSV 02/01/2027 |
| Task tuần 11 | N9 | T37.1 | Cần sửa | CSV 02/01/2027 |
| Task tuần 11 | N11 | T39.1 | Đạt | CSV 02/01/2027 |
| Task tuần 12 | N8 | T41.1 | Đạt | CSV 02/01/2027 |
| Task tuần 12 | N9 | T41.2 | Đạt | CSV 02/01/2027 |
| Task tuần 12 | N10 | T42.1 | Đạt | CSV 02/01/2027 |
| Công việc | L37 | T33 | Cần sửa | CSV 02/01/2027 |
| Công việc | L39 | T35 | Cần sửa | CSV 02/01/2027 |
| Công việc | L41 | T37 | Cần sửa | CSV 02/01/2027 |
| Công việc | L46 | T42 | Đạt | CSV 02/01/2027 |

Cột M tab Công việc giữ nguyên công thức tự động — không nhập tay. T42 cột M hiển thị `Chờ nghiệm thu` do công thức tính từ subtask; cột L đã ghi `Đạt` theo kết quả duyệt chéo T42.1.

## Lý do từng kết luận

| Task | Kết luận | Cơ sở |
|---|---|---|
| T33.2 | Cần sửa | Minh chứng đủ nhưng chờ Kiệt xác nhận T32.1 và đánh giá ảnh hưởng đọc trước `Attack_traces`. Không ghi final test hoàn toàn mù. |
| T35.2 | Cần sửa | Chưa có xác nhận duyệt chéo của Dũng; chưa chốt với giảng viên phạm vi M1 (đối sách mô phỏng) cho SR-04. |
| T37.1 | Cần sửa | Ma trận và disclosure đã có; Kiệt đã sửa nội dung. Kết luận SR-02 cần đánh giá lại sau disclosure truy cập trước. |
| T39.1 | Đạt | Báo cáo gói và checksum có đủ; task cha T39 vẫn Đang làm, không tự nâng cha. |
| T41.1 | Đạt | Hồ sơ clone sạch có đủ; task cha T41 vẫn Đang làm. |
| T41.2 | Đạt | Audit manifest có hồ sơ; task cha T41 vẫn Đang làm. |
| T42.1 | Đạt | Log demo PASS, `final_test_read: false`, 3 biến thể hoạt động. |

## Task của Dũng chờ Kiệt duyệt

Giữ cột L = `Chưa kiểm tra` cho tới khi Kiệt rà và phản hồi. Danh sách: `T23.2`, `T26.2`, `T28.1`, `T28.2`, `T31.1`, `T32.1`, `T34.1`, `T34.2`, `T36.1`, `T36.2`, `T38.1`, `T40.1`, `T43.1`, `T44.1`.

Riêng T32.1: bằng chứng Kiệt đã xác nhận đóng băng chưa có trong hồ sơ hiện truy cập được.
