"""Vẽ sơ đồ hệ thống và ba ranh giới tin cậy (Hình 1). Chạy: python report/T40.1/ve_so_do.py"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

fig, ax = plt.subplots(figsize=(8, 3.6))
ax.set(xlim=(0, 100), ylim=(0, 46))
ax.axis("off")


def box(x, y, text):
    ax.add_patch(FancyBboxPatch((x, y), 17, 9, boxstyle="round,pad=0.4", fc="white", ec="black", lw=1))
    ax.text(x + 8.5, y + 4.5, text, ha="center", va="center", fontsize=8)


def bound(x, y, w, h, text):
    ax.add_patch(Rectangle((x, y), w, h, fill=False, ls="--", ec="gray"))
    ax.text(x + 1, y + h - 1.2, text, fontsize=8, va="top", color="dimgray")


def arrow(a, b):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="->", lw=1))


bound(21, 27, 23, 18, "TB1: firmware trên DUT")
bound(48, 27, 50, 18, "TB2: đường đo (bên cung cấp dữ liệu)")
bound(2, 2, 96, 20, "TB3: dữ liệu và phân tích (nhóm)")
box(1, 30, "Nguồn\nplaintext")
box(24, 30, "ATMega8515\nAES-128 masking")
box(51, 30, "Đầu dò EM và\noscilloscope")
box(77, 30, "Trace raw\n(ASCAD v1)")
box(77, 6, "Manifest, QC,\nchia tập")
box(52, 6, "Tiền xử lý\n(fit trên train)")
box(27, 6, "Welch, ML,\n1D-CNN")
box(4, 6, "Đánh giá,\nbáo cáo")
for a, b in (((18.5, 34.5), (23.5, 34.5)), ((41.5, 34.5), (50.5, 34.5)), ((68.5, 34.5), (76.5, 34.5)),
             ((85.5, 29.5), (85.5, 15.5)), ((76.5, 10.5), (69.5, 10.5)), ((51.5, 10.5), (44.5, 10.5)), ((26.5, 10.5), (21.5, 10.5))):
    arrow(a, b)
fig.savefig(Path(__file__).with_name("hinh1_he_thong.png"), dpi=200, bbox_inches="tight")
