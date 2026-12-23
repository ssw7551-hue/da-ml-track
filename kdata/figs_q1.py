"""1권 개념 그림 (데이터와 무관한 도식)"""
import os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
plt.rcParams["font.family"] = "NanumGothic"
OUT = os.path.join(os.path.dirname(__file__), "..", "out", "book", "img")
os.makedirs(OUT, exist_ok=True)
INK, SOFT, FILL, FILL2 = "#8a2846", "#b07a88", "#f6ebee", "#f2d4dc"


def box(ax, x, y, w, h, title, lines, main=False):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.04",
                                fc=FILL2 if main else FILL, ec=INK if main else SOFT, lw=2 if main else 1.2))
    ax.text(x, y + h / 2 - 0.16, title, ha="center", va="top", fontsize=13 if main else 11.5, color=INK if main else "#333")
    for i, l in enumerate(lines):
        ax.text(x, y + h / 2 - 0.46 - i * 0.27, l, ha="center", va="top", fontsize=10 if main else 9.5,
                color="#333" if main else SOFT)


def star():
    fig, ax = plt.subplots(figsize=(9, 4.8)); ax.set_xlim(-4.8, 5.0); ax.set_ylim(-2.5, 2.5); ax.axis("off")
    box(ax, 0, 0, 2.7, 1.6, "fact_txns", ["grain: 승인·취소 1건", "txn_id · card_id", "merchant_id · date_key", "amount · installment"], main=True)
    for x, y, t, l in [(0, 1.9, "dim_card", "카드 1장: 상품·발급일"), (-3.4, 0, "dim_merchant", "가맹점 1곳: 업종·지역"),
                       (3.6, 1.9, "dim_customer", "사람 1명: 연령대·지역"), (0, -1.9, "dim_date", "날짜 1행: 요일·월·공휴일")]:
        box(ax, x, y, 2.5, 0.8, t, [l])
    kw = dict(color=INK, lw=1)
    ax.plot([0, 0], [0.8, 1.5], **kw); ax.text(0.07, 1.36, "1", fontsize=9); ax.text(0.07, 0.86, "N", fontsize=9)
    ax.plot([0, 0], [-0.8, -1.5], **kw); ax.text(0.07, -1.45, "1", fontsize=9); ax.text(0.07, -0.95, "N", fontsize=9)
    ax.plot([-2.15, -1.35], [0, 0], **kw); ax.text(-2.1, 0.07, "1", fontsize=9); ax.text(-1.52, 0.07, "N", fontsize=9)
    ax.plot([1.25, 2.35], [1.9, 1.9], color=SOFT, lw=1, ls="--"); ax.text(1.32, 1.97, "N", fontsize=9); ax.text(2.25, 1.97, "1", fontsize=9)
    ax.text(1.8, 1.62, "person_id", fontsize=8.5, color=SOFT, ha="center")
    ax.text(1.75, 0.35, "① 측정값(더할 수 있는 숫자)은\n    fact에만 둬요", fontsize=10, color="#333", va="center")
    ax.text(1.75, -0.65, "② dimension끼리는 직접 잇지 않아요\n    (사람은 카드를 거쳐서)", fontsize=10, color="#333", va="center")
    fig.savefig(os.path.join(OUT, "q1-kmodel-c.png"), dpi=110, bbox_inches="tight", facecolor="white")


if __name__ == "__main__":
    star()


def _table(ax, x, y, title, cols, rows, w=1.5, rh=0.32, hl=None):
    ax.text(x, y + 0.12, title, fontsize=10.5, color="#333")
    y0 = y - 0.05
    cw = w / len(cols)
    for i, c in enumerate(cols):
        ax.add_patch(plt.Rectangle((x + i * cw, y0 - rh), cw, rh, fc=FILL2, ec=SOFT, lw=0.8))
        ax.text(x + i * cw + cw / 2, y0 - rh / 2, c, ha="center", va="center", fontsize=9.5)
    for r, row in enumerate(rows):
        for i, v in enumerate(row):
            fc = (FILL2 if (hl and r in hl) else "white")
            ax.add_patch(plt.Rectangle((x + i * cw, y0 - rh * (r + 2)), cw, rh, fc=fc if hl else "white", ec=SOFT, lw=0.8))
            ax.text(x + i * cw + cw / 2, y0 - rh * (r + 1.5), v, ha="center", va="center", fontsize=9.5)


def join():
    fig, ax = plt.subplots(figsize=(9, 4.0)); ax.set_xlim(0, 10); ax.set_ylim(-0.3, 4.3); ax.axis("off")
    _table(ax, 0.2, 4.0, "cards (카드 1장)", ["card_id"], [["A"]], w=1.3)
    _table(ax, 0.2, 2.75, "txns (거래 2건)", ["card_id", "금액"], [["A", "6만"], ["A", "4만"]], w=1.8)
    _table(ax, 0.2, 1.2, "complaints (민원 2건)", ["card_id", "유형"], [["A", "결제오류"], ["A", "앱 오류"]], w=1.8)
    for yy in (3.55, 2.2, 0.65):
        ax.annotate("", xy=(3.3, 2.15), xytext=(2.15, yy), arrowprops=dict(arrowstyle="->", color=INK, lw=1.2))
    ax.text(2.55, 3.35, "card_id로\nJOIN", fontsize=8.5, color=SOFT, ha="center")
    _table(ax, 3.5, 3.5, "결과 (1 × 2 × 2 = 4행)", ["card_id", "금액", "유형"],
           [["A", "6만", "결제오류"], ["A", "6만", "앱 오류"], ["A", "4만", "결제오류"], ["A", "4만", "앱 오류"]], w=2.7, hl={0, 1, 2, 3})
    ax.text(3.5, 1.45, "SUM(금액) = 20만", fontsize=10.5, color=INK)
    ax.text(3.5, 1.1, "실제 이용액은 10만: 2배로 부풀었어요", fontsize=9.5, color=INK)
    ax.add_patch(FancyBboxPatch((7.0, 1.6), 2.7, 2.2, boxstyle="round,pad=0.02,rounding_size=0.05", fc="#eef4ee", ec="#6f8f6f", lw=1.2))
    ax.text(8.35, 3.55, "고치는 법", ha="center", fontsize=11, color="#3d5e3d")
    ax.text(8.35, 2.7, "붙이기 전에\n카드 grain으로 집계\n\ntxns → 이용액 10만\ncomplaints → 민원 2건\n→ 카드당 1행", ha="center", va="center", fontsize=9.3)
    ax.text(6.55, 2.55, "①", fontsize=16, color=INK, ha="center")
    ax.text(7.15, 1.0, "②", fontsize=16, color=INK, ha="center")
    ax.text(7.45, 1.0, "검증: 붙이기 전후\n행 수 · 키 수 · 합계", fontsize=9.3, va="center")
    fig.savefig(os.path.join(OUT, "q1-kjoin-c.png"), dpi=110, bbox_inches="tight", facecolor="white")


if __name__ == "__main__":
    join()
