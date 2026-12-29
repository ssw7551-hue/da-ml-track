"""필기 대비 3권(통계 필기) 그림. 실행: FONT_DIR=<Pretendard otf 폴더> python kdata/figs_exam_stat.py [이름 …]  → site/exam/img/
곡선과 숫자는 본문의 예제 값으로 여기서 직접 계산한다."""
import sys
import numpy as np
from scipy import stats as st
from figs_exam_cs import *
D = {}
def reg(n):
    def d(f): D[n] = lambda: f(n); return f
    return d
def T(a, x, y, t, c=INK, fs=11, b=1, ha="center", va="center", **k): a.text(x, y, t, color=c, fontsize=fs, fontweight="bold" if b else "normal", ha=ha, va=va, **k)
def axes(h=3.9, n=1, l=.06, r=.97, t=None, b=None, y=False, **k):
    """제목 자리 0.95인치, 아래 0.62인치를 비운 좌표축"""
    fig, a = plt.subplots(1, n, figsize=(7.6, h), **k); fig.subplots_adjust(left=l, right=r, top=t or 1 - .95 / h, bottom=b or .62 / h, wspace=.14)
    for q in np.ravel(a):
        q.spines["bottom"].set_visible(True)
        if not y: q.set_yticks([]); q.grid(False)
    return fig, a
def dash(a, x, y0, y1, c=INK, lw=1.2): a.plot([x, x], [y0, y1], color=c, lw=lw, ls=(0, (4, 3)), zorder=2)

@reg("f-joint-1")
def f(n):
    P = np.array([[4, 3, 1], [2, 5, 5]]); fig, a = blank(3.95); X, Y = [2.35, 3.45, 4.55], [2.05, 1.45]
    for j, x in enumerate(X): T(a, x, 2.62, f"X = {j + 1}", SUB)
    for i, y in enumerate(Y):
        T(a, 1.05, y, ["앱 안 씀 (Y = 0)", "앱 씀 (Y = 1)"][i], SUB)
        for j, x in enumerate(X): cell(a, x, y, f"{P[i, j]}/20", 1.06, .56, fc="white", fs=13)
        cell(a, 6.2, y, f"{P[i].sum()}/20", 1.06, .56, fc=SOFT, ec="white", fs=13)
    for j, x in enumerate(X): cell(a, x, .7, f"{P[:, j].sum()}/20", 1.06, .5, fc=BG, ec="white", c=HOT, fs=13)
    arr(a, (5.12, 1.75), (5.62, 1.75), SUB); arr(a, (3.45, 1.15), (3.45, .97), HOT, s=0); T(a, 6.2, 2.62, "가로 합", SUB); T(a, 1.05, .7, "세로 합", HOT)
    for i, (x, y) in enumerate(((1.62, 2.62), (1.62, .7), (5.52, 2.62))): badge(a, x, y, i + 1)
    head(fig, "가로와 세로로 더하면 한쪽만 남아요", "가입한 상품 수 X와 앱 사용 여부 Y의 결합확률", IDEA); out(fig, n)

@reg("f-joint-2")
def f(n):
    fig, a = blank(3.6); w0, w1 = 2.6, 3.9; H = .62; x0 = .5; y0 = .75
    for x, w, m, c, t in ((x0, w0, 1.625, SOFT, "앱 안 씀 40%"), (x0 + w0, w1, 2.25, "#e3b9c0", "앱 씀 60%")): a.add_patch(Rectangle((x, y0), w - .03, m * H, fc=c)); T(a, x + w / 2, y0 + m * H / 2, f"평균 {m}", INK, 13); T(a, x + w / 2, y0 - .2, t, SUB)
    a.plot([x0 - .15, x0 + w0 + w1 + .1], [y0 + 2 * H] * 2, color=HOT, lw=2, ls=(0, (4, 3))); T(a, x0 + 1.2, y0 + 2 * H + .2, "전체 평균 2", HOT, 12)
    badge(a, x0 + .25, y0 + .25, 1); badge(a, x0 + w0 + .25, y0 + .25, 2); badge(a, x0 + .25, y0 + 2 * H + .2, 3)
    head(fig, "집단 평균을 비율대로 섞으면 전체 평균이에요", "가로는 집단의 비율, 세로는 평균 가입 상품 수", IDEA); out(fig, n)

@reg("f-dist-1")
def f(n):
    fig, A = axes(3.8, 2, sharey=True); x = np.arange(0, 10)
    for a, m, k in zip(A, (6, 100), (1, 2)):
        a.bar(x, st.binom.pmf(x, m, 3 / m), color="#e3b9c0", width=.7); a.plot(x, st.poisson.pmf(x, 3), "o", color=INK, ms=5.5); a.set_xticks(x); a.set_ylim(0, .37); badge(a, 5.1, .335, k); T(a, 5.75, .335, f"n = {m}, p = {3 / m:g}", INK, 12, ha="left")
    T(A[0], 6.6, .2, "막대: 이항\n검은 점: 포아송", SUB, 10.5, 0, linespacing=1.6); A[0].set_xlabel("성공 횟수"); A[1].set_xlabel("성공 횟수"); head(fig, "n이 커지면 이항이 포아송과 겹쳐요", "두 그림 모두 평균은 np = 3 · 막대 높이는 확률", IDEA); out(fig, n)

@reg("f-dist-2")
def f(n):
    fig, a = blank(3.9); W = dict(w=2.0, h=.62)
    def b(x, y, t, s, hot=0, w=2.1): a.add_patch(FancyBboxPatch((x - w / 2, y - .32), w, .64, boxstyle="round,pad=0,rounding_size=.08", fc=HOT if hot else "white", ec=HOT if hot else MUTE, lw=1.2)); T(a, x, y + .11, t, "white" if hot else INK, 12); T(a, x, y - .14, s, "white" if hot else SUB, 9.6, 0)
    b(1.2, 1.75, "표준정규 Z", "평균 0, 분산 1", 1); b(3.75, 1.75, "카이제곱 χ²(k)", "Z²을 k개 더하기"); b(6.4, 2.6, "t(k)", "Z ÷ √(χ²(k)/k)"); b(6.4, .9, "F(k, m)", "(χ²(k)/k) ÷ (χ²(m)/m)", w=2.2)
    arr(a, (2.27, 1.75), (2.68, 1.75)); arr(a, (4.82, 1.9), (5.3, 2.45)); arr(a, (4.82, 1.6), (5.26, 1.05)); a.plot([1.2, 1.2, 5.0], [2.08, 2.75, 2.75], color=INK, lw=1.4); arr(a, (4.9, 2.75), (5.33, 2.75)); arr(a, (6.4, 2.26), (6.4, 1.24), HOT); T(a, 5.55, 1.75, "제곱하면\nF(1, k)", HOT, 10)
    badge(a, 2.62, 2.14, 1); badge(a, 5.2, 2.98, 2); badge(a, 5.2, .55, 3); head(fig, "카이제곱, t, F는 모두 정규분포에서 나왔어요", "나눌 때는 위와 아래가 서로 독립이어야 해요", None); out(fig, n)

