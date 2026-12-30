# NT219 · Tuần 7 · T26.1: Thiết kế 1D-CNN

Phạm Minh Dũng phụ trách, Nguyễn Tuấn Kiệt duyệt chéo.
Kiến trúc được định nghĩa trong [`src/models/nets.py`](../../src/models/nets.py).
Kết quả E2 xác nhận kiến trúc: [`experiments/logs/ml/cnn.json`](../../experiments/logs/ml/cnn.json) và [`experiments/logs/ml/cnn_head.json`](../../experiments/logs/ml/cnn_head.json).

---

## Kiến trúc 1: `cnn` (CNN v0)

Dùng trong E2. Lưới tìm kiếm 4 cấu hình, cấu hình được chọn: `filters=16, lr=0.001, wd=0.01`, val AUC=0.7001.

### Sơ đồ lớp — `cnn(n_in=700, filters=16, dropout=0.3)`

```
Đầu vào : (B, 700)
  └─ Unflatten          → (B, 1, 700)

Khối 1
  ├─ Conv1d(1 → 16, k=11, p=5)   → (B, 16, 700)
  ├─ BatchNorm1d(16)
  ├─ ReLU
  └─ AvgPool1d(4)                 → (B, 16, 175)

Khối 2
  ├─ Conv1d(16 → 32, k=11, p=5)  → (B, 32, 175)
  ├─ BatchNorm1d(32)
  ├─ ReLU
  └─ AvgPool1d(2)                 → (B, 32, 87)

Khối 3
  ├─ Conv1d(32 → 64, k=11, p=5)  → (B, 64, 87)
  ├─ BatchNorm1d(64)
  ├─ ReLU
  └─ AvgPool1d(2)                 → (B, 64, 43)

  └─ Flatten                      → (B, 2752)
  └─ Dropout(0.3)
  └─ Linear(2752 → 1)             → logit
```

### Số tham số — `cnn` (filters=16)

| Lớp | Kích thước | Tham số |
|---|---|---|
| Conv1d(1→16, k=11) | weight: 1×16×11 | 176 + 16 bias = **192** |
| BatchNorm1d(16) | weight + bias | **32** |
| Conv1d(16→32, k=11) | weight: 16×32×11 | 5.632 + 32 bias = **5.664** |
| BatchNorm1d(32) | | **64** |
| Conv1d(32→64, k=11) | weight: 32×64×11 | 22.528 + 64 bias = **22.592** |
| BatchNorm1d(64) | | **128** |
| Linear(2752→1) | weight + bias | **2.753** |
| **Tổng** | | **31.425** |

---

## Kiến trúc 2: `cnn_head` (CNN v1) — được chọn cho E3

Thêm vào trong ml_v1.json sau khi thấy CNN v0 thua MLP. Lưới tìm kiếm 3 cấu hình, cấu hình được chọn: `filters=4, lr=0.001, wd=0.01`, val AUC=0.7535 — tốt nhất trong toàn bộ E2.

### Sơ đồ lớp — `cnn_head(n_in=700, filters=4, dropout=0.3, hidden=64)`

```
Đầu vào : (B, 700)
  └─ Unflatten           → (B, 1, 700)

Khối conv 1
  ├─ Conv1d(1 → 4, k=11, p=5)    → (B, 4, 700)
  ├─ BatchNorm1d(4)
  ├─ ReLU
  └─ AvgPool1d(2)                 → (B, 4, 350)

Khối conv 2
  ├─ Conv1d(4 → 8, k=11, p=5)    → (B, 8, 350)
  ├─ BatchNorm1d(8)
  ├─ ReLU
  └─ AvgPool1d(2)                 → (B, 8, 175)

  └─ Flatten                      → (B, 1400)
  └─ Dropout(0.3)

Lớp ẩn FC
  ├─ Linear(1400 → 64)
  ├─ BatchNorm1d(64)
  └─ ReLU
  └─ Dropout(0.3)
  └─ Linear(64 → 1)               → logit
```

