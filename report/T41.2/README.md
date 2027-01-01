# NT219 · Tuần 12 · T41.2: Đóng gói manifest và hồ sơ dữ liệu

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo. Audit được tạo bởi [`src/check_t41_2.py`](../../src/check_t41_2.py) và lưu ở [`t41.2_manifest_audit.json`](../../experiments/logs/t41.2_manifest_audit.json).

## Kết quả audit

- `manifest.csv` có `60.000` dòng và SHA-256 `6da2e0ee7269fe9122c2156fa922eca009b696293f5393615de2b7e0d4adcd76`, khớp `dataset_manifest.json`.
- `split_s-v0_dev.csv` có SHA-256 `ac752d70954dca1f4578ae615e397618f6b8a9d9bf9ab5556aceabb72c92e1ff`, khớp config ML.
- `split_s-v0.csv`, manifest dữ liệu, hồ sơ nguồn và thông tin giấy phép đều nằm trong `data/manifests/`.
- Git không theo dõi trace gốc trong `data/raw/`. Chỉ có `.gitkeep` được theo dõi.
- Metadata ghi nguồn ANSSI-FR/ASCAD, commit upstream `5d0086353269fe03ebf447e8a7ae85a80d071c56`, Licence Ouverte / Open Licence ở cổng dữ liệu và BSD ở kho upstream.
- Bản `data/raw/ASCAD.h5` cục bộ được đối chiếu SHA-256 `f56625977fb6db8075ab620b1f3ef49a2a349ae75511097505855376e9684f91` theo metadata. File này vẫn bị Git ignore và không đưa vào gói repo.

`final_test` không được đọc trong audit (`final_test_read: false`).

## Chạy lại

```bash
python -m src.check_t41_2 .
```
