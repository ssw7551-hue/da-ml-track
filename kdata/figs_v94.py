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

def run(sec, key, **ns):
    """v92 교재의 코드 블록을 그대로 실행해서 같은 숫자를 쓴다"""
    import contextlib, io, json, re, subprocess
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    body = json.loads(subprocess.check_output(["git", "show", "41441f8:site/book/q1.json"], cwd=root))[sec]["body"]
    with contextlib.redirect_stdout(io.StringIO()): exec(next(c for c in re.findall(r"^```python\n(.*?)^```", body, re.S | re.M) if key in c), ns)
    return ns

def delay():
    r = run("q1-agg", "late", **T, pd=pd, np=np)["res"]; m, n = r["mean"].values, r["size"].values; k = len(m)
    fig, ax = plt.subplots(figsize=(7.6, 3.9)); fig.subplots_adjust(left=.05, right=.985, top=.76, bottom=.23)
    ax.bar(range(k), m, width=.62, color=[SOFT] * (k - 1) + [HOT]); ax.set_ylim(0, 5); ax.set_yticks([0, 1, 2, 3, 4, 5]); ax.set_xlim(-.6, k - .4)
    for i, v in enumerate(m): ax.text(i, v + .12, f"{v:.2f}점", ha="center", fontweight="bold", fontsize=12, color=HOT if i == k - 1 else INK)
    ax.set_xticks(range(k), [f"{a}\n응답 {b:,}건" for a, b in zip(r.index.astype(str), n)])
    badge(ax, -.42, m[0] + .3, 1); badge(ax, k - 1.42, m[-1] + .3, 2); badge(ax, k - 1.45, -.88, 3)
    head(fig, "처리가 늦어질수록 민원 만족도가 계단처럼 내려가요", "처리기한보다 늦은 날수별 평균 만족도(1~5점) · 설문에 답한 민원만"); save(fig, "q1-kcard-delay.png")

def missing():
    q = T["complaints"].drop_duplicates("complaint_id"); a = q.groupby("status").resolved_at.apply(lambda s: s.isna().mean()); late = (q.resolved_at - q.due_at).dt.total_seconds() / 86400
    b = q.assign(band=pd.cut(late, [-60, 0, 5, 60], labels=["기한 안", "1~5일 늦음", "6일 이상 늦음"])).groupby("band", observed=True).satisfaction.apply(lambda s: s.notna().mean()); print(a, b)
    fig, ax = plt.subplots(1, 2, figsize=(7.6, 3.6), gridspec_kw=dict(wspace=.16)); fig.subplots_adjust(left=.02, right=.98, top=.66, bottom=.17)
    for i, (x, s, t, hot) in enumerate([(ax[0], a, "완료일이 비어 있는 비율", list(a.index).index("처리중")), (ax[1], b, "설문에 답한 비율", len(b) - 1)]):
        x.bar(range(len(s)), s.values, width=.58, color=[HOT if j == hot else SOFT for j in range(len(s))]); x.set_xticks(range(len(s)), s.index); x.set_yticks([]); x.set_ylim(0, 1.12 if i == 0 else s.max() * 1.18); x.set_xlim(-.6, len(s) - .4)
        for j, v in enumerate(s.values): x.text(j, v + x.get_ylim()[1] * .02, f"{v:.1%}" if v < .995 else "100%", ha="center", fontweight="bold", fontsize=12, color=HOT if j == hot else INK)
        x.annotate(str(i + 1), (.03, 1.12), xycoords="axes fraction", ha="center", va="center", fontsize=9.5, fontweight="bold", color="white", bbox=dict(boxstyle="circle,pad=0.32", fc=INK, ec="white"))
        x.text(.085, 1.12, t, transform=x.transAxes, fontweight="bold", va="center", fontsize=11.5)
    head(fig, "빈칸에는 이유가 있어요", "왼쪽은 민원 상태별, 오른쪽은 처리가 늦은 정도별"); save(fig, "q1-kcard-missing.png")

