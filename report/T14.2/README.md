# NT219 · Tuần 4 · T14.2 — Tóm tắt phân bố, độ ổn định và quy tắc loại trace

**Bản nháp v0.1 · 26/12/2026 · Dũng lập hồ sơ · Chờ Kiệt duyệt chéo**

Phạm Minh Dũng phụ trách. Nguyễn Tuấn Kiệt duyệt chéo.

Nguồn dữ liệu: kết quả QC duyệt chéo độc lập tại commit `39b9271` (25/12/2026), chạy bằng `src/qc/qc_dev.py` với `configs/e1.json` SHA-256 `c45ee5eea25dae3de743fd58a0220e7519a8a1013e1f161a014ce301d72c730e`. Các file tham chiếu thuộc GitHub `dungpmuit/nt219`, chưa có trong local repo (local đang ở `f2f1994`). Hồ sơ T14.1 nằm riêng tại `report/T14.1/README.md`.

## Quy tắc loại trace

Quy tắc được ghi nhận trong `src/qc/qc_dev.py` (commit `e2f54da`) và áp dụng trước khi chốt E1:

| Điều kiện | Hành động |
| --- | --- |
| Sai shape hoặc dtype | Loại |
| Có NaN hoặc Inf | Loại |
| Trace hằng (min bằng max trên toàn trace) | Loại |
| Hơn 1% mẫu chạm biên int8 (−128 hoặc 127) | Loại |
| Biên độ lạ nhưng trong dải int8 | Ghi nhận, không tự loại |
| Lag ≠ 0 so với trace trung bình | Ghi nhận, không tự loại |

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

| Tiêu chí loại | Ngưỡng | Số trace bị loại |
| --- | --- | ---: |
| Sai shape | ≠ (700,) | 0 |
| Sai dtype | ≠ int8 | 0 |
| Có NaN/Inf | bất kỳ | 0 |
| Trace hằng (min = max) | toàn trace | 0 |
| Mẫu chạm biên int8 | > 1% mẫu | 0 |
| **Tổng** | | **0** |

## Phân bố biên độ

Miền giá trị thực tế: `[−66, 47]`, hẹp hơn nhiều so với biên int8 `[−128, 127]`. Không có mẫu nào ở biên int8 (rail_low = 0, rail_high = 0 trên toàn 50.000 trace).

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

Mức trung bình có drift nhỏ theo thứ tự thu nhận (Spearman có ý nghĩa). Biên độ drift là 0,22 đơn vị int8 trên toàn 50.000 trace — nhỏ so với độ lệch chuẩn 25,75. Độ lệch chuẩn ổn định, không có xu hướng theo thứ tự.

Tương quan từng trace với trace trung bình của train: mean = 0,9954, min = 0,9750. Căn chỉnh tốt, không có trace ngoại lai.

Cân bằng nhóm theo block: χ² = 34,69, p = 0,939. Nhãn A/B được phân bổ đều theo thứ tự trace, không có block lệch nhóm đáng kể.

## Độ trễ thời gian (lag)

Lag ước lượng bằng tương quan chéo với trace trung bình của train (cửa sổ ±20 mẫu):

| Lag (mẫu) | Số trace | Tỷ lệ |
| --- | ---: | ---: |
| −1 | 1.849 | 3,7% |
| 0 | 46.372 | 92,7% |
| +1 | 1.779 | 3,6% |

Khoảng 7,3% trace có lag ≠ 0 (±1 mẫu). Dataset gốc ghi `desync = 0` nhưng lag nhỏ vẫn xuất hiện, có thể do biến thiên số hóa. Điều này được **ghi nhận** làm giới hạn; E1 chạy không căn chỉnh thêm. Nếu pipeline tiền xử lý tuần 5 cần căn chỉnh, cần ghi rõ trong config.

## Hạn chế

- Không có session ID hoặc thứ tự đo xác nhận. Drift nhỏ theo chỉ số trace có thể là thứ tự thu nhận hoặc thứ tự lưu trữ; không phân biệt được.
- Lag ±1 chưa được xác nhận là dịch thời gian thực hay artefact số hóa.
- Thống kê theo block dùng chỉ số trace (không phải thứ tự đo xác nhận), ghi theo đúng quy ước `src/qc/qc_dev.py`.

## Quy tắc thực sự được áp dụng trong lượt QC