### Số tham số — `cnn_head` (filters=4)

| Lớp | Kích thước | Tham số |
|---|---|---|
| Conv1d(1→4, k=11) | weight: 1×4×11 | 44 + 4 bias = **48** |
| BatchNorm1d(4) | | **8** |
| Conv1d(4→8, k=11) | weight: 4×8×11 | 352 + 8 bias = **360** |
| BatchNorm1d(8) | | **16** |
| Linear(1400→64) | weight + bias | **89.664** |
| BatchNorm1d(64) | | **128** |
| Linear(64→1) | weight + bias | **65** |
| **Tổng** | | **90.289** |

---

## Lý do chọn kernel=11, AvgPool, BatchNorm

### Chỉ dùng tín hiệu

Cả `cnn` và `cnn_head` nhận đầu vào là vector 700 mẫu điện từ từ `Profiling_traces` — không dùng metadata, nhãn phụ, hay bất kỳ thông tin nào ngoài tín hiệu thô. Tiền xử lý duy nhất là z-score theo `default_preprocessing` trong config, đã được khóa trước khi chạy.

### Kernel=11

Mỗi nơ-ron conv nhìn 11 mẫu liên tiếp trên trục thời gian. Lý do:

1. **Khớp đặc trưng vật lý:** Rò điện từ AES thường trải trên vài mươi mẫu liên tiếp — ngắn hơn kernel thì mất ngữ cảnh, dài hơn thì kết hợp quá nhiều chu kỳ không liên quan.
2. **Tương quan lag-1 của tín hiệu cao:** Từ T23.2, hệ số tự tương quan lag-1 của đường t G1 trên train = 0.948 — tín hiệu rất mượt theo thời gian. Kernel 11 đủ rộng để nắm đỉnh t-test mà không bị "san phẳng" quá mức.
3. **Nhất quán với tài liệu:** Benadjila et al. 2020 (xem mục đối chiếu bên dưới) dùng cùng kernel=11 trên cùng bộ dữ liệu ASCAD 700 mẫu và đây là kích thước dẫn đến kết quả tốt nhất trong nghiên cứu đó.

### AvgPool thay vì MaxPool

AvgPool tính trung bình một vùng, giữ thông tin năng lượng tích lũy từ toàn vùng. Với tín hiệu điện từ mang thông tin rò dạng liên tục (không phải đỉnh cô lập), avg pooling phù hợp hơn max pooling — kết quả này cũng được xác nhận trong Benadjila et al. 2020, nơi avg pooling vượt max pooling và stride pooling.

### BatchNorm sau mỗi lớp conv

BatchNorm chuẩn hóa phân phối kích hoạt theo batch, giúp:
- Gradient ổn định hơn khi huấn luyện với AdamW và early stopping dựa trên validation AUC
- Giảm độ nhạy với tỉ lệ học (quan trọng vì lưới chỉ thử 2 giá trị lr)
- Tương đương một dạng regularization nhẹ, bổ sung cho weight decay

---

## Đối chiếu Benadjila et al. 2020

**Nguồn:** Benadjila, R., Prouff, E., Strullu, R., Cagli, E., Dumas, C. (2020). *Deep learning for side-channel analysis and introduction to ASCAD database.* Journal of Cryptographic Engineering, 10, 163–188. DOI: 10.1007/s13389-019-00220-8

**CNN_best trong bài:**

