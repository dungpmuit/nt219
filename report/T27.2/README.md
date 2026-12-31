# NT219 · Tuần 8 · T27.2: Chọn, xác minh nạp lại checkpoint và phân tích overfit (E3 `cnn_head`)

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo.
Log huấn luyện: [`experiments/logs/e3/cnn_head.json`](../../experiments/logs/e3/cnn_head.json).
Log xác minh nạp lại checkpoint: [`experiments/logs/e3/t27.2_reload_verify.json`](../../experiments/logs/e3/t27.2_reload_verify.json).
Config khóa: [`configs/ml_v2.json`](../../configs/ml_v2.json) (`SHA-256 = d2afbeb3e9031b81d4f677ff22b083f27a8c5b40e6b7073df0be04c6c450cd69`).

**Final test chưa được đọc** (`final_test_read: false`).

## Checkpoint được chọn

- Chọn theo ROC-AUC validation cao nhất trong 3 seed: **`cnn_head_seed0.pt`** (validation ROC-AUC = **0,7577**).
- Cả 3 seed vẫn được lưu và xác minh đầy đủ để phục vụ báo cáo đa seed (`0,7539 ± 0,0033`).

## Xác minh SHA-256 và nạp lại checkpoint trên validation (`9.992` trace)

| Seed | Checkpoint | SHA-256 | Khớp SHA | AUC trong log | AUC nạp lại | Sai lệch tuyệt đối |
|---:|---|---|---:|---:|---:|---:|
| **0 (chọn)** | `cnn_head_seed0.pt` | `88947940883fe1553f9560b5a3d8fd5056d79a707588666c2436f1add2244b61` | Có | 0,757674 | 0,757674 | `1.11e-16` |
| 1 | `cnn_head_seed1.pt` | `541a583da7b753d31244d27ece5b6d641e962be86d402b70d9785cf05fe3a50e` | Có | 0,751389 | 0,751389 | `0.00e+00` |
| 2 | `cnn_head_seed2.pt` | `93c54f98022bfb397a7a3d568d98bf78fab13c4caa65ecb548d2dd9b2ca9b570` | Có | 0,752547 | 0,752547 | `1.11e-16` |

## Đường học

![Đường học E3 cnn_head](hinh1_duong_hoc_e3.png)

## Phân tích overfitting (train vs validation)

| Seed | Best epoch / Chạy | Train ROC-AUC | Val ROC-AUC | Chênh lệch (train − val) |
|---:|---:|---:|---:|---:|
| 0 | 31 / 40 | 0,8203 | 0,7577 | **0,0627** |
| 1 | 26 / 35 | 0,8124 | 0,7514 | **0,0610** |
| 2 | 25 / 34 | 0,8033 | 0,7525 | **0,0507** |

- Có overfitting ở mức **vừa phải** (khoảng cách train − validation dao động `0,0507–0,0627`).
- So với Random Forest ở T24.1 (train `1,0000`, val `0,6611`, chênh `0,3389`), `cnn_head` tổng quát hóa tốt hơn nhiều nhờ `dropout = 0,3`, `weight_decay = 0,01` và dừng sớm (`patience = 8`).
- So với MLP nông ở T24.1 (train `0,7670–0,8113`, val `0,7341 ± 0,0076`), `cnn_head` đạt validation ROC-AUC cao hơn với độ lệch chuẩn nhỏ hơn (`0,0033` vs `0,0076`).

## Giới hạn

- Early stopping và việc chọn seed đại diện (`seed 0`) đều dựa trên tập validation nên có validation selection bias.
- Chưa chạy đối chứng permutation và G2 riêng trên bộ checkpoint E3 mới.
- Final test chưa được đọc (`final_test_read: false`).
