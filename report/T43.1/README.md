# NT219 · T43.1 — Checklist trước khi nộp

Bản kiểm kê dựa trên 20 mục checklist của Topic 01 và 7 nhóm sản phẩm ở mục 21. Các mục được đối chiếu với commit `1344068`.

## Bảy nhóm sản phẩm

| Nhóm | Minh chứng | Trạng thái |
|---|---|---|
| Đề xuất | T09.1, Track A, RQ và experiment matrix | Có bản nháp đã chọn |
| Báo cáo giữa kỳ | T15–T24 và hồ sơ tuần 4–6 | Có |
| Báo cáo cuối | T36.1 | Chưa có PDF cuối |
| Repo tái lập | `README.md`, `report/T39.1`, configs, src, tests | Đã có bản kiểm clone sạch |
| Dataset package | `data/manifests`, T41.2, hướng dẫn tải ASCAD | Có, raw trace để ngoài Git |
| Kết quả | T27, T29, T30, T33.1, T35.1, T42.1 và logs | Có, các kết quả ghi rõ validation |
| Demo | T42.1, `src/demo.py`, ba hình minh họa | Có, chạy dưới 3 phút trên clone sạch |

## Hai mươi mục kiểm tra

| # | Nội dung | Trạng thái | Minh chứng hoặc việc còn lại |
|---:|---|---|---|
| 1 | System boundary, DUT và measurement path | Đạt | T17.1, T17.2 |
| 2 | Asset gồm key, intermediate, firmware, trace và provenance | Đạt | T17.1, dataset manifest |
| 3 | Attacker capability và profiling access | Một phần | Cần đưa bảng attacker model vào bản PDF cuối |
| 4 | SR được đánh số và kiểm thử được | Đạt | T15.1, configs/e1.json |
| 5 | Cryptographic requirements và biến thể triển khai | Đạt | T13.1, T17.1 |
| 6 | Tách Track A và Track B | Đạt | RQ và báo cáo chỉ kết luận Track A |
| 7 | Nguồn, giấy phép và provenance dataset | Đạt | T41.2, dataset_manifest.json |
| 8 | Raw trace bất biến và derived data tách riêng | Đạt | `.gitignore`, T41.2 |
| 9 | Split chống shortcut | Đạt trong development | T18.2, T20.1, T20.2 |
| 10 | Statistical baseline trước DL | Đạt | T15.2, T16.1, T16.2 |
| 11 | ML baseline so với DL | Đạt | T23.1, T24.1, T27.1, T29.1 |
| 12 | Ablation preprocessing | Đạt trên validation | T30.1 |
| 13 | Robustness noise và time-shift | Một phần | T30.2, T33.1, T42.1 có rehearsal; T33.2 final test còn mở |
| 14 | Negative control hoặc label permutation | Đạt | T21.1, T21.2 |
| 15 | Key recovery metric | Không áp dụng | Track A không tuyên bố key recovery |
| 16 | Uncertainty và repeated runs | Đạt | 3 seed, bootstrap T29.1, khoảng tin cậy T20 |
| 17 | Ma trận Requirement → Test → Evidence → Conclusion | Chưa hoàn thiện | Cần T37.1 và bản PDF cuối |
| 18 | Limitations ghi đúng phạm vi | Đạt trong các report đã có | Final report cần gộp lại một lần |
| 19 | Không dùng target trái phép hoặc production secret | Đạt | ASCAD public dataset |
| 20 | README cho người khác tái lập | Đạt ở mức repo | T39.1 đã chạy clone sạch |

## Việc phải khóa trước khi nộp

1. Dũng duyệt lại T23.2, T26.2, T27.1, T27.2, T29.1, T30.1, T30.2, T33.1, T35.1, T41.2 và T42.1.
2. Hoàn thành T33.2 nếu nhóm vẫn giữ tuyên bố final-test robustness.
3. Hoàn thành T37.1, T36.1 và gắn ma trận vào PDF cuối.
4. Chốt T35.2 theo thỏa thuận với Dũng hoặc ghi rõ là ngoài phạm vi.
