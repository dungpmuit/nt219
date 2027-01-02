# Tường trình sự kiện — truy cập `Attack_traces` trước final test

Người lập: Phạm Minh Dũng · Ngày: 02/01/2027 · Lưu hồ sơ nội bộ nhóm NT219 Topic 01.

## Sự kiện

Trước lượt chạy final test ngày 31/12/2026 do Nguyễn Tuấn Kiệt thực hiện, trong một phiên làm việc của Phạm Minh Dũng, một AI assistant đã đọc dữ liệu từ tập `Attack_traces` khi đang soạn hồ sơ T34.1 và T34.2.

## Thời điểm

Trước ngày 31/12/2026. Thời điểm chính xác không còn truy xuất được từ lịch sử phiên làm việc.

## Người thực hiện

AI assistant chạy trong phiên làm việc của Phạm Minh Dũng. Không có bằng chứng Kiệt hoặc Dũng tự tay mở `Attack_traces` ngoài phiên đó.

## Phạm vi đã đọc

| Nội dung đọc | Chi tiết |
|---|---|
| Toàn bộ nhãn `Attack_traces/labels[:]` | Đọc hết 10.000 giá trị nhãn (byte 0–255) |
| Phân phối nhãn | Nhãn = 0: 39 trace; nhãn = 255: 43 trace |
| Kích thước tập trace | shape (10.000, 700) |
| Cấu trúc metadata | dtype và tên các field trong `metadata` |
| Desync của file desync50 | khoảng [0, 49] |
| Desync của file desync100 | khoảng [0, 99] |

## Điều không thực hiện

Không chạy inference, không tính ROC-AUC hay chỉ số nào trên `Attack_traces`, không huấn luyện hoặc chỉnh mô hình dựa trên tập này tại thời điểm đó. Lệnh đánh giá cuối (`python -m src.run_final test experiments/logs/final`) vẫn chỉ chạy một lần duy nhất ngày 31/12/2026, do Kiệt thực hiện trên mã đã đóng băng tại commit `91ea216` (tag `freeze-t32.1`).

## Hậu quả với quy trình

Phát biểu "final test hoàn toàn chưa được đọc trước đó" là không chính xác. Tính mù (blind) của tập đánh giá không còn nguyên vẹn ở phần nhãn và thống kê cơ bản. Kết quả định lượng của lượt chạy final test không thay đổi, nhưng cách diễn giải SR-02 cần nhóm và giảng viên đánh giá lại.

## Minh chứng liên quan

Disclosure đã ghi tại [`report/T36.1/README.md`](README.md), [`report/T37.1/README.md`](../T37.1/README.md) và [`README.md`](../../README.md), commit `2da2793` và `def65bb` trên `main`.
