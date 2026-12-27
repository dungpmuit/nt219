# NT219 · Tuần 4 · T14.2 — Tóm tắt phân bố, độ ổn định và quy tắc loại trace

**Bản v0.2 · 27/12/2026 · Dũng lập hồ sơ · Chờ Kiệt duyệt chéo**

Phạm Minh Dũng phụ trách. Nguyễn Tuấn Kiệt duyệt chéo.

Nguồn dữ liệu: kết quả QC duyệt chéo độc lập tại commit `39b9271` (25/12/2026), chạy bằng `src/qc/qc_dev.py` với `configs/e1.json` SHA-256 `c45ee5eea25dae3de743fd58a0220e7519a8a1013e1f161a014ce301d72c730e`. Hồ sơ T14.1 nằm riêng tại `report/T14.1/README.md`. Bản v0.2 sửa theo nhận xét duyệt chéo của Kiệt: bổ sung kết quả so hai nửa theo chỉ số, sửa diễn giải drift, đúng quy tắc loại của `qc_dev.py` và thứ tự chạy so với E1.

## Quy tắc loại trace

Quy tắc được áp dụng bởi `src/qc/qc_dev.py` trong lượt QC duyệt chéo. Code chỉ loại trace theo ba điều kiện dưới đây; các kiểm tra còn lại chỉ ghi nhận.

| Điều kiện | Hành động | Trường trong `qc_log.json` |
| --- | --- | --- |
| Trace hằng (min = max trên toàn trace) | Loại | `constant_traces` |
| Hơn 1% mẫu chạm biên int8 (−128 hoặc 127) | Loại | `samples_at_int8_limit` |
| Có giá trị không hữu hạn khi ép kiểu `float32` (NaN/Inf) | Loại | gộp trong `excluded`, không ghi riêng |
| Trace trùng nội dung | Ghi nhận, không loại | `duplicate_traces` |
| Miền giá trị trong int8 | Ghi nhận, không loại | `range` |
| Lag ≠ 0 so với trace trung bình train | Ghi nhận, không loại | `lag_counts` |
| Tương quan với trace trung bình train | Ghi nhận, không loại | `corr_with_mean` |

`qc_dev.py` **không** chứa quy tắc loại theo shape hay dtype. Hai mục này thuộc lượt kiểm tra toàn vẹn của T14.1 (`integrity_run.json` kiểm shape `(700,)`, dtype `int8`, NaN/Inf theo từng dòng manifest).

Thứ tự chạy: lượt QC bắt đầu lúc **14:15 ngày 25/12/2026**, sau E1 (13:45 cùng ngày). Vì không trace nào bị loại (`excluded = 0`), tập trace mà E1 đã dùng và kết quả E1 không thay đổi.

Trước khi đọc dữ liệu, `src/data/dev.py::check_inputs` đối chiếu SHA-256 của dataset, manifest và tệp split với giá trị khóa trong `configs/e1.json`; sai mã băm thì dừng. `load_dev` sau đó đối soát từng dòng manifest với split (`split` và `qc_flag` phải khớp) và yêu cầu đúng 50.000 chỉ số liên tục 0..49999. Như vậy nội dung manifest và split mà lượt QC đọc được xác nhận qua mã băm khóa trong config.

## Kết quả QC tổng hợp

| Tập | Nhóm | Trước QC | Bị loại | Sau QC | Shape | dtype | Min | Max | Mẫu chạm biên |
| --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: |
| train | A | 20.015 | 0 | 20.015 | (700,) | int8 | −66 | 47 | 0 |
| train | B | 19.985 | 0 | 19.985 | (700,) | int8 | −66 | 47 | 0 |
| train | A+B | 40.000 | 0 | 40.000 | (700,) | int8 | −66 | 47 | 0 |
| val | A | 5.004 | 0 | 5.004 | (700,) | int8 | −66 | 46 | 0 |
| val | B | 4.996 | 0 | 4.996 | (700,) | int8 | −66 | 47 | 0 |
| val | A+B | 10.000 | 0 | 10.000 | (700,) | int8 | −66 | 47 | 0 |
| **Tổng** | — | **50.000** | **0** | **50.000** | — | — | — | — | — |

