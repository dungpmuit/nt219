"""Sinh slide_nt219.pptx từ hình trong repo. Chạy: python report/T44.1/make_slides.py"""
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt

R = Path(__file__).resolve().parents[1]
p = Presentation()
p.slide_width, p.slide_height = Inches(13.333), Inches(7.5)


def text(s, x, y, w, h, lines, size, bold=False):
    tf = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        para = tf.paragraphs[i] if i == 0 else tf.add_paragraph()
        para.text, para.font.size, para.font.bold, para.space_after = line, Pt(size), bold, Pt(10)


def slide(title, lines=(), image=None, table=None, note=""):
    s = p.slides.add_slide(p.slide_layouts[6])
    text(s, 0.6, 0.35, 12.1, 0.9, [title], 30, True)
    if image:
        from PIL import Image
        iw, ih = Image.open(R / image).size
        bw, bh = (8.0, 5.6) if lines else (12.1, 5.6)
        k = min(bw / iw, bh / ih)
        x = 0.6 + (bw - iw * k) / 2 + (4.1 if lines else 0)
        s.shapes.add_picture(str(R / image), Inches(x), Inches(1.45), Inches(iw * k), Inches(ih * k))
    if lines:
        text(s, 0.6, 1.5, 3.8 if image else 12.1, 5.5, lines, 18 if image or table else 22)
    if table:
        widths = [4.0] + [8.0 / (len(table[0]) - 1)] * (len(table[0]) - 1)
        y = 1.5 + (0.65 * len(lines) + 0.3 if lines else 0)
        t = s.shapes.add_table(len(table), len(table[0]), Inches(0.6), Inches(y), Inches(12.0), Inches(0.45 * len(table))).table
        # kiểu chỉ có đường kẻ, không tô ô
        t._tbl.tblPr.find('{*}tableStyleId').text = '{5940675A-B579-460E-94D1-54222C63F5DA}'
        for j, w in enumerate(widths):
            t.columns[j].width = Inches(w)
        for i, row in enumerate(table):
            for j, v in enumerate(row):
                c = t.cell(i, j)
                c.text = v
                c.text_frame.paragraphs[0].font.size = Pt(16)
    s.notes_slide.notes_text_frame.text = note


slide("Đánh giá rò rỉ kênh kề của AES-128 có masking", ["NT219 Mật mã học · Topic 01, Track A", "Nguyễn Tuấn Kiệt (25520957) · Phạm Minh Dũng (25520376)",
      "Dữ liệu: ASCAD v1 khóa cố định, trace điện từ trên ATMega8515"], note="Kiệt. Nêu phạm vi: đánh giá rò rỉ, không khôi phục khóa.")
slide("Hệ thống và ranh giới tin cậy", image="T40.1/hinh1_he_thong.png", note="Kiệt. TB1, TB2 do bên cung cấp; nhóm kiểm soát TB3.")
slide("Đối thủ và yêu cầu", ["Đối thủ quan sát EM thụ động, biết thuật toán và plaintext, không biết khóa và mask",
      "SR-01: không phân biệt được hai nhóm trace theo giá trị trung gian", "SR-02: kết luận đúng trên dữ liệu giữ riêng",
      "SR-03: mô hình không dùng đường tắt", "SR-04: so đối sách trong điều kiện tương đương"], note="Kiệt.")
slide("Dữ liệu và giao thức", table=[["Tập", "Nguồn", "Trace cân bằng"], ["Train", "Profiling", "39.970"], ["Validation", "Profiling", "9.992"], ["Final test", "Attack", "9.880"]],
      lines=["Nhãn G1: bit 0 của Sbox(p[2] ⊕ k[2]) ⊕ r_out", "Đóng băng mô hình rồi chạy final test một lần"], note="Dũng. Nhắc SHA-256, không loại trace nào, KAT 286/286.")
slide("Mô hình", ["Welch t-test tại 700 mẫu, hiệu chỉnh Holm", "Logistic Regression, Random Forest, MLP một lớp ẩn",
      "1D-CNN: 2 khối tích chập, 90.289 tham số, 3 seed", "Tiền xử lý: z-score tính trên train"], image="T27.2/hinh1_duong_hoc_e3.png", note="Dũng. Nói rõ CNN được đổi kiến trúc sau khi xem validation.")
slide("RQ1: giá trị đã mask rò ở bậc 1", ["G1: max |t| = 47,43, 112 mẫu đạt Holm", "G2 (chưa mask): 0 mẫu", "G3 (xáo nhãn): 10/1000 lần báo sai"],
      image="../experiments/logs/e1/hinh1_t_theo_mau.png", note="Kiệt.")
slide("RQ2: so sánh trên final test", table=[["Mô hình", "ROC-AUC", "Khoảng 95%"], ["Logistic Regression", "0,6759", "0,6656 – 0,6864"], ["Random Forest", "0,6637", "0,6537 – 0,6733"],
      ["MLP nông", "0,7408", "0,7314 – 0,7503"], ["1D-CNN", "0,7501", "0,7413 – 0,7594"]], lines=["CNN hơn MLP 0,0093 và hơn Logistic Regression 0,0741"], note="Kiệt. Chênh lệch với MLP nhỏ.")
slide("RQ3: nhiễu và lệch thời gian", ["CNN cao nhất ở mọi mức nhiễu", "Desync 50, 100: cả ba về quanh 0,5", "Căn chỉnh lại khôi phục CNN còn 0,71–0,73 (validation)"],
      image="T39.1/hinh3_do_ben_final.png", note="Dũng.")
slide("Kết luận và giới hạn", table=[["Yêu cầu", "Kết luận"], ["SR-01", "Không đạt"], ["SR-02", "Đạt trong một chiến dịch đo"], ["SR-03", "Đạt trên development"], ["SR-04", "Chưa kết luận"]],
      lines=["Một thiết bị, một khóa, một chiến dịch đo; không khôi phục khóa"], note="Dũng.")
slide("Demo", ["python -m src.demo", "Đường Welch t", "Điểm của mô hình trên trace gốc", "Trace lệch: không căn chỉnh và có căn chỉnh"], note="Kiệt. Chạy sẵn một lần trước giờ báo cáo.")
p.save(Path(__file__).with_name("slide_nt219.pptx"))
