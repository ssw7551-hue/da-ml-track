"""v94 그림(견본: 1권). 실행: FONT_DIR=<Pretendard otf 폴더> python kdata/figs_v94.py [이름 …]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from figstyle import *
from kdata import make_kcard
T = make_kcard(seed=2026); txns = T["txns"]

def center():
    x = txns.loc[(txns.txn_type == "승인") & (txns.amount > 0), "amount"] / 1e4; me, md = x.mean(), x.median()
    fig, ax = plt.subplots(figsize=(7.6, 4.2)); fig.subplots_adjust(left=.07, right=.98, top=.76, bottom=.17)
    n, b, p = ax.hist(x, bins=np.arange(0, 20.5, 0.5), color=SOFT, rwidth=.9)
    _, _, q = ax.hist(x, bins=np.arange(0, 20.5, 0.5), color="#c99aa3", rwidth=.9)
    cut = plt.Rectangle((0, 0), md, 1e5, transform=ax.transData)
    for r in q: r.set_clip_path(cut)                                  # 딱 중앙값까지만 진하게
    top = n.max()
    ax.set_ylim(0, top * 1.12); ax.set_xlim(-0.2, 20.2); ax.set_xticks(range(0, 21, 5), ["0", "5만", "10만", "15만", "20만"]); ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
    for v, t, c, h in [(md, f"중앙값 {md * 1e4:,.0f}원", HOT, 1.08), (me, f"평균 {me * 1e4:,.0f}원", INK, .82)]:
        ax.plot([v, v], [0, top * h], color=c, lw=1.8); ax.text(v + .18, top * h, t, color=c, fontweight="bold", va="top", fontsize=12)
    ax.text(me + .18, top * .72, f"중앙값의 {me / md:.1f}배", color=SUB, fontsize=10.5, va="top")
    badge(ax, md - .55, top * 1.04, 1); badge(ax, me - .55, top * .78, 2); badge(ax, 17.6, top * .13, 3)
    ax.annotate(f"20만 원을 넘는 결제 {(x > 20).mean():.1%}는\n오른쪽 바깥에 있어요", (17.1, top * .13), ha="right", va="center", fontsize=10, color=SUB)
    head(fig, "큰 결제 몇 건이 평균을 오른쪽으로 끌고 가요", "승인 금액(원)별 거래 수(건) · 진한 부분은 중앙값보다 작은 절반")
    save(fig, "q1-center-1.png"); print(me, md, (x > 20).mean())

def monthly():
    m = txns.approved_at.dt.to_period("M").value_counts().sort_index(); cut = pd.Period("2025-09", "M"); pk = list(m.index).index(pd.Period("2024-11", "M")); n = len(m)
    fig, ax = plt.subplots(figsize=(7.6, 3.9)); fig.subplots_adjust(left=.075, right=.985, top=.75, bottom=.2)
    ax.axvspan(n - 2.5, n - .5, color="#fbeef0", lw=0)
    ax.bar(range(n), m.values, width=.72, color=[HOT if p == pd.Period("2024-11", "M") or p >= cut else SOFT for p in m.index])
    ax.set_xlim(-.6, n - .4); ax.set_ylim(0, 5000); ax.set_yticks(range(0, 5001, 1000)); ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
    ax.set_xticks([i for i, p in enumerate(m.index) if p.month in (1, 5, 9)], [f"{p.month}월" + (f"\n{p.year}년" if p.month == 1 or i == 0 else "") for i, p in enumerate(m.index) if p.month in (1, 5, 9)])
    badge(ax, pk, m.iloc[pk] + 330, 1); ax.text(pk - .75, m.iloc[pk] + 330, f"세일 주간 {m.iloc[pk]:,}건", ha="right", va="center", fontweight="bold", color=HOT)
    badge(ax, n - 1.5, 1250, 2); ax.text(n - 1.5, 620, f"{m.iloc[-2]}건\n{m.iloc[-1]}건", ha="center", va="center", fontsize=9.5, color=HOT, fontweight="bold")
    head(fig, "2025년 9월은 줄어든 게 아니라 데이터가 끊긴 거예요", "월별 거래 수(건) · 분홍 구간은 추세를 볼 때 빼요"); save(fig, "q1-kcard-monthly.png")

def dist():
    ns = {}; import json, re, subprocess
    body = json.loads(subprocess.check_output(["git", "show", "41441f8:site/book/q1.json"]))["q1-dist"]["body"]
    code = next(c for c in re.findall(r"```python\n(.*?)```", body, re.S) if "pd.cut" in c)
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()): exec(code, ns)
    s = np.asarray(ns["s"], float)
    fig, a = plt.subplots(1, 3, figsize=(7.6, 3.7), gridspec_kw=dict(width_ratios=[1.5, .55, 1.2], wspace=.32)); fig.subplots_adjust(left=.075, right=.97, top=.68, bottom=.22)
    n, b, p = a[0].hist(s, bins=np.arange(0, 15.5, .5), color=SOFT, rwidth=.9); a[0].axvline(s.mean(), color=HOT, lw=1.8)
    a[0].annotate(f"평균 {s.mean():.1f}일은\n골짜기에 있어요", (s.mean(), n.max() * .97), (s.mean() + .5, n.max() * .97), va="top", color=HOT, fontweight="bold", fontsize=10.5)
    bp = a[1].boxplot(s, widths=.5, patch_artist=True, flierprops=dict(marker="o", ms=3, mec=MUTE)); bp["boxes"][0].set(fc=SOFT, ec=SUB, lw=1); bp["medians"][0].set(color=HOT, lw=2)
    for k in ("whiskers", "caps"): [l.set(color=SUB, lw=1) for l in bp[k]]
    a[1].set_xticks([]); 
    xs = np.sort(s); q5 = (s <= 5).mean(); a[2].plot(xs, np.arange(1, len(xs) + 1) / len(xs) * 100, color=INK, lw=1.8); a[2].plot([5, 5], [0, q5 * 100], color=HOT, lw=1.4); a[2].plot([0, 5], [q5 * 100] * 2, color=HOT, lw=1.4); a[2].plot(5, q5 * 100, "o", color=HOT, ms=6)
    a[2].text(5.6, q5 * 100 - 7, f"5일 안에 {q5:.0%}", color=HOT, fontweight="bold", va="top", fontsize=10.5); a[2].set_yticks([0, 25, 50, 75, 100], ["0", "25", "50", "75", "100%"]); a[2].set_ylim(0, 103)
    for ax in (a[0], a[2]): ax.set_xlim(0, 15.5); ax.set_xticks([0, 5, 10, 15], ["0", "5", "10", "15"])
    for i, t in enumerate(["히스토그램", "상자그림", "누적분포"]): a[i].text([.09, .22, .11][i], 1.1, t, transform=a[i].transAxes, fontweight="bold", va="center", fontsize=11.5); a[i].annotate(str(i + 1), (0.02 if i != 1 else .02, 1.1), xycoords="axes fraction", ha="center", va="center", fontsize=9.5, fontweight="bold", color="white", bbox=dict(boxstyle="circle,pad=0.32", fc=INK, ec="white"))
    head(fig, "봉우리가 두 개라는 건 히스토그램에서만 바로 보여요", "대출 심사에 걸린 날(일) · 같은 10,000건을 세 가지로 그렸어요", "교육용 가상 데이터"); save(fig, "q1-dist-1.png")

def kjoin():
    fig, ax = plt.subplots(figsize=(7.6, 4.5)); fig.subplots_adjust(0, 0, 1, 1); ax.set_xlim(0, 760); ax.set_ylim(450, 0); ax.axis("off")
    def table(x, y, w, name, cols, rows, hl=()):
        ax.text(x, y - 11, name, fontsize=11, fontweight="bold", va="center"); k = w / len(cols); rh = 25
        ax.add_patch(FancyBboxPatch((x, y), w, rh * (len(rows) + 1), boxstyle="round,pad=0,rounding_size=7", fc="white", ec="#cfc5c8", lw=1))
        for i, v in enumerate(cols): ax.text(x + k * i + 12, y + rh / 2, v, fontsize=9.5, color=MUTE, va="center")
        for r, row in enumerate(rows):
            yy = y + rh * (r + 1); ax.plot([x, x + w], [yy, yy], color=GRID, lw=1)
            for i, v in enumerate(row): ax.text(x + k * i + 12, yy + rh / 2, v, fontsize=10.5, va="center", color=HOT if (r, i) in hl else INK, fontweight="bold" if (r, i) in hl else "normal")
        return y + rh * (len(rows) + 1) / 2
    ys = [table(14, 112, 150, "cards · 카드 1장", ["card_id"], [["A"]]), table(14, 200, 150, "txns · 거래 2건", ["card_id", "금액"], [["A", "6만"], ["A", "4만"]]), table(14, 312, 150, "complaints · 민원 2건", ["card_id", "유형"], [["A", "결제오류"], ["A", "앱 오류"]])]
    for y in ys: ax.add_patch(FancyArrowPatch((168, y), (252, 237), connectionstyle="arc3,rad=0", arrowstyle="-|>", mutation_scale=11, color=MUTE, lw=1.1, shrinkA=2, shrinkB=2))
    table(258, 175, 232, "그대로 붙인 결과 · 4행", ["card_id", "금액", "유형"], [["A", "6만", "결제오류"], ["A", "6만", "앱 오류"], ["A", "4만", "결제오류"], ["A", "4만", "앱 오류"]], {(0, 1), (1, 1), (2, 1), (3, 1)})
    badge(ax, 268, 330, 1); ax.text(286, 330, "더하면 20만 원", fontsize=13, fontweight="bold", color=HOT, va="center"); ax.text(286, 351, "실제 이용액 10만 원의 두 배예요", fontsize=10.5, color=SUB, va="center")
    ax.plot([518, 518], [92, 392], color=GRID, lw=1.2)
    badge(ax, 548, 101, 2); ax.text(566, 101, "먼저 카드마다 한 줄로 줄여요", fontsize=11, fontweight="bold", va="center")
    table(540, 146, 205, "거래를 줄인 표", ["card_id", "이용액"], [["A", "10만"]]); table(540, 230, 205, "민원을 줄인 표", ["card_id", "민원 수"], [["A", "2건"]])
    ax.add_patch(FancyArrowPatch((642, 284), (642, 308), arrowstyle="-|>", mutation_scale=11, color=MUTE, lw=1.1)); table(540, 334, 205, "붙인 결과 · 1행", ["card_id", "이용액", "민원 수"], [["A", "10만", "2건"]], {(0, 1)})
    ax.text(12, 410, "붙이기 전과 후에 행 수 · 키 수 · 합계를 비교하면 바로 드러나요", fontsize=10.5, color=SUB, va="center")
    head(fig, "거래 2건과 민원 2건을 그냥 붙이면 4행이 돼요", "카드 A 한 장으로 본 행 증식", "설명용 예시"); save(fig, "q1-kjoin-c.png")

ALL = dict(center=center, monthly=monthly, dist=dist, kjoin=kjoin)
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
