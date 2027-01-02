# Đối chiếu duyệt chéo trên Google Sheet

Cập nhật ngày 02/01/2027. Trong tab **Công việc**, cột **L** là `Duyệt`, cột **M** là `Trạng thái`, cột **N** là `Cảnh báo`, cột **P** là `Vướng mắc`. Trong các tab task tuần, cột **N** là `Kết quả duyệt chéo`.

## Trạng thái đã nhập trên Sheet

| Tab | Ô | Task | Giá trị | Ghi chú |
|---|---|---|---|---|
| Task tuần 10 | N8 | T33.2 | Cần sửa | Đã nhập 02/01/2027, xác nhận qua CSV |
| Task tuần 10 | N10 | T35.2 | Cần sửa | Đã nhập 02/01/2027, xác nhận qua CSV |

## Còn lại — chờ nhập tay trên Sheet

### Tab "Task tuần 11" (gid=1512511011)

| Ô | Task | Cần nhập |
|---|---|---|
| N7 | T37.1 | `Cần sửa` |
| N9 | T39.1 | `Đạt` |

### Tab "Task tuần 12" (gid=1512511012)

| Ô | Task | Cần nhập |
|---|---|---|
| N6 | T41.1 | `Đạt` |
| N7 | T41.2 | `Đạt` |
| N8 | T42.1 | `Đạt` |

### Tab "Công việc" (gid=302216314) — cột L, M, P

| Dòng | Task | L (Duyệt) | M (Trạng thái) | P (Vướng mắc) |
|---|---|---|---|---|
| 33 | T33 | `Cần sửa` | *(giữ nguyên)* | Chờ Kiệt xác nhận T32.1 và đánh giá ảnh hưởng đọc trước `Attack_traces` |
| 35 | T35 | `Cần sửa` | *(giữ nguyên)* | Chờ Dũng duyệt chéo và chờ giảng viên chốt phạm vi M1 cho SR-04 |
| 37 | T37 | `Cần sửa` | *(giữ nguyên)* | SR-02 cần đánh giá lại sau disclosure truy cập trước final test |
| 42 | T42 | `Đạt` | `Hoàn thành` | *(để trống)* |

## Lý do từng kết luận

| Task | Kết luận | Cơ sở |
|---|---|---|
| T33.2 | Cần sửa | Minh chứng đủ nhưng chờ Kiệt xác nhận T32.1 và đánh giá ảnh hưởng đọc trước `Attack_traces`. Không ghi final test hoàn toàn mù. |
| T35.2 | Cần sửa | Chưa có xác nhận duyệt chéo của Dũng; chưa chốt với giảng viên phạm vi M1 (đối sách mô phỏng) cho SR-04. |
| T37.1 | Cần sửa | Ma trận và disclosure đã có; Kiệt đã sửa nội dung. Kết luận SR-02 cần đánh giá lại sau disclosure truy cập trước. |
| T39.1 | Đạt (subtask) | Báo cáo gói và checksum có đủ; task cha T39 vẫn 90%/Đang làm, không tự nâng cha sang Hoàn thành. |
| T41.1 | Đạt (subtask) | Hồ sơ clone sạch có; task cha T41 vẫn 93,3%/Đang làm. |
| T41.2 | Đạt (subtask) | Audit manifest có hồ sơ; task cha T41 vẫn 93,3%/Đang làm. |
| T42.1 | Đạt | T42 đang 100%/Chờ nghiệm thu; log demo PASS, `final_test_read: false`, 3 biến thể hoạt động. |

## Task của Dũng chờ Kiệt duyệt

Giữ cột L = `Chưa kiểm tra` cho tới khi Kiệt rà và phản hồi. Danh sách: `T23.2`, `T26.2`, `T28.1`, `T28.2`, `T31.1`, `T32.1`, `T34.1`, `T34.2`, `T36.1`, `T36.2`, `T38.1`, `T40.1`, `T43.1`, `T44.1`.

Riêng T32.1: bằng chứng Kiệt đã xác nhận đóng băng chưa có trong hồ sơ hiện truy cập được.
