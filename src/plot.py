from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

from stats import load, returns, linreg

ROOT = Path(__file__).resolve().parent.parent
FIGS = ROOT / "figs"
FIGS.mkdir(exist_ok=True)

# bang mau (tham chieu palette da kiem dinh mu mau)
BLUE, ORANGE = "#257de0", "#f47230"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 200, "font.size": 10,
    "axes.edgecolor": INK2, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.titleweight": "bold", "axes.titlecolor": INK,
})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIGS / name, bbox_inches="tight")
    print("Da luu figs/" + name)


def plot_prices(df):
    """Hinh 1: gia SJC va gia the gioi quy doi theo thoi gian."""
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(df.index, df["sjc"], color=BLUE, lw=2, label="Vàng SJC (bán ra)")
    ax.plot(df.index, df["xau_vnd"], color=ORANGE, lw=2, label="Vàng thế giới quy đổi")
    for col, txt in [("sjc", "SJC"), ("xau_vnd", "Thế giới")]:
        ax.annotate(f"{txt}: {df[col].iloc[-1]:.0f}", (df.index[-1], df[col].iloc[-1]),
                    xytext=(6, 0), textcoords="offset points", va="center", color=INK)
    ax.set_title("Giá vàng SJC và giá vàng thế giới quy đổi (2015–2025)", loc="left")
    ax.set_ylabel("Triệu đồng / lượng")
    ax.legend(frameon=False, loc="upper left")
    ax.grid(axis="x", visible=False)
    save(fig, "1_gia_vang.png")


def plot_gap(df):
    """Hinh 2: chenh lech % SJC so voi the gioi, danh dau moc chinh sach."""
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(df.index, df["gap_pct"], color=BLUE, lw=2)
    ax.axhline(0, color=INK2, lw=1)
    top = df["gap_pct"].idxmax()
    ax.annotate(f"Cao nhất {df['gap_pct'].max():.1f}%\n({top:%m/%Y})",
                (top, df["gap_pct"].max()), xytext=(-110, -10),
                textcoords="offset points", color=INK,
                arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
    for d, txt in [("2024-06-03", "NHNN bán vàng\ntrực tiếp (6/2024)"),
                   ("2025-10-10", "NĐ 232/2025\ncó hiệu lực")]:
        ax.axvline(np.datetime64(d), color=INK2, lw=1, ls="--")
        ax.text(np.datetime64(d), ax.get_ylim()[1], txt, ha="right", va="top",
                fontsize=8.5, color=INK2, rotation=0, linespacing=1.2,
                bbox=dict(fc="white", ec="none", pad=1))
    ax.set_title("Chênh lệch giá vàng SJC so với giá thế giới quy đổi", loc="left")
    ax.set_ylabel("Chênh lệch (%)")
    ax.grid(axis="x", visible=False)
    save(fig, "2_chenh_lech.png")


def plot_scatter(ret):
    """Hinh 3: % thay doi SJC theo vang the gioi va theo ty gia, kem duong hoi quy."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), sharey=True)
    pairs = [("xau", "% thay đổi vàng thế giới (USD/oz)"),
             ("fx", "% thay đổi tỷ giá USD/VND")]
    for ax, (col, xlabel) in zip(axes, pairs):
        x, y = ret[col], ret["sjc"]
        k, b, r2 = linreg(x, y)
        r = np.corrcoef(x, y)[0, 1]
        ax.scatter(x, y, s=36, color=BLUE, alpha=0.75, edgecolor="white", linewidth=0.6)
        xs = np.linspace(x.min(), x.max(), 50)
        ax.plot(xs, k * xs + b, color=ORANGE, lw=2)
        ax.text(0.03, 0.97, f"y = {k:.2f}x + {b:.2f}\nr = {r:.2f}   R² = {r2:.2f}",
                transform=ax.transAxes, va="top", color=INK,
                bbox=dict(fc="white", ec=GRID, pad=4))
        ax.set_xlabel(xlabel)
        ax.axhline(0, color=GRID, lw=1)
        ax.axvline(0, color=GRID, lw=1)
    axes[0].set_ylabel("% thay đổi giá SJC")
    fig.suptitle("Giá SJC bám theo vàng thế giới, gần như không theo tỷ giá (theo tháng)",
                 x=0.01, ha="left", fontweight="bold", color=INK)
    save(fig, "3_hoi_quy.png")


def plot_corr(ret):
    """Hinh 4: ma tran tuong quan cua % thay doi hang thang."""
    names = {"xau": "Vàng TG (USD)", "fx": "Tỷ giá",
             "sjc": "Vàng SJC", "xau_vnd": "Vàng TG (VND)"}
    c = ret.corr()
    cmap = LinearSegmentedColormap.from_list("div", ["#dc3c3d", "#efefef", BLUE])
    fig, ax = plt.subplots(figsize=(6, 5))
    im = ax.imshow(c, cmap=cmap, vmin=-1, vmax=1)
    labels = [names[n] for n in c.columns]
    ax.set_xticks(range(len(c)), labels, rotation=30, ha="right")
    ax.set_yticks(range(len(c)), labels)
    ax.grid(False)
    for i in range(len(c)):
        for j in range(len(c)):
            v = c.iloc[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center",
                    color="white" if abs(v) > 0.7 else INK)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label="Hệ số tương quan r")
    ax.set_title("Tương quan giữa % thay đổi hằng tháng", loc="left")
    save(fig, "4_tuong_quan.png")


if __name__ == "__main__":
    df = load()
    ret = returns(df)
    plot_prices(df)
    plot_gap(df)
    plot_scatter(ret)
    plot_corr(ret)