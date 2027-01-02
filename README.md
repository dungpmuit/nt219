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

## Chạy lại toàn bộ

1. Clone repo, cài môi trường (Python 3.12): `python -m venv .venv`, rồi `.\.venv\Scripts\python.exe -m pip install -r requirements-ml.txt`.
2. Tải [`ASCAD_data.zip`](https://www.data.gouv.fr/api/1/datasets/r/e7ab6f9e-79bf-431f-a5ed-faf0ebe9b08e) (4,4 GB), giải nén, chép `ASCAD.h5`, `ASCAD_desync50.h5`, `ASCAD_desync100.h5` vào `data/raw/`.
3. Đối chiếu `Get-FileHash -Algorithm SHA256`:

| Tệp | SHA-256 |
|---|---|
| `ASCAD.h5` | `f56625977fb6db8075ab620b1f3ef49a2a349ae75511097505855376e9684f91` |
| `ASCAD_desync50.h5` | `8716a01d4aea2df0650636504803af57dd597623854facfa75beae5a563c0937` |
| `ASCAD_desync100.h5` | `f6b9e967af287e82f0a152320e58f8f0ded35cd74d499b5f7b1505a5ce338b8e` |

4. Chạy từng bước theo [report/CHAY_LAI.md](report/CHAY_LAI.md), mỗi bước một lệnh, có thời gian chạy.
5. Kiểm tra bảng so sánh khớp với log đã commit: `.\.venv\Scripts\python.exe -m src.make_package`. Bước này không cần dữ liệu.

Lệnh đánh giá cuối trên `Attack_traces` chỉ chạy một lần; tuy nhiên, trước đó Dũng đã đọc một phần dữ liệu/nhãn và thống kê liên quan. Vì vậy tập test không còn hoàn toàn mù; xem disclosure tại [report/T36.1](report/T36.1/README.md).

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

## Hồ sơ nộp

[Ma trận yêu cầu T37.1](report/T37.1/README.md) · [Đóng gói kết quả T39.1](report/T39.1/README.md) · [Kiểm tra clone sạch T41.1](report/T41.1/README.md) · [Checklist nộp bài T43.1](report/T43.1/README.md) · [Báo cáo cuối (nháp) T40.1](report/T40.1/bao_cao_nhap.md) · [Chốt báo cáo T40.2](report/T40.2/README.md) · [Slide và hỏi đáp T44.1](report/T44.1/README.md)
