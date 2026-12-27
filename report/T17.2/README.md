# NT219 · Tuần 4 · T17.2: Protocol và giới hạn tuần 4

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo. Bản Docs: [T17.2](https://docs.google.com/document/d/1h4-Wz8zSi2yYu9L7sfvEe0drQVhA_vkEIXZKzwjZTM4/edit).

## Quy trình

| Bước | Quy định | Minh chứng |
|---|---|---|
| 1. Dữ liệu | ASCAD.h5 đúng SHA-256, nhãn g-v0, split s-v0 | [T17.1](../T17.1/README.md), [manifest](../../data/manifests/dataset_manifest.json) |
| 2. Phạm vi | Chỉ đọc Profiling_traces, không mở Attack_traces | [dev.py](../../src/data/dev.py) |
| 3. QC | Quy tắc loại trace ở bảng dưới | [bảng QC](../T14-duyet-cheo/qc_theo_tap_va_nhom.csv), [log QC](../T14-duyet-cheo/qc_log.json), [T14.1](../T14.1/README.md), [T14.2](../T14.2/README.md) |
| 4. Ngân sách | 24.981 trace mỗi nhóm G1, seed 0 | [danh sách ID](../../experiments/logs/e1/e1_ids_G1.csv) |
| 5. Kiểm định | Welch hai phía, Holm α = 0,05 trên 700 mẫu | [config E1](../../configs/e1.json), [log E1](../../experiments/logs/e1/e1_log.json) |
| 6. Đối chứng | G2 chưa mask, G3 xáo nhãn 1.000 lần | [T15.2](../T15.2/README.md) |
| 7. Độ ổn định | Hai phần ngẫu nhiên và hai phần theo chỉ số | [T16.1](../T16.1/README.md), [báo cáo độ ổn định T16.2](../T16.2/README.md) |

## Quy tắc loại trace

| Điều kiện | Xử lý |
|---|---|
| Trace hằng | Loại |
| Có NaN hoặc Inf | Loại |
| Hơn 1% mẫu chạm biên int8 | Loại |
| Trace trùng nhau | Chỉ ghi nhận |

Số trace bị loại: 0.

## Kết luận của E1

G1 đạt Holm ở 112/700 mẫu và lặp lại ở cả hai phần ngẫu nhiên. G2 không đạt mẫu nào. G3 có 10/1000 lần báo sai. Theo quy tắc quyết định trong config, có rò rỉ bậc 1 phụ thuộc giá trị đã mask trong cấu hình đo này. SR-01 vì vậy chưa đạt với nhóm G1.

## Ranh giới development và final test

Mọi lựa chọn về cửa sổ, tiền xử lý, mô hình và ngưỡng dùng 50.000 trace development. Final test gồm 10.000 trace Attack, chỉ mở sau mốc đóng băng T32.

## Giới hạn

- Một thiết bị, một khóa cố định, một chiến dịch đo, không có session ID.
- Chỉ xét một bit của một byte. Nhãn G1 cần biết mask.
- Mức trung bình của trace trôi theo chỉ số, nhưng chỉ số chưa được xác nhận là thứ tự đo. Chia theo chỉ số không thay được đánh giá qua phiên.
- Không thấy rò rỉ ở G2 không có nghĩa là thiết bị an toàn trước phân tích bậc cao.

## SR-04

SR-04 cần so sánh có và không có đối sách trong điều kiện tương đương. Giảng viên đã gợi ý dùng AES-128 chưa masking làm tham chiếu. Kiệt đề xuất dùng hai byte có mask bằng 0 trong file raw của ASCAD, đo cùng thiết bị và cùng chiến dịch. Còn chờ cặp trace tương đương được nhóm và giảng viên xác nhận ([tài liệu SR-04](https://docs.google.com/document/d/1CmP05lOsht2ed8qy1LZbydqm8J-Lk_XeJHakjU7R-ow/edit)).
