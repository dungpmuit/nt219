# NT219 · Tuần 8 · T28.2: Kiểm tra tái lập giữa hai máy

Phạm Minh Dũng phụ trách, Nguyễn Tuấn Kiệt duyệt chéo.
Dùng log E2 (Dũng, máy Windows) và E3 (Kiệt, máy Linux) làm hai lần chạy độc lập.
Log E2: [`experiments/logs/ml/cnn_head.json`](../../experiments/logs/ml/cnn_head.json).
Log E3: [`experiments/logs/e3/cnn_head.json`](../../experiments/logs/e3/cnn_head.json).

**Final test chưa được đọc** (`final_test_read: false`).

---

## Thông số hai máy

| Thuộc tính | Máy 1 (Dũng — E2) | Máy 2 (Kiệt — E3) |
|---|---|---|
| Hệ điều hành | Windows | Linux |
| Python | 3.12.3 | 3.14.4 |
| NumPy | 2.5.5 | 2.3.5 |
| SciPy | 1.18.1 | 1.16.3 |
| scikit-learn | 1.10.0 | 1.10.0 |
| PyTorch | 2.16.0+cu132 (CPU) | 2.14.1+cu130 (CPU) |
| h5py | 3.16.0 | 3.16.0 |
| Thời gian chạy | 2026-12-25T14:26:48+07:00 | 2026-12-30T20:35:27+00:00 |
| Config SHA-256 | `5c63f192…` (`ml_v1.json`) | `d2afbeb3…` (`ml_v2.json`) |
| Cấu hình CNN | filters=4, lr=0.001, wd=0.01 | filters=4, lr=0.001, wd=0.01 |
| `train_ids_sha256` | `b6d9c99c…` | `b6d9c99c…` (khớp) |
| `val_ids_sha256` | `4dd8df9f…` | `4dd8df9f…` (khớp) |
| `preprocessing_sha256` | `addf4795…` | `addf4795…` (khớp) |

---

## So sánh ROC-AUC seed 0 (`cnn_head`)

| Seed | Máy 1 (E2) Val ROC-AUC | Máy 2 (E3) Val ROC-AUC | Chênh lệch tuyệt đối |
|---:|---:|---:|---:|
| **0** | **0,755986** | **0,757674** | **0,001688** |
| 1 | 0,751492 | 0,751389 | 0,000103 |
| 2 | 0,753090 | 0,752547 | 0,000543 |
| Trung bình | 0,753523 | 0,753870 | 0,000347 (TB) |

---

## SHA-256 checkpoint seed 0

| | Máy 1 (E2) | Máy 2 (E3) |
|---|---|---|
| Checkpoint | `cnn_head_seed0.pt` | `cnn_head_seed0.pt` |
| SHA-256 | `0e61e577bb6d656657b15fe5032e0479e4b1cc5f4580aaa481f1ec7884d81cfb` | `88947940883fe1553f9560b5a3d8fd5056d79a707588666c2436f1add2244b61` |
| Khớp nhau | **Không** | — |

---

## Phân tích

Hai máy **không** cho ra cùng checkpoint byte-by-byte. Chênh lệch ROC-AUC seed 0 là **0,001688** — nhỏ hơn độ lệch chuẩn giữa các seed trên cùng một máy (E2: 0,002278; E3: 0,003345). Mức lệch nằm trong phạm vi kỳ vọng khi:

1. Phiên bản PyTorch khác nhau (2.16.0 vs 2.14.1) dẫn đến thứ tự phép tính và precision khác trong các phép toán song song (non-deterministic cuDNN ops, thứ tự reduce trên CPU với nhiều thread).
2. NumPy khác phiên bản (2.5.5 vs 2.3.5) có thể ảnh hưởng đến tiền xử lý z-score (cùng SHA preprocessing nên dữ liệu đầu vào giống nhau, song thứ tự nội bộ có thể khác).
3. Hệ điều hành khác nhau ảnh hưởng đến thư viện toán (MKL vs OpenBLAS).

**Kết luận**: mô hình có thể tái lập ở mức ROC-AUC (chênh lệch < 0,002), nhưng không tái lập byte-by-byte giữa hai môi trường khác phiên bản thư viện và hệ điều hành. Đây là hành vi bình thường của deep learning và phù hợp với yêu cầu T28.2.

---

## Giới hạn

- Hai máy dùng **config file khác nhau** (ml_v1.json vs ml_v2.json), dù siêu tham số cnn_head được giữ giống nhau. Lý tưởng nhất là chạy cùng một lệnh với cùng config SHA trên cả hai máy.
- Chênh lệch 0,001688 không thể tách bạch phần đến từ môi trường và phần đến từ sự khác biệt giữa hai config file (nội dung grid E2 vs grid E3).
- Final test chưa được đọc (`final_test_read: false`).
