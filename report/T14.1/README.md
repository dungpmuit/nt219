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