@reg("f-order-1")
def f(n):
    fig, a = blank(3.3); L = lambda v: .5 + v * .64; a.plot([L(0), L(10)], [1.35] * 2, color=INK, lw=2)
    for v in (0, 10): a.plot([L(v)] * 2, [1.2, 1.5], color=INK, lw=2)
    T(a, L(0), 1.0, "0", SUB); T(a, L(10), 1.0, "θ = 10", SUB)
    for r in range(1, 5): v = r * 2; a.plot(L(v), 1.35, "o", ms=15, color=HOT if r == 4 else SOFT, mec=HOT if r == 4 else MUTE, zorder=4); T(a, L(v), 1.0, f"{v}", HOT if r == 4 else SUB); T(a, L(v), 1.68, ["가장 작은 값", "두 번째", "세 번째", "가장 큰 값"][r - 1], HOT if r == 4 else SUB, 10)
    for i in range(5): a.annotate("", (L(2 * i) + .12, .72), (L(2 * i + 2) - .12, .72), arrowprops=dict(arrowstyle="<->", color=MUTE, lw=1))
    arr(a, (L(8) + .15, 2.08), (L(10), 1.56), HOT, rad=-.35); T(a, L(9) + .1, 2.32, "× 5/4", HOT, 12); badge(a, L(1), .46, 1); T(a, L(1) + .22, .46, "다섯 조각의 길이가 평균적으로 같아요", SUB, 10.5, 0, "left"); badge(a, L(8), 1.94, 2); badge(a, L(9) - .42, 2.32, 3)
    head(fig, "가장 큰 값도 끝점에는 조금 못 미쳐요", "0과 10 사이에서 네 개를 뽑았을 때 순서별 평균 위치", IDEA); out(fig, n)

@reg("f-order-2")
def f(n):
    fig, a = axes(3.7); x = np.linspace(0, 10, 500)
    for m, c in ((2, MUTE), (5, "#c0717f"), (20, HOT)): y = m * x ** (m - 1) / 10 ** m; a.plot(x, y, color=c, lw=2.4); a.fill_between(x, y, color=c, alpha=.08)
    T(a, 3.4, .2, "n = 2", SUB, 12); badge(a, 2.75, .2, 1); T(a, 7.1, .33, "n = 5", "#c0717f", 12); T(a, 8.55, 1.35, "n = 20", HOT, 12); badge(a, 7.85, 1.35, 2); dash(a, 10, 0, 2.1)
    a.set_xlim(0, 10.3); a.set_ylim(0, 2.15); a.set_xticks([0, 2, 4, 6, 8, 10]); a.set_xlabel("표본의 최댓값"); head(fig, "표본이 많을수록 최댓값이 끝점 10에 몰려요", "0과 10 사이 균등분포에서 n개를 뽑았을 때 최댓값의 밀도", IDEA); out(fig, n)

@reg("f-limit-1")
def f(n):
    fig, A = axes(3.6, 3, sharex=True); x = np.linspace(0.001, 4, 400)
    for a, m, t in zip(A, (1, 5, 30), ("원래 자료", "5개씩 평균", "30개씩 평균")): y = st.gamma.pdf(x, m, scale=1 / m); a.fill_between(x, y, color=HOT if m == 30 else SOFT, alpha=.85); a.set_ylim(0, y.max() * 1.32); dash(a, 1, 0, y.max() * 1.08); badge(a, 1.75, y.max() * 1.2, (1, 5, 30).index(m) + 1); T(a, 2.05, y.max() * 1.2, t, INK, 11.5, ha="left"); a.set_xticks([0, 1, 2, 3, 4]); a.set_xlim(0, 4)
    A[1].set_xlabel("점선이 모평균 1이에요"); head(fig, "치우친 자료도 평균을 내면 종 모양이 돼요", "평균이 1인 지수분포와, 거기서 뽑은 표본평균의 분포(그림마다 세로 눈금이 달라요)", IDEA); out(fig, n)

@reg("f-limit-2")
def f(n):
    fig, a = axes(4.1, l=.09); g = lambda x: 1 / x; m, s = 1.0, .13; x = np.linspace(.45, 2.1, 300); a.plot(x, g(x), color=INK, lw=2.4); t = np.linspace(.62, 1.5, 9); a.plot(t, 1 - (t - 1), color=HOT, lw=1.8, ls=(0, (5, 3)))
    a.set_xlim(.4, 2.1); a.set_ylim(0, 2.1); u = np.linspace(m - 3 * s, m + 3 * s, 200); k = .32 * np.exp(-((u - m) / s) ** 2 / 2); a.fill_between(u, k, color=SOFT); v = np.linspace(1 - 3 * s, 1 + 3 * s, 200); a.fill_betweenx(v, .4, .4 + .26 * np.exp(-((v - 1) / s) ** 2 / 2), color="#e3b9c0")
    a.plot([m, m], [0, 1], color=MUTE, lw=1, ls=":"); a.plot([.4, m], [1, 1], color=MUTE, lw=1, ls=":"); a.plot(m, 1, "o", color=HOT, ms=8, zorder=5); badge(a, 1.42, .16, 1); T(a, 1.48, .16, "표본평균이 흔들리는 폭", SUB, 10.5, ha="left"); badge(a, 1.2, 1.12, 2); T(a, 1.26, 1.12, "접선: 기울기 g′(μ) = −1", HOT, 10.5, ha="left"); badge(a, .47, .5, 3); T(a, .53, .5, "변환한 값의 폭", HOT, 10.5, ha="left"); T(a, 1.8, .7, "g(x) = 1/x", INK, 12)
    a.set_xticks([.5, 1, 1.5, 2]); a.set_yticks([0, .5, 1, 1.5, 2]); a.set_xlabel("표본평균"); head(fig, "참값 근처에서는 곡선을 직선으로 봐도 돼요", "참값이 1일 때, 표본평균과 그 역수의 흔들림", IDEA); out(fig, n)

@reg("g-mle-1")
def f(n):
    x = np.linspace(.05, .8, 400); l = 3 * np.log(x) - 12 * x; m = 3 * np.log(.25) - 3; fig, a = axes(3.8, l=.09); a.plot(x, l, color=INK, lw=2.4); a.plot([.13, .37], [m, m], color=HOT, lw=2); a.plot(.25, m, "o", color=HOT, ms=9, zorder=5); a.set_ylim(-12.5, -5.8); a.set_xlim(.03, .82); dash(a, .25, -12.5, m, HOT)
    badge(a, .56, -8.0, 1); T(a, .58, -8.0, "로그우도 곡선", SUB, 10.8, ha="left"); badge(a, .275, -11.7, 2); T(a, .295, -11.7, "꼭대기는 λ = 0.25", HOT, 11.5, ha="left"); badge(a, .4, m + .05, 3); T(a, .42, m + .05, "기울기가 0", HOT, 10.8, ha="left"); a.set_xticks([.1, .25, .4, .6, .8]); a.set_yticks([-12, -10, -8, -6]); a.grid(axis="y", color=GRID); a.set_xlabel("모수 λ")
    head(fig, "자료를 가장 잘 설명하는 λ는 꼭대기예요", "기다린 시간 2, 3, 7분의 로그우도 3 ln λ − 12λ", IDEA); out(fig, n)

