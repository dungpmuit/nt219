# NT219 · Tuần 10 · T35.2: So byte không mask và byte có mask (SR-04)

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo. Cấu hình [`configs/sr04.json`](../../configs/sr04.json) khóa ngày 25/12/2026. Kết quả nằm ở [`experiments/logs/sr04`](../../experiments/logs/sr04), không đọc final test.

Welch từng mẫu trên 100.000 mẫu raw, nhãn là bit 0 của `sbox(p[i] xor k[i])`, 24.000 trace mỗi nhóm, Holm trong từng byte.

| Byte | Nhánh | max \|t\| | Mẫu đạt Holm |
|---|---|---:|---:|
| 0 | không mask | 243,16 | 2.795 |
| 1 | không mask | 165,69 | 2.834 |
| 5 | có mask | 8,30 | 18 |
| 13 byte còn lại (2–4, 6–15) | có mask | 3,65 đến 4,72 | 0 |

Byte 2, 3 và 9 có \|t\| hơi vượt mốc tham khảo 4,5 nhưng không mẫu nào đạt Holm.

## Byte 5

`sr04_byte5_tung_bit.csv`: cả 8 bit của `sbox(p^k)` chưa mask đều có \|t\| từ 7,91 đến 10,59, đỉnh ở mẫu raw 41.856 đến 41.861. `sr04_byte5_tuong_quan.csv`: tại mẫu 41.860, tương quan với Hamming weight của giá trị chưa mask là 0,109. Byte có mask này vì vậy vẫn lộ ở bậc 1. Đồ án chưa xác định nguyên nhân.

## Cách dùng cho SR-04

So trước/sau chính là M1 (T30.2): cùng trace, cùng điều kiện, chỉ khác độ dịch do nhóm tạo. Bảng trên là bằng chứng bổ sung, vì hai nhánh là các byte khác nhau chứ không phải cùng một phép tính bật rồi tắt mask. SR-04 ghi **đạt một phần**: đối sách được so là đối sách mô phỏng.

---

## Trạng thái nghiệm thu

- Kết quả SR-04 ghi **đạt một phần** (đối sách được so là đối sách mô phỏng).
- Chưa có xác nhận đồng ý của Dũng và chưa hỏi giảng viên về việc chấp nhận phạm vi tham chiếu. Hai mục này cần hoàn tất trước khi ghi "Đạt" trên Sheet.
