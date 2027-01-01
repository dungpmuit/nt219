# NT219 · Tuần 12 · T40.2: Kiểm tra và chốt báo cáo cuối

Phạm Minh Dũng phụ trách, Nguyễn Tuấn Kiệt duyệt chéo.
Nguồn nội dung: [`report/T40.1/bao_cao_nhap.md`](../T40.1/bao_cao_nhap.md) (đồng bộ Google Docs [T40.1](https://docs.google.com/document/d/1Js_6FmYM3KKwVSc78IgTPRK5f7pdY9aLl4L4upvhWzo/edit)).

**Trạng thái:** **Chưa chốt PDF cuối** — đang chờ duyệt chéo nội dung T40.1 và xác nhận của giảng viên về SR-04.

## Checklist kiểm tra trước khi xuất PDF cuối

- [x] Toàn bộ 7 hình trong `report/T40.1/bao_cao_nhap.md` đều tồn tại đúng đường dẫn tương đối (`hinh1_he_thong.png`, `hinh1_trace_mau.png`, `hinh1_duong_hoc_e3.png`, `hinh1_t_theo_mau.png`, `hinh3_ngan_sach.png`, `hinh1_so_sanh.png`, `hinh3_do_ben_final.png`).
- [x] Số liệu Bảng 7–11 khớp log gốc (`e1_log.json`, `final/t36_tong_hop.csv`, `final/t36_cap.csv`, `final/e5a_nhieu.csv`, `final/e5b_desync.csv`, `ml/ablation.csv`, `sr04_theo_byte.csv`, `e3/t29.1_cost.csv`).
- [x] Hai tài liệu tham khảo `[1]` (ISO/IEC 17825:2024) và `[12]` (Egger et al., COSADE 2022) đã kiểm tra tên và tác giả.
- [x] D = 10, 25 trong mục 8.4 đã ghi rõ nguồn seed (seed 0: `0,52` và `0,51`; trung bình 3 seed mô hình × 3 seed dịch: `0,56` và `0,52`).
- [x] Đã sửa xong T31.1, T34.1, T34.2, gắn tag `freeze-t32.1` tại `91ea216`, và bổ sung `report/T37.1/README.md`.
- [ ] Dũng duyệt chéo `T37.1`, `T39.1`, `T41.1`, `T41.2`, `T42.1`, và Kiệt duyệt chéo `T23.2`, `T26.2`, `T28.1`, `T28.2`, `T31.1`, `T32.1`, `T34.1`, `T34.2`, `T36.1`, `T36.2`, `T38.1`, `T40.1`, `T43.1`, `T44.1`.
- [ ] Chỉnh lại theo góp ý duyệt chéo (nếu có) và xác nhận giảng viên về M1 cho SR-04.
- [ ] Xuất file PDF cuối từ bản Google Docs T40.1 (hoặc `pandoc`/Word) và lưu vào `report/T40.2/`.
