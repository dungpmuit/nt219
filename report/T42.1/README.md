# NT219 · Tuần 12 · T42.1: Demo tái lập từ trace đến minh chứng

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo. Script [`src/demo.py`](../../src/demo.py) chạy một luồng kiểm tra có thể tái lập từ dữ liệu ASCAD đến kiểm định Welch, điểm ROC-AUC và hình minh họa. Log tổng hợp nằm ở [`t42.1_demo.json`](../../experiments/logs/t42.1_demo.json).

## Phạm vi

- Lấy 2.000 trace validation bằng `seed=0`, gồm A = 1.008 và B = 992.
- Kiểm tra SHA của dữ liệu, manifest và split bằng `src.data.dev.check_inputs`.
- Chạy Welch hai phía và Holm α = 0,05 trên 700 mẫu.
- Nạp Logistic Regression, MLP nông và `cnn_head` đã lưu, rồi tính ROC-AUC trên cùng mẫu validation.
- `final_test` không được đọc.

## Kết quả

| Biến thể | G1 max \|t\| | G1 đạt Holm | G2 max \|t\| | G2 đạt Holm | LR AUC | MLP AUC | CNN AUC |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gốc | 8,8 tại 492 | 8 | 2,3 tại 45 | 0 | 0,676 | 0,732 | 0,756 |
| Dịch ngẫu nhiên 0–49 | 2,6 tại 16 | 0 | 1,1 tại 184 | 0 | 0,483 | 0,486 | 0,487 |
| Dịch rồi căn chỉnh | 8,8 tại 492 | 8 | 2,5 tại 76 | 0 | 0,655 | 0,667 | 0,720 |

Kết quả minh họa rằng dịch thời gian mô phỏng có thể làm mất dấu Welch và hiệu năng của mô hình cũ, trong khi bước căn chỉnh phục hồi một phần tín hiệu trên validation. Đây là demo đối sách mô phỏng, không phải phép đo thiết bị thật và không thay thế T33.2 trên final test.

## Đầu vào dẫn xuất

Biến thể dịch dùng [`roi800_dev.npz`](../../data/processed/roi800_dev.npz), một tệp dẫn xuất bị Git ignore. SHA-256 tại lượt chạy là `7e9c6fc286dcd63ee22204b57a6ee3633d197249162758bca970a1190d4b09da`. Tệp này chỉ phục vụ lấy cửa sổ 800 mẫu để mô phỏng dịch, còn đánh giá gốc vẫn đọc 700 mẫu từ ASCAD.h5.

## Minh chứng

- [Log gốc](goc.txt) · [hình](goc/demo.png)
- [Log dịch 50](dich50.txt) · [hình](dich50/demo.png)
- [Log dịch rồi căn chỉnh](dich50_canchinh.txt) · [hình](dich50_canchinh/demo.png)
- [Log JSON](../../experiments/logs/t42.1_demo.json)

## Chạy lại

```powershell
python -m src.demo --n 2000 --seed 0 --shift 0 --out report/T42.1/goc
python -m src.demo --n 2000 --seed 0 --shift 50 --out report/T42.1/dich50
python -m src.demo --n 2000 --seed 0 --shift 50 --align --out report/T42.1/dich50_canchinh
```
