# NT219 · Tuần 6 · T23.2: Đối chiếu trọng số LR với đường t G1

Phạm Minh Dũng phụ trách, Nguyễn Tuấn Kiệt duyệt chéo.
Script: [`src/qc/compare_weights_t.py`](../../src/qc/compare_weights_t.py).
Checkpoint: [`experiments/logs/ml/checkpoints/logreg_seed0.npz`](../../experiments/logs/ml/checkpoints/logreg_seed0.npz).
Đường t: [`experiments/logs/e1/e1_tung_mau.csv`](../../experiments/logs/e1/e1_tung_mau.csv).
Số liệu: [`coef_t_stats.json`](coef_t_stats.json).

## Hình 1 — Trọng số LR cạnh đường t G1

![Hình 1](hinh1_coef_vs_t.png)

Panel trên: thống kê t Welch của G1 theo 700 mẫu thời gian. Vùng màu cam là 112 mẫu đạt Holm (15 đoạn liên tiếp).
Panel dưới: trọng số LR (C=0.001) của cùng 700 mẫu. Cột xanh là coef dương, cột cam là coef âm. Vùng Holm được đánh dấu lại để so sánh trực quan.

## Hình 2 — Scatter |coef| vs |t|

![Hình 2](hinh2_scatter_coef_t.png)

Mỗi điểm là một mẫu. Pearson(|coef|, |t|) = **0,5885**; Spearman = **0,2459**.

## Vùng trùng và vùng lệch

### Vùng trùng rõ nhất

Top 10 chỉ số theo |coef|: `489, 490, 491, 492, 493, 494, 495, 496, 487, 463`.

Các chỉ số 489–496 nằm trong đoạn Holm **486–503** — đây là vùng có |t| lớn nhất (đỉnh t ≈ 47 tại mẫu 492) và cũng là nơi LR tập trung trọng số lớn nhất (|coef|_max = 0,1584 tại mẫu 492). Trùng khớp hoàn toàn.

Chỉ số 463 nằm trong đoạn Holm **460–468** — cũng trùng.

### Vùng lệch đáng chú ý

Các đoạn Holm nhỏ ở đầu dải (33–39, 66–68, 99–101, 116–118) không để lại dấu ấn rõ ràng trong trọng số LR. Nguyên nhân khả dĩ:

1. **Phạt L2 mạnh (C=0.001 ↔ α=1000)**: tất cả trọng số bị ép về 0. Khi nhiều vùng cùng có tín hiệu, L2 phân phối đều "ngân sách trọng số" thay vì cô đặc vào từng vùng nhỏ — vùng có |t| cao hơn chiếm phần lớn.
2. **Tương quan mẫu kề nhau**: hệ số tự tương quan lag-1 của trọng số LR = **0,7471**, của đường t = **0,9488**. Tín hiệu sinh lý học (rò điện từ trong SBox) liên tục theo thời gian. L2 kết hợp với sự tương quan này khiến LR "san phẳng" trọng số qua các mẫu kề — đoạn ngắn dễ bị hòa vào nền.
3. **Dữ liệu z-score**: sau chuẩn hóa, mẫu có phương sai cao (nhiễu nhiều) bị giảm đóng góp tương đối.

### Tỷ lệ |coef| trong vùng Holm vs ngoài

| Nhóm | |coef| trung bình |
|---|---|
| Trong vùng Holm (112 mẫu) | 0,03783 |
| Ngoài vùng Holm (588 mẫu) | 0,01482 |
| **Tỷ lệ trong/ngoài** | **2,55×** |

LR tập trung trọng số vào vùng Holm rõ hơn vùng ngoài gấp 2,55 lần — xác nhận mô hình đã khai thác đúng vùng rò.

## Phụ thuộc trọng số vào mức phạt L2

Với C=0.001 (α=1000), LR bị ép rất mạnh: |coef|_max = 0,1584, |coef|_min = −0,1005. Nếu tăng C (giảm phạt), ví dụ C=0.01 hay C=0.1, trọng số sẽ lớn hơn nhưng AUC validation thấp hơn (0,6720 và 0,6684). Điều này cho thấy phạt L2 tại C=0.001 đã tìm được điểm cân bằng tốt giữa độ khớp train và khả năng tổng quát hóa trên dữ liệu có nhiều mẫu tương quan.

## Chạy lại

```powershell
.\.venv\Scripts\python.exe -m src.qc.compare_weights_t `
    experiments/logs/ml/checkpoints/logreg_seed0.npz `
    experiments/logs/e1/e1_tung_mau.csv `
    report/T23.2
```

Đầu ra: `report/T23.2/hinh1_coef_vs_t.png`, `hinh2_scatter_coef_t.png`, `coef_t_stats.json`.

Final test chưa được đọc.
