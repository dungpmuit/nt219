# Đề xuất cập nhật trạng thái Sheet (cột N)

Quy ước cột N: **Chưa kiểm tra** / **Cần sửa** / **Đạt** — chỉ ghi "Đạt" khi đủ tiêu chí.

Tài liệu này ghi lại các trạng thái cần sửa so với lần thao tác gần nhất, kèm lý do. Sau khi sửa task và cập nhật minh chứng trên Sheet thì chờ duyệt lại.

## 1. Dũng duyệt chéo task của Kiệt

| Task | Đề xuất | Lý do |
|---|---|---|
| T33.2 | Cần sửa | Số liệu khớp T36.1, nhưng còn vướng (a) mốc đóng băng T32.1 chưa có xác nhận của Kiệt, (b) disclosure đã đọc trước một phần `Attack_traces`. |
| T35.2 | Cần sửa | Báo cáo rõ ràng ("đạt một phần"), nhưng thiếu xác nhận đồng ý của Dũng và chưa hỏi giảng viên về phạm vi tham chiếu. |
| T37.1 | Cần sửa | Ma trận đầy đủ, đã bổ sung disclosure. Kết luận SR-02 "Đạt trong một chiến dịch đo" cần giảng viên đánh giá lại ảnh hưởng của việc đọc trước `Attack_traces`. |
| T39.1 | Đạt | Gói bảng/hình/SHA-256 đầy đủ, clone sạch khớp (T41.1). |
| T41.1 | Đạt | Kiểm tra clone sạch thành công, không cần mạng. |
| T41.2 | Đạt | Audit manifest đầy đủ, `final_test_read: false`. |
| T42.1 | Đạt | Demo tái lập đầy đủ, chạy dưới 3 phút. |

## 2. Task của Dũng chờ Kiệt duyệt (giữ "Chưa kiểm tra")

| Task | Lưu ý |
|---|---|
| T32.1 | Xác nhận đóng băng của Kiệt chưa có bằng chứng → chưa thể "Đạt" cho đến khi Kiệt xác nhận lại. |
| T31.1 | Kiệt đã sửa trên nhánh riêng (phân tích lỗi, bảng so sánh T22.1). Cần Dũng đối chiếu bản sửa trước khi duyệt. |
| T34.1 | Chưa đủ 100%: D = 10 và D = 25 chưa chạy trên final test (thiếu `ATMega8515_raw_traces.h5`). |
| T34.2 | Chưa đủ 100%: chưa đối chiếu final test cho D = 10 và D = 25. |
| T36.1 | Kết quả final test hợp lệ về mặt "chạy một lần", nhưng cần ghi nhận disclosure đã đọc trước một phần `Attack_traces`. |
| T36.2 | Tương tự T36.1. |
| T23.2, T26.2, T28.1, T28.2, T38.1, T40.1, T43.1, T44.1 | Chờ Kiệt duyệt chéo, chưa có ghi chú đặc biệt. |

## 3. Không thay đổi

Các task đã ghi "Đạt" và không nằm trong diện xem lại ở trên: T27.1, T27.2, T29.1, T30.1, T30.2, T33.1, T35.1.