def corr():
    r = np.random.default_rng(1); a, b = r.normal(size=30), r.normal(size=30); d = run("q1-corr", "default_rng(21)")["d"]
    g = np.random.default_rng(5); cx = np.linspace(-3, 3, 70); cy = cx ** 2 + g.normal(0, .9, 70); x = np.random.default_rng(0).normal(size=260); y = .8 * x + np.random.default_rng(3).normal(scale=.6, size=260); c = lambda u, v: np.corrcoef(u, v)[0, 1]; top = x > .8
    fig, A = plt.subplots(2, 2, figsize=(7.6, 6.1), gridspec_kw=dict(wspace=.1, hspace=.42)); fig.subplots_adjust(left=.02, right=.98, top=.8, bottom=.07); A = A.ravel()
    S = lambda ax, u, v, col=SOFT, z=2, s=22: ax.scatter(u, v, s=s, color=col, edgecolor="white", lw=.4, zorder=z)
    S(A[0], a, b, "#b9adb0"); S(A[0], [10], [10], HOT, 3, 60); S(A[1], d.visits[1:], d.spend[1:], "#b9adb0"); S(A[1], d.visits[:1], d.spend[:1], HOT, 3, 60); S(A[2], cx, cy, HOT); S(A[3], x[~top], y[~top], SOFT); S(A[3], x[top], y[top], HOT)
    L = [("점 하나가 관계를 만들었어요", f"전체 r = {c(np.append(a, 10), np.append(b, 10)):.2f}\n빼면 r = {c(a, b):.2f}".replace("-", "−"), .04, .93), ("점 하나가 관계를 깎았어요", f"전체 r = {c(d.visits, d.spend):.2f}\n빼면 r = {c(d.visits[1:], d.spend[1:]):.2f}", .96, .93),
         ("곡선 관계는 r이 못 잡아요", f"r = {c(cx, cy):.2f}".replace("-0.00", "0.00"), .5, .93), ("일부만 보면 r이 줄어요", f"전체 r = {c(x, y):.2f}\n버건디만 r = {c(x[top], y[top]):.2f}", .04, .93)]
    for i, (ax, (t, n, tx, ty)) in enumerate(zip(A, L)):
        ax.set_xticks([]); ax.set_yticks([]); ax.grid(False); [s.set(visible=True, color=GRID) for s in ax.spines.values()]; ax.margins(.09)
        ax.annotate(str(i + 1), (.03, 1.09), xycoords="axes fraction", ha="center", va="center", fontsize=9.5, fontweight="bold", color="white", bbox=dict(boxstyle="circle,pad=0.32", fc=INK, ec="white"))
        ax.text(.08, 1.09, t, transform=ax.transAxes, fontweight="bold", va="center", fontsize=11.5); ax.text(tx, ty, n, transform=ax.transAxes, va="top", ha={.04: "left", .5: "center", .96: "right"}[tx], fontsize=10.5, color=SUB, linespacing=1.5)
    head(fig, "상관계수만 보면 놓치는 네 장면", "점 하나가 데이터 한 줄 · r은 피어슨 상관계수", "교육용 가상 데이터"); save(fig, "q1-corr-1.png")

def window():
    fig, ax = plt.subplots(figsize=(7.6, 4.3)); fig.subplots_adjust(0, 0, 1, 1); ax.set_xlim(0, 760); ax.set_ylim(430, 0); ax.axis("off"); X = lambda d: 232 + (d - 1) * 51
    for d in range(1, 11): ax.text(X(d) + 22, 92, f"{d}일", ha="center", va="center", fontsize=10, color=MUTE if d != 8 else HOT)
    R = [("누적합", "처음부터 지금까지", range(1, 11), "9줄"), ("ROWS · 최근 7줄", "줄 수로 세요", range(3, 11), "7줄인데 8일 동안이에요"), ("RANGE · 최근 7일", "날짜로 세요", range(4, 11), "딱 7일이에요 (6줄)")]
    for i, (a, b, inn, note) in enumerate(R):
        y = 112 + i * 98; badge(ax, 24, y + 14, i + 1); ax.text(44, y + 14, a, fontsize=12, fontweight="bold", va="center"); ax.text(44, y + 35, b, fontsize=10, color=SUB, va="center")
        for d in range(1, 11):
            if d == 8: ax.add_patch(FancyBboxPatch((X(d), y), 44, 42, boxstyle="round,pad=0,rounding_size=6", fc="white", ec="#cfc5c8", lw=1, ls=(0, (3, 3)))); ax.text(X(d) + 22, y + 21, "없음", ha="center", va="center", fontsize=9, color=MUTE); continue
            fc, tc = (HOT, "white") if d == 10 else ("#ecc9cf", INK) if d in inn else ("#f3eff0", MUTE)
            ax.add_patch(FancyBboxPatch((X(d), y), 44, 42, boxstyle="round,pad=0,rounding_size=6", fc=fc, ec="none")); ax.text(X(d) + 22, y + 21, "지금" if d == 10 else str(d), ha="center", va="center", fontsize=10.5, color=tc, fontweight="bold" if d == 10 else "normal")
        l, r = X(min(inn)), X(10) + 44; ax.plot([l, l, r, r], [y + 49, y + 54, y + 54, y + 49], color=SUB, lw=1); ax.text((l + r) / 2, y + 67, note, ha="center", va="center", fontsize=10.5, color=HOT if i == 1 else SUB, fontweight="bold" if i == 1 else "normal")
    head(fig, "빠진 날이 있으면 '최근 7줄'은 7일이 아니에요", "10일 줄을 계산할 때 들어가는 칸(분홍) · 8일은 거래가 없어 줄이 없어요", "설명용 예시"); save(fig, "q1-window-c.png")

