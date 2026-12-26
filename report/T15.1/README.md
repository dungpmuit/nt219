# NT219 · Tuần 4 · T15.1 — Protocol, cấu hình và mẫu đầu ra E1

**Bản nháp v0.2 · 26/12/2026 · Dũng lập hồ sơ · Chờ Kiệt duyệt chéo**

Phạm Minh Dũng phụ trách. Nguyễn Tuấn Kiệt duyệt chéo.

Bản v0.1 (24/12/2026) chỉ là phiếu quản lý hành chính. Bản v0.2 mở rộng thành protocol đầy đủ dựa trên `configs/e1.json` đã khóa (25/12/2026) và kết quả chạy E1 tại commit `e2f54da` / log `experiments/logs/e1/e1_log.json`. Hồ sơ quản lý phiên bản vẫn nằm trong `report/T15.1/README.md` (phiên bản cũ).

## Câu hỏi nghiên cứu và mục tiêu

**RQ1 / SR-01**: Có bằng chứng leakage dữ liệu phụ thuộc giữa hai nhóm trace G1 (bit 0 của `sbox(p[2]^k[2]) ^ r_out`, nhóm chính) và G2 (bit 0 của `sbox(p[2]^k[2])` khi chưa mask, nhóm đối chứng) trên ASCAD v1 fixed key?

Kết quả E1 là baseline thống kê, không phải tấn công key recovery. Bằng chứng leakage được đánh giá bằng Welch t-test hai phía với hiệu chỉnh Holm.

## Dữ liệu và split

| Mục | Giá trị |
| --- | --- |
| Dataset | ASCAD v1 fixed key, `data/raw/ASCAD.h5` |
| SHA-256 dataset | `f56625977fb6db8075ab620b1f3ef49a2a349ae75511097505855376e9684f91` |
| Manifest | `data/manifests/manifest.csv` SHA-256 `6da2e0ee7269fe9122c2156fa922eca009b696293f5393615de2b7e0d4adcd76` |
| Split development | `split_s-v0_dev.csv` SHA-256 `ac752d70954dca1f4578ae615e397618f6b8a9d9bf9ab5556aceabb72c92e1ff` |
| Phạm vi | 50.000 trace development (train + val), không chạm final test |
| Split s-v0 | train 40.000, val 10.000, final_test 10.000 (khóa tại T18.2) |

## Nhãn

| Nhãn | Định nghĩa | Vai trò |
| --- | --- | --- |
| G1 | Nhóm chính, bit 0 của `sbox(p[2]^k[2]) ^ r_out` | Mục tiêu chính |
| G2 | Nhóm đối chứng, bit 0 của `sbox(p[2]^k[2])` chưa mask | Kiểm tra xem leakage có chỉ ở masked version không |
| G3 | G1 bị hoán vị ngẫu nhiên | Đối chứng xáo nhãn, kỳ vọng không vượt tiêu chí |

Nhóm G1 có 25.019 trace, G2 có 24.981 trace (chênh lệch 38 trace). Ngân sách cân bằng lấy theo nhóm nhỏ hơn.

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

Các tệp mẫu đầu ra cần chuẩn bị cho Kiệt tiếp quản T15.2:

| Tệp | Nội dung |
| --- | --- |
| `e1_tung_mau.csv` | Bảng Welch từng mẫu: `mau`, `mau_raw`, `t_G1`, `df_G1`, `p_G1`, `p_holm_G1`, `dat_holm_G1`, `t_G2`, `p_holm_G2`, `dat_holm_G2`, `t_G3_mot_lan_xao`, `t_nua_ngau_nhien_1/2`, `t_nua_chi_so_1/2` |
| `e1_log.json` | Log tổng hợp: config hash, kết quả G1/G2/G3, ổn định hai nửa, môi trường |
| `e1_ids_G1.csv`, `e1_ids_hai_nua.csv` | Danh sách ID trace dùng cho G1 và hai nửa ổn định |
| `e1_theo_ngan_sach.csv` | Kết quả theo grid ngân sách trace |
| `e1_g3_xao_nhan.csv` | Kết quả hoán vị nhãn G3 |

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

## Phiếu quản lý phiên bản (kế thừa từ v0.1)

| Phiên bản | Ngày | Thay đổi | Người cập nhật |
| --- | --- | --- | --- |
| v0.1 | 24/12/2026 | Tạo phiếu quản lý tài liệu, ghi phân công và trạng thái ban đầu. | Phạm Minh Dũng |
| v0.2 | 26/12/2026 | Mở rộng thành protocol đầy đủ: nhãn, cửa sổ, phép kiểm định, mẫu đầu ra, kết quả tham chiếu và giới hạn. | Phạm Minh Dũng |

Việc tạo hồ sơ này không thay đổi trạng thái nghiệm thu trên Sheet. Kiệt duyệt chéo T15.1 khi nhận gói T14.1, T14.2, T15.1.
