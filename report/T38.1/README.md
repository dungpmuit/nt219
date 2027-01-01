# NT219 · Tuần 11 · T38.1: Kết luận, hạn chế và rủi ro còn lại

Phạm Minh Dũng phụ trách, Nguyễn Tuấn Kiệt duyệt chéo. Bản nháp.

## Trả lời câu hỏi nghiên cứu

RQ1. Giá trị đã mask rò ở bậc 1: E1 trên development có max |t| = 47,4 và 112 mẫu đạt Holm, lặp lại ở hai nửa dữ liệu.

RQ2. Trên final test, 1D-CNN E3 đạt ROC-AUC 0,7501, MLP nông 0,7408, Logistic Regression 0,6759, Random Forest 0,6637. CNN hơn MLP 0,0093 và hơn Logistic Regression 0,0741, cả hai khoảng tin cậy 95% nằm trên 0.

RQ3. Nhiễu Gauss làm ROC-AUC giảm dần, ở k = 2 CNN còn 0,5767. Desync 50 hoặc 100 mẫu đưa cả ba mô hình về quanh 0,5.

RQ4. Trên validation, z-score, làm mượt và giảm mẫu cho kết quả gần nhau, cắt cửa sổ 450–620 làm CNN giảm còn 0,664. Với trace bị dịch, căn chỉnh khôi phục CNN từ quanh 0,51 lên 0,71 đến 0,73 (T30.2).

## Kết luận theo yêu cầu

SR-01 không đạt. SR-02 đạt trong phạm vi một chiến dịch đo. SR-03 đạt trên development. SR-04 chưa kết luận được vì đối sách chỉ là mô phỏng. SR-05 không áp dụng. CR-01, CR-02 đạt, CR-03 đạt về mô tả, CR-04 đạt một phần. Chi tiết ở mục 10 của [bản nháp T40.1](../T40.1/bao_cao_nhap.md).

## Hạn chế

Dữ liệu từ một thiết bị, một khóa cố định và một chiến dịch đo. Không có session ID nên chia theo chỉ số trace không phải đánh giá qua phiên. Chỉ xét một bit nhãn. Desync trên final test mới có hai mức 50 và 100, và chưa thử căn chỉnh trên tập này. Đối sách so trước/sau là đối sách mô phỏng.

## Rủi ro còn lại

Không phát hiện được rò rỉ ở một phép thử không chứng minh thiết bị an toàn. Kết quả desync quanh 0,5 đo mô hình huấn luyện trên trace đồng bộ, kẻ tấn công có căn chỉnh hoặc huấn luyện lại có thể khôi phục một phần (T30.2). Đồ án không khôi phục khóa và không tuyên bố tuân thủ ISO/IEC 17825.