def funnel():
    from kdata import make_app_events
    e = make_app_events(seed=2026); st = ["screen_view", "card_detail_view", "apply_start", "identity_verify", "apply_submit"]; u = e.groupby(["device_category", "event_name"]).user_pseudo_id.nunique().unstack()[st]; s = u.div(u["screen_view"], axis=0) * 100
    m, w = s.loc["mobile"].values, s.loc["desktop"].values; print(m, w)
    fig, ax = plt.subplots(figsize=(7.6, 4.1)); fig.subplots_adjust(left=.02, right=.98, top=.74, bottom=.16)
    for k, (v, c) in enumerate([(m, HOT), (w, "#b9adb0")]):
        ax.bar(np.arange(5) + (k - .5) * .4, v, width=.37, color=c)
        for i, x in enumerate(v): ax.text(i + (k - .5) * .4, x + 1.8, f"{x:.1f}%" if i else "100%", ha="center", fontweight="bold", fontsize=11, color=HOT if k == 0 else SUB)
    ax.set_xlim(-.5, 4.5); ax.set_ylim(0, 112); ax.set_yticks([]); ax.grid(False); ax.set_xticks(range(5), ["방문", "카드 상세", "신청 시작", "본인인증", "신청 완료"])
    ax.text(3.3, 96, "■ 앱(모바일)", color=HOT, fontweight="bold", fontsize=11.5); ax.text(3.3, 86, "■ 웹(PC)", color="#8b8083", fontweight="bold", fontsize=11.5)
    for i in (1, 2, 3): badge(ax, i, m[i] + 15, i)
    head(fig, "앱과 웹은 카드 상세와 본인인증에서 차이가 벌어져요", "방문한 사람을 100%로 놓고 각 단계까지 온 비율", "카드사 앱 로그 · 교육용 가상 데이터"); save(fig, "q1-kapp-funnel.png")

def heat(ax, V, vmax, fmt, box, fs):
    for (i, j), v in np.ndenumerate(V):
        if v == v: ax.add_patch(FancyBboxPatch((j - .46, i - .43), .92, .86, boxstyle="round,pad=0,rounding_size=.08", mutation_aspect=1, fc=CMAP(min(v / vmax, 1) * .8), ec="none")); ax.text(j, i, fmt(v), ha="center", va="center", fontsize=fs, color="white" if v / vmax > .68 else INK)
    for i, j in box: ax.add_patch(FancyBboxPatch((j - .46, i - .43), .92, .86, boxstyle="round,pad=0,rounding_size=.08", fc="none", ec=INK, lw=1.9, zorder=5))
    ax.set_xlim(-.5, V.shape[1] - .5); ax.set_ylim(V.shape[0] - .5, -.5); ax.grid(False); ax.xaxis.tick_top(); ax.spines["bottom"].set_visible(False)

