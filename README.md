# NT219 — Topic 01

Đồ án đánh giá rò rỉ kênh kề của triển khai AES theo Track A.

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