@reg("g-mle-2")
def f(n):
    fig, a = axes(3.7); x = np.linspace(10, 20, 300); a.plot(x, 1e3 / x ** 3, color=INK, lw=2.4); a.plot([1, 10], [0, 0], color=INK, lw=3.4, zorder=4); dash(a, 10, 0, 1, HOT, 1.6); a.plot(10, 1, "o", color=HOT, ms=10, zorder=5); a.plot([3, 5, 10], [0, 0, 0], "o", color=SOFT, mec=INK, ms=11, zorder=6, clip_on=False)
    a.set_xlim(1, 20); a.set_ylim(-.06, 1.2); badge(a, 5.0, .3, 1); T(a, 5.55, .3, "우도가 0", SUB, 11.5, ha="left"); badge(a, 13.3, .56, 2); T(a, 13.85, .56, "θ가 커질수록 줄어요", SUB, 11, ha="left"); badge(a, 10.6, 1.06, 3); T(a, 11.15, 1.06, "꼭대기 = 가장 큰 자료 10", HOT, 11.5, ha="left"); a.set_xticks([3, 5, 10, 15, 20]); a.set_xlabel("모수 θ (동그라미는 자료 3, 5, 10)")
    head(fig, "기울기가 0인 곳이 없어도 꼭대기는 있어요", "균등분포의 우도 1/θ³ · 세로는 꼭대기를 1로 맞춘 높이", IDEA); out(fig, n)

@reg("g-good-1")
def f(n):
    fig, a = blank(3.9); r = np.random.default_rng(4)
    for i, (x, t, s, c, w) in enumerate(((1.35, "가운데에 모임", "편향 작음 · 분산 작음", (0, 0), .12), (3.8, "가운데서 흩어짐", "편향 없음 · 분산 큼", (0, 0), .42), (6.25, "한쪽에 모임", "편향 있음 · 분산 작음", (.52, .42), .12))):
        for k, q in enumerate((.95, .64, .33)): a.add_patch(plt.Circle((x, 2.0), q, fc=["#f7f2f3", SOFT, "#e3b9c0"][k], ec="white", lw=1.5))
        p = r.normal(size=(12, 2)); p = (p - p.mean(0)) / p.std(0) * w + c; a.plot(x + p[:, 0], 2.0 + p[:, 1], "o", color=INK, ms=5, mec="white", mew=.5, zorder=5); badge(a, x - .72, .75, i + 1); T(a, x + .1, .75, t, INK, 11.5); T(a, x, .47, s, SUB, 10, 0)
    head(fig, "좋은 추정량은 가운데에 촘촘히 모여요", "가운데가 참값, 점이 추정값이에요", IDEA); out(fig, n)

@reg("g-good-2")
def f(n):
    fig, a = axes(3.6); x = np.linspace(.05, .95, 400)
    for m, c in ((10, MUTE), (100, HOT)): l = m * (.4 * np.log(x / .4) + .6 * np.log((1 - x) / .6)); a.plot(x, l, color=c, lw=2.6)
    a.set_ylim(-6, .7); a.set_xlim(.05, .95); a.plot(.4, 0, "o", color=INK, ms=8, zorder=5); dash(a, .4, -6, 0); badge(a, .57, -4.6, 1); T(a, .59, -4.6, "100명 중 40명: 뾰족해요", HOT, 11.5, ha="left"); badge(a, .67, -1.0, 2); T(a, .69, -1.0, "10명 중 4명: 완만해요", SUB, 11.5, ha="left"); a.set_xticks([.2, .4, .6, .8]); a.set_xlabel("성공 확률 p"); head(fig, "자료가 많으면 꼭대기가 뾰족해져요", "성공 비율이 0.4로 같은 두 자료의 로그우도(꼭대기를 0으로 맞춤)", IDEA); out(fig, n)

@reg("g-bayes-1")
def f(n):
    fig, a = blank(4.1)
    def b(x, y, w, t, s, fc="white", c=INK): a.add_patch(FancyBboxPatch((x, y), w, .62, boxstyle="round,pad=0,rounding_size=.07", fc=fc, ec=HOT if fc == HOT else MUTE)); T(a, x + w / 2, y + .4, t, c, 12.5); T(a, x + w / 2, y + .17, s, c if fc == HOT else SUB, 9.6, 0)
    b(.2, 1.55, 1.5, "10,000건", "전체 거래", SOFT); b(2.5, 2.35, 1.6, "100건", "이상 거래 1%"); b(2.5, .8, 1.6, "9,900건", "정상 거래 99%"); b(4.95, 2.35, 1.6, "90건", "경보 (90%)", HOT, "white"); b(4.95, .8, 1.6, "495건", "헛경보 (5%)")
    for p, q in (((1.72, 2.0), (2.48, 2.6)), ((1.72, 1.7), (2.48, 1.15)), ((4.12, 2.66), (4.93, 2.66)), ((4.12, 1.11), (4.93, 1.11))): arr(a, p, q, MUTE, s=1)
    badge(a, 4.95, 2.97, 1); badge(a, 4.95, 1.42, 2); a.plot([6.65, 6.8, 6.8, 6.65], [2.9, 2.9, .85, .85], color=INK, lw=1.3); T(a, 7.18, 2.1, "585건\n중 90건", INK, 10.5, linespacing=1.5); T(a, 7.18, 1.62, "15%", HOT, 15); badge(a, 7.18, 2.55, 3)
    head(fig, "경보가 울려도 진짜는 15%뿐이에요", "이상 거래가 워낙 드물어서 헛경보가 더 많아요", IDEA); out(fig, n)

@reg("g-bayes-2")
def f(n):
    fig, a = axes(3.7); x = np.linspace(0, 1, 500)
    for (p, q), c, k, t, xy in (((2, 8), MUTE, 1, "사전 Beta(2, 8)", (.03, 4.75)), ((11, 11), "#c0717f", 2, "자료만 (우도)", (.6, 3.5)), ((12, 18), HOT, 3, "사후 Beta(12, 18)", (.4, 4.95))): y = st.beta.pdf(x, p, q); a.plot(x, y, color=c, lw=2.6); a.fill_between(x, y, color=c, alpha=.1); badge(a, xy[0], xy[1], k); T(a, xy[0] + .025, xy[1], t, c if c != MUTE else SUB, 11.5, ha="left")
    a.set_xlim(0, 1); a.set_ylim(0, 5.4); a.set_xticks([0, .2, .4, .6, .8, 1]); a.set_xlabel("가입 확률 p"); head(fig, "사후분포는 사전과 자료 사이에 있어요", "20명 중 10명이 가입했을 때 · 우도는 넓이를 1로 맞췄어요", IDEA); out(fig, n)

