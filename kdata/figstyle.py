"""교재 그림 공통 모양. 회색은 배경 정보, 버건디는 꼭 볼 것. 제목은 그림이 말하는 결론 한 줄.
글꼴: Pretendard(OFL). FONT_DIR에 otf 폴더를 주면 쓰고, 없으면 나눔고딕으로 그린다."""
import glob, os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.colors import LinearSegmentedColormap
for f in glob.glob(os.path.join(os.environ.get("FONT_DIR", ""), "Pretendard-*.otf")) if os.environ.get("FONT_DIR") else []: fm.fontManager.addfont(f)
FONT = "Pretendard" if any(f.name == "Pretendard" for f in fm.fontManager.ttflist) else "NanumGothic"
INK, SUB, MUTE, GRID, HOT, SOFT, COOL = "#1d1719", "#4b4144", "#8b8083", "#ece7e8", "#8a2433", "#d9cfd1", "#35566f"
CMAP = LinearSegmentedColormap.from_list("wine", ["#fbf6f7", "#e9c9cf", "#c0717f", "#8a2433", "#4f1520"])
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site/book/img")
plt.rcParams.update({"font.family": FONT, "font.size": 11, "text.color": INK, "axes.edgecolor": MUTE, "axes.labelcolor": SUB, "xtick.color": SUB, "ytick.color": SUB,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "axes.linewidth": 0.8, "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "xtick.major.size": 0, "ytick.major.size": 0, "axes.unicode_minus": False, "figure.facecolor": "white"})

def head(fig, title, sub, src="K카드 · 교육용 가상 데이터"):
    """왼쪽 위 결론 제목과 단위 설명, 왼쪽 아래 출처. 자리는 인치로 잡아서 그림 높이가 달라도 같다"""
    W, H = fig.get_size_inches(); x = 0.12 / W
    fig.text(x, 1 - 0.12 / H, title, fontsize=15, fontweight="bold", va="top")
    fig.text(x, 1 - 0.47 / H, sub, fontsize=10.5, color=SUB, va="top")
    if src: fig.text(x, 0.08 / H, src, fontsize=9, color=MUTE, va="bottom")

def badge(ax, x, y, n, **kw):
    ax.annotate(str(n), (x, y), ha="center", va="center", fontsize=9.5, fontweight="bold", color="white", zorder=9, annotation_clip=False,
                bbox=dict(boxstyle="circle,pad=0.32", fc=INK, ec="white", lw=1.2), **kw)

def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=200); plt.close(fig); print(name)
