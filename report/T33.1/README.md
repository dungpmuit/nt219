# NT219 · Tuần 10 · T33.1: Script và rehearsal nhiễu Gauss trên validation (E5a)

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo. Script [`src/run_robust.py`](../../src/run_robust.py) chạy rehearsal trên validation và ghi [`experiments/logs/ml/e5_thu.csv`](../../experiments/logs/ml/e5_thu.csv), [`e5_thu.json`](../../experiments/logs/ml/e5_thu.json). `final_test` chưa được đọc (`final_test_read: false`).

Nhiễu được cộng theo công thức `X + k × std_train × N(0, 1)` với `k ∈ {0; 0,25; 0,5; 1; 2}`. `k = 0` dùng một noise seed, các mức còn lại dùng ba noise seed. MLP và CNN có ba seed mô hình. Các giá trị dưới đây là trung bình ± độ lệch chuẩn trên các tổ hợp seed được ghi trong CSV.

## ROC-AUC validation

| k | Logistic Regression | MLP nông | CNN `cnn_head` |
|---:|---:|---:|---:|
| 0 | 0,67484 | 0,73412 ± 0,00761 | 0,75352 ± 0,00228 |
| 0,25 | 0,66752 ± 0,00120 | 0,71302 ± 0,00366 | 0,74408 ± 0,00195 |
| 0,5 | 0,65084 ± 0,00235 | 0,67131 ± 0,00302 | 0,71727 ± 0,00285 |
| 1 | 0,61338 ± 0,00419 | 0,60619 ± 0,00765 | 0,65386 ± 0,00517 |
| 2 | 0,56765 ± 0,00580 | 0,55270 ± 0,00904 | 0,58243 ± 0,00535 |

Tất cả số liệu là validation rehearsal, chưa phải kết quả final test. Hiệu năng giảm dần khi `k` tăng, nhưng không được suy rộng thành kết luận về độ bền trên dữ liệu cuối trước T33.2.

## Chạy lại

```bash
python -m src.run_robust configs/ml_v1.json configs/e5_rehearsal.json experiments/logs/ml
```
