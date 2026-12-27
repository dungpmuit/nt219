# NT219 · Tuần 4 · T16.1: E1 trên hai phần development

Nguyễn Tuấn Kiệt phụ trách, Phạm Minh Dũng duyệt chéo. Bản đầy đủ kèm bảng và hình: [Google Docs T16.1](https://docs.google.com/document/d/1VJOvE4zN5BmOAiVfANVmzMoVhf5as99-96tqDyGzNdQ/edit).

## Cách chia

Từ ngân sách cân bằng của T15.2, chia đôi trong từng ô tập × nhóm, mỗi phần 12.490 trace mỗi nhóm. Hai cách: ngẫu nhiên (seed 0) và theo chỉ số. Chỉ số trace chưa được nguồn xác nhận là thứ tự đo.

## Kết quả

| Phần | max \|t\| | Mẫu | Điểm đạt Holm |
|---|---|---|---|
| Ngẫu nhiên 1 | 32,83 | 492 | 78 |
| Ngẫu nhiên 2 | 34,25 | 492 | 86 |
| Chỉ số thấp | 34,04 | 492 | 91 |
| Chỉ số cao | 33,04 | 492 | 71 |

Số ID chung giữa hai phần: 0 ở cả hai cách chia. Final test: 0 trace.

## Minh chứng

[danh sách ID](../../experiments/logs/e1/e1_ids_hai_nua.csv) · [log](../../experiments/logs/e1/e1_log.json) · [config](../../configs/e1.json)
