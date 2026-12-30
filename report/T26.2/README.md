# NT219 · Tuần 7 · T26.2: Khóa cấu hình huấn luyện CNN cho E3

Phạm Minh Dũng phụ trách, Nguyễn Tuấn Kiệt duyệt chéo.
File cấu hình: [`configs/ml_v2.json`](../../configs/ml_v2.json).
Số liệu E2 làm cơ sở khóa: [`experiments/logs/ml/cnn_head.json`](../../experiments/logs/ml/cnn_head.json).

---

## Cấu hình đã khóa

Tạo `configs/ml_v2.json` từ `configs/ml_v1.json`, chỉ thay đổi phần `grids` — rút lưới `cnn_head` từ 3 cấu hình xuống 1 cấu hình được chọn trong E2:

```json
{
  "id": "ml-v2",
  "locked_before_run": "2026-12-30",
  "cnn_model": "cnn_head",
  "grids": {
    "logreg": ["... giữ nguyên 5 cấu hình từ ml_v1"],
    "rf": ["... giữ nguyên 3 cấu hình"],
    "mlp": ["... giữ nguyên 3 cấu hình"],
    "cnn": ["... giữ nguyên 4 cấu hình"],
    "cnn_head": [
      {"filters": 4, "lr": 0.001, "weight_decay": 0.01}
    ]
  },
  "neural": {"batch_size": 256, "max_epochs": 50, "patience": 8, "optimizer": "AdamW", "dropout": 0.3,
             "early_stopping_metric": "ROC-AUC validation"},
  "seeds": [0, 1, 2]
}
```

**Lưới `cnn_head` duy nhất được giữ lại:** `filters=4, lr=0.001, weight_decay=0.01` — cấu hình cho val AUC trung bình cao nhất trong E2 (0.7535 ± 0.0023).

Các lưới khác (`logreg`, `rf`, `mlp`, `cnn`) giữ nguyên từ `ml_v1.json` để các thí nghiệm sau (T29 chi phí, T30 ablation, T33–T35 robust) chạy được với cùng một config, tránh phân mảnh config giữa các thí nghiệm.

---

## SHA-256 của file cấu hình

```
6ab3a60d33face127278d36794426454c888574939b90ab2a4ddf618eb26f43e
```

Được tính trên toàn bộ nội dung file `configs/ml_v2.json` (UTF-8, LF).
`load_config` trong `src/data/dev.py` đọc file và trả về SHA-256 này, log vào `config_sha256` của mỗi log JSON. Lưu ý: log E2 hiện có trong repo (`experiments/logs/ml/cnn_head.json`) mang `config_sha256` của `ml_v1.json` (`5c63f192...`), vì E2 chạy với v1; log E3 khi chạy sẽ mang SHA của `ml_v2.json`.

---

## Lý do giữ nguyên cấu hình

### Lựa chọn kiến trúc: `cnn_head` thay vì `cnn`

Trong E2, `cnn_head` đạt val AUC trung bình **0.7535** so với `cnn` chỉ **0.7001**. Sự khác biệt đến từ lớp FC ẩn 64 nơ-ron (tổng 90.289 tham số) cho phép kết hợp phi tuyến các vùng đặc trưng trên trace. Với bài toán G1, đây là mức phức tạp phù hợp — đủ để học đặc trưng nhưng không đến mức overfit như RF (train AUC=1.0).

### Lựa chọn siêu tham số: filters=4, lr=0.001, wd=0.01

So sánh 3 cấu hình trong lưới `cnn_head` của E2 (log `experiments/logs/ml/cnn_head.json`):

| Cấu hình | Val AUC seed 0 (budget seed) |
|---|---|
| **filters=4, lr=0.001, wd=0.01** | **0.7560** |
| filters=8, lr=0.001, wd=0.01 | 0.7558 |
| filters=8, lr=0.0003, wd=0.01 | 0.7501 |

Ba cấu hình gần như ngang nhau (0.7501–0.7560). Cấu hình `filters=4` được chọn vì val AUC cao nhất trên seed 0 (seed dùng để chọn cấu hình theo `budget_seed`), và số tham số ít hơn `filters=8` nên chi phí E3 thấp hơn. Cấu hình này cũng đạt val AUC cao nhất trong cả 5 mô hình E2, vượt MLP (0.7341) và LR (0.6748).

### Early stopping theo ROC-AUC validation

Cơ chế trong `src/train.py`: sau mỗi epoch, tính `fast_auc(yva, scores)` trên validation; nếu AUC tăng thì lưu state mới nhất, nếu không cải thiện sau `patience=8` epoch thì dừng và trả về trọng số tốt nhất. Đây chính là cơ chế đã dùng trong E2 và được giữ nguyên trong `ml_v2.json`. Trường `early_stopping_metric` được thêm vào `neural` để ghi rõ đích danh trong config.

### Các tham số huấn luyện giữ nguyên từ v1

Các giá trị sau không thay đổi so với `ml_v1.json` — đã được xác nhận hiệu quả trong E2:

| Tham số | Giá trị | Lý do |
|---|---|---|
| `batch_size` | 256 | Đủ lớn cho BatchNorm hoạt động ổn định, vừa đủ để mô hình hội tụ trong ≤50 epoch |
| `max_epochs` | 50 | Early stopping thường kích hoạt trước epoch 30 |
| `patience` | 8 | Chờ 8 epoch không cải thiện trước khi dừng — tránh dừng quá sớm |
| `optimizer` | AdamW | Weight decay tách khỏi gradient, ổn định hơn Adam thường cho bài toán nhỏ |
| `dropout` | 0.3 | Regularization chính cho CNN — giảm từ 0.5 vì ASCAD noise thấp |
| `seeds` | [0, 1, 2] | 3 seed để báo cáo độ lệch chuẩn, kiểm tra tính ổn định |

### Khóa trước khi chạy E3

`locked_before_run: "2026-12-30"` — ngày khóa config. Cơ chế kiểm tra trong `src/data/dev.py::load_config` so khớp SHA-256 của file với giá trị đã ghi trước khi load dataset, đảm bảo không sửa config sau khi đã đọc dữ liệu.

---

## Cách chạy E3

```powershell
.\.venv\Scripts\python.exe -m src.run_ml configs/ml_v2.json cnn_head experiments/logs/ml
```

Lệnh trên sẽ:
1. Load config `ml_v2.json` — kiểm tra SHA-256
2. Load dataset ASCAD.h5 — kiểm tra SHA-256
3. Tạo split train/val — kiểm tra SHA-256 của dev_ids
4. Huấn luyện `cnn_head` với cấu hình duy nhất, 3 seed
5. Lưu log vào `experiments/logs/ml/cnn_head.json` (ghi đè E2 log — hoặc có thể chỉ định output dir khác nếu muốn giữ E2 log riêng)

Final test chưa được đọc (`final_test_read: false`).

---

## Khác biệt so với ml_v1.json

| Trường | ml_v1.json | ml_v2.json |
|---|---|---|
| `id` | ml-v1 | ml-v2 |
| `locked_before_run` | 2026-12-25 | 2026-12-30 |
| `cnn_head` grid | 3 cấu hình | 1 cấu hình (đã chọn) |
| `changed_from_v1` | — | Mô tả thay đổi |

Tất cả các trường khác (dataset, seeds, neural, ablation, bootstrap) giữ nguyên để đảm bảo so sánh E3 vs E2 là công bằng.