@reg("h-test-1")
def f(n):
    fig, a = axes(4.0); x = np.linspace(42, 63, 700); c = 50 + 1.645 * 2; y0, y1 = st.norm.pdf(x, 50, 2), st.norm.pdf(x, 55, 2)
    a.fill_between(x, y1, where=x >= c, color="#e3b9c0", alpha=.75); a.fill_between(x, y1, where=x <= c, color=SOFT); a.fill_between(x, y0, where=x >= c, color=HOT); a.plot(x, y0, color=INK, lw=2.2); a.plot(x, y1, color=HOT, lw=2.2); dash(a, c, 0, .235, INK, 1.6); T(a, c, .247, "기준선 53.29", INK, 10.8)
    T(a, 47.2, .178, "평균이 50일 때", INK, 11, ha="right"); T(a, 57.8, .178, "평균이 55일 때", HOT, 11, ha="left"); arr(a, (58.6, .045), (54.0, .012), HOT); badge(a, 58.9, .05, 1); T(a, 59.45, .05, "제1종 오류 5%", HOT, 10.8, ha="left"); arr(a, (47.3, .075), (52.2, .035), SUB); badge(a, 46.9, .08, 2); T(a, 46.4, .08, "제2종 오류 20%", SUB, 10.8, ha="right"); badge(a, 54.1, .09, 3); T(a, 54.6, .09, "검정력 80%", INK, 11, ha="left")
    a.set_ylim(0, .265); a.set_xlim(42, 63.5); a.set_xticks([45, 50, 55, 60]); a.set_xlabel("표본평균(분)"); head(fig, "기준선을 옮기면 한쪽 실수가 줄고 다른 쪽이 늘어요", "표준오차가 2분일 때 표본평균의 분포", IDEA); out(fig, n)

@reg("h-test-2")
def f(n):
    for s in range(400):
        r = np.random.default_rng(s); m = 50 + 2 * r.normal(size=20); miss = np.abs(m - 50) > 3.92
        if miss.sum() == 1 and 5 < np.argmax(miss) < 15 and np.abs(m - 50)[miss][0] < 5.2: break
    fig, a = axes(4.4); k = int(np.argmax(miss))
    for i, v in enumerate(m): c = HOT if miss[i] else MUTE; a.plot([v - 3.92, v + 3.92], [i, i], color=c, lw=2.6 if miss[i] else 1.8, solid_capstyle="round"); a.plot(v, i, "o", color=c, ms=5)
    a.plot([50, 50], [-1, 20.2], color=INK, lw=1.8); a.set_ylim(-1.2, 21.6); a.set_xlim(39, 62.5); badge(a, 50, 20.9, 1); T(a, 50.6, 20.9, "진짜 모평균 50", INK, 11, ha="left"); badge(a, 57.2, 11, 2); badge(a, m[k] + (4.8 if m[k] > 50 else -4.8), k, 3); T(a, m[k] + (5.4 if m[k] > 50 else -5.4), k, "놓쳤어요", HOT, 11, ha="left" if m[k] > 50 else "right"); T(a, 57.9, 11, "표본마다\n구간이 달라요", SUB, 10.5, ha="left", linespacing=1.5)
    a.set_xticks([40, 45, 50, 55, 60]); a.set_xlabel("모평균의 95% 신뢰구간"); head(fig, "스무 개 중 한 개꼴로 참값을 놓쳐요", "같은 모집단에서 표본을 20번 뽑아 만든 95% 신뢰구간(교육용 가상)", IDEA); out(fig, n)

@reg("h-best-1")
def f(n):
    fig, a = axes(3.9); x = np.linspace(-3.4, 5, 600); y0, y1 = st.norm.pdf(x), st.norm.pdf(x, 1.6); c = 1.645; a.fill_between(x, y1, where=x >= c, color="#e3b9c0", alpha=.7); a.fill_between(x, y0, where=x >= c, color=HOT); a.plot(x, y0, color=INK, lw=2.3); a.plot(x, y1, color=HOT, lw=2.3); dash(a, c, 0, .47)
    badge(a, -1.9, .35, 1); T(a, -1.65, .35, "H₀" , INK, 12, ha="left"); T(a, 2.75, .33, "H₁", HOT, 12, ha="left")
    for v in (0, 1.645, 2.6):
        k = st.norm.pdf(v, 1.6) / st.norm.pdf(v); T(a, v, -.055, f"{k:.1f}배", HOT if v >= c else SUB, 11)
    badge(a, -1.0, -.055, 2); T(a, -1.25, -.055, "H₁ 밀도 ÷ H₀ 밀도", SUB, 10, 0, "right"); arr(a, (c + .05, .45), (3.6, .45), HOT, s=0); T(a, 2.9, .478, "기각역", HOT, 11); badge(a, 3.85, .45, 3); a.set_ylim(-.09, .5); a.set_xlim(-3.4, 5); a.spines["bottom"].set_position(("data", 0)); a.set_xticks([]); a.set_xlabel("")
    head(fig, "비율이 높은 곳부터 기각역에 넣어요", "두 가설에서 구한 밀도의 비율이 오른쪽으로 갈수록 커져요", IDEA); out(fig, n)

@reg("h-best-2")
def f(n):
    fig, a = axes(4.1); l = lambda p: 60 * np.log(p / .6) + 40 * np.log((1 - p) / .4); x = np.linspace(.44, .74, 400); a.plot(x, l(x), color=INK, lw=2.4); a.set_xlim(.42, .76); a.set_ylim(-5.6, .9); h0 = l(.5); a.plot([.5, .6], [h0, 0], "o", color=INK, ms=8, zorder=5); g = 60 / .5 - 40 / .5
    a.plot([.42, .6], [0, 0], color=MUTE, lw=1, ls=":"); a.annotate("", (.5, 0), (.5, h0), arrowprops=dict(arrowstyle="<->", color=HOT, lw=2, shrinkA=6, shrinkB=0)); badge(a, .487, -1.0, 1); T(a, .478, -1.0, "높이", HOT, 11.5, ha="right")
    dash(a, .6, -4.4, 0, MUTE); dash(a, .5, -4.4, h0, MUTE); a.annotate("", (.5, -4.2), (.6, -4.2), arrowprops=dict(arrowstyle="<->", color=INK, lw=1.8, shrinkA=0, shrinkB=0)); badge(a, .537, -4.65, 2); T(a, .547, -4.65, "거리", INK, 11.5, ha="left")
    t = np.array([.476, .528]); a.plot(t, h0 + g * (t - .5), color="#c0717f", lw=3); badge(a, .535, -2.05, 3); T(a, .545, -2.05, "기울기", "#c0717f", 11.5, ha="left"); a.set_xticks([.5, .6, .7], ["0.5\n귀무가설", "0.6\n꼭대기", "0.7"]); head(fig, "세 검정은 같은 언덕을 다르게 재요", "100명 중 60명이 찬성했을 때 로그우도(꼭대기를 0으로 맞춤)", IDEA); out(fig, n)

