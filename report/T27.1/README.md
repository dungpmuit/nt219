# NT219 · Tuần 7 · T27.1: Huấn luyện 1D-CNN (E3, `cnn_head`, 3 seed)

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo. Log: [`experiments/logs/e3/cnn_head.json`](../../experiments/logs/e3/cnn_head.json). Config khóa trước khi chạy: [`configs/ml_v2.json`](../../configs/ml_v2.json).

Đây là kết quả trên tập **validation** (`9.992` trace, cân bằng). **Final test chưa được đọc** (`final_test_read: false`).

## Xác minh tái lập và đầu vào

| Mục | Giá trị |
|---|---|
| `run_id` | `ml-v2-cnn_head` |
| Thời gian chạy (UTC) | `2026-12-30T20:35:27+00:00` → `2026-12-30T20:40:03+00:00` |
| `config_sha256` (`configs/ml_v2.json`, LF) | `d2afbeb3e9031b81d4f677ff22b083f27a8c5b40e6b7073df0be04c6c450cd69` |
| `train_ids_sha256` (`39.970` trace) | `b6d9c99ccd88d573efff979c91c463538c056fbcce16d776c4d4c5f83283751f` |
| `val_ids_sha256` (`9.992` trace) | `4dd8df9f19e0aadffc77aae20beda8f5ccc217d9c44eeb9c9da606a4d12a0884` |
| `preprocessing_sha256` (`zscore`) | `addf47955683f72fee4503daa086169b608cfd921636f5ed0d1da77a3d3f0d05` |
| Cấu hình chọn | `filters=4, lr=0.001, weight_decay=0.01` (`90.289` tham số) |
| `final_test_read` | `false` |

## Kết quả theo từng seed (validation)

| Seed | Train ROC-AUC | Val ROC-AUC | Val PR-AUC | Val Bal. Acc | Ngưỡng | Best epoch / Chạy | Thời gian (s) | Suy luận (µs/trace) | Peak RSS (MB) | Checkpoint SHA-256 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | 0,8203 | 0,7577 | 0,7509 | 0,6878 | 0,1133 | 31 / 40 | 98,6 | 12,03 | 1.068 | `88947940883fe1553f9560b5a3d8fd5056d79a707588666c2436f1add2244b61` |
| 1 | 0,8124 | 0,7514 | 0,7461 | 0,6874 | −0,0547 | 26 / 35 | 85,5 | 12,46 | 1.069 | `541a583da7b753d31244d27ece5b6d641e962be86d402b70d9785cf05fe3a50e` |
| 2 | 0,8033 | 0,7525 | 0,7466 | 0,6852 | −0,0790 | 25 / 34 | 88,5 | 12,26 | 1.069 | `93c54f98022bfb397a7a3d568d98bf78fab13c4caa65ecb548d2dd9b2ca9b570` |

- **Trung bình validation ROC-AUC**: **0,7539 ± 0,0033** (`val_auc_mean = 0.753870`, `val_auc_sd = 0.003345`).
- Lưu ý: seed 0 dừng sớm sau epoch 40 với `best_epoch = 31` (vượt mốc 30).

## So sánh với các mốc và E2 (validation)

| Mô hình / Mốc | Val ROC-AUC |
|---|---|
| Chance / Majority (T22.1, khoảng 95%) | [0,4887; 0,5113] |
| Một mẫu thời gian (T22.1, mẫu 492) | 0,6106 |
| Random Forest (T24.1, 3 seed) | 0,6611 ± 0,0006 |
| Logistic Regression (T23.1, 3 seed) | 0,6748 ± 0,0000 |
| MLP nông (T24.1, 3 seed) | 0,7341 ± 0,0076 |
| **1D-CNN `cnn_head` (E3, T27.1, 3 seed)** | **0,7539 ± 0,0033** |

## Môi trường chạy

- Python `3.14.4`, NumPy `2.3.5`, SciPy `1.16.3`, scikit-learn `1.10.0`, PyTorch `2.14.1+cu130` (chạy trên CPU, 16 core, `OMP_NUM_THREADS=8`), h5py `3.16.0`.

## Giới hạn

- Early stopping và ngưỡng balanced accuracy đều chọn trên tập validation, nên số liệu trên hơi lạc quan (validation selection bias).
- Có khoảng cách giữa train ROC-AUC (`0,8033–0,8203`) và validation ROC-AUC (`0,7514–0,7577`), thể hiện mức overfitting vừa phải.
- Cấu hình `cnn_head` (`filters=4, lr=0.001, weight_decay=0.01`) được kế thừa từ kết quả tốt nhất trên validation của E2 (`configs/ml_v1.json`).
- Chưa chạy đối chứng permutation và G2 riêng trên bản checkpoint E3 này.
- Final test chưa được đọc (`final_test_read: false`).

## Chạy lại

```bash
python -m src.run_ml configs/ml_v2.json cnn_head experiments/logs/e3
```

Đầu ra: `experiments/logs/e3/cnn_head.json`, `experiments/logs/e3/cnn_head_val_scores.npz`, `experiments/logs/e3/checkpoints/cnn_head_seed{0,1,2}.pt`.
