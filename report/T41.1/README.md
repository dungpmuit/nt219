# NT219 · T41.1: Kiểm tra clone sạch (codex, commit 1344068)

Nguyễn Tuấn Kiệt phụ trách. Hồ sơ này bổ sung đường chạy tái lập cho repo ở commit `1344068`.

## Chuẩn bị môi trường

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock.txt
```

Repo không chứa trace gốc. Tải `ASCAD_data.zip` từ [data.gouv.fr](https://www.data.gouv.fr/api/1/datasets/r/e7ab6f9e-79bf-431f-a5ed-faf0ebe9b08e), giải nén và đặt `ASCAD.h5` vào `data/raw/ASCAD.h5`. SHA-256 phải là `f56625977fb6db8075ab620b1f3ef49a2a349ae75511097505855376e9684f91`. Nguồn, giấy phép và checksum được ghi trong [`dataset_manifest.json`](../../data/manifests/dataset_manifest.json).

## Các bước có thể chạy lại

| Bước | Lệnh | Mục đích |
|---|---|---|
| Kiểm tra cấu hình | `python -m src.data.smoke_config configs/ascad.json` | Kiểm tra đường dẫn và log cấu hình |
| Kiểm tra manifest | `python -m src.check_t41_2 .` | Đối chiếu manifest, split, hash và giấy phép |
| E1 | `python -m src.baselines.run_e1 configs/e1.json experiments/logs/e1` | Welch, Holm và đối chứng G2/G3 trên development |
| Baseline ML | `python -m src.run_ml configs/ml.json logreg experiments/logs/ml` | Logistic Regression |
| CNN E3 | `python -m src.run_ml configs/ml_v2.json cnn_head experiments/logs/e3` | Huấn luyện `cnn_head` theo cấu hình đã khóa |
| Ablation E4 | `python -m src.run_ablation configs/ml_v1.json experiments/logs/ml` | So sánh pipeline tiền xử lý |
| M1 mô phỏng | `python -m src.run_m1 configs/ml_v1.json experiments/logs/ml` | Dịch cửa sổ và căn chỉnh trên development |
| Rehearsal E5a | `python -m src.run_robust configs/ml_v1.json configs/e5_rehearsal.json experiments/logs/ml` | Nhiễu Gauss trên validation |
| Demo | `python -m src.demo --n 2000 --seed 0 --shift 50 --align --out demo_out` | Hiển thị Welch, điểm mô hình và hình minh họa |

Các bước E1, ML, E4, M1 và E5a chỉ dùng development hoặc validation theo log. Final test chỉ được mở sau mốc đóng băng T32.1.

## Kiểm tra clone sạch

Đã clone nhánh `codex/fix-t23-t26` tại commit `1344068` vào thư mục tạm, chép `data/raw/ASCAD.h5` và `data/processed/roi800_dev.npz` theo hướng dẫn, sau đó chạy thành công

- `python -m src.check_t41_2 .`
- `python -m src.demo --n 2000 --seed 0 --shift 0 --out clean_demo/goc`
- `python -m src.demo --n 2000 --seed 0 --shift 50 --align --out clean_demo/dich50_canchinh`

Kết quả clone sạch khớp log T42.1, không cần mạng trong lúc chạy. `roi800_dev.npz` là dữ liệu dẫn xuất bị Git ignore và cần được tạo hoặc chép theo quy trình nội bộ trước các lệnh có `--shift`.

## Kiểm tra clone sạch ngày 01/01/2027 (nhánh `codex/fix-t23-t26`)

Đã clone sạch từ nhánh `codex/fix-t23-t26` vào thư mục tạm `/tmp/nt219_clean_verify` (không mạng, không dùng `final_test`) và chạy thành công:

- `python -m src.make_t31_1 experiments/logs/ml`
- `python -m src.make_t34_2 --from-saved`
- `python -m src.make_package` (4/4 bảng validation + `final/t36, e5a, e5b` khớp tuyệt đối)
- `sha256sum -c report/T39.1/SHA256SUMS` (tất cả tệp `OK`)
- Log `experiments/logs/t13.1-kat.json` xác nhận `286/286` vector KAT PASS (chạy lại script `tests/test_aes_kat.py` cần thư mục vector NIST CAVS `ECB*128.rsp`).

## Ghi chú tái lập

- `data/raw/ASCAD.h5` không được commit.
- Mọi config, manifest, split, log và checkpoint cần đối chiếu SHA trước khi diễn giải.
- Chi phí baseline ở T29.1 có provenance từ hai môi trường khác nhau, nên không dùng README này để tuyên bố xếp hạng tốc độ tuyệt đối.
