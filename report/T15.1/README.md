# NT219 · Tuần 4 · T15.1 — Protocol, cấu hình và mẫu đầu ra E1

**Bản v0.3 · 27/12/2026 · Dũng lập hồ sơ · Kiệt duyệt chéo đạt ngày 27/12/2026**

Phạm Minh Dũng phụ trách. Nguyễn Tuấn Kiệt duyệt chéo.

Bản v0.3 sửa theo nhận xét duyệt chéo của Kiệt: sửa mô tả nhãn G1/G2 (G1 và G2 là hai cách gán nhãn A/B trên cùng tập trace; G2 làm đối chứng chứ không phải nhóm nhỏ hơn), sửa số trace A/B, diễn đạt lại câu hỏi nghiên cứu, và dọn các mục "trên máy"/"chưa push" đã cũ.

## Câu hỏi nghiên cứu và mục tiêu

**RQ1 / SR-01**: Trên cùng một tập 50.000 trace development, bit 0 của `sbox(p[2]^k[2]) ^ r_out` (masked, gán nhãn A/B) có phụ thuộc thống kê với trace đo được hay không, và mức phụ thuộc đó lớn hơn thế nào so với cùng phép kiểm khi dùng `sbox(p[2]^k[2])` chưa mask (nhãn A/B thay thế làm đối chứng)?

Trong E1, mỗi phép kiểm G1/G2/G3 chia cùng tập trace thành hai nhóm A/B theo một cách gán nhãn. G1 dùng nhãn masked làm mục tiêu chính; G2 dùng nhãn chưa mask làm đối chứng để kiểm tra xem leakage có chỉ xuất hiện ở phiên bản masked hay không. G3 xáo nhãn G1 làm đối chứng âm. Kết quả E1 là baseline thống kê, không phải tấn công key recovery; bằng chứng leakage được đánh giá bằng Welch t-test hai phía với hiệu chỉnh Holm.

## Dữ liệu và split

| Mục | Giá trị |
| --- | --- |
| Dataset | ASCAD v1 fixed key, `data/raw/ASCAD.h5` |
| SHA-256 dataset | `f56625977fb6db8075ab620b1f3ef49a2a349ae75511097505855376e9684f91` |
| Manifest | g-v0 · `data/manifests/manifest.csv` SHA-256 `6da2e0ee7269fe9122c2156fa922eca009b696293f5393615de2b7e0d4adcd76` |
| Split development | s-v0 · `split_s-v0_dev.csv` SHA-256 `ac752d70954dca1f4578ae615e397618f6b8a9d9bf9ab5556aceabb72c92e1ff` |
| Phạm vi | 50.000 trace development (train + val), không chạm final test |
| Split s-v0 | train 40.000, val 10.000, final_test 10.000 (khóa tại T18.2) |

## Nhãn

| Nhãn | Định nghĩa | Vai trò |
| --- | --- | --- |
| G1 | Nhóm chính, bit 0 của `sbox(p[2]^k[2]) ^ r_out` | Mục tiêu chính |
| G2 | Nhóm đối chứng, bit 0 của `sbox(p[2]^k[2])` chưa mask | Kiểm tra xem leakage có chỉ ở masked version không |
| G3 | G1 bị hoán vị ngẫu nhiên | Đối chứng xáo nhãn, kỳ vọng không vượt tiêu chí |

G1 và G2 đều áp dụng trên cùng 50.000 trace development; sự khác nhau là cách gán nhãn A/B. Trong G1: nhóm A = 25.019 trace, nhóm B = 24.981 trace; ngân sách cân bằng = 24.981 (nhóm B nhỏ hơn). Trong G2: hai nhóm có 24.983 và 25.017 trace; ngân sách cân bằng = 24.919 trace mỗi nhóm, lấy theo nhóm nhỏ hơn trong từng tập (train 19.951, validation 4.968).

## Cửa sổ phân tích

- ROI: `[0, 700)` mẫu trên trace đã trích xuất, ứng với mẫu `[45400, 46100)` của trace gốc ASCAD.
- Không căn chỉnh thêm (lag ±1 ghi nhận tại T14.2 là giới hạn).