`qc_log.json` ghi `command: "python -m src.qc.qc_dev configs/e1.json report/T14-duyet-cheo"` và `config_sha256`. Script `src/qc/qc_dev.py` tại commit `e2f54da` áp dụng các kiểm tra sau, và log ghi kết quả thực tế của từng kiểm tra:

| Kiểm tra | Trường trong log | Kết quả |
| --- | --- | --- |
| Miền giá trị (ghi nhận, không loại) | `range: [-66, 47]` | Ghi nhận |
| Mẫu chạm biên int8 | `samples_at_int8_limit: 0` | 0 mẫu |
| Trace hằng (min = max) | `constant_traces: 0` | 0 trace |
| Trace trùng nội dung | `duplicate_traces: 0` | 0 trace |
| Lag ≠ 0 (ghi nhận, không loại) | `lag_counts: {"-1": 1849, "0": 46372, "+1": 1779}` | Ghi nhận |
| Tương quan với trace trung bình (ghi nhận) | `corr_with_mean: {mean: 0.9954, min: 0.9750}` | Ghi nhận |
| Tổng trace bị loại | `excluded: 0` | **0 trace bị loại** |

Log không ghi riêng các kiểm tra shape/dtype/NaN/Inf vì những mục này đã được xác nhận ở lượt toàn vẹn T14.1 trước đó. `excluded: 0` là tổng hợp tất cả tiêu chí loại. Giới hạn: log không ghi số lượng trace bị loại theo từng tiêu chí riêng lẻ (vì tất cả đều 0).

## Nguồn truy xuất

| Mục | Giá trị |
| --- | --- |
| Commit duyệt chéo | `39b9271` ngày 25/12/2026 |
| Script QC | `src/qc/qc_dev.py` (commit `e2f54da`) |
| Config | `configs/e1.json` SHA-256 `c45ee5eea25dae3de743fd58a0220e7519a8a1013e1f161a014ce301d72c730e` |
| Log QC | `report/T14-duyet-cheo/qc_log.json` |
| Bảng theo tập/nhóm | `report/T14-duyet-cheo/qc_theo_tap_va_nhom.csv` |
| Bảng theo khối | `report/T14-duyet-cheo/qc_theo_khoi.csv` |
| Danh sách loại | `report/T14-duyet-cheo/trace_bi_loai.csv` |
| Hình 1 (trace mẫu) | `report/T14-duyet-cheo/hinh1_trace_mau.png` |
| Hình 2 (phân bố) | `report/T14-duyet-cheo/hinh2_phan_bo.png` |
| Hình 3 (theo khối) | `report/T14-duyet-cheo/hinh3_theo_khoi.png` |

Tất cả file trên thuộc GitHub `dungpmuit/nt219`, chưa có trong local repo. Hồ sơ này tham chiếu trực tiếp đến commit đó làm căn cứ truy xuất.

## Phiếu bàn giao và duyệt chéo

