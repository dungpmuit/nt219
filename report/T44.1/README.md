# NT219 · T44.1: Slide, phân công nói và hỏi đáp

Slide: [slide_nt219.pptx](slide_nt219.pptx) (10 slide, khoảng 12 phút).

| Slide | Nội dung | Người nói | Phút |
|---:|---|---|---:|
| 1–3 | Đề tài, hệ thống, mô hình đe dọa và yêu cầu | Kiệt | 3 |
| 4–5 | Dữ liệu, giao thức, mô hình | Dũng | 2,5 |
| 6–7 | E1, so sánh mô hình | Kiệt | 2,5 |
| 8 | Nhiễu và lệch thời gian | Dũng | 1,5 |
| 9 | Ma trận kết luận và giới hạn | Dũng | 1,5 |
| 10 | Demo | Kiệt | 1 |

Chưa tập lần nào. Ghi thời gian hai lần tập vào bảng dưới đây trước khi nộp:

| Lần tập | Ngày | Tổng thời lượng (phút) | Ghi chú / điểm cần chỉnh |
|---:|---|---:|---|
| 1 | — | — | Chưa thực hiện |
| 2 | — | — | Chưa thực hiện |

## Hỏi đáp dự kiến

Các câu trả lời dưới đây chỉ dùng số liệu đã có trong repo và ghi rõ số nào từ validation, số nào từ final test.

## 1. Vì sao chọn ASCAD v1 fixed-key?

ASCAD có nguồn ANSSI, manifest và checksum rõ, gồm 50.000 trace profiling và 10.000 trace attack. Nhóm dùng bản fixed-key để ưu tiên pipeline Track A có thể tái lập trong thời gian đồ án.

## 2. G1, G2 và G3 khác nhau thế nào?

G1 là bit 0 của giá trị đã mask và là mục tiêu chính. G2 là cùng byte nhưng chưa mask, dùng làm đối chứng. G3 là nhãn G1 bị xáo trộn, dùng làm negative control.

## 3. E1 cho thấy điều gì?

G1 có 112/700 mẫu đạt Holm với max |t| = 47,43 ở mẫu 492. G2 không có mẫu đạt Holm. G3 được dùng để ước lượng báo sai. Kết luận chỉ nói có bằng chứng phụ thuộc dữ liệu trong cấu hình đo này.

## 4. CNN có tốt hơn baseline không?

Có. Trên final test (9.880 trace), 1D-CNN E3 đạt ROC-AUC 0,7501, MLP nông 0,7408, Logistic Regression 0,6759, Random Forest 0,6637. CNN hơn MLP 0,0093 (khoảng 95%: 0,0034 đến 0,0152), chênh lệch nhỏ.

## 5. Vì sao không báo accuracy là chỉ số chính?

ROC-AUC và PR-AUC phù hợp hơn khi cần đánh giá khả năng phân biệt theo nhiều ngưỡng. Báo cáo vẫn giữ balanced accuracy và ngưỡng chọn trên validation để minh bạch.

## 6. Có dùng final test để chọn model hoặc ROI không?

Không. Mô hình, checkpoint, ngưỡng và z-score được đóng băng ở T32.1, sau đó final test chạy một lần ngày 31/12/2026 tại commit `91ea216`. Lưu ý: một phần `Attack_traces` đã được đọc trước lượt chạy (xem T36.1), nên tính "mù" của tập đánh giá không còn nguyên vẹn.

## 7. T27.2 xác minh checkpoint ra sao?

Ba checkpoint được băm SHA-256 và nạp lại trên validation. AUC nạp lại khớp log với sai lệch tối đa `1,11e-16`. Khoảng train − validation là 0,0507–0,0627.

## 8. Vì sao T30.2 không được gọi là countermeasure thật?

T30.2 chỉ dịch cửa sổ để mô phỏng hiding hoặc desynchronization. Nó cho thấy mô hình cũ gần mức ngẫu nhiên khi không căn chỉnh, nhưng không chứng minh thiết bị vật lý đã được bảo vệ.

## 9. Kết quả E5a nói gì?

Trên final test, CNN giảm từ 0,7501 ở k = 0 xuống 0,5767 ở k = 2 và vẫn cao nhất. MLP xuống dưới Logistic Regression từ k = 1.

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

Báo cáo chưa được duyệt chéo và chưa xuất bản cuối. D = 10, 25 chưa chạy trên final test. SR-04 mới có đối sách mô phỏng. Checklist nội bộ không phải nghiệm thu của giảng viên.

## 16. Lệch thời gian làm mô hình hỏng, vậy desync có phải đối sách tốt không?

Chưa kết luận được vậy. Con số quanh 0,5 đo mô hình huấn luyện trên trace đồng bộ. Trên validation, căn chỉnh rồi huấn luyện lại đưa CNN về 0,71 đến 0,73 (T30.2).
