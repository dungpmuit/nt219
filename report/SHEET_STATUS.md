# Đề xuất cập nhật trạng thái Sheet (cột N)

Quy ước cột N: **Chưa kiểm tra** / **Cần sửa** / **Đạt** — chỉ ghi "Đạt" khi đủ tiêu chí.

Tài liệu này ghi lại các trạng thái cần sửa so với lần thao tác gần nhất, kèm lý do. Sau khi sửa task và cập nhật minh chứng trên Sheet thì chờ duyệt lại.

## 1. Cần hạ từ "Đạt" xuống "Cần sửa"

| Task | Trạng thái hiện tại | Đề xuất | Lý do |
|---|---|---|---|
| T33.2 | Đạt | Cần sửa | Chưa nghiệm thu tổng thể: còn vướng (a) mốc đóng băng T32.1 chưa có xác nhận của Kiệt, (b) quy trình final test — một phần `Attack_traces` đã được đọc trước lượt chạy (xem `report/T36.1/README.md`). |
| T35.2 | Đạt | Cần sửa | Thiếu xác nhận đồng ý của Dũng và chưa hỏi giảng viên về việc chấp nhận phạm vi tham chiếu. |

## 2. Giữ "Chưa kiểm tra" nhưng cần lưu ý khi duyệt

| Task | Lưu ý |
|---|---|
| T32.1 | Xác nhận đóng băng của Kiệt chưa có bằng chứng → chưa thể "Đạt" cho đến khi Kiệt xác nhận lại. |
| T31.1 | Kiệt đã sửa trên nhánh riêng (phân tích lỗi, bảng so sánh T22.1). Cần Dũng đối chiếu bản sửa trước khi duyệt. |
| T34.1 | Chưa đủ 100%: D = 10 và D = 25 chưa chạy trên final test (thiếu `ATMega8515_raw_traces.h5`). |
| T34.2 | Chưa đủ 100%: chưa đối chiếu final test cho D = 10 và D = 25. |

## 3. Tuần 11 (chờ nghiệm thu)

| Task | Lưu ý |
|---|---|
| T36.1 | Kết quả final test hợp lệ về mặt "chạy một lần" bằng `src.run_final test` tại commit `91ea216`, nhưng cần ghi nhận disclosure đã đọc trước một phần `Attack_traces`. |
| T36.2 | Tương tự T36.1. |

## 4. Không thay đổi

Các task đã ghi "Đạt" và không nằm trong diện xem lại ở trên: T27.1, T27.2, T29.1, T30.1, T30.2, T33.1, T35.1.
