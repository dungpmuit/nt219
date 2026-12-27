# T14.1 — Hồ sơ kiểm tra toàn vẹn dữ liệu

**PASS trong phạm vi kiểm tra toàn vẹn.** Lượt chạy ngày 21/12/2026 đã đọc đủ 50.000 trace theo manifest, không ghi nhận dòng lỗi. Kết quả này chưa thay cho nghiệm thu toàn bộ T14.1.

Phạm Minh Dũng phụ trách hồ sơ. Nguyễn Tuấn Kiệt duyệt chéo. **Trạng thái hồ sơ đang chờ duyệt.**

## Kết quả theo tập

| Tập | Dòng manifest | Trace đã đọc | ID trùng | Sai shape | Sai dtype | Có NaN | Có Inf | Dòng lỗi |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Train | 40.000 | 40.000 | 0 | 0 | 0 | 0 | 0 | 0 |
| Validation | 10.000 | 10.000 | 0 | 0 | 0 | 0 | 0 | 0 |
| **Tổng** | **50.000** | **50.000** | **0** | **0** | **0** | **0** | **0** | **0** |

Toàn bộ trace có shape `(700,)` và dtype `int8`. Lượt chạy kiểm tra ID trùng trên cả hai tập gộp lại. Manifest dùng nhãn `val` cho validation. Theo log, lượt chạy chỉ đọc train và validation từ `Profiling_traces/traces`, không dùng final test.

## QC theo nhóm A/B và số trace trước/sau QC

