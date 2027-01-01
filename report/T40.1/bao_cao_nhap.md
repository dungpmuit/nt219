# Đánh giá rò rỉ kênh kề của AES-128 có masking bằng kiểm định thống kê và học máy

NT219 Mật mã học · Topic 01, Track A · Nguyễn Tuấn Kiệt (25520957), Phạm Minh Dũng (25520376) · Bản nháp T40.1, ngày 01/01/2027

## Tóm tắt

Đồ án đánh giá trace điện từ (EM) của AES-128 có masking bậc 1 trên ATMega8515, lấy từ bộ ASCAD v1 khóa cố định. Kiểm định Welch trên 50.000 trace development cho max |t| = 47,43 với bit 0 của giá trị S-box đã mask, 112/700 mẫu đạt sau hiệu chỉnh Holm. Trên 9.880 trace giữ riêng, 1D-CNN đạt ROC-AUC 0,7501, cao hơn MLP 0,0093 và Logistic Regression 0,0741. Khi trace bị lệch thời gian (desync 50 và 100 mẫu) mà không căn chỉnh, cả ba mô hình về gần 0,5. Yêu cầu SR-01 không đạt. Đồ án không khôi phục khóa và không tuyên bố tuân thủ ISO/IEC 17825 [1].

## 1. Phạm vi và câu hỏi nghiên cứu

Đồ án làm Track A (đánh giá rò rỉ). Khôi phục khóa (Track B), tấn công trên thiết bị thật và gây lỗi nằm ngoài phạm vi. Nhóm chỉ dùng dữ liệu công khai, không đo trên thiết bị nào.

Bảng 1. Câu hỏi nghiên cứu và thí nghiệm trả lời.

| Mã | Câu hỏi | Thí nghiệm |
|---|---|---|
| RQ1 | Trace có phụ thuộc thống kê vào giá trị trung gian đã mask không? | E1 |
| RQ2 | 1D-CNN hơn các mô hình ML cơ sở bao nhiêu trên cùng dữ liệu? | E2, E3 |
| RQ3 | Kết quả đổi thế nào khi thêm nhiễu và lệch thời gian? | E5 |
| RQ4 | Tiền xử lý ảnh hưởng thế nào đến kết quả? | E4 |

## 2. Cơ sở và công trình liên quan

DPA cho thấy dao động công suất của thiết bị mã hóa mang thông tin về dữ liệu đang xử lý [2]. TVLA kiểm tra rò rỉ bằng Welch t-test với ngưỡng tham khảo |t| > 4,5 [3], và Schneider cùng Moradi mô tả cách chạy phép thử này với thiết kế có masking [4]. Wang và Tang tổng quan các phương pháp đánh giá rò rỉ [5]. DL-LA dùng mạng nơ-ron để phân biệt hai nhóm trace thay cho t-test [6], là công trình gần nhất với cách làm của nhóm.

ASCAD cung cấp trace của AES có masking cùng các bản bị lệch thời gian [7]. Picek và cộng sự cho thấy CNN không phải lúc nào cũng hơn ML cổ điển [8], nên nhóm chạy baseline trước CNN. CNN kết hợp augmentation được dùng để chống jitter [9], và regularization làm giảm overfitting trong phân tích kênh kề dùng học sâu [10].

## 3. Hệ thống và ranh giới tin cậy

Hình 1 mô tả chuỗi từ plaintext đến kết quả đánh giá.

![](hinh1_he_thong.png)

Hình 1. Thành phần hệ thống và ba ranh giới tin cậy.

DUT là vi điều khiển ATMega8515 chạy AES-128 viết bằng assembly, khóa cố định. Trace EM được bên cung cấp đo bằng oscilloscope 2 GS/s. TB1 là firmware trên DUT, TB2 là đường đo, TB3 là dữ liệu và phần phân tích do nhóm kiểm soát. Nhóm không kiểm chứng được TB1 và TB2 ngoài việc đối chiếu SHA-256 và ciphertext.

## 4. Tài sản, mô hình đe dọa và yêu cầu

Bảng 2. Tài sản cần bảo vệ.

