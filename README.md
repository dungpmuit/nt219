# NT219 — Topic 01

Đồ án đánh giá rò rỉ kênh bên của triển khai AES theo Track A.

| Thư mục | Nội dung |
|---|---|
| `data/raw/` | Dữ liệu gốc, giữ nguyên và lưu ngoài Git |
| `data/manifests/` | Manifest, metadata và danh sách chia tập |
| `data/processed/` | Dữ liệu dẫn xuất, lưu riêng với dữ liệu gốc |
| `configs/` | Cấu hình dữ liệu và thí nghiệm |
| `src/data/` | Mã đọc dữ liệu và xử lý metadata |
| `tests/` | Kiểm thử AES và tính toàn vẹn của dữ liệu |
| `experiments/` | Log chạy và kết quả thí nghiệm |
| `notebooks/` | Notebook khám phá dữ liệu |
| `report/` | Báo cáo đồ án |

## Chạy thử cấu hình ASCAD

Yêu cầu Python 3.12. Mở PowerShell tại thư mục gốc của repo và chạy:

```powershell
python3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock.txt
.\.venv\Scripts\python.exe .\src\data\smoke_config.py .\configs\ascad.json
```

Có thể dùng `python` thay cho `python3.12` nếu `python --version` hiển thị Python 3.12.

Script đọc cấu hình ASCAD v1 fixed key và dùng seed trong `configs/ascad.json`. Lệnh in `OK - Log: ...` khi tạo được log JSON trong `experiments/logs/` có `run_id`, `config_sha256`, `seed` và phiên bản môi trường. Bước chạy thử này có thể thực hiện trước khi chuẩn bị tệp `ASCAD.h5`.

## T11.2 — Chạy thử loader ASCAD

Chạy từ thư mục gốc của repo sau khi chuẩn bị `data/raw/ASCAD.h5`
theo T11.1 và cài môi trường theo T10.2.

```powershell
.\.venv\Scripts\python.exe .\src\data\ascad_loader.py --config .\configs\ascad.json ascad_fk_000000 ascad_fk_049999
```

Kết quả mong đợi là hai trace, mỗi trace có 700 mẫu, kiểu `int8`
và `desync = 0`. Log tại `experiments/logs/t11.2-loader-smoke.txt`
cũng ghi kết quả kiểm thử khi thiếu trường `desync`.

## T13.2 — Kiểm tra tính toàn vẹn ASCAD

Đặt manifest Kiệt bàn giao tại `data/manifests/manifest.csv`.
Chạy từ thư mục gốc của repo trong PowerShell.

```powershell
.\.venv\Scripts\python.exe -m src.data.audit_ascad --config .\configs\ascad.json --manifest .\data\manifests\manifest.csv --out .\experiments\logs\t13.2-integrity.json
```

Minh chứng nằm ở `experiments/logs/t13.2-integrity.json`.

## T14.1 — Kiểm tra toàn vẹn 50.000 trace

[Hồ sơ T14.1](report/T14.1/README.md) gồm kết quả trên train và validation, danh sách lỗi và log chạy để duyệt chéo.

## Xác minh cấu hình và nguồn dữ liệu

`config_sha256` trong log smoke test được tính sau khi chuẩn hóa dấu xuống dòng của tệp cấu hình về LF. `config_hash_mode` ghi quy ước `sha256-lf` để có thể đối chiếu giữa các máy.

Hồ sơ nguồn, phiên bản, checksum và thông tin bàn giao manifest nằm ở `data/manifests/dataset_manifest.json`.

## T39.1 — Reproducibility

Hướng dẫn cài môi trường, tải ASCAD, chạy các bước chính và kết quả clone sạch nằm ở [report/T39.1/README.md](report/T39.1/README.md). Checklist nộp bài ở [report/T43.1/README.md](report/T43.1/README.md), bộ hỏi đáp ở [report/T44.1/README.md](report/T44.1/README.md).

Bản tóm tắt lệnh chính:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock.txt
.\.venv\Scripts\python.exe -m src.check_t41_2 .
.\.venv\Scripts\python.exe -m src.demo --n 2000 --seed 0 --shift 50 --align --out demo_out
```

`ASCAD.h5` và `roi800_dev.npz` là dữ liệu ngoài Git. SHA, nguồn tải và giấy phép phải được đối chiếu theo `data/manifests/dataset_manifest.json` trước khi chạy.
