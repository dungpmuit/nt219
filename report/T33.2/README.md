# NT219 · Tuần 10 · T33.2: E5a trên final test

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo.

Chạy ngày 31/12/2026 bằng `python -m src.run_final test experiments/logs/final`, mã tại commit `91ea216` (commit trước khi mở final test). Trước đó `run_final val` ra đúng ROC-AUC validation đã ghi. Tập đánh giá gồm 9.880 trace `Attack_traces` cân bằng (4.940 mỗi nhóm), khoảng tin cậy 95% bằng bootstrap 2.000 lần. Log: [`experiments/logs/final`](../../experiments/logs/final).

Nhiễu `X + k × std_train × N(0,1)`, noise seed 0, 1, 2 (k = 0 một lần), mô hình và z-score đã đóng băng. CNN là checkpoint E3 đã khóa ở T32.1, khác bản thử T33.1 dùng checkpoint E2.

| k | Logistic Regression | MLP nông | 1D-CNN E3 |
|---|---:|---:|---:|
| 0 | 0,6759 [0,6656; 0,6864] | 0,7408 [0,7314; 0,7503] | 0,7501 [0,7413; 0,7594] |
| 0,25 | 0,6690 [0,6590; 0,6793] | 0,7174 [0,7084; 0,7266] | 0,7392 [0,7306; 0,7482] |
| 0,5 | 0,6521 [0,6424; 0,6617] | 0,6734 [0,6650; 0,6817] | 0,7122 [0,7041; 0,7207] |
| 1 | 0,6142 [0,6058; 0,6227] | 0,6060 [0,5987; 0,6133] | 0,6489 [0,6418; 0,6564] |
| 2 | 0,5682 [0,5609; 0,5753] | 0,5514 [0,5448; 0,5580] | 0,5767 [0,5705; 0,5832] |

![Độ bền](../../experiments/logs/final/hinh_do_ben.png)

k = 0 ra đúng kết quả T36.1. Ở k = 2, CNN còn 0,5767 và vẫn cao nhất. MLP xuống thấp hơn Logistic Regression từ k = 1.

---

> **Lưu ý:** xem mục "Lưu ý về quy trình final test" trong [`T36.1`](../T36.1/README.md) về việc một phần `Attack_traces` đã được đọc trước lượt chạy này.