| Mã | Tài sản | Thuộc tính |
|---|---|---|
| A01 | Khóa AES | Bí mật |
| A02 | Giá trị trung gian và mask | Bí mật khi chạy, đúng khi dùng làm nhãn |
| A03 | Firmware AES có masking | Toàn vẹn, đúng phiên bản |
| A04 | Trace và metadata | Toàn vẹn, truy được nguồn |
| A05 | Cấu hình đo | Tái lập được |
| A06 | Mô hình, checkpoint, pipeline | Toàn vẹn, tái lập được |

Bảng 3. Khả năng của đối thủ.

| Khả năng | Giả định |
|---|---|
| Tiếp cận vật lý | Ở gần thiết bị, thu được EM một cách thụ động |
| Plaintext | Biết, không được chọn |
| Thiết bị để profiling | Không xét trong Track A |
| Hiểu biết | Biết thuật toán AES. Không biết khóa, mask, trạng thái nội bộ |
| Can thiệp | Không sửa firmware, không gây lỗi |
| Mục tiêu | Tìm thông tin phụ thuộc dữ liệu trong trace |

Người đánh giá (nhóm) biết khóa và mask từ metadata để tạo nhãn kiểm chứng. Các trường này không được đưa vào đầu vào mô hình.

Bốn kịch bản được nêu ra: S01 rò rỉ trên trace gốc, S02 có thêm nhiễu, S03 lệch thời gian, S04 phiên đo hoặc thiết bị mới. S04 không thực hiện vì dữ liệu không có ID phiên và ID thiết bị.

Bảng 4. Yêu cầu an toàn.

| Mã | Yêu cầu |
|---|---|
| SR-01 | Không phân biệt được hai nhóm trace theo giá trị trung gian trong cấu hình đo đã mô tả |
| SR-02 | Kết luận đúng trên dữ liệu không dùng để chọn mô hình |
| SR-03 | Mô hình không dựa vào đường tắt (metadata, trùng lặp, nhãn lọt vào đầu vào) |
| SR-04 | So sánh có và không có đối sách dùng cùng điều kiện và cùng ngân sách trace |
| SR-05 | Chỉ áp dụng cho Track B |

Bảng 5. Yêu cầu mật mã.

| Mã | Yêu cầu |
|---|---|
| CR-01 | AES-128 được đánh giá cho bản mã đúng |
| CR-02 | Đại lượng nhạy cảm được xác định rõ |
| CR-03 | Biến thể triển khai và đối sách truy được theo nguồn |
| CR-04 | Cấu hình thử nghiệm và khóa được ghi lại |

## 5. Kiến trúc đánh giá và cơ chế mật mã

Đối sách của DUT là masking Boolean bậc 1: mỗi byte trạng thái được che bằng một mask, S-box được tính lại với cặp mask vào/ra (r_in, r_out). Đại lượng được đánh giá là v = Sbox(p[2] ⊕ k[2]) ⊕ r_out. Hai byte đầu của bộ dữ liệu có mask bằng 0.

Để kết luận đáng tin, quy trình đánh giá có các chốt sau: kiểm SHA-256 của file raw trước khi đọc; manifest ghi nguồn, trace ID, nhóm và tập; chia train, validation, final test trước khi phân tích; tham số tiền xử lý chỉ tính trên train; đóng băng mô hình, checkpoint và ngưỡng rồi mới chạy final test một lần (lưu ý: một phần `Attack_traces` đã được đọc trước lượt chạy, xem mục 12).

## 6. Dữ liệu

Bộ dữ liệu là ASCAD v1 khóa cố định của ANSSI [11], mỗi trace 700 mẫu kiểu int8, ứng với mẫu 45.400 đến 46.099 của trace raw. File `ASCAD.h5` có SHA-256 `f56625977fb6db8075ab620b1f3ef49a2a349ae75511097505855376e9684f91`.

Bảng 6. Chia tập và nhóm nhãn G1.

| Tập | Nguồn | Số trace | Sau cân bằng |
|---|---|---:|---:|
| Train | Profiling | 40.000 | 39.970 |
| Validation | Profiling | 10.000 | 9.992 |
| Final test | Attack | 10.000 | 9.880 |