def kcohort():
    c = T["cards"]; new = c[c.issue_date >= "2023-09-01"]; new = new.assign(co=new.issue_date.dt.to_period("M")); size = new.groupby("co").card_id.nunique()
    a = txns[txns.txn_type == "승인"].merge(new[["card_id", "co"]], on="card_id"); a["k"] = (a.approved_at.dt.to_period("M") - a.co).apply(lambda x: x.n)
    p = a.groupby(["co", "k"]).card_id.nunique().unstack().div(size, axis=0).loc["2023-09":"2025-02", list(range(7))]; N = pd.Period("2024-11", "M")
    box = [(i, (N - x).n) for i, x in enumerate(p.index) if 0 <= (N - x).n <= 6]; print(p[0].min(), p[0].max())
    fig, ax = plt.subplots(figsize=(7.6, 7.2)); fig.subplots_adjust(left=.185, right=.985, top=.845, bottom=.05); heat(ax, p.values, .75, lambda v: f"{v:.0%}", box, 10)
    ax.set_xticks(range(7), [f"{k}개월" for k in range(7)]); ax.set_yticks(range(len(p)), [f"{x.year}.{x.month:02d}  {size[x]}장" for x in p.index], fontsize=9.5)
    badge(ax, -.4, -.5, 1); badge(ax, 1.6, -.5, 2); badge(ax, 6.42, box[0][0] - .42, 3)
    head(fig, "발급하고 두 달이 지나면 열에 하나쯤만 써요", "그 달에 한 번이라도 쓴 카드 비율 · 줄은 발급 월과 카드 수 · 테두리는 모두 2024년 11월"); save(fig, "q1-kcard-cohort.png")

def cohort1():
    r = run("q1-cohort", "default_rng(4)")["ret"]; V = r.drop(columns="규모").values.astype(float)[:, :5]; P = pd.period_range("2026-01", "2026-06", freq="M"); box = [(i, 3 - i) for i in range(4)]
    fig, ax = plt.subplots(figsize=(7.6, 4.3)); fig.subplots_adjust(left=.2, right=.985, top=.74, bottom=.09); heat(ax, V, .5, lambda v: f"{v:.2f}", box, 11.5)
    for i, j in np.argwhere(np.isnan(V)): ax.text(j, i, "아직 몰라요" if (i, j) == (5, 0) else "", ha="center", va="center", fontsize=9.5, color=MUTE)
    ax.set_xticks(range(5), [f"{k}개월째" for k in range(1, 6)]); ax.set_yticks(range(6), [f"{p.month}월 가입  {n:,}명" for p, n in zip(P, r["규모"])]); ax.get_yticklabels()[3].set(color=HOT, fontweight="bold")
    badge(ax, -.42, -.52, 1); badge(ax, 3.42, -.4, 2); badge(ax, -.42, 2.62, 3)
    head(fig, "테두리 친 칸은 모두 5월이라 함께 튀었어요", "가입한 달별로 다시 온 비율 · 왼쪽은 가입한 달과 사람 수", "교육용 가상 데이터"); save(fig, "q1-cohort-1.png")

def spread():
    D = [("450이 없을 때", 6.1, 7), ("450이 들어온 뒤", 152, 9)]
    fig, ax = plt.subplots(figsize=(7.6, 3.7)); fig.subplots_adjust(left=.03, right=.97, top=.76, bottom=.12); ax.axis("off"); ax.set_xlim(-52, 180); ax.set_ylim(4.9, -.7)
    for i, (t, sd, q) in enumerate(D):
        y = i * 2.6; badge(ax, -49, y + .5, i + 1); ax.text(-44, y + .5, t, fontweight="bold", va="center", fontsize=11.5)
        for k, (n, v, c) in enumerate([("표준편차", sd, HOT if i else "#c99aa3"), ("IQR", q, "#b9adb0")]): ax.barh(y + k, v, height=.72, color=c, left=20); ax.text(18, y + k, n, ha="right", va="center", fontsize=10.5, color=SUB); ax.text(22 + v, y + k, f"{v:g}", va="center", fontweight="bold", fontsize=12, color=HOT if i and not k else INK)
    head(fig, "값 하나가 표준편차를 25배로 늘렸어요", "같은 데이터에 450을 넣기 전과 뒤 · 막대가 길수록 넓게 흩어진 것", "설명용 예시"); save(fig, "q1-spread-1.png")