Danh sách trace bị loại: [`trace_bi_loai.csv`](trace_bi_loai.csv) chỉ có hàng tiêu đề. **Không có trace nào bị loại.**

Số trace bị loại theo từng tiêu chí thực áp dụng của `qc_dev.py`:

| Tiêu chí loại | Ngưỡng | Số trace bị loại |
| --- | --- | ---: |
| Trace hằng (min = max) | toàn trace | 0 |
| Mẫu chạm biên int8 | > 1% mẫu/trace | 0 |
| NaN/Inf khi ép `float32` | bất kỳ giá trị | 0 |
| **Tổng (`excluded`)** | | **0** |

`duplicate_traces = 0` (ghi nhận): không có trace trùng nội dung.

## Phân bố biên độ

Miền giá trị thực tế: `[−66, 47]`, hẹp so với biên int8 `[−128, 127]`. Không có mẫu nào chạm biên int8 (`samples_at_int8_limit = 0` trên toàn 50.000 trace).

| Thống kê | Giá trị |
| --- | --- |
| Trung bình (mức trung bình của từng trace) | khoảng −11,59 |
| Độ lệch chuẩn (std của từng trace) | khoảng 25,75 |

Phân bố biên độ theo tập (train / val) và theo nhóm (A / B) trùng khít nhau, phù hợp với giả định rằng biên độ nền không phụ thuộc nhãn G1 trực tiếp.

![Trace mẫu theo tập và nhóm A/B](hinh1_trace_mau.png)

![Phân bố biên độ theo tập và nhóm A/B](hinh2_phan_bo.png)

Cân bằng nhóm trong development: nhóm A — 25.019 trace, nhóm B — 24.981 trace. Chênh lệch 38 trace (< 0,2%). Nhóm nhỏ hơn là **B với 24.981 trace**.

Ngân sách cân bằng A/B tối đa cho E1:
- Development (train + val): **24.981 mỗi nhóm**
- Train: **19.985 mỗi nhóm**
- Val: **4.996 mỗi nhóm**

## Độ ổn định theo block

Development chia thành 50 khối, mỗi khối 1.000 trace theo thứ tự chỉ số:

![Mức trung bình và độ lệch chuẩn theo khối chỉ số](hinh3_theo_khoi.png)

| Chỉ số | Khoảng dao động (50 khối) | ANOVA p | Spearman ρ / p |
| --- | --- | --- | --- |
| Mức trung bình (mean per trace) | [−11,69, −11,47], biên độ 0,22 | p ≈ 0 | ρ = 0,44, p = 0,0014 |
| Độ lệch chuẩn (std per trace) | [25,71, 25,78], biên độ 0,07 | p ≈ 0,00016 | ρ = 0,18, p = 0,22 |

Mức trung bình có xu hướng theo chỉ số trace (Spearman có ý nghĩa). Biên độ xu hướng là 0,22 đơn vị int8 trên toàn 50.000 trace — nhỏ so với độ lệch chuẩn 25,75. Độ lệch chuẩn ổn định, không có xu hướng theo chỉ số. Vì chỉ số trace chưa được xác nhận là thứ tự đo (xem **Hạn chế**), xu hướng này được ghi nhận theo chỉ số, không khẳng định là drift theo thời gian thu nhận.

Tương quan từng trace với trace trung bình của train: mean = 0,9954, min = 0,9750. Căn chỉnh tốt, không có trace ngoại lai.

Cân bằng nhóm theo block: χ² = 34,69, p = 0,939. Nhãn A/B được phân bổ đều theo chỉ số trace, không có block lệch nhóm đáng kể.

## So sánh nửa đầu với nửa sau theo chỉ số

Welch t-test hai nửa 25.000 trace theo chỉ số, hiệu chỉnh Holm α = 0,05:

