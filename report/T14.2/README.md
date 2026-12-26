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

Danh sách trace bị loại: `report/T14-duyet-cheo/trace_bi_loai.csv` chỉ có hàng tiêu đề. **Không có trace nào bị loại.**

## Phân bố biên độ

Miền giá trị thực tế: `[−66, 47]`, hẹp hơn nhiều so với biên int8 `[−128, 127]`. Không có mẫu nào ở biên int8 (rail_low = 0, rail_high = 0 trên toàn 50.000 trace).

| Thống kê | Giá trị |
| --- | --- |
| Trung bình (mức trung bình của từng trace) | khoảng −11,59 |
| Độ lệch chuẩn (std của từng trace) | khoảng 25,75 |

Phân bố biên độ theo tập (train / val) và theo nhóm (A / B) trùng khít nhau, phù hợp với giả định rằng biên độ nền không phụ thuộc nhãn G1 trực tiếp. Hình `hinh2_phan_bo.png` tại commit `39b9271`.

Cân bằng nhóm trong development: nhóm A — 25.019 trace, nhóm B — 24.981 trace. Chênh lệch 38 trace (< 0,2%). Nhóm nhỏ hơn là **B với 24.981 trace**.

Ngân sách cân bằng A/B tối đa cho E1:
- Development (train + val): **24.981 mỗi nhóm**
- Train: **19.985 mỗi nhóm**
- Val: **4.996 mỗi nhóm**

## Độ ổn định theo block

Development chia thành 50 khối, mỗi khối 1.000 trace theo thứ tự chỉ số:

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
