# NT219 · Tuần 6 · T23.2: Đối chiếu trọng số LR với đường t G1

Phạm Minh Dũng phụ trách, Nguyễn Tuấn Kiệt duyệt chéo.
Script: [`src/qc/compare_weights_t.py`](../../src/qc/compare_weights_t.py).
Checkpoint: [`experiments/logs/ml/checkpoints/logreg_seed0.npz`](../../experiments/logs/ml/checkpoints/logreg_seed0.npz).
Số liệu: [`coef_t_stats.json`](coef_t_stats.json).

## Nguồn dữ liệu

Đường t G1 được tính bằng kiểm định Welch **trên tập train** của E2 (n=39.970, 19.985 trace mỗi nhóm) — cùng split cân bằng mà LR đã học. Hiệu chỉnh Holm α=0.05 cho 700 mẫu, kết quả 106 mẫu đạt ngưỡng (15 đoạn), max |t|=42.83 tại mẫu 492. Trọng số lấy từ checkpoint `logreg_seed0.npz` (C=0.001).

### Đối chiếu với T15.2 (đường t của E1)

T15.2 tính t trên toàn development (n≈49.960, 24.981 trace mỗi nhóm): 112/700 mẫu đạt Holm, max |t|=47,43 tại mẫu 492 ([hồ sơ T15.2](../T15.2/README.md)). Bản tính trên train split của T23.2 cho 106/700 mẫu đạt Holm, max |t|=42,83, cùng đỉnh tại mẫu 492. Đỉnh và vùng Holm lớn (487–503) trùng nhau giữa hai bản tính; số mẫu đạt ngưỡng giảm nhẹ do train split bỏ đi ~10.000 trace validation. LR học trên đúng train split này, nên mọi đối chiếu trọng số ở hồ sơ này dùng bản t của train.

## Hình 1 — Trọng số LR cạnh đường t G1 (train)

![Hình 1](hinh1_coef_vs_t.png)

Panel trên: thống kê t Welch của G1 trên train theo 700 mẫu thời gian. Vùng màu cam là 106 mẫu đạt Holm (15 đoạn liên tiếp).
Panel dưới: trọng số LR (C=0.001) của cùng 700 mẫu. Cột xanh là coef dương, cột cam là coef âm. Vùng Holm được đánh dấu lại để so sánh trực quan.

## Hình 2 — Scatter |coef| vs |t|

![Hình 2](hinh2_scatter_coef_t.png)

Mỗi điểm là một mẫu. Pearson(|coef|, |t| trên train) = **0,5635**; Spearman = **0,2202**.

## Hình 3 — Phụ thuộc trọng số và AUC vào mức phạt L2

![Hình 3](hinh3_phu_thuoc_l2.png)

Quét lại LR trên 5 mức C trong lưới. Kết quả chi tiết trong phần bảng bên dưới.

## Vùng trùng và vùng lệch

### Vùng trùng rõ nhất

Top 10 chỉ số theo |coef|: `492, 490, 489, 493, 491, 494, 495, 463, 496, 487`.

Các chỉ số 489–496 nằm hoàn toàn trong đoạn Holm **487–503** — đây là vùng có |t|_train lớn nhất (đỉnh 42.83 tại mẫu 492) và cũng nơi LR tập trung trọng số lớn nhất (|coef|_max = 0,1584 tại mẫu 492). Trùng khớp hoàn toàn.

Chỉ số 463 nằm trong đoạn Holm **460–465** — cũng trùng.

### Vùng lệch đáng chú ý

Các đoạn Holm ngắn ở đầu dải có trọng số thấp hơn vùng chính và cần được diễn giải thận trọng. Riêng đoạn **34–39** vẫn để lại dấu ấn rõ trong trọng số LR: |coef| trung bình của đoạn này là **0,069**, gần gấp bốn mức chung **0,018**, nên không được xếp vào nhóm “không để lại dấu ấn”. Các đoạn 64, 66–69 và 100 có ảnh hưởng nhỏ hơn và không nằm trong nhóm trọng số lớn nhất.

1. **Tương quan mẫu kề nhau:** hệ số tự tương quan lag-1 của trọng số LR = **0,7471**, của đường t = **0,9480**. Tín hiệu rò điện từ liên tục theo thời gian, nên các mẫu kề nhau có thể chia sẻ ảnh hưởng trong trọng số LR.

### Tỷ lệ |coef| trong vùng Holm vs ngoài

| Nhóm | \|coef\| trung bình |
|---|---|
| Trong vùng Holm (106 mẫu) | 0,03519 |
| Ngoài vùng Holm (594 mẫu) | 0,01552 |
| **Tỷ lệ trong/ngoài** | **2,27×** |

LR tập trung trọng số vào vùng Holm rõ hơn vùng ngoài gấp 2,27 lần — xác nhận mô hình đã khai thác đúng vùng rò.

## Phụ thuộc trọng số vào mức phạt L2

Kết quả quét lại trên toàn bộ lưới C (cùng Xtr từ E2):

| C | max \|coef\| | ‖coef‖₂ | Pearson coef↔t | val AUC |
|---|---|---|---|---|
| 0.0001 | 0,0959 | 0,285 | **0,7315** | 0,6621 |
| **0.001** | 0,1584 | 0,726 | **0,4779** | **0,6748** |
| 0.01 | 0,2253 | 1,520 | 0,2817 | 0,6720 |
| 0.1 | 0,3056 | 2,051 | 0,2223 | 0,6684 |
| 1.0 | 0,3227 | 2,154 | 0,2133 | 0,6677 |

Phát hiện quan trọng: **khi phạt L2 mạnh hơn (C nhỏ hơn), tương quan coef↔t cao hơn**. Nguyên nhân: với C=0.0001, L2 ép toàn bộ trọng số về 0 đồng đều — mô hình không thể "cô đặc" vào vài mẫu, nên trọng số phân phối gần tỷ lệ thuận với cường độ tín hiệu từng mẫu (phản ánh bởi |t|). Với C lớn hơn (ít phạt), LR tự do chọn tập con mẫu ít tương quan hơn, tách xa phân phối đường t.

Checkpoint `logreg_seed0.npz` đã xác nhận nhất quán với LR huấn luyện lại tại C=0.001: Pearson(checkpoint_coef, refitted_coef) = **1.0000**.

## Chạy lại

```powershell
.\.venv\Scripts\python.exe -m src.qc.compare_weights_t `
    configs/ml.json `
    experiments/logs/ml/checkpoints/logreg_seed0.npz `
    report/T23.2
```

Đầu ra: `report/T23.2/hinh1_coef_vs_t.png`, `hinh2_scatter_coef_t.png`, `hinh3_phu_thuoc_l2.png`, `coef_t_stats.json`.

Final test chưa được đọc (`final_test_read: false`).