| Phép đo | Giá trị |
| --- | --- |
| max \|t\| | **10,07** |
| Số điểm Holm | **71** |

Đây là dấu hiệu trôi đáng chú ý nhất trong hồ sơ: mức trung bình giữa hai nửa khác nhau có ý nghĩa thống kê tại 71/700 mẫu. Kết hợp với xu hướng theo khối chỉ số ở trên, hồ sơ ghi nhận có khác biệt phân bố theo chỉ số trace.

E1 cũng chia development theo hai cách, ngẫu nhiên và theo chỉ số. Cả hai nửa theo chỉ số đều phát hiện rò rỉ G1 (91 và 71 điểm Holm, trùng nhau 61, đỉnh cùng ở mẫu 492), nên kết luận G1 của E1 vẫn giữ. Split s-v0 giữ nguyên. Khác biệt theo chỉ số được ghi là giới hạn, cần lưu ý khi làm pipeline tiền xử lý tuần 5.

## Độ trễ thời gian (lag)

Lag ước lượng bằng tương quan chéo với trace trung bình của train (cửa sổ ±20 mẫu):

| Lag (mẫu) | Số trace | Tỷ lệ |
| --- | ---: | ---: |
| −1 | 1.849 | 3,7% |
| 0 | 46.372 | 92,7% |
| +1 | 1.779 | 3,6% |

Khoảng 7,3% trace có lag ≠ 0 (±1 mẫu). Dataset gốc ghi `desync = 0` nhưng lag nhỏ vẫn xuất hiện, có thể do biến thiên số hóa. Điều này được **ghi nhận** làm giới hạn; E1 chạy không căn chỉnh thêm. Nếu pipeline tiền xử lý tuần 5 cần căn chỉnh, cần ghi rõ trong config.

## Hạn chế

- Không có session ID hoặc thứ tự đo xác nhận. Chỉ số trace chưa được xác nhận là thứ tự thu nhận hay thứ tự lưu trữ; mọi nhận xét "theo chỉ số" (khối, xu hướng, hai nửa) được đọc trong giới hạn đó.
- Lag ±1 chưa được xác nhận là dịch thời gian thực hay artefact số hóa.
- So sánh hai nửa theo chỉ số ghi nhận khác biệt có ý nghĩa (max |t| = 10,07; 71 điểm Holm) nhưng chưa kết luận được nguyên nhân vì thiếu metadata thu nhận.

## Nguồn truy xuất

| Mục | Giá trị |
| --- | --- |
| Commit duyệt chéo | `39b9271` ngày 25/12/2026 |
| Script QC | `src/qc/qc_dev.py` (commit `e2f54da`) |
| Nạp dữ liệu | `src/data/dev.py` (kiểm SHA-256 và đối soát manifest/split) |
| Config | `configs/e1.json` SHA-256 `c45ee5eea25dae3de743fd58a0220e7519a8a1013e1f161a014ce301d72c730e` |
| Log QC | `report/T14-duyet-cheo/qc_log.json` |
| Bảng theo tập/nhóm | `report/T14-duyet-cheo/qc_theo_tap_va_nhom.csv` |
| Bảng theo khối | `report/T14-duyet-cheo/qc_theo_khoi.csv` |
| Danh sách loại | `report/T14-duyet-cheo/trace_bi_loai.csv` |
| Hình 1 (trace mẫu) | `report/T14-duyet-cheo/hinh1_trace_mau.png` |
| Hình 2 (phân bố) | `report/T14-duyet-cheo/hinh2_phan_bo.png` |
| Hình 3 (theo khối) | `report/T14-duyet-cheo/hinh3_theo_khoi.png` |

Hồ sơ này tham chiếu trực tiếp bộ QC chung tại commit `39b9271` làm căn cứ truy xuất; các bản sao dùng trong README nằm tại `report/T14.2/`.

## Phiếu bàn giao và duyệt chéo