G1 là bit 0 của v (nhãn chính). G2 là cùng bit của Sbox(p[2] ⊕ k[2]) chưa mask (đối chứng masking). G3 là G1 bị hoán vị (đối chứng âm).

Kiểm tra chất lượng đọc đủ 50.000 trace development: không có NaN, Inf, trace hằng hay mẫu chạm biên int8, không loại trace nào. Hai nhóm gần cân bằng (25.019 và 24.981). AES tham chiếu đạt 286/286 vector KAT của NIST, và 60.000/60.000 ciphertext trong file raw khớp.

![](../T14-duyet-cheo/hinh1_trace_mau.png)

Hình 2. Trace mẫu của hai nhóm.

## 7. Tiền xử lý và mô hình

Pipeline mặc định là z-score theo từng mẫu, trung bình và độ lệch chuẩn tính trên train. Thay toàn bộ validation không làm đổi SHA-256 của tham số.

E1 chạy Welch t-test hai phía tại 700 mẫu, hiệu chỉnh Holm với α = 0,05. E2 gồm Logistic Regression, Random Forest và MLP một lớp ẩn. E3 là 1D-CNN `cnn_head`: hai khối tích chập (4 và 8 kênh, kernel 11, BatchNorm, AvgPool), một lớp ẩn 64 nơ-ron, 90.289 tham số, dropout 0,3, weight decay 0,01, dừng sớm theo validation. Mỗi mô hình học chạy 3 seed (0, 1, 2). Metric chính là ROC-AUC, kèm PR-AUC và balanced accuracy.

Kiến trúc `cnn_head` được thêm sau khi nhóm thấy CNN đầu tiên (ROC-AUC 0,7001) thua MLP trên validation. Lựa chọn này vì vậy có dùng thông tin validation, và final test là phép kiểm tra cho nó.

![](../T27.2/hinh1_duong_hoc_e3.png)

Hình 3. Đường học của 1D-CNN E3.

## 8. Kết quả

### 8.1. RQ1: kiểm định thống kê

Bảng 7. Kết quả E1 trên development.

| Nhóm | Trace mỗi nhóm | max \|t\| | Mẫu đạt Holm |
|---|---:|---:|---:|
| G1 (đã mask) | 24.981 | 47,43 (mẫu 492) | 112 |
| G2 (chưa mask) | 24.919 | 3,02 | 0 |
| G3 (xáo nhãn) | 24.981 | trung vị 2,61 qua 1.000 lần | 10/1000 lần có mẫu đạt |

![](../../experiments/logs/e1/hinh1_t_theo_mau.png)

Hình 4. Giá trị t theo vị trí mẫu cho G1, G2, G3.

Rò rỉ của G1 lặp lại khi chia đôi dữ liệu: ngẫu nhiên được 78 và 86 mẫu đạt, chia theo chỉ số được 91 và 71. G1 vượt mốc |t| = 4,5 ngay từ 250 trace mỗi nhóm (Hình 5).

![](../../experiments/logs/e1/hinh3_ngan_sach.png)

Hình 5. max |t| theo số trace mỗi nhóm.

Kết quả G2 không cho thấy rò rỉ bậc 1 của giá trị chưa mask ở byte 2. CNN vẫn đoán được G2 (ROC-AUC 0,6509, Logistic Regression 0,4863). Cách giải thích phù hợp là CNN ghép phần rò của mask với phần rò của giá trị đã mask, nhóm chưa làm thí nghiệm tách riêng.

### 8.2. RQ2: ML cơ sở và CNN

Bảng 8. ROC-AUC trung bình 3 seed. Khoảng tin cậy 95% trên final test lấy bằng bootstrap 2.000 lần.

| Mô hình | Validation | Final test | Khoảng 95% | PR-AUC final | Balanced acc. final |
|---|---:|---:|---|---:|---:|
| Logistic Regression | 0,6748 | 0,6759 | 0,6656 – 0,6864 | 0,6608 | 0,6261 |
| Random Forest | 0,6611 | 0,6637 | 0,6537 – 0,6733 | 0,6486 | 0,6197 |
| MLP nông | 0,7341 | 0,7408 | 0,7314 – 0,7503 | 0,7344 | 0,6727 |
| 1D-CNN E3 | 0,7539 | 0,7501 | 0,7413 – 0,7594 | 0,7463 | 0,6809 |

