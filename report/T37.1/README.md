# NT219 · Tuần 11 · T37.1: Ma trận Yêu cầu → Phép kiểm chứng → Minh chứng → Kết luận

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo.
Đồng bộ với Google Docs [T37.1](https://docs.google.com/document/d/1m46i4A70-Bt74hnfq4hS3OHT6oz8AhHqT-EDGWQHZxY/edit).

**Tình trạng.** Ma trận điền theo kết quả development và final test tính đến 01/01/2027. `SR-01` không đạt; `SR-02` đạt trong phạm vi một chiến dịch đo; `SR-03` đạt trên development; `SR-04` chưa kết luận (chỉ có đối sách mô phỏng); `SR-05` không áp dụng. Final test đã chạy **một lần duy nhất** ngày 31/12/2026 tại commit `91ea216` (tag `freeze-t32.1`).

> **Lưu ý về quy trình final test:** một phần `Attack_traces` đã được đọc trước lượt chạy này (xem [T36.1](../T36.1/README.md)). Phát biểu "final test hoàn toàn chưa được đọc trước đó" là không chính xác; tính "mù" của tập đánh giá không còn nguyên vẹn và cần nhóm/giảng viên đánh giá ảnh hưởng.

---

## Yêu cầu an toàn (SR)

| Mã | Mối đe dọa, giả định | Phép kiểm chứng | Minh chứng | Kết luận |
|---|---|---|---|---|
| **SR-01** | Người quan sát thụ động thu tín hiệu EM, biết plaintext | Welch t-test từng mẫu với Holm (E1), hai nửa độc lập, ML (E2) và 1D-CNN (E3) | G1: `max \|t\| = 47,43`, `112/700` mẫu đạt Holm, lặp lại ở hai nửa. 1D-CNN E3 đạt `0,7539` (val) / `0,7501` (final test) với G1 và `0,6509` với G2 (E2, T21.2). Xem [T15.2](../T15.2/README.md), [T16.2](../T16.2/README.md), [T27.1](../T27.1/README.md), [T36.1](../T36.1/README.md) | **Không đạt.** Bit đã mask rò ở bậc 1. Bit chưa mask (G2) không lộ ở bậc 1 nhưng CNN vẫn đoán được (giả thuyết ghép hai share, chưa tách riêng). |
| **SR-02** | Kết quả chỉ đúng với dữ liệu đã dùng để chọn mô hình | Tách `final_test` 10.000 trace (9.880 trace cân bằng), đóng băng mô hình/ngưỡng/tiền xử lý tại T32.1 rồi mở một lần | Ba tập không giao nhau, `final_test` đọc một lần tại commit `91ea216` (`freeze-t32.1`). CNN E3 đạt `0,7501` (val `0,7539`), MLP `0,7408` (val `0,7341`). Xem [T32.1](../T32.1/README.md), [T36.1](../T36.1/README.md), [T36.2](../T36.2/README.md), [T18.2 Docs](https://docs.google.com/document/d/1q0MgSr6xRFH2XfqHHWdpA3RR9wAg0J3Utkaak9Uk1wM/edit) | **Đạt trong một chiến dịch đo.** Không đánh giá được phiên đo hay thiết bị khác vì dataset thiếu ID phiên/thiết bị. |
| **SR-03** | Mô hình học đường tắt từ metadata hoặc dữ liệu trùng | Kiểm tra đặc trưng metadata, xáo nhãn huấn luyện lại, kiểm tra trace trùng byte & plaintext 16B lặp | Metadata cho ROC-AUC `0,499–0,508` (CI 95%: `[0,4887; 0,5113]`). Xáo nhãn: LR `0,5001` (100 lần), CNN `0,5070` (3 seed; 1 seed `0,5155`). `0` trace trùng byte, `0` plaintext 16B lặp. Xem [T20.1](../T20.1/README.md), [T20.2](../T20.2/README.md), [T21.1](../T21.1/README.md), [T21.2](../T21.2/README.md) | **Đạt trên development.** T20, T21 đã duyệt chéo đạt. |
| **SR-04** | So sánh đối sách bị lẫn khác biệt về điều kiện đo | M1 dịch cửa sổ ngẫu nhiên và căn chỉnh trên cùng trace (T30.2); so sánh bổ sung 16 byte có/không mask trên raw trace (T35.2) | M1: số mẫu đạt Welch giảm `112 → 0` ở D = 50, 100 và phục hồi `109, 105` sau căn chỉnh. Raw 16 byte: byte 0, 1 (không mask) `max \|t\| = 243,16` và `165,69`; 13/14 byte mask `0` mẫu đạt; riêng byte 5 (mask) đạt `18` mẫu (`max \|t\| = 8,30`). Xem [T30.2](../T30.2/README.md), [T35.2](../T35.2/README.md) | **Chưa kết luận (mới đạt một phần).** M1 chỉ là đối sách mô phỏng; so sánh 16 byte là bằng chứng bổ sung vì khác byte. Chờ giảng viên xác nhận. |
| **SR-05** | Kẻ tấn công khôi phục khóa | Không thực hiện | Ngoài phạm vi (Track A chỉ đánh giá rò rỉ) | **Không áp dụng.** |

---

## Yêu cầu mật mã (CR)

| Mã | Giả định | Phép kiểm chứng | Minh chứng | Kết luận |
|---|---|---|---|---|
| **CR-01** | AES được đánh giá phải đúng chuẩn | KAT của NIST trên AES tham chiếu, đối chiếu ciphertext trong file raw | `286/286` vector KAT PASS, `60.000/60.000` ciphertext khớp. Xem [`t13.1-kat.json`](../../experiments/logs/t13.1-kat.json), [`t13-ciphertext.json`](../../experiments/logs/t13-ciphertext.json), [T13.1 Docs](https://docs.google.com/document/d/12dfjeDUIm90M7RnGybVjQeadQLuvv60pEpvDWXmzE_o/edit) | **Đạt.** KAT chạy trên bản tham chiếu, dữ liệu thật kiểm qua ciphertext. |
| **CR-02** | Đại lượng nhạy cảm phải xác định rõ | Công thức nhãn `g-v0`, SNR của từng share | SNR của `sbox(p[2]^k[2]) ^ r_out` là `0,775` tại mẫu 492; bản chưa mask là `0,0073`. Xem [T15.2](../T15.2/README.md) | **Đạt.** |
| **CR-03** | Biến thể và đối sách phải truy nguyên được | Đối chiếu bài báo và mã nguồn ASCAD | Masking Boolean bậc 1, hai byte đầu có mask bằng 0. Xem [T35.2](../T35.2/README.md), [T06.1 Docs](https://docs.google.com/document/d/1wunj1oeKcSWQt7fVheTK-pquNyOzzxg_krs5UdXxiMM/edit) | **Đạt về mô tả.** |
| **CR-04** | Cấu hình đo và khóa phải được ghi lại | Hồ sơ dữ liệu, manifest, SHA-256 | Một khóa cố định, nguồn, giấy phép và SHA-256 đầy đủ. Xem [`dataset_manifest.json`](../../data/manifests/dataset_manifest.json), [T41.2](../T41.2/README.md), [T17.1](../T17.1/README.md) | **Đạt một phần.** Thiếu thông tin trigger, nhiệt độ, điện áp, vị trí đầu dò. |

---

## Câu hỏi nghiên cứu (RQ)

| Câu hỏi | Trả lời tổng hợp |
|---|---|
| **RQ1** | Có bằng chứng rò rỉ bậc 1 của giá trị đã mask (`max \|t\| = 47,43`, `112` mẫu Holm), vượt ngưỡng TVLA `\|t\| > 4,5` từ `250` trace mỗi nhóm. |
| **RQ2** | Trên final test (`9.880` trace), 1D-CNN E3 đạt `0,7501`, hơn MLP `0,0093` (`[0,0034; 0,0152]`), hơn LR `0,0741` (`[0,0656; 0,0830]`) và hơn RF `0,0863` (`[0,0780; 0,0948]`). CNN v0 ban đầu thua MLP, nên lợi thế phụ thuộc kiến trúc. |
| **RQ3** | Nhiễu Gauss `k = 2` làm AUC final test giảm còn `0,5767` (CNN), `0,5682` (LR), `0,5514` (MLP). Desync 50/100 (final test) đưa cả ba về quanh `0,50–0,51`; trên validation, `D = 10` vẫn giữ được một phần tín hiệu ở một số seed CNN/MLP (`0,5618` trung bình 3 seed CNN), từ `D = 25` trở lên mới sụp mạnh về `~0,50–0,52`. |
| **RQ4** | Trên validation, z-score, làm mượt 5 và giảm mẫu 2/5 cho kết quả gần nhau (`0,750–0,755` với CNN). Cắt cửa sổ hẹp 450–620 làm CNN giảm còn `0,6642`. Căn chỉnh là bước có ảnh hưởng lớn nhất khi trace bị lệch thời gian (T30.2). |

---

## Rủi ro còn lại

- Kết quả chỉ áp dụng cho một thiết bị, một khóa cố định và một chiến dịch đo.
- `final_test` lấy từ cùng thiết bị và cùng chiến dịch với development.
- Chia theo chỉ số trace (T35.1) làm ROC-AUC giảm `~0,005` với LR và `0,012–0,013` với MLP; không thay thế cho đánh giá qua phiên đo.
- Không phát hiện rò rỉ ở một phép thử không chứng minh thiết bị an toàn.
- Đồ án không khôi phục khóa và không tuyên bố tuân thủ ISO/IEC 17825.