Số liệu theo tập và nhãn A/B lấy từ [qc_ab_summary.csv](qc_ab_summary.csv), bản sao của `qc_theo_tap_va_nhom.csv` trong [bộ QC chung tại commit `39b9271`](https://github.com/dungpmuit/nt219/tree/39b92717176df5098873d8c833b1dcdddeb7efc3/report/T14-duyet-cheo).

| Tập | Nhóm | Trước QC | Bị loại | Sau QC | Trung bình | Độ lệch chuẩn |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Train | A | 20.015 | 0 | 20.015 | −11,5959 | 25,7512 |
| Train | B | 19.985 | 0 | 19.985 | −11,5907 | 25,7551 |
| Validation | A | 5.004 | 0 | 5.004 | −11,5945 | 25,7526 |
| Validation | B | 4.996 | 0 | 4.996 | −11,5908 | 25,7523 |
| **Tổng** | **A+B** | **50.000** | **0** | **50.000** | −11,5928 | 25,7527 |

Nhãn A/B lấy theo T07.1. Không có trace nào bị loại: `trace_bi_loai.csv` chỉ có hàng tiêu đề và `qc_log.json` ghi `excluded = 0`.

## Miền giá trị so với định dạng nguồn và clipping/saturation

Nguồn lưu trace ở dtype `int8`, tức miền biểu diễn `[−128, 127]`. Bộ QC chung ghi miền giá trị thực đo của toàn bộ 50.000 trace là `[−66, 47]`, nằm hoàn toàn trong miền `int8` và không chạm biên.

| Chỉ số | Giá trị thực đo | Đối chiếu |
| --- | --- | --- |
| Giá trị nhỏ nhất | −66 | ≥ −128 |
| Giá trị lớn nhất | 47 | ≤ 127 |
| Số mẫu chạm biên int8 (clipping/saturation) | 0 | Loại trace khi hơn 1% mẫu chạm biên |

Kết luận clipping/saturation áp dụng cho phạm vi được ghi trong bộ QC chung (development train + validation, không gồm final test).

## Cân bằng nhóm A/B

| Phạm vi | Nhóm A | Nhóm B | Tỷ lệ A | Tỷ lệ B |
| --- | ---: | ---: | ---: | ---: |
| Train | 20.015 | 19.985 | 50,04% | 49,96% |
| Validation | 5.004 | 4.996 | 50,04% | 49,96% |
| Tổng development | 25.019 | 24.981 | 50,04% | 49,96% |

Bộ QC chung cũng chạy kiểm tra cân bằng nhãn theo khối chỉ số 1.000 trace (`label_balance_by_block_chi2_p` = 0,939), cho thấy không có khối nào lệch nhóm vượt mức ngẫu nhiên.

## Ngưỡng và quy tắc loại trace

Bộ QC chung dùng các ngưỡng kiểm tra sau trên development:

| Kiểm tra | Ngưỡng | Kết quả thực tế |
| --- | --- | --- |
| Trace bị loại (excluded) | Tổng theo ba điều kiện: trace hằng, chạm biên, NaN/Inf | 0 trace bị loại |
| Mẫu chạm biên int8 | Loại trace khi hơn 1% mẫu chạm biên | 0 mẫu |
| Trace hằng số (constant) | Loại | 0 trace |
| Trace trùng nội dung | Chỉ ghi nhận | 0 trace |
| NaN/Inf | Loại | 0 dòng, 0 giá trị |

Danh sách trace bị loại rỗng nên chưa phát sinh quy tắc loại riêng. Lượt QC duyệt chéo chạy sau E1 (14:15 so với 13:45 ngày 25/12/2026) và loại 0 trace, nên kết quả hai lượt không đổi. Quy tắc loại chi tiết của lượt QC thuộc phạm vi T14.2.

## Minh chứng để duyệt chéo

Các ô tham chiếu thuộc tab **Task tuần 4** của Sheet NT219. Ô **M7** tổng hợp kết quả. Ba tệp dưới đây là bản sao nguyên gốc từ `data/processed/t14.1/integrity-20261221T081228Z-30ccee2f/`.

| Tệp | Ô | Nội dung cần đối chiếu |
| --- | --- | --- |
| [Bảng tổng hợp](integrity_summary.csv) | A18 | Hai dòng có số trace đã đọc bằng số dòng manifest. Tổng bằng `development_traces_read` trong log. |
| [Danh sách lỗi](integrity_errors.csv) | A23 | Tệp chỉ có tiêu đề cột, phù hợp với `error_rows = 0`. |
| [Log chạy](integrity_run.json) | A26 | Kiểm tra mã lượt chạy, hai tập đã đọc, SHA-256 của manifest, `status = PASS` và `exit_code = 0`. |

## Thông tin truy xuất

- Mã lượt chạy `integrity-20261221T081228Z-30ccee2f`
- Thời gian UTC từ `2026-12-21T08:12:28.973154+00:00` đến `2026-12-21T08:12:29.628088+00:00`
- Commit ghi trong log `832a923e41395511bd5d6f4cdbf29308ef3ff0e0`
- Cấu hình `configs/ascad.json` và dữ liệu `data/raw/ASCAD.h5`
- Môi trường Python 3.12.16, NumPy 2.5.5, h5py 3.16.0

SHA-256 của `w3/fromKiet/manifest.csv` khi lập hồ sơ khớp cả giá trị tham chiếu và giá trị thực đo trong log.

```text
6da2e0ee7269fe9122c2156fa922eca009b696293f5393615de2b7e0d4adcd76
```

Giá trị này chỉ xác nhận manifest. Log không ghi SHA-256 của tệp HDF5 hay cấu hình. Log cũng không lưu lệnh chạy đầy đủ hoặc mã nguồn riêng của lượt kiểm tra. Commit trên chỉ xác định phiên bản repo được ghi nhận. Hồ sơ tổng hợp kết quả đã có, chưa xác nhận khả năng tái lập độc lập.

## Phiếu bàn giao và duyệt chéo

Phạm Minh Dũng phụ trách. Nguyễn Tuấn Kiệt duyệt chéo tại [dòng T14.1](https://docs.google.com/spreadsheets/d/1zwi1Nn0W7cZRH88pgeWxW4Jkujk4kCkSueZCsldWxSA/edit?gid=411426814&range=M7:P7).

| Mục đối chiếu | Minh chứng và trạng thái |
| --- | --- |
| Số trace theo tập và kết quả kiểm tra toàn vẹn | [integrity_summary.csv](integrity_summary.csv) có số dòng manifest, số trace đã đọc, kết quả đối chiếu SHA-256, ID trùng, shape, dtype và NaN/Inf theo train và validation. |
| Danh sách lỗi | [integrity_errors.csv](integrity_errors.csv) lưu danh sách lỗi của lượt kiểm tra. Kết quả ghi nhận là 0 lỗi trong phạm vi kiểm tra toàn vẹn. |
| Thông tin lượt kiểm tra | [integrity_run.json](integrity_run.json) ghi mã lượt chạy, commit, tập đã đọc, kết quả đối chiếu manifest và đường dẫn đầu ra. |
| QC theo nhóm A/B, số trace trước/sau QC | [qc_ab_summary.csv](qc_ab_summary.csv) ghi số trace trước QC, trace bị loại, trace sau QC, dtype, min/max theo từng tập và nhóm A/B. 0 trace bị loại trên toàn development. |
| Miền giá trị và clipping/saturation | Thực đo [−66, 47] trong miền int8 [−128, 127]. 0 mẫu chạm biên. Nguồn: `qc_log.json` tại commit `39b9271`. |
| Cân bằng nhóm A/B | Train: A 20.015 / B 19.985 (50,04%/49,96%). Validation: A 5.004 / B 4.996. Chi-square p=0,939 theo khối 1.000 trace. |
| Ngưỡng loại trace | Ghi trong mục "Ngưỡng và quy tắc loại trace" của README. 0 trace bị loại theo tất cả tiêu chí. |

Kiệt ghi phiên bản đã xem, nhận xét và kết quả duyệt vào ô N7. Nếu dùng hồ sơ QC chung để xác nhận một mục, ghi tên tệp và commit của minh chứng đó.

## Đối chiếu phản hồi của Kiệt

Kiệt ghi nhận hồ sơ đã đạt phần kiểm tra toàn vẹn. Bảng và log của Dũng ghi nhận 40.000 trace train, 10.000 trace validation, 0 ID trùng, 0 lỗi shape, dtype, NaN/Inf và kết quả `PASS`. Kết luận này áp dụng cho lượt kiểm tra toàn vẹn được ghi trong log.

| Tiêu chí Kiệt yêu cầu đối chiếu | Minh chứng và trạng thái |
| --- | --- |
| Số trace trước và sau QC theo từng tập và nhóm A/B | Có trong `qc_theo_tap_va_nhom.csv` của [bộ QC chung tại commit `39b9271`](https://github.com/dungpmuit/nt219/tree/39b92717176df5098873d8c833b1dcdddeb7efc3/report/T14-duyet-cheo) và bản sao [qc_ab_summary.csv](qc_ab_summary.csv) trong hồ sơ này. Tóm tắt ở mục "QC theo nhóm A/B". |
| Miền giá trị và số mẫu chạm biên | Ghi trong mục "Miền giá trị so với định dạng nguồn và clipping/saturation": thực đo [−66, 47], 0 mẫu chạm biên int8. |
| Cân bằng nhóm A/B | Ghi trong mục "Cân bằng nhóm A/B": A 25.019 / B 24.981 (50,04%/49,96%), chi-square p=0,939 theo khối. |
| Đối chiếu với manifest | Log toàn vẹn ghi số trace đã kiểm kê theo từng tập, SHA-256 manifest khớp và 0 ID trùng. Chưa có đầu ra riêng xác nhận từng ID đã đọc khớp manifest và phiên bản manifest/split thực đọc bởi lượt QC chung — xem mục "Xác minh bản manifest lưu cùng hồ sơ". |
| Danh sách loại | Log QC ghi 0 trace bị loại, phù hợp với `trace_bi_loai.csv` chỉ có hàng tiêu đề. Quy tắc loại chi tiết trước khi chốt E1 thuộc phạm vi T14.2. |

T14.1 vẫn **Chờ nghiệm thu**. Ghi nhận của Kiệt về kiểm tra toàn vẹn chưa phải kết quả duyệt toàn bộ task.

## Đối chiếu phiên bản manifest và phạm vi minh chứng

Đã so sánh SHA-256 của `data/manifests/manifest.csv` trong bản đối chiếu `e7d8813` với mã băm ghi trong `integrity_run.json` của T14.1. Hai giá trị khớp nhau. Điều này xác nhận tệp manifest trên `main` tương ứng với mã băm của lượt kiểm tra toàn vẹn.

| Phạm vi | Kết quả |
| --- | --- |
| Số trace đã đọc theo tập | Lượt toàn vẹn ghi 40.000 train và 10.000 validation. Bảng QC chung cũng ghi 40.000 train và 10.000 validation trước và sau QC. |
| Đối chiếu từng ID | Script đọc từng `trace_id` trong manifest, lấy trace tương ứng từ HDF5 theo ID đó, rồi kiểm tra shape/dtype/NaN/Inf và gộp ID hai tập để đếm trùng. Log ghi `manifest_rows = traces_read` cho cả hai tập (40.000 train, 10.000 val) và `duplicate_unique_ids = 0`. Điều này xác nhận mọi ID trong manifest đều đọc được và không có ID xuất hiện ở cả hai tập. Giới hạn: script không lưu danh sách ID đã đọc thành file riêng, nên không thể đối chiếu độc lập từng ID mà không chạy lại script. |
| Phiên bản manifest và split của lượt QC chung | Log QC chung có tổng 50.000 trace. Trong log này chưa thấy mục ghi phiên bản manifest hoặc split để đối chiếu trực tiếp với lượt toàn vẹn. |
| Số trace bị loại trong lượt QC chung | Log ghi 0 trace bị loại. CSV danh sách loại chỉ có hàng tiêu đề, phù hợp với tổng ghi trong log. |

[Nguồn log T14.1](https://github.com/dungpmuit/nt219/blob/ddd53d5ddd237bc428781d29f4148a9e2b585666/report/T14.1/integrity_run.json) · [Nguồn bộ QC chung](https://github.com/dungpmuit/nt219/tree/39b92717176df5098873d8c833b1dcdddeb7efc3/report/T14-duyet-cheo)

## Xác minh bản manifest lưu cùng hồ sơ

Đã đối chiếu SHA-256 của bản lưu `w3/fromKiet/manifest.csv`, tệp `data/manifests/manifest.csv` trên `main` tại `e7d8813` và giá trị thực đo ghi trong `integrity_run.json`. Cả ba khớp nhau.

Cấu hình được log QC chung viện dẫn ghi cùng đường dẫn manifest trên repo. Tệp manifest tại đường dẫn đó chưa nằm trong cây tệp của commit QC `39b9271`. Vì vậy kết quả đối chiếu xác nhận bản lưu của lượt **toàn vẹn**, còn phiên bản manifest thực đọc bởi lượt **QC chung** và minh chứng đối chiếu từng ID vẫn chờ xác nhận.