Trên final test, CNN hơn Logistic Regression 0,0741 (0,0656 – 0,0830), hơn Random Forest 0,0863 (0,0780 – 0,0948) và hơn MLP 0,0093 (0,0034 – 0,0152). Chênh lệch so với MLP nhỏ. Mốc một mẫu (mẫu 492) đạt 0,6106 trên validation.

![](../T39.1/hinh1_so_sanh.png)

Hình 6. So sánh mô hình trên validation (CNN v1 là bản chọn lưới, ml_v1).

Bảng 9. Chi phí huấn luyện và suy luận. Các số đo từ hai máy khác nhau nên chỉ dùng để tham khảo độ lớn.

| Mô hình | Tham số | Huấn luyện (s) | Suy luận (µs/trace) |
|---|---:|---:|---:|
| Logistic Regression | 701 | 1,4 | 1,75 |
| Random Forest | 2.049.044 | 176,6 | 33,39 |
| MLP nông | 180.225 | 39,6 | 3,39 |
| 1D-CNN E3 | 90.289 | 90,9 | 12,25 |

### 8.3. RQ4: tiền xử lý

Bảng 10. Ablation trên validation.

| Biến thể | Số mẫu vào | LR | CNN (3 seed) |
|---|---:|---:|---:|
| Chỉ chia tỉ lệ | 700 | 0,5513 | 0,7143 |
| z-score | 700 | 0,6748 | 0,7538 |
| Cửa sổ 450–620 | 170 | 0,6656 | 0,6642 |
| Làm mượt 5 | 696 | 0,6775 | 0,7532 |
| Giảm mẫu 2 | 350 | 0,6744 | 0,7550 |
| Giảm mẫu 5 | 140 | 0,6692 | 0,7496 |
| z-score từng trace | 700 | 0,6748 | 0,7523 |

z-score cần cho Logistic Regression. Làm mượt và giảm mẫu cho kết quả gần với z-score. Cắt còn cửa sổ 450–620 làm CNN giảm khoảng 0,09.

### 8.4. RQ3: nhiễu và lệch thời gian

Bảng 11. ROC-AUC trên final test khi thêm nhiễu Gauss k × độ lệch chuẩn và khi dùng bản desync của ASCAD.

| Điều kiện | Logistic Regression | MLP nông | 1D-CNN E3 |
|---|---:|---:|---:|
| Gốc | 0,6759 | 0,7408 | 0,7501 |
| k = 0,25 | 0,6690 | 0,7174 | 0,7392 |
| k = 0,5 | 0,6521 | 0,6734 | 0,7122 |
| k = 1 | 0,6142 | 0,6060 | 0,6489 |
| k = 2 | 0,5682 | 0,5514 | 0,5767 |
| desync 50 | 0,4944 | 0,5022 | 0,5050 |
| desync 100 | 0,4900 | 0,5002 | 0,5072 |

![](../T39.1/hinh3_do_ben_final.png)

Hình 7. ROC-AUC trên final test theo mức nhiễu và desync.

CNN cao nhất ở mọi mức nhiễu. MLP xuống dưới Logistic Regression từ k = 1. Mô hình học vị trí của tín hiệu trong cửa sổ, nên trace lệch làm cả ba mất khả năng phân biệt. D = 10 và 25 chỉ chạy trên validation: CNN seed 0 đạt 0,52 và 0,51, trung bình ba seed mô hình và ba seed độ dịch là 0,56 và 0,52.

Căn chỉnh lại khôi phục được phần lớn tín hiệu trên validation: ở D = 50 và 100, huấn luyện lại sau căn chỉnh cho CNN 0,7251 và 0,7123.

### 8.5. So trước và sau đối sách (SR-04)

Đối sách M1 là dịch cửa sổ ngẫu nhiên do nhóm tạo trên cùng trace. Số mẫu đạt Welch giảm từ 112 xuống 0 ở D = 50 và 100, và trở lại 109 và 105 sau căn chỉnh. M1 mô phỏng random delay, không phải phép đo trên firmware có đối sách.

