# Bản nháp câu hỏi gửi giảng viên — T43.1 mục 4

Người soạn: Phạm Minh Dũng · Ngày: 02/01/2027. Trạng thái: **nháp** — chờ Nguyễn Tuấn Kiệt xem trước khi gửi.

---

Kính gửi thầy,

Nhóm NT219 Topic 01 (Phạm Minh Dũng — 25520376, Nguyễn Tuấn Kiệt — 25520957) có hai câu hỏi muốn xin ý kiến thầy trước khi hoàn thiện báo cáo cuối.

**Câu hỏi 1 — Ảnh hưởng của việc đọc trước `Attack_traces`**

Trước lượt chạy final test ngày 31/12/2026, trong một phiên làm việc của nhóm, toàn bộ 10.000 nhãn của tập `Attack_traces` đã được đọc (kèm đếm phân phối nhãn, kích thước trace và metadata). Không có inference hay chỉ số nào được tính trên tập này tại thời điểm đó. Sau đó, lệnh đánh giá cuối chỉ chạy một lần duy nhất bằng script đã đóng băng tại commit `91ea216`.

Nhóm xin hỏi: việc đọc trước toàn bộ nhãn và thống kê cơ bản theo cách trên ảnh hưởng như thế nào đến tính hợp lệ của final test, và đến cách nhóm nên trình bày hoặc đánh giá kết quả SR-02 ("kết quả đúng trên dữ liệu không dùng để chọn mô hình")?

**Câu hỏi 2 — M1 có đủ cho SR-04 không**

Để so sánh trước/sau đối sách (SR-04), nhóm dùng đối sách mô phỏng M1: dịch cửa sổ trace ngẫu nhiên trên cùng dữ liệu gốc, không đo trên firmware có chỉnh sửa thật. Kết quả trên validation: số mẫu đạt Welch giảm từ 112 xuống 0 ở D = 50 và D = 100, và phục hồi lên 109 và 105 sau khi căn chỉnh lại cửa sổ.

Nhóm xin hỏi: đối sách mô phỏng M1 theo cách trên có đủ phạm vi để kết luận SR-04 ("so sánh đối sách dùng cùng điều kiện và ngân sách trace") hay không? Nếu chưa đủ, nhóm cần bổ sung gì để kết luận SR-04 hợp lệ trong phạm vi đồ án?

Nhóm xin cảm ơn thầy.
