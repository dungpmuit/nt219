# NT219 · Phiếu bàn giao tuần 4 của Phạm Minh Dũng

Phạm Minh Dũng phụ trách T14.1, T14.2 và T15.1. Nguyễn Tuấn Kiệt duyệt chéo. Trạng thái khi lập phiếu là **Chờ nghiệm thu** cho cả ba task. [Bảng theo dõi tuần 4](https://docs.google.com/spreadsheets/d/1zwi1Nn0W7cZRH88pgeWxW4Jkujk4kCkSueZCsldWxSA/edit?gid=411426814&range=A7:P9)

## T14.1 · Hồ sơ kiểm tra toàn vẹn

Hồ sơ trên GitHub nằm tại `report/T14.1/` và gồm `README.md`, `integrity_summary.csv`, `integrity_errors.csv` và `integrity_run.json`.

Kết quả ghi trong hồ sơ là **0 lỗi trong phạm vi kiểm tra toàn vẹn** của lượt đã lưu. Khi duyệt, Kiệt ghi rõ minh chứng dùng cho các mục chưa thể hiện trong bảng tổng hợp và mục nào còn thiếu căn cứ theo tiêu chí ở dòng 7.

## T14.2 · Hồ sơ tổng hợp QC

Bản Dũng dùng để bàn giao là **v0.1 ngày 26/12/2026**, lưu tại `report/T14.2/README.md` trong bản trên máy.

Bộ minh chứng dùng chung do Kiệt đăng ở `report/T14-duyet-cheo/` tại commit `39b9271`.

| Nội dung | Minh chứng |
| --- | --- |
| Bảng tổng hợp | `qc_theo_tap_va_nhom.csv`, `qc_theo_khoi.csv` |
| Biểu đồ | `hinh1_trace_mau.png`, `hinh2_phan_bo.png`, `hinh3_theo_khoi.png` |
| Danh sách loại và nhật ký | `trace_bi_loai.csv`, `qc_log.json` |

Khi ghi nhận xét, Kiệt xác nhận phiên bản đã xem và ghi rõ các mục còn thiếu thông tin thu nhận. Chỉ số trace chưa được xác nhận là thứ tự đo.

## T15.1 · Hồ sơ bàn giao E1

Bản Dũng dùng để bàn giao là **v0.2 ngày 26/12/2026**, lưu tại `report/T15.1/README.md` trong bản trên máy. Phiếu theo dõi phiên bản bàn giao ghi nhận protocol, cấu hình tham chiếu và bảng mẫu trong mục **Mẫu đầu ra** của bản v0.2.

README v0.2 trên máy của Dũng đã có **mẫu bảng ghi nhận kết quả để điền** và **mẫu log bàn giao**. Kiệt xem hai mục **Mẫu ghi nhận kết quả bàn giao** và **Mẫu log bàn giao** ở cuối README khi duyệt bản v0.2.

T15.1 vẫn **Chờ nghiệm thu**. Kết quả thực hiện của T15.2 được theo dõi riêng ở dòng 10.

## Đối chiếu phản hồi của Kiệt

Ba README trên máy của Dũng đã được bổ sung. Cả ba task vẫn **Chờ nghiệm thu**.

| Task | Đã bổ sung hoặc xác minh | Còn mở khi duyệt |
| --- | --- | --- |
| T14.1 | SHA-256 của bản manifest lưu trên máy, bản trên `main` tại `e7d8813` và giá trị trong log toàn vẹn khớp nhau. Tổng số trace theo train/validation cũng khớp giữa hai báo cáo. | Log T18.2 xác nhận danh sách ID của split khớp manifest. Chưa có minh chứng đối chiếu từng ID mà lượt T14.1 thực đọc. Cấu hình QC chung ghi đường dẫn manifest, nhưng log chưa xác nhận nội dung manifest và split thực đọc ở lượt QC đó. |
| T14.2 | Bản trên máy có hình riêng về độ dài trace theo bốn nhóm train/validation × A/B, lấy từ bảng QC của Kiệt. Tệp split được cấu hình QC tham chiếu có cùng nội dung ở `39b9271` và `e7d8813`. Log ghi 0 trace bị loại, khớp với CSV chỉ có hàng tiêu đề. | Còn chờ xác nhận điều kiện loại thực tế. Phần jitter và trigger chưa xác nhận được do thiếu metadata thu nhận. Hồ sơ nguồn T17.1 ghi thiếu mã phiên, thời điểm đo và mô tả trigger. Chỉ số trace chưa được xác nhận là thứ tự đo. |
| T15.1 | README v0.2 trên máy có mẫu bảng ghi nhận kết quả bàn giao và mẫu log bàn giao. Mã băm cấu hình trong log QC và log E1 cùng khớp với tệp trên `main` tại `e7d8813`. | Còn chờ xác nhận phiên bản protocol v0.2 được xem và hai đầu ra thực nghiệm dùng khi nghiệm thu gồm bảng kết quả mẫu và log mẫu. Hai mẫu hành chính đã thêm phục vụ ghi nhận bàn giao. |

Trên [nhánh main tại commit `e7d8813`](https://github.com/dungpmuit/nt219/tree/e7d88131fdceb7cdca1f626f3d01caf0fb43817b), Git đã theo dõi bộ QC chung trong `report/T14-duyet-cheo/`, `src/qc/`, `configs/e1.json` và các tệp log E1 hiện có. Các README cập nhật và hình độ dài mới hiện nằm trên máy Dũng.

**Minh chứng nguồn từ T18.2.** [Log kiểm tra split](https://github.com/dungpmuit/nt219/blob/e7d88131fdceb7cdca1f626f3d01caf0fb43817b/experiments/logs/t18.2-split.json) ghi kết quả đạt cho việc đối chiếu danh sách ID của split với manifest và xác nhận split development chỉ có train/validation. Mã băm manifest trong log T18.2 khớp với log toàn vẹn T14.1. Mã băm split development cũng khớp với tệp trên `main`. Minh chứng này xác nhận danh sách đầu vào đã lưu. Việc đối chiếu từng ID mà lượt T14.1 thực đọc và xác nhận mã băm đầu vào tại lúc chạy QC chung vẫn còn mở.

**Phạm vi đánh giá T14.2.** Tiêu chí ở dòng 8 yêu cầu ghi nhận jitter hoặc ổn định trigger khi đo được. [Hồ sơ nguồn T17.1](https://docs.google.com/spreadsheets/d/1zwi1Nn0W7cZRH88pgeWxW4Jkujk4kCkSueZCsldWxSA/edit?gid=411426814&range=M13) ghi rõ nguồn không cung cấp mã phiên, thời điểm đo hoặc mô tả trigger. Phiếu ghi nhận giới hạn đó. Điều kiện loại thực tế vẫn cần minh chứng riêng.

## Ghi kết quả duyệt

Kiệt ghi phiên bản đã xem, nhận xét và kết quả riêng cho từng task tại các ô dưới đây. Nếu bản trên máy chưa được cung cấp để xem, ghi rõ phần hồ sơ còn chờ.

| Task | Ô ghi kết quả |
| --- | --- |
| T14.1 | [N7](https://docs.google.com/spreadsheets/d/1zwi1Nn0W7cZRH88pgeWxW4Jkujk4kCkSueZCsldWxSA/edit?gid=411426814&range=N7) |
| T14.2 | [N8](https://docs.google.com/spreadsheets/d/1zwi1Nn0W7cZRH88pgeWxW4Jkujk4kCkSueZCsldWxSA/edit?gid=411426814&range=N8) |
| T15.1 | [N9](https://docs.google.com/spreadsheets/d/1zwi1Nn0W7cZRH88pgeWxW4Jkujk4kCkSueZCsldWxSA/edit?gid=411426814&range=N9) |
