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

## Phiếu quản lý phiên bản (kế thừa từ v0.1)

| Phiên bản | Ngày | Thay đổi | Người cập nhật |
| --- | --- | --- | --- |
| v0.1 | 24/12/2026 | Tạo phiếu quản lý tài liệu, ghi phân công và trạng thái ban đầu. | Phạm Minh Dũng |
| v0.2 | 26/12/2026 | Mở rộng thành protocol đầy đủ: nhãn, cửa sổ, phép kiểm định, mẫu đầu ra, kết quả tham chiếu và giới hạn. | Phạm Minh Dũng |

Việc tạo hồ sơ này không thay đổi trạng thái nghiệm thu trên Sheet. Kiệt duyệt chéo T15.1 khi nhận gói T14.1, T14.2, T15.1.

## Phiếu bàn giao và duyệt chéo

Bản Dũng chuyển Kiệt xem là **v0.2 ngày 26/12/2026** của README này. Theo dõi việc duyệt tại [dòng T15.1](https://docs.google.com/spreadsheets/d/1zwi1Nn0W7cZRH88pgeWxW4Jkujk4kCkSueZCsldWxSA/edit?gid=411426814&range=M9:P9).

| Hạng mục bàn giao | Vị trí và trạng thái |
| --- | --- |
| Protocol | Nội dung ở bản v0.2 này. Ghi mã commit của bản Kiệt xem khi chốt duyệt. |
| Cấu hình được dẫn | `configs/e1.json`. Ghi mã commit của cấu hình dùng cùng bản protocol khi chốt bàn giao. |
| Mẫu bảng kết quả | Có trong mục [Mẫu đầu ra](#mẫu-đầu-ra) của bản v0.2. |
| Mẫu log bàn giao | Bản v0.2 chưa chỉ ra mẫu log riêng. Cần xác nhận vị trí của mẫu hoặc ghi mục này còn chờ. |
| Log tham chiếu | `experiments/logs/e1/e1_log.json` là log đã chạy được dẫn để đối chiếu. Kết quả thực hiện và nghiệm thu T15.2 được theo dõi riêng ở dòng 10. |

Kiệt ghi phiên bản đã xem, nhận xét và kết quả duyệt vào ô N9. Nếu protocol và cấu hình nằm ở các commit khác nhau, ghi rõ cả hai mã commit.

## Mẫu ghi nhận kết quả bàn giao

Bảng này dùng để ghi lại kết quả đã có trong minh chứng và giúp Kiệt đối chiếu từng mục. Các ô để trống được điền khi bàn giao. Nếu chưa có minh chứng, ghi “Chưa có” trong cột ghi chú.

| STT | Hạng mục | Kết quả ghi trong minh chứng | Tệp và mục cần xem | Phiên bản / commit | Ghi chú của Kiệt |
| --- | --- | --- | --- | --- | --- |
| 1 | Protocol và cấu hình | Welch hai phía + Holm α=0,05; nhãn G1/G2/G3; seed=0; ROI [0,700); manifest g-v0 + split s-v0 | README này, mục "Phép kiểm định" và "Dữ liệu và split" | v0.2, commit hiện tại | Chờ Kiệt ghi |
| 2 | Danh sách ID và ngân sách cân bằng | G1: 24.981 mỗi nhóm; train: 19.985; val: 4.996; nhóm nhỏ hơn = B | README mục "Nhãn"; `e1_ids_G1.csv` | commit `e2f54da` | Chờ Kiệt ghi |
| 3 | Mẫu bảng kết quả và log chạy | Cột `e1_tung_mau.csv` ghi rõ; `e1_log.json` có config hash, kết quả G1/G2/G3, môi trường | README mục "Mẫu đầu ra"; `experiments/logs/e1/e1_log.json` | commit `e2f54da` / `e7d8813` | Chờ Kiệt ghi |

## Mẫu log bàn giao

Mỗi lần bàn giao hoặc cập nhật minh chứng dùng một bản ghi. Mẫu này bổ sung cho phiếu ở trên và theo dõi việc chuyển, nhận và duyệt hồ sơ.

| Trường | Nội dung |
| --- | --- |
| Mã task | T15.1 |
| Ngày giờ bàn giao | 27/12/2026 |
| Người bàn giao | Phạm Minh Dũng |
| Người duyệt chéo | Nguyễn Tuấn Kiệt |
| Phiên bản README bàn giao | v0.2 |
| Tệp đính kèm hoặc liên kết và phiên bản tương ứng | `configs/e1.json` SHA-256 `c45ee5...`; `experiments/logs/e1/e1_log.json`; commit `e2f54da` |
| Nội dung thay đổi so với lần bàn giao trước | v0.1 là phiếu quản lý tài liệu; v0.2 bổ sung protocol đầy đủ: nhãn G1/G2/G3, cửa sổ ROI, phép kiểm định, mẫu đầu ra, kết quả tham chiếu và giới hạn |
| Mục còn chờ xác nhận | Kiệt ghi phiên bản đã xem và kết quả duyệt vào ô N9 |
| Ngày giờ và phiên bản Kiệt đã xem | Chờ Kiệt ghi |
| Nhận xét của Kiệt | Chờ Kiệt ghi |
| Trạng thái tại thời điểm lập mẫu | Chờ nghiệm thu |
| Kết quả duyệt chéo | [Ô N9 trong Task tuần 4](https://docs.google.com/spreadsheets/d/1zwi1Nn0W7cZRH88pgeWxW4Jkujk4kCkSueZCsldWxSA/edit?gid=411426814&range=N9) · Chưa kiểm tra |

## Đối chiếu phản hồi của Kiệt

Kiệt nhận xét bản v0.1 trên GitHub chưa đủ để nghiệm thu protocol. Bản v0.1 là phiếu quản lý tài liệu. Bản **v0.2 ngày 26/12/2026** là bản protocol nháp đang lưu trên máy của Dũng và là phiên bản được nêu trong phiếu bàn giao.

| Mục bàn giao | Phiên bản và trạng thái |
| --- | --- |
| Phiếu trên GitHub | [PR #1](https://github.com/dungpmuit/nt219/pull/1) chứa phiếu bàn giao và ghi rõ bản v0.2 lưu trên máy. |
| Protocol và cấu hình tham chiếu | README v0.2 có nội dung protocol và tham chiếu cấu hình. Kiệt cần xác nhận bản protocol và cấu hình thực tế đã xem trước khi ghi kết quả duyệt. |
| Mẫu bảng và mẫu log | Hai mục cuối của lần bổ sung trước là mẫu ghi nhận kết quả và mẫu log **bàn giao**. Chúng dùng để theo dõi minh chứng, phiên bản và nhận xét. Phần xác nhận mẫu đầu ra và log thực nghiệm theo tiêu chí T15.1 vẫn còn mở. |
| Nhận xét về phiên bản Git | Theo nhánh `main` tại commit `e7d8813`, thư mục `report/T14-duyet-cheo/`, `src/qc/`, `configs/e1.json` và các tệp hiện có trong `experiments/logs/e1/` đã được Git theo dõi. Trạng thái untracked của tệp khác trên máy không áp dụng cho những tệp này. |

T15.1 vẫn **Chờ nghiệm thu**. Kiệt ghi phiên bản đã xem và kết quả ở ô N9. Kết quả chạy và nghiệm thu T15.2 được theo dõi riêng.

## Phiên bản minh chứng của T15.1

Đối chiếu các tệp theo nhánh `main` tại commit `e7d8813`. Bản protocol nháp v0.2 có các phần bàn giao bổ sung trong README này trên máy Dũng.

| Hạng mục | Tệp và phiên bản | Kết quả đối chiếu |
| --- | --- | --- |
| Protocol | `report/T15.1/README.md` v0.2 | Bản v0.1 là phiếu quản lý tài liệu. v0.2 bổ sung protocol đầy đủ. |
| Cấu hình | `configs/e1.json` SHA-256 `c45ee5ee...` | Khớp giữa log QC, log E1 và tệp trên main tại `e7d8813`. |
| Mẫu bảng kết quả | `experiments/logs/e1/e1_tung_mau.csv` | Là đầu ra thực của lượt chạy `e1-v0`. Format đúng để Kiệt đối chiếu cho T15.2. |
| Mẫu log chạy | `experiments/logs/e1/e1_log.json` | Là log thực của lượt chạy `e1-v0`. Format đúng để Kiệt đối chiếu cho T15.2. |

T15.1 vẫn **Chờ nghiệm thu**. Phiếu trong PR #1 là nguồn theo dõi bàn giao. Phiên bản protocol được xem và kết quả duyệt được ghi ở ô N9.

## Đối chiếu phiên bản cấu hình giữa hai hồ sơ

SHA-256 cấu hình trong log QC chung, SHA-256 ghi trong log E1 tham chiếu và SHA-256 tính từ tệp cấu hình trên `main` tại `e7d8813` khớp nhau. Git cũng ghi cùng nội dung tệp cấu hình ở commit QC `39b9271` và ở `e7d8813`.

Kết quả này bổ sung minh chứng rằng hai log dẫn cùng phiên bản cấu hình. Phiên bản README để Kiệt xem vẫn là v0.2 trên máy. Mẫu bảng kết quả thực nghiệm và mẫu log thực nghiệm vẫn là các mục riêng còn mở.