def outlier():
    ns = run("q1-outlier", "default_rng(8)"); d = ns["d"]; x = d.amount.values; z = np.abs((x - x.mean()) / x.std(ddof=1)) > 3; med = np.median(x); rz = np.abs(.6745 * (x - med) / np.median(np.abs(x - med))) > 3.5
    iq = lambda v: (lambda a, b: (v < a - 1.5 * (b - a)) | (v > b + 1.5 * (b - a)))(*np.percentile(v, [25, 75])); R = [("Z-score", z), ("로버스트 z", rz), ("IQR", iq(x)), ("로그 IQR", iq(np.log(x)))]; print([(a, int(b.sum())) for a, b in R])
    fig, ax = plt.subplots(figsize=(7.6, 4.2)); fig.subplots_adjust(left=.155, right=.9, top=.76, bottom=.15); g = np.random.default_rng(1).uniform(-.2, .2, len(x))
    for i, (n, m) in enumerate(R): ax.scatter(x[~m], i + g[~m], s=14, color=SOFT, lw=0); ax.scatter(x[m], i + g[m] * .5, s=42, color=HOT, edgecolor="white", lw=.7, zorder=3); ax.text(1.03, i, f"{m.sum()}건", transform=ax.get_yaxis_transform(), va="center", fontweight="bold", fontsize=13, color=HOT)
    ax.set_xscale("log"); ax.set_ylim(3.6, -.6); ax.set_yticks(range(4), [n for n, _ in R], fontsize=11.5, color=INK); ax.set_xticks([.1, 1, 10, 100, 1000], ["100원", "1천 원", "1만 원", "10만 원", "100만 원"]); ax.minorticks_off(); ax.grid(False); ax.grid(True, axis="x", color=GRID)
    badge(ax, 1000, -.42, 1); badge(ax, .1, 2.6, 2); badge(ax, 100, 1.58, 3)
    head(fig, "같은 200건인데 규칙마다 잡는 개수가 달라요", "점 하나가 승인 한 건(가로는 로그 눈금) · 버건디가 이상치로 잡힌 결제", "교육용 가상 데이터"); save(fig, "q1-outlier-1.png")

def bias():
    fig, ax = plt.subplots(figsize=(7.6, 4)); fig.subplots_adjust(left=.03, right=.97, top=.77, bottom=.13); t = run("q1-bias", "default_rng(3)"); m1, m2, low, tr = (t[k] for k in ("m1", "m2", "low", "treat"))
    a = (m1[tr].mean(), m2[tr].mean()); c = low & ~tr; b = (m1[c].mean(), m2[c].mean()); print(a, b)
    ax.plot([0, 1], b, color=MUTE, lw=2.6, marker="o", ms=8, mec="white"); ax.plot([0, 1], a, color=HOT, lw=2.6, marker="o", ms=8, mec="white"); ax.set_xlim(-.42, 1.62); ax.set_ylim(72, 93); ax.set_yticks([75, 80, 85, 90], [""] * 4); ax.set_xticks([0, 1], ["1월 성과", "2월 성과"])
    ax.text(0, 73.6, f"두 그룹 모두 약 {a[0]:.0f}점에서 시작", ha="center", color=SUB, fontsize=10.5); ax.text(1.04, a[1] + .9, f"코칭 {a[1]:.1f}  (+{a[1] - a[0]:.1f})", color=HOT, fontweight="bold", va="center", fontsize=12); ax.text(1.04, b[1] - 1.1, f"코칭 없음 {b[1]:.1f}  (+{b[1] - b[0]:.1f})", color=SUB, fontweight="bold", va="center", fontsize=12)
    badge(ax, .62, np.interp(.62, [0, 1], b) - 1.6, 1); badge(ax, .5, np.interp(.5, [0, 1], a) + 1.6, 2); badge(ax, 1.09, (a[1] + b[1]) / 2, 3); ax.text(1.14, (a[1] + b[1]) / 2, f"코칭의 몫 약 {(a[1] - a[0]) - (b[1] - b[0]):.1f}점", va="center", fontsize=10.5)
    head(fig, "코칭을 안 받은 곳도 거의 같이 올랐어요", "1월 하위 10% 영업점의 평균 성과(점)", "교육용 가상 데이터"); save(fig, "q1-bias-1.png")

