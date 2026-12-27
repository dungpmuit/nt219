# NT219 · Tuần 4 · T15.2: Baseline thống kê E1

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo. Bản đầy đủ kèm bảng và hình: [Google Docs T15.2](https://docs.google.com/document/d/1Wj5uOyTrI9SQ13LrsuNu66l7gL_y4XjSEtK9GUXXAgU/edit).

## Kết quả

G1 đạt Holm ở 112/700 mẫu, max |t| = 47,43 tại mẫu 492, 24.981 trace mỗi nhóm. G2 có 0 mẫu đạt (max |t| = 3,02, 24.919 trace mỗi nhóm). G3 xáo nhãn: 10/1000 lần có điểm đạt Holm.

## Kết luận

Trong cấu hình đo này, tín hiệu EM phụ thuộc vào giá trị đã mask của byte 2. Chưa thấy bằng chứng bậc 1 với giá trị chưa mask ở byte này. Hai kết quả phù hợp với masking bậc 1.

## Giới hạn

- Một thiết bị, một khóa, một chiến dịch đo, không có session ID.
- Chỉ xét một bit của một byte.
- Tạo nhãn G1 cần biết mask. Kết quả không cho thấy khóa bị lấy được.
- Không thấy rò rỉ ở G2 không loại trừ rò rỉ bậc cao.
- Final test chưa được đọc.

## Chạy lại

    python -m src.baselines.run_e1 configs/e1.json experiments/logs/e1

`configs/e1.json` SHA-256 `c45ee5eea25dae3de743fd58a0220e7519a8a1013e1f161a014ce301d72c730e`, seed 0.

## Minh chứng

[log](../../experiments/logs/e1/e1_log.json) · [bảng từng mẫu](../../experiments/logs/e1/e1_tung_mau.csv) · [danh sách ID](../../experiments/logs/e1/e1_ids_G1.csv) · [t-curve](../../experiments/logs/e1/hinh1_t_theo_mau.png)
