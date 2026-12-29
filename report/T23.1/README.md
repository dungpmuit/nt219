# NT219 · Tuần 6 · T23.1: Logistic Regression (E2)

Phạm Minh Dũng phụ trách, Nguyễn Tuấn Kiệt duyệt chéo.
Log: [`experiments/logs/ml/logreg.json`](../../experiments/logs/ml/logreg.json),
checkpoint: [`experiments/logs/ml/checkpoints/logreg_seed{0,1,2}.npz`](../../experiments/logs/ml/checkpoints/).

## Cấu hình thử nghiệm

Cấu hình trong `configs/ml.json` (`id=ml-v0`, `config_sha256=418aa17e...`):

- Mô hình: `sklearn.linear_model.LogisticRegression`, `max_iter=3000`, `random_state=seed`
- Lưới `C` (inverso của phạt L2, `alpha=1/C`): `0.0001, 0.001, 0.01, 0.1, 1.0`
- Tiền xử lý: `zscore` theo pipeline T19.1 (`preprocessing_sha256=addf4795...`)
- Tập cân bằng: train 39.970 trace (19.985 mỗi lớp), validation 9.992 (4.996 mỗi lớp), `input_length=700`
- Chọn cấu hình bằng ROC-AUC validation với seed đầu tiên (`seeds=[0,1,2]`), sau đó huấn luyện lại cấu hình đã chọn với cả 3 seed
- Ngưỡng balanced accuracy chọn trên validation (`best_threshold` trong `src/evaluate.py`)

## Kết quả lưới

| C | train AUC | val ROC-AUC | val PR-AUC | val bal. acc |
|---|---|---|---|---|
| 0.0001 | 0.6701 | 0.6621 | 0.6469 | 0.6187 |
| **0.001** | 0.6900 | **0.6748** | **0.6635** | **0.6257** |
| 0.01 | 0.6998 | 0.6720 | 0.6613 | 0.6215 |
| 0.1 | 0.7014 | 0.6684 | 0.6575 | 0.6213 |
| 1.0 | 0.7015 | 0.6677 | 0.6568 | 0.6209 |

Cấu hình được chọn: **C=0.001** (val ROC-AUC cao nhất, gap train–validation nhỏ nhất trong nhóm top).

## Kết quả 3 seed (C=0.001)

| Seed | train AUC | val ROC-AUC | val PR-AUC | val bal. acc | Ngưỡng | Gap train–val |
|---|---|---|---|---|---|---|
| 0 | 0.6900 | 0.6748 | 0.6635 | 0.6257 | 0.0019 | 0.0152 |
| 1 | 0.6900 | 0.6748 | 0.6635 | 0.6257 | 0.0019 | 0.0152 |
| 2 | 0.6900 | 0.6748 | 0.6635 | 0.6257 | 0.0019 | 0.0152 |

- `val_auc_mean = 0.6748`, `val_auc_sd = 0.0` — ba seed cho kết quả giống hệt nhau vì LR trên dữ liệu đã z-score có nghiệm duy nhất (hàm lồi) và chỉ khác `random_state` trong solver lbfgs không ảnh hưởng đến nghiệm hội tụ.
- Khoảng cách train–validation = 0,0152 — model không overfit đáng kể.
- Checkpoint SHA-256 (cả 3 seed giống nhau): `12a43dc96db9ba64232778e0ff17f251a8a167bf581d85a76123af4c829e1c1a`

## So sánh với baseline (T22.1)

| Mốc | ROC-AUC validation |
|---|---|
| Majority / chance (khoảng 95%) | [0,4887; 0,5113] |
| Một mẫu thời gian (`|t|` lớn nhất) | 0,6106 |
| **Logistic Regression (T23.1)** | **0,6748** |

LR vượt xa cả hai mốc, xác nhận có tín hiệu phân loại G1 trong trace ASCAD fixed-key.

## Lưu ý phiên bản môi trường

Log gốc của Kiệt (25/12/2026) chạy trên sklearn 1.10.0, torch 2.16.0+cu132. Tái lập trên máy Windows (29/12/2026) dùng sklearn 1.9.1, torch 2.15.0+cpu.

- `src/train.py` đã thêm lớp tương thích: sklearn ≥1.10 dùng tham số `alpha` (inverso C), sklearn <1.10 dùng `C` trực tiếp.
- **AUC tái lập đúng**: cả 3 seed cho val ROC-AUC = 0,6748, PR-AUC = 0,6635, bal. acc = 0,6257 — khớp 100% với log gốc.
- **Checkpoint SHA-256 thay đổi** (4929a26b → 12a43dc9) do khác phiên bản sklearn lưu trữ hệ số với độ chính xác nội bộ khác nhau. Hệ số `coef` và `intercept` trong checkpoint mới tương đương về mặt toán học (cùng nghiệm tối ưu của hàm lồi).

## Chạy lại

```powershell
.\.venv\Scripts\python.exe -m src.run_ml configs/ml.json logreg experiments/logs/ml
```

Thời gian: ~42 giây trên CPU (5 cấu hình × seed 0 + 3 seed × cấu hình chọn).

Final test chưa được đọc (`final_test_read: false`).