Bản bàn giao của Dũng là **v0.1 ngày 26/12/2026**. Bộ minh chứng dùng chung do Kiệt đăng tại [commit `39b9271`](https://github.com/dungpmuit/nt219/tree/39b92717176df5098873d8c833b1dcdddeb7efc3/report/T14-duyet-cheo). Nguyễn Tuấn Kiệt ghi kết quả duyệt riêng cho [dòng T14.2](https://docs.google.com/spreadsheets/d/1zwi1Nn0W7cZRH88pgeWxW4Jkujk4kCkSueZCsldWxSA/edit?gid=411426814&range=M8:P8).

| Phần hồ sơ | Tệp trong bộ minh chứng chung |
| --- | --- |
| Bảng tổng hợp theo tập và nhóm | `qc_theo_tap_va_nhom.csv` |
| Bảng tổng hợp theo khối chỉ số | `qc_theo_khoi.csv` |
| Hình minh họa | `hinh1_trace_mau.png`, `hinh2_phan_bo.png`, `hinh3_theo_khoi.png` |
| Danh sách trace bị loại | `trace_bi_loai.csv` |
| Nhật ký QC | `qc_log.json` |

Chỉ số trace chưa được xác nhận là thứ tự đo. Các nhận xét theo khối chỉ số được đọc trong giới hạn đó. Các mục cần thông tin thu nhận như độ ổn định của trigger giữa các phiên vẫn chờ minh chứng. Xem thêm mục **Hạn chế** của bản v0.1.

Kiệt ghi phiên bản đã xem, nhận xét và kết quả duyệt vào ô N8. Phiếu này ghi nhận bộ hồ sơ chung và phần tổng hợp riêng của Dũng.

## Đối chiếu phản hồi của Kiệt

| Mục Kiệt yêu cầu làm rõ | Minh chứng đã có và phần còn mở |
| --- | --- |
| Quy tắc, ngưỡng và danh sách loại | Bản v0.1 có mục **Quy tắc loại trace**. Log chung ghi **0 trace bị loại** và `trace_bi_loai.csv` có hàng tiêu đề `trace_id,ly_do`. Hồ sơ hiện chưa xác nhận đầy đủ điều kiện thực áp dụng hoặc số lượng theo từng lý do. Kết quả 0 trace bị loại chưa đủ căn cứ để ghi “không có trace vượt ngưỡng”. |
| Khác biệt theo chỉ số trace | Kiệt ghi nhận có khác biệt giữa hai nửa theo chỉ số. Chỉ số trace chưa được xác nhận là thứ tự đo và hồ sơ thiếu mã phiên. Nhận xét về ổn định theo thời gian và việc chấp nhận split vẫn cần xác nhận riêng. |
| Phân bố theo tập và nhóm | `qc_theo_tap_va_nhom.csv` có số liệu cho train A/B và validation A/B. `hinh2_phan_bo.png` trình bày so sánh theo tập và theo nhóm ở hai ô riêng. Bảng chưa đi kèm biểu đồ phân bố cho từng tổ hợp tập và nhóm. |
| Độ dài | Cột `so_mau` ghi 700 mẫu ở cả bốn nhóm. Hồ sơ hiện có số liệu độ dài trong bảng và chưa có hình phân bố độ dài riêng. |
| Jitter, trigger và metadata | Hồ sơ có ghi nhận về độ trễ theo mẫu và các giới hạn dữ liệu. Chưa có căn cứ xác nhận định lượng về trigger giữa các phiên. Những nhận xét phụ thuộc vào thứ tự đo hoặc mã phiên cần để ở trạng thái chưa xác nhận. |

Các tệp được đối chiếu nằm trong [bộ QC Kiệt đã đăng tại commit `39b9271`](https://github.com/dungpmuit/nt219/tree/39b92717176df5098873d8c833b1dcdddeb7efc3/report/T14-duyet-cheo). T14.2 vẫn **Chờ nghiệm thu**.

## Biểu đồ độ dài theo tập và nhóm

![Số trace sau QC được ghi ở độ dài 700 mẫu cho train A, train B, validation A và validation B](phan_bo_do_dai_trace.png)

Hình tổng hợp cột `so_mau` và số trace sau QC của bốn nhóm trong [bảng QC tại commit `39b9271`](https://github.com/dungpmuit/nt219/blob/39b92717176df5098873d8c833b1dcdddeb7efc3/report/T14-duyet-cheo/qc_theo_tap_va_nhom.csv). Bảng ghi cùng một độ dài **700 mẫu/trace** cho train A (20.015), train B (19.985), validation A (5.004) và validation B (4.996), tổng cộng **50.000 trace**.

Hình minh họa dữ liệu đã tổng hợp trong bảng QC. Các mục còn chờ về điều kiện loại thực tế và metadata thu nhận tiếp tục được ghi trong phần **Đối chiếu phản hồi của Kiệt**. T14.2 vẫn **Chờ nghiệm thu**.

## Xác minh nguồn split trong hồ sơ QC chung

Log QC chung ghi mã băm của cấu hình đã dùng. Tệp cấu hình có cùng mã băm trong bản đối chiếu và ghi tham chiếu đến `data/manifests/split_s-v0_dev.csv`. Tệp split ở commit QC `39b9271` có nội dung Git giống hệt bản ở `main` tại `e7d8813`.

Kết quả trên xác nhận phiên bản **tệp split được cấu hình tham chiếu**. Log hiện chưa ghi mã băm của từng đầu vào tại lúc chạy, nên chưa xác nhận riêng nội dung split hoặc manifest mà lượt QC đã đọc. Điều kiện loại thực tế và các mục phụ thuộc metadata thu nhận tiếp tục được theo dõi ở phần phản hồi của Kiệt.