@reg("r-ols-1")
def f(n):
    x, y = np.arange(1, 6), np.array([2, 3, 5, 4, 6]); fig, a = axes(4.0, l=.07); a.plot([.5, 5.6], [1.3 + .45, 1.3 + .9 * 5.6], color=HOT, lw=2.4); a.plot([.5, 5.6], [4, 4], color=MUTE, lw=1.4, ls=(0, (4, 3))); a.plot(x, y, "o", color=INK, ms=9, zorder=5); T(a, .55, 4.3, "평균 4", SUB, 10.5, ha="left"); T(a, 4.55, 6.3, "y = 1.3 + 0.9x", HOT, 11, ha="right")
    p = 5.8; a.set_xlim(.4, 7.6); a.set_ylim(1, 7)
    a.plot([5, 5], [4, 5.8], color="#c0717f", lw=4, zorder=3); a.plot([5, 5], [5.8, 6], color=INK, lw=4, zorder=3)
    for y0, y1, c, X, k, t in ((4, 6, MUTE, 6.0, 1, "전체 2.0"), (4, 5.8, "#c0717f", 6.35, 2, "설명한 몫 1.8"), (5.8, 6, INK, 6.35, 3, "남은 몫 0.2")): a.plot([X, X], [y0, y1], color=c, lw=5, solid_capstyle="butt")
    badge(a, 6.0, 3.6, 1); T(a, 6.0, 3.15, "전체 2.0", SUB, 10.5); badge(a, 6.62, 4.9, 2); T(a, 6.77, 4.9, "설명 1.8", "#c0717f", 10.5, ha="left"); badge(a, 6.62, 5.95, 3); T(a, 6.77, 5.95, "남음 0.2", INK, 10.5, ha="left"); a.set_xticks(x); a.set_yticks([2, 4, 6]); a.grid(axis="y", color=GRID); a.set_xlabel("x")
    head(fig, "전체 차이는 설명한 몫과 남은 몫으로 나뉘어요", "맨 오른쪽 점(5, 6)이 평균에서 떨어진 거리", IDEA); out(fig, n)

@reg("r-ols-2")
def f(n):
    from matplotlib.patches import Polygon
    fig, a = blank(3.9); a.add_patch(Polygon([(.5, .5), (5.6, .5), (7.1, 1.75), (2.0, 1.75)], fc="#f7f2f3", ec=MUTE)); O, H, Y = (1.7, .85), (5.0, 1.25), (5.0, 2.95); arr(a, O, Y, INK, lw=2.4, s=0); arr(a, O, H, HOT, lw=2.4, s=0); arr(a, H, Y, SUB, lw=2, ls="--", s=0); a.plot([4.8, 4.8, 5.0], [1.225, 1.42, 1.445], color=SUB, lw=1.2)
    T(a, 3.1, 2.25, "y (실제값)", INK, 12); T(a, 3.75, .82, "ŷ (예측값)", HOT, 12); T(a, 5.5, 2.2, "잔차 e", SUB, 12, ha="left"); badge(a, 2.55, 1.58, 1); badge(a, 3.02, .82, 2); badge(a, 5.32, 2.2, 3); T(a, 1.35, 2.0, "바닥: X로 만들 수\n있는 모든 예측값", SUB, 10.3, linespacing=1.5); arr(a, (1.6, 1.74), (2.4, 1.6), MUTE, s=0)
    head(fig, "예측값은 y를 바닥에 내린 그림자예요", "그림자에서 y까지가 가장 짧은 거리라서 잔차가 가장 작아요", IDEA); out(fig, n)

@reg("r-ridge-1")
def f(n):
    fig, a = axes(3.7, l=.09); x = np.linspace(0, .978, 400); v = lambda r: 1 / (1 - r * r); a.plot(x, v(x), color=INK, lw=2.5); a.set_ylim(0, 22); a.set_xlim(0, 1.02); a.plot([0, 1], [10, 10], color=HOT, lw=1.4, ls=(0, (4, 3))); T(a, .02, 11.4, "10을 넘으면 의심해요", HOT, 10.8, ha="left")
    for r, k, dx in ((.5, 1, 0), (.9, 2, -.11), (.95, 3, -.13)): a.plot(r, v(r), "o", color=HOT, ms=9, zorder=5); badge(a, r + dx - .03, v(r) + 2 + (.4 if k == 3 else 0), k); T(a, r + dx, v(r) + 2 + (.4 if k == 3 else 0), f"{v(r):.1f}배", INK, 11.5, ha="left")
    a.set_yticks([1, 5, 10, 20]); a.grid(axis="y", color=GRID); a.set_xticks([0, .25, .5, .75, .9, 1]); a.set_xlabel("두 설명변수의 상관계수"); head(fig, "상관이 0.9를 넘으면 분산이 치솟아요", "분산팽창인자(VIF) = 계수의 분산이 몇 배가 됐는지", IDEA); out(fig, n)

@reg("r-ridge-2")
def f(n):
    A = np.array([[1, .9], [.9, 1]]); b = np.ones(2); L = np.logspace(-2.3, 1.3, 200); V, B = [], []
    for l in L: Q = np.linalg.inv(A + l * np.eye(2)); V.append(np.trace(Q @ A @ Q)); u = -l * Q @ b; B.append(u @ u)
    V, B = np.array(V), np.array(B); M = V + B; i = M.argmin(); fig, a = axes(3.9, l=.08); a.plot(L, V, color=MUTE, lw=2.2); a.plot(L, B, color="#c0717f", lw=2.2); a.plot(L, M, color=HOT, lw=3); a.plot(L[i], M[i], "o", color=HOT, ms=10, zorder=5); a.set_xscale("log"); a.set_ylim(0, 11.5); a.set_xlim(L[0], L[-1]); a.set_xticks([.01, .1, 1, 10], ["0.01", "0.1", "1", "10"]); a.minorticks_off()
    badge(a, .0085, 7.1, 1); T(a, .0104, 7.1, "분산", SUB, 11.5, ha="left"); badge(a, 4.6, 2.35, 2); T(a, 5.7, 2.35, "편향의 제곱", "#c0717f", 11.5, ha="left"); badge(a, L[i], M[i] + 3.4, 3); T(a, L[i] * 1.24, M[i] + 3.4, "여기서 가장 낮아요 (λ ≈ 1)", HOT, 11.5, ha="left"); dash(a, L[i], M[i], M[i] + 3, HOT); T(a, .032, 8.3, "둘을 더한 MSE", HOT, 11.5, ha="left"); a.set_yticks([0, 5, 10]); a.grid(axis="y", color=GRID); a.set_xlabel("벌점 λ")
    head(fig, "벌점은 적당히 줄 때 가장 좋아요", "상관이 0.9인 두 변수, 참 계수가 (1, 1)일 때", IDEA); out(fig, n)

@reg("r-logit-1")
def f(n):
    fig, A = axes(3.8, 2, y=True, l=.07, sharey=True); g = np.linspace(-4.2, 4.2, 400)
    X = np.arange(1, 9); Y = np.array([0, 0, 1, 0, 1, 0, 1, 1]); W = np.column_stack([np.ones(8), X]); b = np.zeros(2)
    for _ in range(25): p = 1 / (1 + np.exp(-W @ b)); b += np.linalg.solve(W.T @ (W * (p * (1 - p))[:, None]), W.T @ (Y - p))
    A[0].plot(g + 4.5, 1 / (1 + np.exp(-(b[0] + b[1] * (g + 4.5)))), color=HOT, lw=2.6); A[0].plot(X, Y, "o", color=INK, ms=8, zorder=5); x2 = np.array([-3.4, -2.5, -1.6, -.9, .8, 1.7, 2.6, 3.5])
    for k, c, l in ((1, SOFT, "1"), (3, "#c0717f", "3"), (30, HOT, "30")): A[1].plot(g, 1 / (1 + np.exp(-np.clip(k * g, -500, 500))), color=c, lw=2.4)
    A[1].plot(x2, (x2 > 0) * 1, "o", color=INK, ms=8, zorder=5); T(A[1], 1.5, .7, "기울기 1", MUTE, 10, ha="left"); T(A[1], .3, .45, "기울기 30", HOT, 10, ha="left")
    for a, k, t, x in ((A[0], 1, "섞여 있으면 S자", 1.2), (A[1], 2, "완전히 갈리면 계단", -3.6)): badge(a, x, 1.17, k); T(a, x + .5, 1.17, t, INK, 11.5, ha="left"); a.set_ylim(-.08, 1.28); a.set_yticks([0, .5, 1])
    A[0].set_xlabel("x"); A[1].set_xlabel("x"); head(fig, "0과 1이 완전히 갈리면 기울기가 끝없이 커져요", "점은 실제 답, 곡선은 1이 될 확률", IDEA); out(fig, n)