Bàn giao của Dũng là **v0.2 ngày 27/12/2026**. Bộ minh chứng dùng chung do Kiệt đăng tại [commit `39b9271`](https://github.com/dungpmuit/nt219/tree/39b92717176df5098873d8c833b1dcdddeb7efc3/report/T14-duyet-cheo). Nguyễn Tuấn Kiệt ghi kết quả duyệt riêng cho [dòng T14.2](https://docs.google.com/spreadsheets/d/1zwi1Nn0W7cZRH88pgeWxW4Jkujk4kCkSueZCsldWxSA/edit?gid=411426814&range=M8:P8).

| Phần hồ sơ | Tệp trong bộ minh chứng chung |
| --- | --- |
| Bảng tổng hợp theo tập và nhóm | `qc_theo_tap_va_nhom.csv` |
| Bảng tổng hợp theo khối chỉ số | `qc_theo_khoi.csv` |
| Hình minh họa | `hinh1_trace_mau.png`, `hinh2_phan_bo.png`, `hinh3_theo_khoi.png` |
| Danh sách trace bị loại | `trace_bi_loai.csv` |
| Nhật ký QC | `qc_log.json` |

Kiệt ghi phiên bản đã xem, nhận xét và kết quả duyệt vào ô N8.

## Biểu đồ độ dài theo tập và nhóm

![Số trace sau QC được ghi ở độ dài 700 mẫu cho train A, train B, validation A và validation B](phan_bo_do_dai_trace.png)

Hình tổng hợp cột `so_mau` và số trace sau QC của bốn nhóm trong [bảng QC tại commit `39b9271`](https://github.com/dungpmuit/nt219/blob/39b92717176df5098873d8c833b1dcdddeb7efc3/report/T14-duyet-cheo/qc_theo_tap_va_nhom.csv). Bảng ghi cùng một độ dài **700 mẫu/trace** cho train A (20.015), train B (19.985), validation A (5.004) và validation B (4.996), tổng cộng **50.000 trace**.

## Đối chiếu phản hồi của Kiệt

| Mục Kiệt yêu cầu làm rõ | Trạng thái trong bản v0.2 |
| --- | --- |
| Quy tắc, ngưỡng và danh sách loại | Mục **Quy tắc loại trace** liệt kê đúng ba điều kiện loại của `qc_dev.py` kèm trường log tương ứng; số bị loại theo từng tiêu chí đều 0; `trace_bi_loai.csv` rỗng phù hợp với `excluded = 0`. |
| Khác biệt hai nửa theo chỉ số | Mục **So sánh nửa đầu với nửa sau theo chỉ số**: max \|t\| = 10,07; 71 điểm Holm. Trong E1, cả hai nửa theo chỉ số đều phát hiện rò rỉ G1 (91 và 71 điểm Holm, trùng 61). |
| Drift "theo thứ tự thu nhận" | Đã sửa thành "xu hướng theo chỉ số trace" ở mục **Độ ổn định theo block**; phần Hạn chế vẫn ghi chỉ số chưa được xác nhận là thứ tự đo. |
| Quy tắc loại shape/dtype | Đã bỏ khỏi bảng quy tắc. `qc_dev.py` không kiểm shape/dtype; hai mục này do lượt toàn vẹn T14.1 kiểm trong `integrity_run.json`. |
| "Áp dụng trước khi chốt E1" | Đã sửa: QC chạy 14:15, sau E1 13:45 ngày 25/12/2026; 0 trace bị loại nên kết quả không đổi. |
| Phân bố theo tập và nhóm | `qc_theo_tap_va_nhom.csv` đủ số liệu bốn tổ hợp; `hinh2_phan_bo.png` so sánh theo tập và theo nhóm; thêm hình phân bố độ dài ở mục **Biểu đồ độ dài**. |
| Độ dài | 700 mẫu/trace ở cả bốn nhóm, kèm hình phân bố độ dài riêng. |
| Jitter, trigger và metadata | Lag ±1 được ghi nhận định lượng; trigger giữa các phiên và session ID vẫn chưa có metadata — mục này còn mở cho đến khi có thông tin thu nhận. |

T14.2 vẫn **Chờ nghiệm thu**.
