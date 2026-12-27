# NT219 · Tuần 4 · T16.2: Độ ổn định của baseline

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo. Bản đầy đủ kèm bảng và hình: [Google Docs T16.2](https://docs.google.com/document/d/1qZGXwk6-bbzV_Obu35ddjZqZpUpMhBkCWxI58G4OyMA/edit).

## So sánh

| Chỉ số | Ngẫu nhiên | Theo chỉ số |
|---|---|---|
| Đạt Holm ở cả hai phần | 72 | 61 |
| Đạt ở ít nhất một phần | 92 | 101 |
| Jaccard | 0,78 | 0,60 |
| Tương quan hai đường t | 0,967 | 0,873 |
| Mẫu có t khác nhau đáng kể (Holm) | 0 | 0 |

![Hai đường t chồng nhau](../../experiments/logs/e1/hinh2_on_dinh.png)

## Phạm vi diễn giải

Kết luận lặp lại chỉ áp dụng trong development của một thiết bị và một chiến dịch đo. Nguồn không có session ID nên chưa đánh giá được độ ổn định giữa các phiên. Chỉ số trace chưa được xác nhận là thứ tự đo.