## Phép kiểm định

| Tham số | Giá trị |
| --- | --- |
| Test | Welch t-test hai phía tại từng mẫu (mẫu 0–699) |
| Hiệu chỉnh | Holm, α = 0.05 toàn vùng |
| Ngưỡng TVLA tham chiếu | \|t\| > 4.5 |
| Ngân sách trace | Cân bằng A/B theo nhóm nhỏ hơn, seed = 0 |
| Đối chứng xáo nhãn | 1.000 lần hoán vị G3, seed = 0 |
| Hai nửa kiểm tra ổn định | `random` và `index`, mỗi nửa 24.980 trace |
| Grid ngân sách | `[250, 500, 1000, 2500, 5000, 10000, 20000]` trace/nhóm |

## Mẫu đầu ra

Các tệp dưới đây nằm trong `experiments/logs/e1/` tại commit `e7d8813` và là **kết quả thực của lượt chạy reference** ngày 25/12/2026 (commit `e2f54da`). Vai trò kép: (1) xác nhận protocol chạy được và format đúng; (2) mẫu định dạng để Kiệt đối chiếu và tiếp quản T15.2. Đây không phải template trống — chúng chứa dữ liệu thực của development (train + val), chưa chạm final test.

| Tệp | Vai trò | Nội dung |
| --- | --- | --- |
| `e1_tung_mau.csv` | Mẫu bảng kết quả Welch | Bảng Welch từng mẫu: `mau`, `mau_raw`, `t_G1`, `df_G1`, `p_G1`, `p_holm_G1`, `dat_holm_G1`, `t_G2`, `p_holm_G2`, `dat_holm_G2`, `t_G3_mot_lan_xao`, `t_nua_ngau_nhien_1/2`, `t_nua_chi_so_1/2` |
| `e1_log.json` | Mẫu log chạy | Log tổng hợp: config hash, kết quả G1/G2/G3, ổn định hai nửa, môi trường |
| `e1_ids_G1.csv` | Danh sách ID G1 | 24.981 ID mỗi nhóm A/B; xác nhận ngân sách cân bằng thực tế |
| `e1_ids_hai_nua.csv` | Danh sách ID hai nửa | 12.490 ID mỗi nhóm/nửa cho kiểm tra ổn định |
| `e1_theo_ngan_sach.csv` | Kết quả theo ngân sách | Grid `[250, 500, 1000, 2500, 5000, 10000, 20000]` trace/nhóm |
| `e1_g3_xao_nhan.csv` | Kết quả hoán vị nhãn | 1.000 lần hoán vị G3; 10 lần có Holm point, tỷ lệ 1% |

## Kết quả đã chạy (tham chiếu, không phải nghiệm thu T15.2)

Chạy ngày 25/12/2026 với commit `e2f54da`, config `e1-v0`, seed = 0:

| Nhóm | n_A | n_B | max \|t\| | mẫu max | điểm Holm | điểm \|t\|>4.5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| G1 (toàn dev) | 24.981 | 24.981 | 47,43 | 492 | 112 | 102 |
| G2 | 24.919 | 24.919 | 3,02 | 494 | 0 | 0 |
| G1 train | 19.985 | 19.985 | 42,83 | 492 | 106 | 97 |
| G1 val | 4.996 | 4.996 | 20,39 | 492 | 34 | 23 |

G3 hoán vị: 10/1.000 lần có ít nhất một điểm Holm, tỷ lệ 1%, max \|t\| trung vị 2,61 — trong ngưỡng chấp nhận.

Kết luận sơ bộ: G1 có bằng chứng leakage rõ ràng; G2 và G3 không vượt tiêu chí. Đây là kết quả của người chạy (Kiệt), Dũng chưa nghiệm thu.

## Quyết định và giới hạn

- Chỉ dùng development (train + val) cho E1. Final test giữ kín theo T18.2.
- Không căn chỉnh lag ±1; ghi nhận là giới hạn.
- Không có session ID; không khẳng định leakage ổn định qua phiên đo.
- SR-04 (AES-128 chưa masking) là tham chiếu lý thuyết, không phải phép kiểm thử mới ở tuần 4.

