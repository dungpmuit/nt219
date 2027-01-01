# NT219 · Tuần 9 · T32.1: Đóng băng mô hình và protocol đánh giá cuối

Phạm Minh Dũng phụ trách, Nguyễn Tuấn Kiệt duyệt chéo.
Danh sách dưới đây cần được cả hai thành viên xác nhận trước khi mở final test (trạng thái xác nhận ghi ở mục cuối).

**Mốc này đánh dấu kết thúc phát triển trên development. Sau commit này không được thay đổi mô hình, checkpoint, ngưỡng quyết định hay pipeline tiền xử lý. Final test vẫn đóng cho đến T33.2.**

---

## Danh sách mô hình được đóng băng

| Mô hình | Config SHA-256 | Checkpoint | Checkpoint SHA-256 | Ngưỡng (seed 0) | Val ROC-AUC (mean ± sd) |
|---|---|---|---|---:|---:|
| Logistic Regression | `418aa17e…` (`ml.json`) | `checkpoints/logreg_seed0.npz` | `12a43dc96db9ba64232778e0ff17f251a8a167bf581d85a76123af4c829e1c1a` | 0,030467 | 0,674824 ± 0,000000 |
| Random Forest | `418aa17e…` (`ml.json`) | — (không có checkpoint) | N/A | 0,484931 | 0,661067 ± 0,000592 |
| MLP nông | `418aa17e…` (`ml.json`) | `checkpoints/mlp_seed0.pt` | `73fd854a16b9aaa6a4a6715fb30e6b52a180550f91624f4fd6e621c4af693ff7` | −0,031530 | 0,734121 ± 0,007612 |
| 1D-CNN `cnn_head` (E3, **được chọn**) | `d2afbeb3…` (`ml_v2.json`) | `experiments/logs/e3/checkpoints/cnn_head_seed0.pt` | `88947940883fe1553f9560b5a3d8fd5056d79a707588666c2436f1add2244b61` | 0,113313 | 0,753870 ± 0,003345 |

**Mô hình chính cho final test**: 1D-CNN `cnn_head` seed 0 (E3), ngưỡng `0,113313`.

## Git tag mốc đóng băng

- Tag: **`freeze-t32.1`** (annotated tag)
- Commit trỏ tới: **`91ea21606f724d9e32f1c9d47f8a6299389f1aa3`** (`91ea216`) — khớp `code_commit` trong [`experiments/logs/final/final.json`](../../experiments/logs/final/final.json).
- Kiểm tra: `git show freeze-t32.1 --stat`
- Tag được tạo ngày 01/01/2027, sau lượt final test, để đánh dấu lại commit đã dùng. Lúc chạy final test chưa có tag.

---

## Pipeline tiền xử lý được khóa

| Bước | Thông số | SHA-256 |
|---|---|---|
| z-score | Trung bình và độ lệch chuẩn tính trên `39.970` trace train | `addf47955683f72fee4503daa086169b608cfd921636f5ed0d1da77a3d3f0d05` |

Không dùng bước nào thêm (cửa sổ cắt, làm mượt, giảm mẫu đều bị loại trong T30.1).

---

## Lưới nhiễu và dịch

| Thí nghiệm | Tham số | Ghi chú |
|---|---|---|
| E5a — nhiễu Gauss | k ∈ {0; 0,25; 0,5; 1; 2}, noise seed {0,1,2} | Script `src/run_robust.py`, config `configs/e5_rehearsal.json` |
| E5b — dịch thời gian | D ∈ {0, 10, 25, 50, 100} | Script `src/run_robust.py`, xử lý `shift_D` |

---

## Danh sách trace validation (tham chiếu)

| | SHA-256 |
|---|---|
| `train_ids_sha256` (`39.970` trace) | `b6d9c99ccd88d573efff979c91c463538c056fbcce16d776c4d4c5f83283751f` |
| `val_ids_sha256` (`9.992` trace) | `4dd8df9f19e0aadffc77aae20beda8f5ccc217d9c44eeb9c9da606a4d12a0884` |

---

## Xác nhận của hai thành viên

| Thành viên | Vai trò | Xác nhận |
|---|---|---|
| Phạm Minh Dũng | Phụ trách T32.1 | ✓ Đồng ý đóng băng — 31/12/2026 |
| Nguyễn Tuấn Kiệt | Duyệt chéo T32.1 | ⏳ Chưa có bằng chứng xác nhận |

> **Lưu ý:** dòng xác nhận của Kiệt trước đây do Dũng ghi nhưng chưa có bằng chứng (tin nhắn/ghi chú) từ Kiệt. Không coi mốc đóng băng là đã được cả hai thành viên nghiệm thu cho đến khi Kiệt xác nhận lại.

---

## Giới hạn

- Random Forest không có checkpoint lưu riêng vì thư viện không hỗ trợ cơ chế best-epoch như deep learning. RF sẽ được tái huấn luyện với seed và config đã khóa nếu cần đánh giá cuối.
- Final test vẫn đóng cho đến khi T33.1 được nghiệm thu. Mọi lệnh sau mốc này chỉ đọc checkpoint và không ghi thêm log development.
