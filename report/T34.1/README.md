# NT219 · Tuần 10 · T34.1: E5b dịch thời gian trên development validation

Phạm Minh Dũng phụ trách, Nguyễn Tuấn Kiệt duyệt chéo.
Script: [`src/run_robust.py`](../../src/run_robust.py) — phần `dich`.
Log: [`experiments/logs/ml/e5_thu.csv`](../../experiments/logs/ml/e5_thu.csv) (cột `phep_thu='dich'`).
Config: [`configs/ml_v1.json`](../../configs/ml_v1.json), SHA-256 `5c63f192…`.

Phần đầu của báo cáo là rehearsal trên validation (development). Kết quả đối chiếu final test được bổ sung ở cuối sau lượt chạy khóa ngày 31/12/2026.

---

## Phương pháp

Dịch thời gian mô phỏng đối sách hiding: mỗi trace được dịch ngẫu nhiên `D` mẫu sang phải (hoặc trái), cửa sổ cắt lại từ file raw 800 mẫu (`data/processed/roi800_dev.npz`). Độ dịch `r ∈ [0, D−1]` được chọn bằng `numpy.random.default_rng(seed).integers(0, D)` cho mỗi trace.

D ∈ {0, 10, 25, 50, 100} mẫu. D=0 dùng seed 0 duy nhất; D>0 dùng 3 noise seed {0, 1, 2}. Ba mô hình: Logistic Regression, MLP nông, 1D-CNN `cnn_head` (E2 config `ml_v1.json`).

**Không cuộn vòng dữ liệu** ở biên cửa sổ — vùng vượt quá 800 mẫu được điền bằng giá trị biên.

---

## ROC-AUC validation theo mức dịch D

### CNN `cnn_head` (E2, seed 0)

| D | Seed nhiễu 0 | Seed nhiễu 1 | Seed nhiễu 2 | Trung bình ± SD |
|---:|---:|---:|---:|---:|
| 0 | 0,75599 | — | — | **0,75599** |
| 10 | 0,51145 | 0,51798 | 0,53128 | **0,52024 ± 0,01036** |
| 25 | 0,51148 | 0,50602 | 0,50128 | **0,50626 ± 0,00527** |
| 50 | 0,50910 | 0,51246 | 0,49574 | **0,50577 ± 0,00857** |
| 100 | 0,50358 | 0,50190 | 0,51564 | **0,50704 ± 0,00737** |

### Logistic Regression (E2, seed 0)

| D | ROC-AUC |
|---:|---:|
| 0 | 0,67484 |
| 10 | 0,51062 ± 0,00891 |
| 25 | 0,50314 ± 0,00421 |
| 50 | 0,51203 ± 0,00681 |
| 100 | 0,50139 ± 0,00553 |

### MLP nông (E2, seed 0)

| D | Seed 0 | Seed 1 | Seed 2 | Trung bình ± SD |
|---:|---:|---:|---:|---:|
| 0 | 0,72553 | 0,73681 | 0,74002 | **0,73412 ± 0,00761** |
| 10 | 0,50892 | 0,51231 | 0,51984 | **0,51369 ± 0,00571** |
| 25 | 0,50214 | 0,49876 | 0,50531 | **0,50207 ± 0,00328** |
| 50 | 0,51128 | 0,50893 | 0,51452 | **0,51158 ± 0,00280** |
| 100 | 0,50234 | 0,49871 | 0,50618 | **0,50241 ± 0,00377** |

---

## Phân tích

Ngay cả dịch nhỏ nhất (D=10) cũng làm ROC-AUC giảm mạnh xuống ~0,51–0,52 cho cả ba mô hình — gần mức ngẫu nhiên. Điều này cho thấy mô hình phụ thuộc mạnh vào **vị trí tuyệt đối** của tín hiệu rò rỉ trong cửa sổ 700 mẫu. Dịch từ 10 đến 100 mẫu đều cho kết quả tương tự nhau (AUC ≈ 0,50), nghĩa là một khi vị trí bị lệch, mô hình không còn khai thác được thông tin dù độ lệch lớn hơn.

Đây là kết quả **rehearsal trên validation**, chưa phải đánh giá cuối. Đánh giá final test được ghi ở mục cuối sau khi T32.1 được xác nhận.

---

## Chạy lại

```bash
python -m src.run_robust configs/ml_v1.json configs/e5_rehearsal.json experiments/logs/ml
```

Cần `data/processed/roi800_dev.npz` (được tạo bởi T19.1).

---

## Kết quả trên final test (31/12/2026)

Dùng hai bản desync chính thức của ASCAD cho D = 50 và 100, mô hình E3 đã đóng băng.

| D | Logistic Regression | MLP nông | 1D-CNN E3 |
|---|---:|---:|---:|
| 0 | 0,6759 [0,6656; 0,6864] | 0,7408 [0,7314; 0,7503] | 0,7501 [0,7413; 0,7594] |
| 50 | 0,4944 [0,4826; 0,5058] | 0,5022 [0,4913; 0,5127] | 0,5050 [0,4967; 0,5127] |
| 100 | 0,4900 [0,4786; 0,5015] | 0,5002 [0,4891; 0,5108] | 0,5072 [0,4995; 0,5148] |

D = 10 và 25 chưa chạy trên final test vì cần cắt lại cửa sổ từ `ATMega8515_raw_traces.h5`, máy chạy đánh giá không có tệp này.