## Truy xuất

| Mục | Giá trị |
| --- | --- |
| Commit code | `e2f54da` (GitHub `dungpmuit/nt219`) |
| Commit kết quả | `39b9271` (QC T14), `e2f54da` chứa config và code E1 |
| Config | `configs/e1.json` SHA-256 `c45ee5eea25dae3de743fd58a0220e7519a8a1013e1f161a014ce301d72c730e` |
| Log chạy | `experiments/logs/e1/e1_log.json` |
| Script | `src/baselines/run_e1.py`, `src/baselines/welch.py`, `src/data/dev.py` |

## Phiếu quản lý phiên bản

| Phiên bản | Ngày | Thay đổi | Người cập nhật |
| --- | --- | --- | --- |
| v0.1 | 24/12/2026 | Tạo phiếu quản lý tài liệu, ghi phân công và trạng thái ban đầu. | Phạm Minh Dũng |
| v0.2 | 26/12/2026 | Mở rộng thành protocol đầy đủ: nhãn, cửa sổ, phép kiểm định, mẫu đầu ra, kết quả tham chiếu và giới hạn. | Phạm Minh Dũng |
| v0.3 | 27/12/2026 | Sửa theo nhận xét duyệt chéo của Kiệt: câu hỏi nghiên cứu, mô tả nhãn G1/G2 (gán nhãn A/B khác nhau, không phải nhóm khác tập), số trace A/B trong G1; dọn các mục "bản trên máy"/"chưa push" đã cũ. | Phạm Minh Dũng |

Kiệt duyệt chéo T15.1 khi nhận gói T14.1, T14.2, T15.1.

## Phiếu bàn giao và duyệt chéo

Bàn giao của Dũng là **v0.3 tại commit hiện tại**. Theo dõi việc duyệt tại [dòng T15.1](https://docs.google.com/spreadsheets/d/1zwi1Nn0W7cZRH88pgeWxW4Jkujk4kCkSueZCsldWxSA/edit?gid=411426814&range=M9:P9).

| Hạng mục bàn giao | Vị trí |
| --- | --- |
| Protocol và cấu hình | README này, mục "Câu hỏi nghiên cứu", "Nhãn", "Phép kiểm định", "Dữ liệu và split". Cấu hình: `configs/e1.json` SHA-256 `c45ee5ee...`. |
| Mẫu bảng kết quả | Mục [Mẫu đầu ra](#mẫu-đầu-ra): `e1_tung_mau.csv` là đầu ra thực của lượt chạy `e1-v0`. |
| Mẫu log chạy | Mục [Mẫu đầu ra](#mẫu-đầu-ra): `e1_log.json` là log thực của lượt chạy `e1-v0`. |
| Log tham chiếu | `experiments/logs/e1/e1_log.json` commit `e7d8813`. Kết quả nghiệm thu T15.2 theo dõi riêng ở dòng 10. |

Kiệt ghi phiên bản đã xem, nhận xét và kết quả duyệt vào ô N9.

## Minh chứng

| Hạng mục | Tệp và phiên bản | Ghi chú |
| --- | --- | --- |
| Protocol | `report/T15.1/README.md` v0.3, commit hiện tại | Kiệt ghi mã commit đã xem khi chốt duyệt |
| Cấu hình | `configs/e1.json` SHA-256 `c45ee5ee...` | Khớp giữa log QC (`39b9271`), log E1 (`e2f54da`) và tệp trên main (`e7d8813`) |
| Mẫu bảng kết quả | `experiments/logs/e1/e1_tung_mau.csv` commit `e7d8813` | Đầu ra thực của lượt chạy `e1-v0`; format cho T15.2 |
| Mẫu log chạy | `experiments/logs/e1/e1_log.json` commit `e7d8813` | Log thực của lượt chạy `e1-v0`; format cho T15.2 |

T15.1 vẫn **Chờ nghiệm thu**. Kết quả duyệt ghi ở ô N9.