| Thành phần | Benadjila 2020 (CNN_best) | `cnn` (E2, v0) | `cnn_head` (E2, v1) |
|---|---|---|---|
| Số khối conv | 5 | 3 | 2 |
| Số filter mỗi khối | 64 → 128 → 256 → 512 → 512 | 16 → 32 → 64 | 4 → 8 |
| Kernel | 11 | 11 | 11 |
| Pooling | AvgPool(2) mỗi khối | AvgPool(4) khối 1, AvgPool(2) còn lại | AvgPool(2) mỗi khối |
| BatchNorm | Không (Conv-ReLU nhúng-AvgPool, không BN) | Có | Có |
| FC head | 2 lớp FC 4.096 nơ-ron → 256 lớp | 1 Linear → logit nhị phân | 1 FC 64 nơ-ron → logit nhị phân |
| Số tham số | ≈ 66,7 triệu | 31.425 | 90.289 |
| Bài toán | 256 lớp (key byte), softmax | Nhị phân (G1), logit | Nhị phân (G1), logit |
| Đầu vào | 700 mẫu | 700 mẫu | 700 mẫu |

Kiểm chứng từ source gốc: hàm `cnn_best` trong [`ASCAD_train_models.py` của ANSSI-FR/ASCAD](https://github.com/ANSSI-FR/ASCAD/blob/master/ASCAD_train_models.py) — 5 khối `Conv1D(f, 11, activation='relu', padding='same')` + `AveragePooling1D(2, strides=2)`, rồi `Flatten → Dense(4096) → Dense(4096) → Dense(256, softmax)`, không có lớp BatchNorm. Số tham số tính lại trên đầu vào 700 mẫu: phần conv 4.778.112; sau 5 lần pool còn 21×512 = 10.752 đặc trưng, hai lớp Dense(4096) chiếm 44,0 triệu + 16,8 triệu, lớp ra 1,05 triệu — tổng ≈ 66,7 triệu.

**Điểm tương đồng:** kernel=11 trên dữ liệu ASCAD 700 mẫu, avg pooling thay vì max pooling, kiến trúc nhiều khối conv tăng dần số filter (mô phỏng VGG), đầu vào 700 mẫu chỉ gồm tín hiệu.

**Điểm khác biệt có chủ ý:**

- **Ít khối conv hơn và hẹp hơn nhiều (2–3 khối, 4–64 filter vs 5 khối, 64–512 filter):** Bài toán của dự án là phân loại nhị phân (nhóm G1), đơn giản hơn so với bài toán 256 lớp trong bài gốc, và development chỉ có 50.000 trace nên mô hình 66,7 triệu tham số sẽ overfit nặng. Với 700 mẫu đầu vào, 3 khối đã đưa chiều thời gian xuống ~43, đủ compact.
- **Có BatchNorm, bài gốc thì không:** BN được thêm sau mỗi lớp conv để ổn định phân phối kích hoạt khi huấn luyện với AdamW và early stopping theo validation AUC. Đây là khác biệt có chủ ý so với CNN_best gốc.
- **FC head gọn hơn nhiều:** Thay 2 lớp FC 4.096 nơ-ron bằng 1 lớp 64 nơ-ron (cnn_head). Điều này giảm nguy cơ overfitting rõ rệt — thực tế RF overfits hoàn toàn (train AUC=1.0), nên giữ FC nhỏ là hợp lý. `cnn_head` đạt val AUC=0.7535 với chỉ 90.289 tham số, so với cnn_v0 31.425 tham số nhưng val AUC thấp hơn (0.7001) do thiếu lớp ẩn phi tuyến giữa feature và logit.
- **Binary output:** Softmax 256 lớp không phù hợp; logit một nơ-ron + BCEWithLogitsLoss chuẩn hơn cho bài toán phân loại nhị phân này.

---

## Kết quả E2 (xác nhận thiết kế)

| Mô hình | Cấu hình tốt nhất | Val AUC trung bình (3 seed) |
|---|---|---|
| `cnn` (v0) | filters=16, lr=0.001, wd=0.01 | 0.7001 ± 0.0015 |
| `cnn_head` (v1) | filters=4, lr=0.001, wd=0.01 | **0.7535 ± 0.0023** |

`cnn_head` vượt `cnn` +5.34 điểm AUC nhờ lớp FC ẩn 64 nơ-ron cho phép học các tổ hợp đặc trưng phi tuyến từ bản đồ đặc trưng conv.

Final test chưa được đọc (`final_test_read: false`).
