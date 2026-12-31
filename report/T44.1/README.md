# NT219 · T44.1 — Bộ hỏi đáp dự kiến

Các câu trả lời dưới đây chỉ dùng số liệu đã có trong repo và không mở rộng kết luận quá phạm vi validation.

## 1. Vì sao chọn ASCAD v1 fixed-key?

ASCAD có nguồn ANSSI, manifest và checksum rõ, gồm 50.000 trace profiling và 10.000 trace attack. Nhóm dùng bản fixed-key để ưu tiên pipeline Track A có thể tái lập trong thời gian đồ án.

## 2. G1, G2 và G3 khác nhau thế nào?

G1 là bit 0 của giá trị đã mask và là mục tiêu chính. G2 là cùng byte nhưng chưa mask, dùng làm đối chứng. G3 là nhãn G1 bị xáo trộn, dùng làm negative control.

## 3. E1 cho thấy điều gì?

G1 có 112/700 mẫu đạt Holm với max |t| = 47,43 ở mẫu 492. G2 không có mẫu đạt Holm. G3 được dùng để ước lượng báo sai. Kết luận chỉ nói có bằng chứng phụ thuộc dữ liệu trong cấu hình đo này.

## 4. CNN có tốt hơn baseline không?

Trên validation đã khóa, `cnn_head` đạt 0,7539 ± 0,0033 ROC-AUC, MLP nông 0,7341 ± 0,0076 và Logistic Regression 0,6748. T29.1 dùng bootstrap theo cặp, nhưng chưa phải kết quả final test.

## 5. Vì sao không báo accuracy là chỉ số chính?

ROC-AUC và PR-AUC phù hợp hơn khi cần đánh giá khả năng phân biệt theo nhiều ngưỡng. Báo cáo vẫn giữ balanced accuracy và ngưỡng chọn trên validation để minh bạch.

## 6. Có dùng final test để chọn model hoặc ROI không?

Không. Các log hiện tại đều ghi `final_test_read: false`. Final test phải chờ mốc đóng băng T32.1 và quy trình của nhóm.

## 7. T27.2 xác minh checkpoint ra sao?

Ba checkpoint được băm SHA-256 và nạp lại trên validation. AUC nạp lại khớp log với sai lệch tối đa `1,11e-16`. Khoảng train − validation là 0,0507–0,0627.

## 8. Vì sao T30.2 không được gọi là countermeasure thật?

T30.2 chỉ dịch cửa sổ để mô phỏng hiding hoặc desynchronization. Nó cho thấy mô hình cũ gần mức ngẫu nhiên khi không căn chỉnh, nhưng không chứng minh thiết bị vật lý đã được bảo vệ.

## 9. Kết quả E5a nói gì?

Trong rehearsal validation, CNN giảm từ khoảng 0,7535 ở k = 0 xuống 0,5824 ở k = 2. T33.1 chưa thay thế cho T33.2 trên final test.

## 10. Có đánh giá unseen session hoặc device không?

Chưa. Dataset không có session ID và chỉ có một thiết bị. T35.1 chỉ chia theo chỉ số trace, vì vậy không được gọi là đánh giá qua phiên đo.

## 11. Tại sao CNN có thể đoán G2 ở T21.2?

Đây là tín hiệu cần thận trọng. CNN có thể ghép thông tin phần rò của mask với giá trị đã mask, nhưng nhóm chưa có thí nghiệm riêng để chứng minh cơ chế đó. Không nên gọi đây là bằng chứng rò bậc một của giá trị chưa mask.

## 12. Repo có chứa trace gốc không?

Không. Trace gốc bị Git ignore. Repo chứa manifest, split, checksum, giấy phép, code, log và hướng dẫn tải chính thức.

## 13. Chi phí nào cần nói rõ khi bị hỏi?

T29.1 ghi số tham số, thời gian, latency và peak RSS. Baseline được đo lại trên Windows, còn peak RSS cũ lấy từ log Linux, nên bảng là provenance report và chưa đủ cho xếp hạng tốc độ tuyệt đối.

## 14. Kết luận an toàn cuối cùng là gì?

Bằng chứng hiện hỗ trợ kết luận rằng triển khai trong ASCAD có dấu hiệu phụ thuộc dữ liệu đã mask dưới cấu hình và ngân sách development đã nêu. Bằng chứng chưa chứng minh an toàn trên mọi thiết bị, phiên đo hoặc điều kiện vận hành, và chưa phải tuyên bố key recovery.

## 15. Nếu bị hỏi phần còn thiếu?

Nói thẳng T33.2, T36.1, T37.1 và nghiệm thu chéo vẫn còn mở. Không dùng số liệu validation để thay cho final test và không gọi checklist nội bộ là nghiệm thu của giảng viên.
