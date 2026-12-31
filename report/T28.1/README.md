# NT219 · Tuần 8 · T28.1: Lặp ML/DL với ít nhất 3 seed

Phạm Minh Dũng phụ trách, Nguyễn Tuấn Kiệt duyệt chéo.
Nguồn dữ liệu: E2 (`experiments/logs/ml/*.json`, Dũng chạy trên máy Windows Python 3.12.3) và E3 (`experiments/logs/e3/cnn_head.json`, Kiệt chạy trên máy Linux Python 3.14.4).

Đây là bảng so sánh trên tập **validation** (`9.992` trace, cân bằng). **Final test chưa được đọc** (`final_test_read: false`).

---

## Bảng seed 0, 1, 2 — ROC-AUC validation

### Logistic Regression (E2, `configs/ml.json`, SHA-256 `418aa17e…`)

| Seed | Val ROC-AUC | Train ROC-AUC | Tham số | Ngưỡng | Checkpoint SHA-256 (rút gọn) |
|---:|---:|---:|---:|---:|---|
| 0 | 0,674824 | 0,689988 | 701 | 0,030467 | `12a43dc9…` |
| 1 | 0,674824 | 0,689988 | 701 | 0,030467 | `12a43dc9…` |
| 2 | 0,674824 | 0,689988 | 701 | 0,030467 | `12a43dc9…` |
| **Trung bình** | **0,674824** | **0,689988** | | | |
| Độ lệch chuẩn | 0,000000 | — | | | |
| Nhỏ nhất | 0,674824 | — | | | |
| Lớn nhất | 0,674824 | — | | | |

**Lưu ý LR**: LR được huấn luyện với cùng một split và cùng một siêu tham số `C=0.001` cho mọi seed, không có ngẫu nhiên trong quá trình tối ưu (solver lbfgs xác định). Vì vậy ba seed cho cùng kết quả — độ lệch chuẩn = 0 không phải do "ngẫu nhiên nhỏ" mà do bài toán thực sự xác định. Checkpoint SHA-256 giống nhau cho cả 3 seed xác nhận điều này.

### Random Forest (E2, `configs/ml.json`, SHA-256 `418aa17e…`)

| Seed | Val ROC-AUC | Train ROC-AUC | Tham số | Ngưỡng |
|---:|---:|---:|---:|---:|
| 0 | 0,660820 | 0,999993 | 2.049.044 | 0,484931 |
| 1 | 0,661742 | 0,999991 | 2.048.608 | 0,499629 |
| 2 | 0,660638 | 0,999991 | 2.049.356 | 0,499361 |
| **Trung bình** | **0,661067** | **0,999992** | | |
| Độ lệch chuẩn | **0,000592** | — | | |
| Nhỏ nhất | 0,660638 | — | | |
| Lớn nhất | 0,661742 | — | | |

### MLP nông (E2, `configs/ml.json`, SHA-256 `418aa17e…`)

| Seed | Val ROC-AUC | Train ROC-AUC | Tham số | Ngưỡng | Checkpoint SHA-256 (rút gọn) |
|---:|---:|---:|---:|---:|---|
| 0 | 0,725529 | 0,767013 | 180.225 | −0,031530 | `73fd854a…` |
| 1 | 0,736809 | 0,803995 | 180.225 | 0,116817 | `e7b93849…` |
| 2 | 0,740025 | 0,811318 | 180.225 | 0,085639 | `11c74f7b…` |
| **Trung bình** | **0,734121** | **0,794109** | | | |
| Độ lệch chuẩn | **0,007612** | — | | | |
| Nhỏ nhất | 0,725529 | — | | | |
| Lớn nhất | 0,740025 | — | | | |

### 1D-CNN `cnn_head` — hai bộ log

**E2 (Dũng, `configs/ml_v1.json`, SHA-256 `5c63f192…`, Python 3.12.3, torch 2.16.0+cu132):**

| Seed | Val ROC-AUC | Train ROC-AUC | Tham số | Ngưỡng | Checkpoint SHA-256 (rút gọn) |
|---:|---:|---:|---:|---:|---|
| 0 | 0,755986 | 0,822136 | 90.289 | 0,060821 | `0e61e577…` |
| 1 | 0,751492 | 0,804568 | 90.289 | −0,097949 | `b697a28f…` |
| 2 | 0,753090 | 0,805013 | 90.289 | −0,006995 | `cf828d6d…` |
| **Trung bình** | **0,753523** | **0,810572** | | | |
| Độ lệch chuẩn | **0,002278** | — | | | |
| Nhỏ nhất | 0,751492 | — | | | |
| Lớn nhất | 0,755986 | — | | | |