def metric():
    V = [("활성 카드 수", .0187, 1), ("카드당 건수", .0069, 1), ("건단가", .0524, 2), ("전체 변화", .0780, 3)]; fig, ax = plt.subplots(figsize=(7.6, 3.7)); fig.subplots_adjust(left=.19, right=.95, top=.76, bottom=.08); L = 0
    for i, (n, v, b) in enumerate(V):
        l = L if i < 3 else 0; ax.barh(i, v, left=l, height=.6, color=[SOFT, SOFT, HOT, "#6f6468"][i]); ax.text(l + v + .001, i, f"+{v:.4f}", va="center", fontweight="bold", fontsize=12, color=HOT if i == 2 else INK); L += v if i < 3 else 0
        if i < 3: ax.plot([L, L], [i + .3, i + .7], color=MUTE, lw=1)
    for y, b in [(0, 1), (2, 2), (3, 3)]: ax.annotate(str(b), (-.215, y), xycoords=("axes fraction", "data"), ha="center", va="center", fontsize=9.5, fontweight="bold", color="white", annotation_clip=False, bbox=dict(boxstyle="circle,pad=0.32", fc=INK, ec="white"))
    ax.set_ylim(3.5, -.5); ax.set_xlim(0, .09); ax.set_yticks(range(4), [v[0] for v in V], fontsize=11.5, color=INK); ax.set_xticks([]); ax.grid(False); ax.spines["bottom"].set_visible(False)
    head(fig, "이용액이 늘어난 몫의 3분의 2는 건단가예요", "2025년 6월에서 7월로 바뀐 크기(로그 변화) · 세 몫을 더하면 전체와 같아요"); save(fig, "q1-metric-1.png")

def simpson():
    A, B = [(81, 87), (192, 263), (273, 350)], [(234, 270), (55, 80), (289, 350)]; f = lambda R: [a / b * 100 for a, b in R]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.6, 4.1), gridspec_kw=dict(width_ratios=[1.45, 1], wspace=.12)); fig.subplots_adjust(left=.03, right=.98, top=.66, bottom=.12)
    for i, (a, b) in enumerate(zip(f(A), f(B))):
        ax.plot([i, i], [a, b], color=GRID, lw=9, solid_capstyle="round", zorder=1); up = a > b
        for v, c, n in [(a, HOT, "A"), (b, MUTE, "B")]: ax.scatter(i, v, s=150, color=c, zorder=3); hi = v == max(a, b); ax.text(i, v + (3.4 if hi else -3.4), f"{n} {v:.0f}%", ha="center", va="center", fontweight="bold", color=c if c == HOT else SUB, fontsize=11.5)
    ax.axvspan(1.5, 2.5, color="#fbeef0", lw=0, zorder=0); ax.set_xlim(-.5, 2.5); ax.set_ylim(60, 102); ax.set_yticks([]); ax.set_xticks(range(3), ["작은 결석", "큰 결석", "전체"]); ax.get_xticklabels()[2].set(fontweight="bold", color=INK)
    for i, (n, L) in enumerate([("A", 263 / 350), ("B", 80 / 350)]):
        bx.barh(i, L, color=HOT if i == 0 else "#8b8083", height=.5); bx.barh(i, 1 - L, left=L, color="#ecc9cf" if i == 0 else SOFT, height=.5); bx.text(L / 2, i, f"큰 결석\n{L:.0%}", ha="center", va="center", color="white", fontweight="bold", fontsize=10); bx.text(L + (1 - L) / 2, i, f"작은 결석\n{1 - L:.0%}", ha="center", va="center", fontsize=10); bx.text(0, i - .37, f"치료 {n}", fontweight="bold", fontsize=10.5, color=HOT if i == 0 else SUB)
    bx.set_ylim(1.45, -.65); bx.set_xlim(0, 1); bx.axis("off")
    for x, n, t, k in [(ax, 1, "성공률", .025), (bx, 2, "맡은 환자의 구성", .035)]: x.annotate(str(n), (k, 1.12), xycoords="axes fraction", ha="center", va="center", fontsize=9.5, fontweight="bold", color="white", bbox=dict(boxstyle="circle,pad=0.32", fc=INK, ec="white")); x.text(k * 2.6, 1.12, t, transform=x.transAxes, fontweight="bold", va="center", fontsize=11.5)
    head(fig, "부분에서는 A가 이기는데 전체에서는 B가 이겨요", "신장 결석 치료 A와 B의 성공률 · A는 어려운 큰 결석을 훨씬 많이 맡았어요", "1986년 신장 결석 치료 비교 연구"); save(fig, "q1-simpson-1.png")

ALL = dict(center=center, monthly=monthly, dist=dist, kjoin=kjoin, delay=delay, missing=missing, corr=corr, window=window, funnel=funnel, kcohort=kcohort, cohort1=cohort1, spread=spread, outlier=outlier, bias=bias, metric=metric, simpson=simpson)
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
