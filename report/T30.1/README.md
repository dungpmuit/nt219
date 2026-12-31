# NT219 · Tuần 9 · T30.1: Ablation tiền xử lý (E4)

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo. Kết quả lấy từ [`experiments/logs/ml/ablation.csv`](../../experiments/logs/ml/ablation.csv) và log chạy [`ablation.json`](../../experiments/logs/ml/ablation.json), được sinh bởi [`src/run_ablation.py`](../../src/run_ablation.py).

Thí nghiệm dùng cùng development split, cùng danh sách trace và chỉ đổi pipeline tiền xử lý theo từng dòng. Holm và `max |t|` được tính trên train. `final_test` chưa được đọc (`final_test_read: false`). Config SHA-256 là `5c63f192aa35e8d5e8a17442a67a3adec9c2e0998232dda538ca77100fbd2e9d`.

## Kết quả validation

| Biến thể | Các bước | Độ dài | `max |t|` train | Điểm Holm | LR ROC-AUC | CNN ROC-AUC seed 0; 1; 2 | CNN trung bình ± SD |
|---|---|---:|---:|---:|---:|---:|---:|
| raw | scale | 700 | 42,833 | 106 | 0,55126 | 0,72076; 0,70444; 0,71760 | 0,71427 ± 0,00866 |
| z-score | zscore | 700 | 42,833 | 106 | 0,67484 | 0,75778; 0,75136; 0,75220 | 0,75378 ± 0,00349 |
| Cửa sổ Holm | crop 450–620 + zscore | 170 | 42,833 | 105 | 0,66560 | 0,66447; 0,66379; 0,66420 | 0,66415 ± 0,00034 |
| Làm mượt | smooth 5 + zscore | 696 | 40,505 | 116 | 0,67746 | 0,75616; 0,75206; 0,75136 | 0,75319 ± 0,00259 |
| Giảm mẫu 2 | mean pool 2 + zscore | 350 | 40,838 | 58 | 0,67439 | 0,75707; 0,75557; 0,75242 | 0,75502 ± 0,00237 |
| Giảm mẫu 5 | mean pool 5 + zscore | 140 | 40,505 | 23 | 0,66923 | 0,74927; 0,75029; 0,74933 | 0,74963 ± 0,00057 |
| Chuẩn hóa từng trace | trace zscore + zscore | 700 | 45,818 | 115 | 0,67479 | 0,75514; 0,75013; 0,75162 | 0,75230 ± 0,00257 |

Chi phí huấn luyện và tiền xử lý theo từng dòng vẫn nằm trong `ablation.csv`. Z-score giữ được kết quả CNN cao, còn cửa sổ con 450–620 làm ROC-AUC giảm mạnh xuống khoảng 0,664. Đây là kết quả validation, nên không dùng để kết luận trên final test.

## Chạy lại

```bash
python -m src.run_ablation configs/ml_v1.json experiments/logs/ml
```