**E3 (Kiệt, `configs/ml_v2.json`, SHA-256 `d2afbeb3…`, Python 3.14.4, torch 2.14.1+cu130):**

| Seed | Val ROC-AUC | Train ROC-AUC | Tham số | Ngưỡng | Checkpoint SHA-256 |
|---:|---:|---:|---:|---:|---|
| 0 | 0,757674 | 0,820333 | 90.289 | 0,113313 | `88947940…` |
| 1 | 0,751389 | 0,812386 | 90.289 | −0,054652 | `541a583d…` |
| 2 | 0,752547 | 0,803265 | 90.289 | −0,079029 | `93c54f98…` |
| **Trung bình** | **0,753870** | **0,811995** | | | |
| Độ lệch chuẩn | **0,003345** | — | | | |
| Nhỏ nhất | 0,751389 | — | | | |
| Lớn nhất | 0,757674 | — | | | |

---

## Bảng tổng hợp — Trung bình ± Độ lệch chuẩn

| Mô hình | Nguồn | Config SHA | Val ROC-AUC (mean ± sd) | Min | Max |
|---|---|---|---:|---:|---:|
| Logistic Regression | E2 | `418aa17e…` | **0,674824 ± 0,000000** | 0,674824 | 0,674824 |
| Random Forest | E2 | `418aa17e…` | **0,661067 ± 0,000592** | 0,660638 | 0,661742 |
| MLP nông | E2 | `418aa17e…` | **0,734121 ± 0,007612** | 0,725529 | 0,740025 |
| 1D-CNN `cnn_head` (E2) | E2 | `5c63f192…` | **0,753523 ± 0,002278** | 0,751492 | 0,755986 |
| 1D-CNN `cnn_head` (E3) | E3 | `d2afbeb3…` | **0,753870 ± 0,003345** | 0,751389 | 0,757674 |

---

## Môi trường hai lần chạy

| Thuộc tính | E2 (Dũng) | E3 (Kiệt) |
|---|---|---|
| Hệ điều hành | Windows | Linux |
| Python | 3.12.3 | 3.14.4 |
| NumPy | 2.5.5 | 2.3.5 |
| SciPy | 1.18.1 | 1.16.3 |
| scikit-learn | 1.10.0 | 1.10.0 |
| PyTorch | 2.16.0+cu132 | 2.14.1+cu130 |
| h5py | 3.16.0 | 3.16.0 |
| `n_train` | 39.970 | 39.970 |
| `n_val` | 9.992 | 9.992 |
| `train_ids_sha256` | `b6d9c99c…` | `b6d9c99c…` |
| `val_ids_sha256` | `4dd8df9f…` | `4dd8df9f…` |
| `preprocessing_sha256` | `addf4795…` | `addf4795…` |
| Cấu hình CNN chọn | filters=4, lr=0.001, wd=0.01 | filters=4, lr=0.001, wd=0.01 |

Siêu tham số CNN giống nhau giữa E2 và E3. Khác biệt duy nhất là config file (ml_v1.json chứa toàn bộ lưới E2; ml_v2.json chỉ giữ một cấu hình được chọn) và môi trường phần mềm/hệ điều hành.

---

## Giới hạn

- Cả E2 và E3 đều dùng **cùng danh sách trace train/val** (SHA khớp nhau), nên khác biệt kết quả giữa hai máy không đến từ dữ liệu mà từ môi trường phần mềm và ngẫu nhiên khởi tạo mạng.
- RF không có checkpoint (không lưu tham số) — `checkpoint_sha256 = N/A`.
- LR có checkpoint giống nhau cho cả 3 seed do tính xác định của solver lbfgs.
- Validation selection bias: early stopping và ngưỡng đều chọn trên validation.
- Final test chưa được đọc (`final_test_read: false`).

## Chạy lại

```bash
# E2 baseline (RF, MLP, LR)
python -m src.run_ml configs/ml.json logreg experiments/logs/ml
python -m src.run_ml configs/ml.json rf experiments/logs/ml
python -m src.run_ml configs/ml.json mlp experiments/logs/ml

# E2 CNN cnn_head (lưới đầy đủ)
python -m src.run_ml configs/ml_v1.json cnn_head experiments/logs/ml

# E3 CNN cnn_head (một cấu hình khóa)
python -m src.run_ml configs/ml_v2.json cnn_head experiments/logs/e3
```
