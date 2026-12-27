# NT219 · Tuần 5 · T19.1: Pipeline tiền xử lý tái lập được

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo.

Mã: [pipeline.py](../../src/preprocessing/pipeline.py), [fit_hashes.py](../../src/preprocessing/fit_hashes.py). Config: [preprocess.json](../../configs/preprocess.json). Log: [t19.1-preprocess.json](../../experiments/logs/t19.1-preprocess.json).

## Chạy lại

    python -m src.preprocessing.fit_hashes configs/preprocess.json experiments/logs/t19.1-preprocess.json

Chạy hai lần cho hai tệp log giống hệt từng byte.

## Pipeline và SHA-256 của tham số

Tham số khớp trên 39.970 trace train. Các bước chạy theo thứ tự ghi trong cột Các bước.

| Tên | Các bước | SHA-256 |
|---|---|---|
| mac_dinh | zscore | `addf47955683f72fee4503daa086169b608cfd921636f5ed0d1da77a3d3f0d05` |
| raw | scale | `14d6c649a7f2cb30fe5fcdd23b348cb8ed83ecf0460dece5e1a5c71bbfaa7bc4` |
| cua_so_450_620 | crop_450_620, zscore | `4fc31a4ed9c16405881777e62a87c6ef2d0ec0546681c13e93deb641e14cfd47` |
| lam_muot_5 | smooth_5, zscore | `993b62f5c94b18d1f80b77ad72aa67f6df553e2aaa7f4fae290e4dfd325ad29d` |
| giam_mau_2 | mean_pool_2, zscore | `15744bc920f61bda666464d06906e05352a1aff8db88430cd0217a663a5c813c` |
| giam_mau_5 | mean_pool_5, zscore | `22d91e3794cc6e342678b2f9aa311cba88483f61f5e11e052eca05d0cf70b196` |
| chuan_hoa_tung_trace | trace_zscore, zscore | `5777797915c56525e86c7a6efc54d7fda912d2cd6f498d8c03deff3ca37fd574` |
| can_chinh_desync50 | align_50, zscore | `75ccc1281bdd18ce3edd64a814fb01eeb92b71dae7728109c7264a2733e6fedb` |
| can_chinh_desync100 | align_100, zscore | `7208b41a993090b9c6bc0fbcbb766b9900c6da78f2d6bffbd5ff15648bddecbd` |

Pipeline mặc định là `mac_dinh`. Không pipeline nào đọc final test: dữ liệu lấy từ Profiling_traces, chỉ số dòng train theo split s-v0.
