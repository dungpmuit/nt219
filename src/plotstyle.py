"""Kiểu vẽ chung cho hình trong báo cáo."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.6, "axes.axisbelow": True, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.titlesize": 10, "axes.titlelocation": "left", "legend.frameon": False,
    "figure.dpi": 100, "savefig.dpi": 160, "lines.linewidth": 1.4,
})


def save(fig, path):
    fig.tight_layout()
    fig.savefig(path, facecolor="white", metadata={"Software": None})
    plt.close(fig)