Một so sánh bổ sung dùng 24.000 trace raw mỗi nhóm: hai byte không mask có max |t| là 243,16 và 165,69; 13 trong 14 byte có mask không có mẫu nào đạt Holm. Byte 5 có mask nhưng đạt 18 mẫu (max |t| = 8,30), phù hợp với ghi nhận trước đó về rò rỉ bậc 1 ngoài dự kiến ở ASCAD [12]. Hai nhóm byte khác nhau nên đây không phải phép so bật/tắt masking.

## 9. Kiểm tra độ tin cậy của phép đo

Đoán nhãn G1 từ chỉ số trace, trung bình, độ lệch chuẩn, plaintext và desync cho ROC-AUC từ 0,499 đến 0,508, nằm trong khoảng ngẫu nhiên 0,4887 – 0,5113. Xáo nhãn rồi huấn luyện lại cho 0,5001 (Logistic Regression, 100 lần) và 0,5070 (CNN, 3 seed; một seed đạt 0,5155, hơi trên cận). Không có trace trùng giữa train và validation. Nạp lại ba checkpoint CNN cho đúng ROC-AUC đã ghi.

Chia theo chỉ số trace và đánh giá sang nửa còn lại làm ROC-AUC giảm khoảng 0,005 với Logistic Regression và 0,012 – 0,013 với MLP. Chỉ số trace chưa được xác nhận là thứ tự đo, nên phép này không thay cho đánh giá qua phiên.

## 10. Ma trận yêu cầu và minh chứng

Bảng 12. Kết luận theo từng yêu cầu. Chi tiết và link ở hồ sơ [T37.1](../T37.1/README.md).

| Yêu cầu | Mối đe dọa, giả định | Phép kiểm | Minh chứng | Kết luận |
|---|---|---|---|---|
| SR-01 | Quan sát EM thụ động | E1, E2, E3 | Bảng 7, 8 | Không đạt |
| SR-02 | Chọn mô hình quá khớp dữ liệu | Final test một lần sau đóng băng | Bảng 8 | Đạt trong một chiến dịch đo |
| SR-03 | Đường tắt, rò dữ liệu | Metadata, xáo nhãn, trùng lặp | Mục 9 | Đạt trên development |
| SR-04 | So sánh bị lẫn điều kiện đo | M1, so 16 byte | Mục 8.5 | Chưa kết luận (chỉ có đối sách mô phỏng) |
| SR-05 | Khôi phục khóa | Không làm | — | Không áp dụng |
| CR-01 | AES sai chuẩn | KAT, đối chiếu ciphertext | Mục 6 | Đạt |
| CR-02 | Nhãn sai đại lượng | Công thức nhãn, SNR | SNR 0,775 (đã mask), 0,0073 (chưa mask) | Đạt |
| CR-03 | Không truy được đối sách | Đối chiếu bài báo và mã ASCAD | Mục 5 | Đạt về mô tả |
| CR-04 | Không tái lập được cấu hình | Manifest, SHA-256 | Mục 6 | Đạt một phần (thiếu trigger, nhiệt độ, điện áp, vị trí đầu dò) |

## 11. Tái lập và demo

Mã nguồn, config, manifest, log và checkpoint nằm ở https://github.com/dungpmuit/nt219, nhánh `codex/fix-t23-t26`. `report/CHAY_LAI.md` liệt kê lệnh và thời gian chạy của từng task. `python -m src.make_package` sinh lại các bảng so sánh, hình độ bền và đối chiếu điểm final test đã lưu. `python -m src.demo` hiển thị đường Welch, điểm của mô hình và trường hợp lệch có và không căn chỉnh.

Final test được chạy ngày 31/12/2026 tại commit `91ea216` (tag `freeze-t32.1`, Python 3.13.18, scikit-learn 1.10.0, PyTorch 2.16.0).

## 12. Giới hạn, rủi ro còn lại và đạo đức

