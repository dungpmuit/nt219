# NT219 · Tuần 7 · T26.2: Khóa cấu hình huấn luyện CNN cho E3

Phạm Minh Dũng phụ trách, Nguyễn Tuấn Kiệt duyệt chéo.
File cấu hình: [`configs/ml_v2.json`](../../configs/ml_v2.json).
Số liệu E2 làm cơ sở khóa: [`experiments/logs/ml/cnn_head.json`](../../experiments/logs/ml/cnn_head.json).

---

## Cấu hình đã khóa

Tạo `configs/ml_v2.json` từ `configs/ml_v1.json`, chỉ giữ lưới `cnn_head` với một cấu hình được chọn trong E2:

```json
{
  "id": "ml-v2",
  "locked_before_run": "2026-12-30",
  "cnn_model": "cnn_head",
  "grids": {
    "cnn_head": [
      {"filters": 4, "lr": 0.001, "weight_decay": 0.01}
    ]
  },
  "neural": {"batch_size": 256, "max_epochs": 50, "patience": 8, "optimizer": "AdamW", "dropout": 0.3},
  "seeds": [0, 1, 2]
}
```

**Cấu hình duy nhất được giữ lại:** `filters=4, lr=0.001, weight_decay=0.01` — cấu hình cho val AUC cao nhất trong E2 trên seed 0 (budget seed, 0.7560).

---

## SHA-256 của file cấu hình

```
d2afbeb3e9031b81d4f677ff22b083f27a8c5b40e6b7073df0be04c6c450cd69
```

Được tính trên toàn bộ nội dung file `configs/ml_v2.json` (UTF-8, LF).

File này đã được commit tại `7f535a9` và **không thay đổi kể từ đó** — SHA-256 trên là của đúng phiên bản đã dùng để chạy E3. Mọi thay đổi sau này sẽ tạo `ml_v3.json` mới theo quy định (đổi lưới sau khi xem kết quả thì tăng phiên bản và ghi lý do).

Lưu ý: `load_config` trong `src/data/dev.py` trả về SHA-256 của file config, log vào `config_sha256` của mỗi log JSON. Log E2 (`cnn_head.json` hiện có trong repo) mang SHA của `ml_v1.json` (`5c63f192...`); log E3 khi chạy với `ml_v2.json` sẽ mang SHA `d2afbeb3...`.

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

Ba cấu hình gần như ngang nhau (0.7501–0.7560). Cấu hình `filters=4` được chọn vì val AUC cao nhất trên seed 0 (seed dùng để chọn cấu hình theo `budget_seed`), và số tham số ít hơn `filters=8` nên chi phí huấn luyện thấp hơn. Cấu hình này cũng cho val AUC cao nhất trong cả 5 mô hình E2, vượt MLP (0.7341) và LR (0.6748).

### Early stopping theo ROC-AUC validation

Cơ chế trong `src/train.py`: sau mỗi epoch, tính `fast_auc(yva, scores)` trên validation; nếu AUC tăng thì lưu state mới nhất, nếu không cải thiện sau `patience=8` epoch thì dừng và trả về trọng số tốt nhất. Đây chính là cơ chế đã dùng trong E2 và được giữ nguyên trong `ml_v2.json`.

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

`locked_before_run: "2026-12-30"` — ngày khóa config. File đã commit tại `7f535a9` trước khi E3 chạy và không thay đổi từ đó.

---

## Cách chạy E3

```powershell
.\.venv\Scripts\python.exe -m src.run_ml configs/ml_v2.json cnn_head experiments/logs/ml
```

Lệnh trên sẽ:
1. Load config `ml_v2.json` — tính SHA-256 để ghi vào log
2. Load dataset ASCAD.h5 — kiểm tra SHA-256
3. Tạo split train/val — kiểm tra SHA-256 của dev_ids
4. Huấn luyện `cnn_head` với cấu hình duy nhất, 3 seed
5. Ghi log vào `experiments/logs/ml/cnn_head.json`

Các thí nghiệm sau (T29 chi phí, T30 ablation, T33–T35 robust) tiếp tục dùng `configs/ml_v1.json` như lệnh trong `report/CHAY_LAI.md`, không bị ảnh hưởng bởi `ml_v2.json`.

Final test chưa được đọc (`final_test_read: false`).

---

## Khác biệt so với ml_v1.json

| Trường | ml_v1.json | ml_v2.json |
|---|---|---|
| `id` | ml-v1 | ml-v2 |
| `locked_before_run` | 2026-12-25 | 2026-12-30 |
| `cnn_model` | _(không có)_ | `cnn_head` |
| `grids.cnn_head` | 3 cấu hình | 1 cấu hình (đã chọn) |
| `grids.logreg/rf/mlp/cnn` | có | _(bị bỏ — ml_v2 chỉ dùng cho E3)_ |
| `changed_from_v1` | — | "E3: giu nguyen cau hinh tot nhat cnn_head… Khoa truoc khi chay E3." |

`ml_v2.json` chỉ chứa grid `cnn_head` — đủ cho E3. Các thí nghiệm khác (T29–T35) dùng `ml_v1.json`.
