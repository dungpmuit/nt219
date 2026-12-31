# T39.1 Gói bảng, hình và SHA-256

Lệnh: `python -m src.make_package`. Script chép `experiments/logs` sang thư mục tạm, chạy lại `src.compare` và `src.make_t29_1`, rồi so bốn bảng `so_sanh.csv`, `so_sanh_cap.csv`, `t29.1_auc.csv`, `t29.1_pairs.csv` với bản đã commit. Cả bốn bảng khớp. Script cũng tính lại ROC-AUC của `final/t36_tong_hop.csv` từ `scores.npz`, khớp.

`hinh1_so_sanh.png`, `hinh2_duong_hoc.png` là hình sinh lại từ log E2. `SHA256SUMS` ghi SHA-256 của các tệp trong `experiments/logs`, `configs`, `data/manifests`.

Chi phí suy luận (`chi_phi.csv`) là số đo thời gian nên không đem so. Bảng và hình final test do `src.run_final` sinh, cần dữ liệu gốc và chỉ chạy một lần, nên `make_package` chỉ kiểm lại từ điểm đã lưu.
