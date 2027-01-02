# NT219 · Tuần 11 · T36.1: Đánh giá cuối trên final test

Phạm Minh Dũng phụ trách, Nguyễn Tuấn Kiệt duyệt chéo. Kiệt chạy theo thống nhất của nhóm ngày 31/12/2026.

Chạy ngày 31/12/2026 bằng `python -m src.run_final test experiments/logs/final`, mã tại commit `91ea216` (commit trước khi mở final test). Trước đó `run_final val` ra đúng ROC-AUC validation đã ghi. Manifest có 10.000 dòng `final_test`. Hàm chọn mẫu cân bằng giữ 4.940 trace mỗi nhóm, nên lượt đánh giá dùng 9.880 trace và loại 120 trace dư của nhóm có nhiều mẫu hơn. Khoảng tin cậy 95% dùng bootstrap 2.000 lần. Log: [`experiments/logs/final`](../../experiments/logs/final).

Số của mỗi mô hình là trung bình 3 seed. Ngưỡng lấy từ log validation theo từng seed. Random Forest không có checkpoint nên được huấn luyện lại bằng seed và cấu hình đã khóa.

| Mô hình | ROC-AUC | KTC 95% | PR-AUC | Balanced accuracy |
|---|---:|---:|---:|---:|
| Logistic Regression | 0,6759 | 0,6656 đến 0,6864 | 0,6608 | 0,6261 |
| Random Forest | 0,6637 | 0,6537 đến 0,6733 | 0,6486 | 0,6197 |
| MLP nông | 0,7408 | 0,7314 đến 0,7503 | 0,7344 | 0,6727 |
| 1D-CNN E3 | 0,7501 | 0,7413 đến 0,7594 | 0,7463 | 0,6809 |

| Cặp | ΔROC-AUC | KTC 95% |
|---|---:|---:|
| 1D-CNN E3 − Logistic Regression | 0,0741 | 0,0656 đến 0,0830 |
| 1D-CNN E3 − MLP nông | 0,0093 | 0,0034 đến 0,0152 |
| 1D-CNN E3 − Random Forest | 0,0863 | 0,0780 đến 0,0948 |
| MLP nông − Logistic Regression | 0,0648 | 0,0574 đến 0,0722 |
| Random Forest − Logistic Regression | −0,0122 | −0,0188 đến −0,0056 |

Mô hình chính đã chọn ở T32.1 (CNN seed 0, ngưỡng 0,113313): ROC-AUC 0,7519, PR-AUC 0,7476, balanced accuracy 0,6815. Kết quả từng seed ở `t36_tung_seed.csv`, danh sách ID ở `ids.csv`.

---

## Lưu ý về quy trình "chỉ mở final test một lần"

Trước lượt chạy final test ngày 31/12/2026 (do Kiệt thực hiện), trong một phiên làm việc trước đó, Dũng đã đọc một phần dữ liệu/nhãn và thống kê liên quan đến `Attack_traces`. Do đó, phát biểu "final test hoàn toàn chưa được đọc trước đó" là **không chính xác**.

Ảnh hưởng của việc đọc trước này đối với quy trình "chỉ mở một lần" cần được nhóm và giảng viên đánh giá. Các kết quả final test (T33.2, T36.1, T36.2) vẫn được tạo từ một lượt chạy duy nhất bằng `src.run_final test` tại commit `91ea216`, nhưng tính "mù" (blind) của tập đánh giá không còn nguyên vẹn như mô tả ban đầu.

Bản tường trình chi tiết: [`report/T36.1/tuong_trinh_truy_cap.md`](tuong_trinh_truy_cap.md).