@reg("r-logit-2")
def f(n):
    d = np.array([3, 5, 6, 8, 9, 12, 15, 21, 30]); r = np.random.default_rng(0); S = np.sort(r.choice(d, (3, 9)), axis=1); fig = plt.figure(figsize=(7.6, 4.4)); a = fig.add_axes([0, 0, 1, 1]); a.set_xlim(0, 7.6); a.set_ylim(0, 4.4); a.axis("off")
    T(a, .62, 3.3, "표본", INK, 11.5)
    for j, v in enumerate(d): cell(a, 1.4 + j * .4, 3.3, v, .37, .37, fc=SOFT, ec="white", fs=10.5)
    arr(a, (3.0, 3.05), (3.0, 2.72), INK, s=0); badge(a, .3, 2.45, 1); T(a, 3.2, 2.88, "되돌려 넣으며 9개씩", SUB, 10.3, 0, "left")
    for i, s in enumerate(S):
        y = 2.45 - i * .5; T(a, .82, y, f"{i + 1}번째", SUB, 10.5)
        for j, v in enumerate(s): cell(a, 1.4 + j * .4, y, v, .37, .37, fc=HOT if j == 4 else "white", ec=HOT if j == 4 else MUTE, c="white" if j == 4 else INK, fs=10.5)
    badge(a, 2.55, 1.02, 2); T(a, 2.77, 1.02, "빨간 칸이 중앙값", HOT, 10.5, ha="left")
    q = np.random.default_rng(0); [q.uniform(0, 1, N) for N in (100, 10_000, 1_000_000)]; M = np.median(q.choice(d, (10000, 9)), axis=1)  # 본문 코드와 같은 난수 순서; b = fig.add_axes([.71, .2, .27, .5]); v, c = np.unique(M, return_counts=True); b.bar(range(len(v)), c / 1e4, color=["#e3b9c0" if q != 9 else HOT for q in v]); b.set_xticks(range(len(v)), [f"{q:.0f}" for q in v], fontsize=9.5); b.set_yticks([]); b.grid(False); b.spines["bottom"].set_visible(True); b.set_xlabel("중앙값 1만 개", fontsize=10); badge(a, 6.05, 3.3, 3); T(a, 6.22, 3.3, f"표준편차 {M.std(ddof=1):.1f}", HOT, 11, ha="left"); arr(a, (4.95, 1.95), (5.35, 1.95), INK, s=0)
    head(fig, "가진 표본에서 다시 뽑아 흔들림을 재요", "처리일수 9개의 중앙값이 얼마나 흔들리는지(교육용 가상)", IDEA); out(fig, n)

@reg("w-anova-1")
def f(n):
    G = [[8, 10, 9, 9], [11, 13, 12, 12], [9, 11, 10, 10]]; m = np.mean(G); fig, a = axes(4.0, l=.08); a.plot([-.5, 2.95], [m, m], color=MUTE, lw=1.5, ls=(0, (4, 3)))
    for i, g in enumerate(G):
        u = np.mean(g); a.plot([i - .3, i + .3], [u, u], color=HOT, lw=3, zorder=3); a.plot(i + np.array([-.21, -.07, .07, .21]), g, "o", color=INK, ms=9, zorder=5)
    a.annotate("", (1.42, m), (1.42, 12), arrowprops=dict(arrowstyle="<->", color=HOT, lw=1.8, shrinkA=0, shrinkB=0)); badge(a, 1.52, 11.5, 2); T(a, 1.6, 11.5, "집단 사이", HOT, 11, ha="left"); a.annotate("", (.93, 13), (.93, 12), arrowprops=dict(arrowstyle="<->", color=SUB, lw=1.6, shrinkA=5, shrinkB=0)); badge(a, 1.12, 13.0, 3); T(a, 1.2, 13.0, "집단 안", SUB, 11, ha="left"); badge(a, 2.6, m + .45, 1); T(a, 2.68, m + .45, "평균 10.33", SUB, 10.5, ha="left")
    a.set_xticks(range(3), ["방법 A₁", "방법 A₂", "방법 A₃"]); a.set_xlim(-.5, 3.2); a.set_ylim(7.4, 13.8); a.set_yticks([8, 10, 12]); a.grid(axis="y", color=GRID); head(fig, "집단 사이가 집단 안보다 크게 벌어졌어요", "안내 방법별 처리 시간(분) · 빨간 선은 방법마다의 평균", "교육용 가상 데이터"); out(fig, n)

@reg("w-anova-2")
def f(n):
    fig, A = axes(3.8, 2, l=.07, sharey=True)
    for a, V, k, t in ((A[0], ((10, 13), (12, 15)), 1, "나란해요: 교호작용 없음"), (A[1], ((11, 15), (14, 10)), 2, "엇갈려요: 교호작용 있음")):
        for v, c, s in zip(V, (INK, HOT), ("A₁", "A₂")): a.plot([0, 1], v, "-o", color=c, lw=2.6, ms=9); T(a, 1.08, v[1], s, c, 12, ha="left")
        badge(a, -.12, 16.7, k); T(a, -.04, 16.7, t, INK, 11.5, ha="left"); a.set_xticks([0, 1], ["B₁", "B₂"]); a.set_xlim(-.25, 1.3); a.set_ylim(8.8, 17.4); a.set_yticks([10, 12, 14]); a.grid(axis="y", color=GRID)
    head(fig, "선이 엇갈리면 조합을 봐야 해요", "조건마다의 평균을 선으로 이었어요", "교육용 가상 데이터"); out(fig, n)