Kết quả chỉ áp dụng cho một thiết bị, một khóa và một chiến dịch đo. Final test lấy cùng thiết bị và cùng chiến dịch với development. Chỉ xét một bit của một byte, và nhãn cần biết mask, nên các con số không cho biết khóa có lấy được hay không. Không thấy rò rỉ ở một phép thử không chứng minh thiết bị an toàn. Phần tự dịch D = 10 và 25 chưa chạy trên final test vì máy đánh giá không có file raw. Đối sách dùng cho SR-04 là mô phỏng và chưa được giảng viên xác nhận là đủ. Trước lượt chạy final test, một phần `Attack_traces` đã được đọc để kiểm tra dữ liệu/nhãn và thống kê, nên tính "mù" của tập đánh giá không còn nguyên vẹn; ảnh hưởng của việc này cần được đánh giá.

Dữ liệu là bộ công khai dùng cho nghiên cứu. Đồ án không công bố công cụ khôi phục khóa và không thử trên thiết bị của người khác.

## 13. Kết luận

Triển khai được đánh giá vẫn rò rỉ bậc 1 ở giá trị đã mask, nên không đạt SR-01. 1D-CNN phân biệt hai nhóm tốt hơn các baseline, nhưng chỉ hơn MLP 0,0093. Kết quả giữ được khi nhiễu nhỏ và mất khi trace lệch mà không căn chỉnh. Hướng tiếp theo là đo trên thiết bị có ID phiên, so firmware bật và tắt đối sách trong cùng điều kiện, và thử augmentation dịch thời gian cho CNN.

## Phân công

| Thành viên | Phần chính |
|---|---|
| Nguyễn Tuấn Kiệt | Nguồn tài liệu, hệ thống và trust boundary, E1, pipeline, Random Forest và MLP, huấn luyện E3, ablation, M1, final test |
| Phạm Minh Dũng | Protocol và dữ liệu, Logistic Regression, kiểm tra đường tắt và rò dữ liệu, thiết kế CNN, lặp seed, phân tích lỗi, đóng băng mô hình, E5b |

## Tài liệu tham khảo

[1] ISO/IEC 17825:2024, Testing methods for the mitigation of non-invasive attack classes against cryptographic modules.

[2] P. Kocher, J. Jaffe, B. Jun, "Differential Power Analysis", CRYPTO 1999, doi:10.1007/3-540-48405-1_25.

[3] G. Goodwill, B. Jun, J. Jaffe, P. Rohatgi, "A testing methodology for side-channel resistance validation", NIST NIAT Workshop, 2011.

[4] T. Schneider, A. Moradi, "Leakage Assessment Methodology", CHES 2015, doi:10.1007/978-3-662-48324-4_25.

[5] Y. Wang, M. Tang, "A Survey of Side-Channel Leakage Assessment", Electronics 12(16):3461, 2023, doi:10.3390/electronics12163461.

[6] T. Moos, F. Wegener, A. Moradi, "DL-LA: Deep Learning Leakage Assessment", TCHES 2021(3), doi:10.46586/tches.v2021.i3.552-598.

[7] R. Benadjila, E. Prouff, R. Strullu, E. Cagli, C. Dumas, "Deep learning for side-channel analysis and introduction to ASCAD database", J. Cryptogr. Eng. 10(2):163–188, 2020, doi:10.1007/s13389-019-00220-8.

[8] S. Picek và cộng sự, "On the Performance of Convolutional Neural Networks for Side-Channel Analysis", SPACE 2018, doi:10.1007/978-3-030-05072-6_10.

[9] E. Cagli, C. Dumas, E. Prouff, "Convolutional Neural Networks with Data Augmentation against Jitter-Based Countermeasures", CHES 2017, doi:10.1007/978-3-319-66787-4_3.

[10] A. Rezaeezade, L. Batina, "Regularizers to the rescue: fighting overfitting in deep learning-based side-channel analysis", J. Cryptogr. Eng. 14:609–629, 2024, doi:10.1007/s13389-024-00361-5.

[11] ANSSI-FR, ASCAD repository, https://github.com/ANSSI-FR/ASCAD.

[12] M. Egger, T. Schamberger, L. Tebelmann, F. Lippert, G. Sigl, "A Second Look at the ASCAD Databases", COSADE 2022, doi:10.1007/978-3-030-99766-3_4.
