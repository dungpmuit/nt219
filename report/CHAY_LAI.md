# Chạy lại các thí nghiệm của Kiệt (tuần 4 đến tuần 9)

Mọi lệnh chạy từ thư mục gốc của repo, sau khi đặt `ASCAD.h5` vào `data/raw/`. Các script kiểm tra SHA-256 của dữ liệu và manifest rồi mới chạy, và chỉ đọc `Profiling_traces`. Final test chỉ được đọc ở bước đánh giá cuối (T33.2, T34, T36).

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-ml.txt
```

| Task | Lệnh (sau `.\.venv\Scripts\python.exe -m`) | Thời gian trên 2 lõi CPU |
|---|---|---|
| T13.2 | `src.data.audit_ascad --config configs/ascad.json --manifest data/manifests/manifest.csv --out experiments/logs/t13.2-integrity.json` | vài giây |
| T14, QC | `src.qc.qc_dev configs/e1.json report/T14-duyet-cheo` | 10 giây |
| T15.2, T16 | `src.baselines.run_e1 configs/e1.json experiments/logs/e1` | 10 giây |
| SNR | `src.baselines.run_snr configs/e1.json experiments/logs/e1` | 10 giây |
| SR-04 | `src.baselines.run_sr04 configs/sr04.json TAM`, rồi `src.baselines.sr04_report configs/sr04.json TAM/partial.npz experiments/logs/sr04` | 1 phút, cần `ATMega8515_raw_traces.h5` |
| T23, T24 | `src.run_ml configs/ml.json logreg experiments/logs/ml`, thay `logreg` bằng `rf` hoặc `mlp` | 0,5 đến 5 phút |
| T23.2 | `src.qc.compare_weights_t configs/ml.json experiments/logs/ml/checkpoints/logreg_seed0.npz report/T23.2` | vài giây, cần log T23 đã có |
| T27, T28 (E2) | `src.run_ml configs/ml.json cnn experiments/logs/ml` và `src.run_ml configs/ml_v1.json cnn_head experiments/logs/ml` | 25 phút mỗi lệnh |
| T26.2, E3 | `src.run_ml configs/ml_v2.json cnn_head experiments/logs/e3` | ~25 phút, SHA-256 config: d2afbeb3e9031b81d4f677ff22b083f27a8c5b40e6b7073df0be04c6c450cd69 |
| T20–T22 | `src.run_checks configs/ml_v1.json experiments/logs/ml` | 15 phút |
| T19.2 | `src.qc.check_pipeline configs/ml_v1.json experiments/logs/t19.2-pipeline.json` | 1 phút, cần hai tệp desync |
| T19.1, lưu tham số z-score | `src.preprocessing.save_state configs/ml_v1.json experiments/logs/ml/checkpoints/preprocess.npz` | 5 giây |
| T29.1, chi phí huấn luyện | `src.measure_cost configs/ml_v1.json experiments/logs/ml` | 13 phút, để máy rảnh |
| T29 | `src.compare configs/ml_v1.json experiments/logs/ml` | 1 phút |
| T30.1 | `src.run_ablation configs/ml_v1.json experiments/logs/ml` | 2 giờ |
| T30.2 | `src.run_m1 configs/ml_v1.json experiments/logs/ml` | 1,5 giờ, cần hai tệp desync |
| T31.1, phân tích lỗi validation | `src.make_t31_1 experiments/logs/ml` | vài giây, không cần dữ liệu |
| T33–T35, thử trên validation | `src.run_robust configs/ml_v1.json configs/e5_rehearsal.json experiments/logs/ml` | 5 phút |
| T34.2, đối chiếu desync chính thức | `src.make_t34_2 --from-saved` (hoặc bỏ `--from-saved` khi có 2 file desync) | vài giây |
| T34, thử căn chỉnh với mô hình cũ | `src.run_align_check configs/ml_v1.json configs/e5_rehearsal.json experiments/logs/ml/can_chinh_mo_hinh_cu.csv` | 1 phút |
| T35.1, bổ sung kiểm tra trôi | `src.make_t35_1 configs/ml_v1.json experiments/logs/ml` | dưới 1 phút |
| T41.2, kiểm manifest và giấy phép | `src.check_t41_2` | vài giây |
| T33.2, T34, T36, đánh giá cuối | `src.run_final test experiments/logs/final` (đã chạy, không chạy lại) | 8 phút |
| T42.1, demo | `src.demo`, thêm `--shift 50` hoặc `--shift 50 --align` | vài giây |
| T39.1, sinh lại bảng và SHA-256 | `src.make_package` | 1 phút, không cần dữ liệu |

`run_robust`, `run_align_check` và `demo --shift` cần thêm `data/processed/roi800_dev.npz`, là mẫu raw 45.400–46.199 của 50.000 trace development.
