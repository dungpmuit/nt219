# NT219 · Tuần 11 · T36.2: So validation với final test

Phạm Minh Dũng phụ trách, Nguyễn Tuấn Kiệt duyệt chéo.

ROC-AUC trung bình 3 seed.

| Mô hình | Validation | Final test | Chênh lệch |
|---|---:|---:|---:|
| Logistic Regression | 0,6748 | 0,6759 | 0,0011 |
| Random Forest | 0,6611 | 0,6637 | 0,0027 |
| MLP nông | 0,7341 | 0,7408 | 0,0066 |
| 1D-CNN E3 | 0,7539 | 0,7501 | −0,0038 |

CNN E3 giảm 0,0038, ba mô hình còn lại tăng từ 0,0011 đến 0,0066. CNN là mô hình được chọn theo validation nên mức giảm này phù hợp với độ lạc quan do chọn mô hình, nhưng một lần đo chưa đủ để tách nó khỏi dao động lấy mẫu. CNN vẫn cao hơn MLP 0,0093 (KTC 95% 0,0034 đến 0,0152), thấp hơn chênh lệch 0,0197 trên validation.
