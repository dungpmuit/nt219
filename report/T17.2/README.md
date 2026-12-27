# NT219 · Tuần 4 · T17.2: Protocol và giới hạn tuần 4

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo. Bản đầy đủ kèm bảng và hình: [Google Docs T17.2](https://docs.google.com/document/d/1h4-Wz8zSi2yYu9L7sfvEe0drQVhA_vkEIXZKzwjZTM4/edit).

## Protocol

1. Dữ liệu ASCAD.h5 đúng SHA-256, nhãn g-v0, split s-v0 (T17.1).
2. Chỉ đọc Profiling_traces.
3. Loại trace hằng, có NaN/Inf, hoặc hơn 1% mẫu chạm biên int8. Kết quả: 0 trace bị loại.
4. Welch hai phía, Holm α = 0,05 trên 700 mẫu.
5. Đối chứng G2 và G3, độ ổn định theo T16.

## Ranh giới và giới hạn

Development gồm 50.000 trace. Final test 10.000 trace chỉ mở sau T32. Một thiết bị, một chiến dịch đo, không có session ID. Chia theo chỉ số không thay được đánh giá qua phiên.

## Minh chứng

[bảng QC](../T14-duyet-cheo/qc_theo_tap_va_nhom.csv) · [log QC](../T14-duyet-cheo/qc_log.json) · [config E1](../../configs/e1.json) · [log E1](../../experiments/logs/e1/e1_log.json) · [T15.2](../T15.2/README.md) · [độ ổn định](../T16.2/README.md)
