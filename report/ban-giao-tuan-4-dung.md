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

Ba README trên máy của Dũng đã bổ sung mục đối chiếu phản hồi. Cả ba task vẫn **Chờ nghiệm thu**.

| Task | Đã bổ sung hoặc xác minh | Còn chờ khi duyệt |
| --- | --- | --- |
| T14.1 | Ghi rõ kết quả PASS áp dụng cho kiểm tra toàn vẹn. Đối chiếu bảng QC chung cho số trace trước/sau QC theo tập và nhóm, miền giá trị và số mẫu chạm biên. | Xác nhận minh chứng đối chiếu từng ID và việc hai lượt dùng cùng phiên bản manifest và split. |
| T14.2 | Đối chiếu bảng và hình theo tập, nhóm, khối chỉ số và cột độ dài. Log ghi 0 trace bị loại, khớp với danh sách chỉ có hàng tiêu đề. Ghi nhận phản hồi về khác biệt theo chỉ số và giới hạn do thiếu metadata thu nhận. | Xác nhận điều kiện loại thực tế và cách ghi số lượng theo lý do. Làm rõ mức chi tiết của minh chứng theo từng tập và nhóm, cùng các mục về jitter và trigger còn thiếu căn cứ. Chỉ số trace chưa được xác nhận là thứ tự đo, nên phần ổn định theo thời gian và việc chấp nhận split vẫn còn mở. |
| T15.1 | Phân biệt phiếu v0.1 trên GitHub với protocol nháp v0.2 trên máy. Bản v0.2 có mẫu ghi nhận kết quả bàn giao và mẫu log bàn giao. | Xác nhận phiên bản protocol và cấu hình Kiệt đã xem, cùng mẫu đầu ra và log thực nghiệm dùng khi nghiệm thu. |

Trên [nhánh main tại commit `e7d8813`](https://github.com/dungpmuit/nt219/tree/e7d88131fdceb7cdca1f626f3d01caf0fb43817b), Git đã theo dõi bộ QC chung trong `report/T14-duyet-cheo/`, `src/qc/`, `configs/e1.json` và các tệp log E1 hiện có. Các phiên bản README trên máy được ghi riêng trong từng mục.

## Ghi kết quả duyệt

Kiệt ghi phiên bản đã xem, nhận xét và kết quả riêng cho từng task tại các ô dưới đây. Nếu bản trên máy chưa được cung cấp để xem, ghi rõ phần hồ sơ còn chờ.

| Task | Ô ghi kết quả |
| --- | --- |
| T14.1 | [N7](https://docs.google.com/spreadsheets/d/1zwi1Nn0W7cZRH88pgeWxW4Jkujk4kCkSueZCsldWxSA/edit?gid=411426814&range=N7) |
| T14.2 | [N8](https://docs.google.com/spreadsheets/d/1zwi1Nn0W7cZRH88pgeWxW4Jkujk4kCkSueZCsldWxSA/edit?gid=411426814&range=N8) |
| T15.1 | [N9](https://docs.google.com/spreadsheets/d/1zwi1Nn0W7cZRH88pgeWxW4Jkujk4kCkSueZCsldWxSA/edit?gid=411426814&range=N9) |