@reg("w-sample-1")
def f(n):
    fig, a = blank(4.0); r = np.random.default_rng(7); C = ["#e3b9c0", SOFT, "#b9c7d3"]
    for k, (x0, t, s) in enumerate(((.35, "단순확률추출", "아무나 9명"), (2.85, "층화추출", "층마다 3명"), (5.35, "집락추출", "덩어리 2개를 모두"))):
        G = np.array([[(i // 2) if k < 2 else (i // 2) * 3 + j // 2 for j in range(6)] for i in range(6)]); g = np.repeat(np.arange(3), 12).reshape(6, 6); pick = np.zeros((6, 6), bool)
        if k == 0: pick.flat[r.choice(36, 9, replace=False)] = 1
        if k == 1:
            for h in range(3): pick.flat[h * 12 + r.choice(12, 3, replace=False)] = 1
        if k == 2: pick[(G == 1) | (G == 6)] = 1
        for i in range(6):
            for j in range(6):
                x = x0 + .15 + j * .32 + (j // 2 * .06 if k == 2 else 0) - (.06 if k == 2 else 0); y = 2.72 - i * .32 - (i // 2 * .06 if k else 0); q = pick[i, j]; col = C[[0, 1, 2][g[i, j]]] if k == 1 else SOFT; a.add_patch(plt.Circle((x, y), .125, fc=HOT if q else col, ec="white", zorder=3))
        if k == 1: [a.add_patch(FancyBboxPatch((x0 - .02, 2.72 - h * .70 - .32 - .15), 1.94, .63, boxstyle="round,pad=0,rounding_size=.06", fc="none", ec=MUTE, lw=1)) for h in range(3)]
        if k == 2: [a.add_patch(FancyBboxPatch((x0 - .06 + q * .70, 2.72 - h * .70 - .32 - .15), .62, .63, boxstyle="round,pad=0,rounding_size=.06", fc="none", ec=HOT if h * 3 + q in (1, 6) else MUTE, lw=1.4 if h * 3 + q in (1, 6) else 1)) for h in range(3) for q in range(3)]
        badge(a, x0 + .12, .6, k + 1); T(a, x0 + .32, .6, t, INK, 12, ha="left"); T(a, x0 + .32, .33, s, SUB, 10.2, 0, "left")
    head(fig, "같은 36명이라도 뽑는 방법이 달라요", "빨간 점이 뽑힌 사람, 테두리가 층 또는 집락", None); out(fig, n)

@reg("w-sample-2")
def f(n):
    W, s = np.array([.6, .3, .1]), np.array([4, 5, 10]); p = 49 * W; q = 49 * W * s / (W * s).sum(); fig, a = axes(3.7); x = np.arange(3)
    for d, v, c in ((-.19, p, SOFT), (.19, q, HOT)):
        a.bar(x + d, v, .35, color=c)
        for i in range(3): T(a, x[i] + d, v[i] + 1.7, f"{v[i]:.1f}".replace(".0", ""), HOT if c == HOT else SUB, 11.5)
    fig.subplots_adjust(bottom=.24); a.set_xticks(x, [f"층 {i + 1}\n크기 {W[i]:.0%} · 표준편차 {s[i]}" for i in range(3)]); a.set_ylim(0, 36); badge(a, 1.2, 31, 1); T(a, 1.28, 31, "비례배분", SUB, 11.5, ha="left"); badge(a, 1.85, 31, 2); T(a, 1.93, 31, "네이만 배분", HOT, 11.5, ha="left"); head(fig, "들쭉날쭉한 층에서는 더 많이 뽑아요", "49명을 세 층에 나눌 때 층별 표본 수", "교육용 가상 데이터"); out(fig, n)

@reg("t-arma-1")
def f(n):
    fig, A = plt.subplots(2, 2, figsize=(7.6, 4.7), sharex=True, sharey=True); fig.subplots_adjust(left=.13, right=.98, top=.73, bottom=.13, hspace=.38, wspace=.1); k = np.arange(1, 9); ph, th = .7, .8
    rho = np.r_[th / (1 + th * th), np.zeros(7)]; mp = [-(-th) ** j * (1 - th * th) / (1 - th ** (2 * (j + 1))) for j in k]
    for a, v, i, h in zip(A.flat, (ph ** k, np.r_[ph, np.zeros(7)], rho, mp), (1, 2, 3, 4), (0, 1, 1, 0)):
        a.bar(k, v, .5, color=HOT if h else "#c9bcbf"); a.axhline(0, color=INK, lw=.9); a.set_ylim(-.5, .95); a.set_yticks([]); a.grid(False); a.set_xticks(k); a.spines["bottom"].set_visible(False); badge(a, 4.2, .72, i); T(a, 4.7, .72, ["서서히 줄어요", "시차 1에서 끊겨요", "시차 1에서 끊겨요", "서서히 줄어요"][i - 1], HOT if h else SUB, 11, ha="left")
    for j, t in enumerate(("ACF", "PACF")): A[0, j].set_title(t, fontsize=12, fontweight="bold", pad=4); A[1, j].set_xlabel("시차")
    for i, t in enumerate(("AR(1)\nφ = 0.7", "MA(1)\nθ = 0.8")): A[i, 0].text(-.03, .4, t, transform=A[i, 0].transAxes, ha="right", va="center", fontweight="bold", fontsize=11, linespacing=1.5)
    head(fig, "뚝 끊기는 쪽을 보면 모형이 보여요", "막대는 이론으로 계산한 자기상관(ACF)과 부분자기상관(PACF)", IDEA); out(fig, n)

@reg("t-arma-2")
def f(n):
    r = np.random.default_rng(11); s = 1.6 ** .5
    for q in range(5000):
        r = np.random.default_rng(q); x = [5]
        for _ in range(24): x.append(5 + .6 * (x[-1] - 5) + s * r.normal())
        if abs(x[-1] - 8) < .04 and min(x) > 1.5: break
    x[-1] = 8; h = np.arange(0, 11); m = 5 + 3 * .6 ** h; sd = np.sqrt(1.6 * (1 - .36 ** h) / .64); fig, a = axes(3.9, l=.07); t = np.arange(-24, 1); a.plot(t, x, color=INK, lw=1.8); a.fill_between(h, m - 1.96 * sd, m + 1.96 * sd, color="#e3b9c0", alpha=.55, lw=0); a.plot(h, m, "-o", color=HOT, lw=2.2, ms=5); a.plot([-24, 10], [5, 5], color=MUTE, lw=1.3, ls=(0, (4, 3))); a.plot(0, 8, "o", color=INK, ms=9, zorder=6)
    a.set_ylim(0, 11); a.set_xlim(-24, 13.5); a.set_yticks([2, 5, 8]); a.set_xticks([-20, -10, 0, 5, 10], ["20칸 전", "10칸 전", "오늘", "5칸 뒤", "10칸 뒤"]); badge(a, -1.2, 9.0, 1); T(a, -2.0, 9.0, "오늘 8", INK, 11, ha="right"); badge(a, 5.3, 6.15, 2); T(a, 6.25, 6.15, "평균으로", HOT, 11, ha="left"); badge(a, 5.3, 9.3, 3); T(a, 6.25, 9.3, "95% 예측구간", SUB, 10.8, ha="left"); T(a, 10.4, 5, "평균 5", SUB, 10.5, ha="left")
    head(fig, "멀리 갈수록 예측은 평균으로 돌아가요", "φ = 0.6인 AR(1) · 왼쪽은 모의실험 자료, 오른쪽은 예측", IDEA); out(fig, n)

@reg("t-unit-1")
def f(n):
    for q in range(2000):
        r = np.random.default_rng(q); e = r.normal(size=(2, 150)); a1, b1 = e.cumsum(1)
        if a1[-1] - b1[-1] > 22 and np.abs(e.cumsum(1)).max() < 24 and abs(a1[70] - b1[70]) > 9: break
    r = np.random.default_rng(q + 1); u = np.zeros(150)
    for t in range(1, 150): u[t] = .6 * u[t - 1] + r.normal() * 1.1
    fig, A = axes(3.8, 2); A[0].plot(a1, color=INK, lw=1.9); A[0].plot(b1, color=HOT, lw=1.9); A[1].plot(a1, color=INK, lw=1.9); A[1].plot(a1 - 6 + u, color=HOT, lw=1.9)
    for a, k, t in ((A[0], 1, "상관없는 둘: 벌어져요"), (A[1], 2, "공적분: 간격이 유지돼요")): lo, hi = a.get_ylim(); a.set_ylim(lo, hi + (hi - lo) * .22); y = hi + (hi - lo) * .12; badge(a, 6, y, k); T(a, 14, y, t, INK, 11.5, ha="left"); a.set_xticks([0, 50, 100, 150]); a.set_xlabel("시간"); a.set_xlim(-4, 152)
    head(fig, "둘 다 떠돌아도 목줄이 있으면 멀어지지 않아요", "컴퓨터로 만든 시계열 두 쌍", IDEA); out(fig, n)

@reg("t-unit-2")
def f(n):
    def sim(q):
        r = np.random.default_rng(q); v, x, S = 1.0, [], []
        for _ in range(400): e = r.normal() * v ** .5; x.append(e); S.append(v ** .5); v = .03 + .15 * e * e + .82 * v
        return np.array(x), np.array(S)
    q = next(q for q in range(5000) if (lambda S: S[:130].max() < 1.1 and S[200:270].max() > 2.2 and S[340:].max() < 1.4)(sim(q)[1])); x, S = sim(q); fig, A = plt.subplots(2, 1, figsize=(7.6, 4.5), sharex=True, gridspec_kw=dict(height_ratios=[1.5, 1])); fig.subplots_adjust(left=.09, right=.97, top=.79, bottom=.14, hspace=.18)
    A[0].bar(range(400), x, 1.0, color=INK); A[1].plot(S, color=HOT, lw=2); A[1].fill_between(range(400), S, color="#e3b9c0", alpha=.5)
    for a in A: a.set_yticks([]); a.grid(False); a.set_xlim(0, 400)
    m = np.abs(x).max(); A[0].set_ylim(-m * 1.05, m * 1.3); badge(A[0], 45, m * .85, 1); T(A[0], 54, m * .85, "조용한 때", SUB, 11, ha="left"); p = int(S.argmax()); badge(A[0], p + 38, m * .95, 2); T(A[0], p + 47, m * .95, "크게 흔들리는 때", INK, 11, ha="left"); badge(A[1], p + 38, S.max() * .82, 3); T(A[1], p + 47, S.max() * .82, "올라갔다가 서서히 내려와요", HOT, 11, ha="left"); A[1].set_ylim(0, S.max() * 1.1); A[1].spines["bottom"].set_visible(True); A[1].set_xlabel("시간"); A[0].set_ylabel("값"); A[1].set_ylabel("표준편차"); head(fig, "크게 흔들린 다음에는 한동안 크게 흔들려요", "GARCH(1,1)로 만든 시계열 400칸과 그날그날의 표준편차", IDEA); out(fig, n)

@reg("m-multi-1")
def f(n):
    fig, a = axes(4.6, l=.08); C = np.array([[100, 30], [30, 25]]); w, V = np.linalg.eigh(C); t = np.linspace(0, 2 * np.pi, 300)
    for k, c in ((2.45, "#f7eef0"), (1.55, "#efd6da"), (.75, "#e3b9c0")): e = V @ (np.sqrt(w)[:, None] * k * np.array([np.cos(t), np.sin(t)])); a.fill(50 + e[0], 60 + e[1], fc=c, ec="white")
    x = np.array([26, 77]); a.plot(x, 60 + .3 * (x - 50), color=INK, lw=2); a.plot([70, 70], [44, 76], color=HOT, lw=1.5, ls=(0, (4, 3))); v = np.linspace(54, 78, 300); a.fill_betweenx(v, 70, 70 + 9 * np.exp(-((v - 66) / 4) ** 2 / 2), color=HOT, alpha=.85, lw=0); a.plot(70, 66, "o", color=INK, ms=9, zorder=6)
    badge(a, 34, 65.5, 1); T(a, 33, 67.7, "점수가 몰린 곳", SUB, 10.8); badge(a, 81, 66, 2); T(a, 82.8, 66, "평균 66\n표준편차 4", HOT, 11, ha="left", linespacing=1.5); badge(a, 30.5, 51.7, 3); T(a, 32.2, 51.7, "1차 점수마다의 2차 평균", INK, 10.5, ha="left")
    a.set_xlim(22, 93); a.set_ylim(44, 78); a.set_xticks([30, 50, 70]); a.set_yticks([50, 60, 70]); a.grid(axis="y", color=GRID); a.set_xlabel("1차 점수"); head(fig, "1차 점수를 알면 2차 점수의 폭이 좁아져요", "평균 50과 60, 표준편차 10과 5, 상관 0.6인 이변량 정규분포 · 세로는 2차 점수", IDEA); out(fig, n)

@reg("m-multi-2")
def f(n):
    S = np.array([[5, 2], [2, 2]]); r = np.random.default_rng(5); z = r.normal(size=(180, 2)); z = (z - z.mean(0)); z = z @ np.linalg.inv(np.linalg.cholesky(np.cov(z.T))).T; X = z @ np.linalg.cholesky(S).T
    fig, a = blank(4.6); s = .36; O = np.array([3.0, 2.1]); a.plot(O[0] + X[:, 0] * s, O[1] + X[:, 1] * s, "o", color="#cdbfc3", ms=5, zorder=2); u = np.array([2, 1]) / 5 ** .5; w = np.array([-1, 2]) / 5 ** .5
    arr(a, O, O + u * 6 ** .5 * 2 * s, HOT, lw=3.4, s=0); arr(a, O, O + w * 1 * 2 * s, INK, lw=3, s=0); badge(a, *(O + u * 6 ** .5 * 2 * s + (.2, .1)), 1); badge(a, *(O + w * 2 * s + (-.08, .2)), 2)
    T(a, 5.9, 2.35, "첫째 주성분", HOT, 12.5, ha="left"); T(a, 5.9, 2.07, "분산 6", SUB, 11, 0, "left"); T(a, 5.9, 1.62, "둘째 주성분", INK, 12.5, ha="left"); T(a, 5.9, 1.34, "분산 1", SUB, 11, 0, "left"); a.add_patch(Rectangle((5.55, .62), 1.8 * 6 / 7, .24, fc=HOT)); a.add_patch(Rectangle((5.55 + 1.8 * 6 / 7, .62), 1.8 / 7, .24, fc=SOFT)); badge(a, 5.35, .74, 3); T(a, 5.55 + .77, .74, "86%", "white", 11); T(a, 5.55 + 1.67, .74, "14%", INK, 8.5)
    head(fig, "가장 길게 퍼진 방향이 첫째 주성분이에요", "분산이 5와 2, 공분산이 2인 자료 180개(교육용 가상)", IDEA); out(fig, n)

if __name__ == "__main__":
    for k in sys.argv[1:] or D: D[k]()
