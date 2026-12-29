"""회귀 그림 모음(1·2·3·5권). 실행: FONT_DIR=<Pretendard otf 폴더> python kdata/figs_reg.py [이름 …]
강의노트에서 다룬 그림 종류를 우리 예시(가맹점 매출)와 우리 모양으로 새로 그린다. 원본 그림·자료는 쓰지 않는다. 대응표: docs/reg_figures.md"""
import os, sys, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); warnings.simplefilter("ignore")
import numpy as np, pandas as pd, statsmodels.api as sm, statsmodels.formula.api as smf
from scipy import stats
from statsmodels.nonparametric.smoothers_lowess import lowess
from figstyle import *
FAKE = "교육용 가상 데이터"; STORE = "가맹점 120곳 · 교육용 가상 데이터"; PINK = "#c99aa3"; DASH = (0, (4, 3)); GREY = "#a89ea1"
def store(n=120, seed=7):
    """유동인구(천 명/일)가 많은 곳은 광고비(만 원)도 많이 쓴다. 매출은 월 만 원"""
    r = np.random.default_rng(seed); flow = r.gamma(4, 1.5, n); size = np.clip(r.normal(66, 16, n), 25, None); ad = np.clip(40 + 9 * flow + r.normal(0, 22, n), 5, None)
    return pd.DataFrame(dict(flow=flow, size=size, ad=ad, sales=300 + 9 * size + 110 * flow + 1.6 * ad + r.normal(0, 170, n)))
NAME = dict(flow="유동인구", size="면적", ad="광고비", sales="매출")
def visit40():
    """영향점 연습용 40곳. 12번은 매출이 튀고, 27번은 면적이 멀리 떨어져 있고 매출도 어긋난다"""
    r = np.random.default_rng(11); size = r.normal(60, 13, 40); flow = r.gamma(4, 1.5, 40); size[26] = 128; y = 400 + 9 * size + 100 * flow + r.normal(0, 130, 40)
    y[11] += 520; y[26] -= 560; size[4] = 118; y[4] = 400 + 9 * 118 + 100 * flow[4] + 30
    d = pd.DataFrame(dict(size=size, flow=flow, sales=y), index=range(1, 41)); return d, smf.ols("sales ~ size + flow", d).fit()
def dots(ax, x, y, c=GREY, s=18, **k): ax.scatter(x, y, s=s, color=c, ec="white", lw=.4, **k)
def tag(ax, n, t, y=1.09, sub=None, c=INK, x=.0):
    """그림 칸 왼쪽 위 번호와 제목"""
    ax.annotate(str(n), (x, y), xycoords="axes fraction", xytext=(7, 0), textcoords="offset points", ha="center", va="center", fontsize=9.5, fontweight="bold", color="white", annotation_clip=False, bbox=dict(boxstyle="circle,pad=0.32", fc=INK, ec="white"))
    ax.annotate(t, (x, y), xycoords="axes fraction", xytext=(20, 0), textcoords="offset points", va="center", fontsize=11.5, fontweight="bold", color=c, annotation_clip=False)
    if sub: ax.annotate(sub, (x, y), xycoords="axes fraction", xytext=(20, -15), textcoords="offset points", va="center", fontsize=9.5, color=SUB, annotation_clip=False)
def box(ax):
    for s in ax.spines.values(): s.set_visible(True); s.set_color(GRID)
def line(ax, x, y, c=HOT, lw=2.4, ext=None, **k):
    b = np.polyfit(x, y, 1); g = np.array(ext or [min(x), max(x)]); ax.plot(g, np.polyval(b, g), color=c, lw=lw, **k); return b
def canvas(r, c, h, w=7.6, top=.8, bottom=.13, left=.08, right=.98, ws=.25, hs=.6, **k):
    fig, A = plt.subplots(r, c, figsize=(w, h), **k); fig.subplots_adjust(left=left, right=right, top=top, bottom=bottom, wspace=ws, hspace=hs); return fig, A
FIG = {}
def reg(name):
    def f(fn): FIG[name] = fn; return fn
    return f

@reg("q1-dist-2")
def dist2():
    d = store(); fig, A = canvas(2, 3, 4.8, top=.74, bottom=.17, hs=.08, ws=.12, left=.03, gridspec_kw=dict(height_ratios=[4, 1]))
    for i, (k, u) in enumerate([("size", "㎡"), ("flow", "천 명/일"), ("sales", "만 원/월")]):
        v = d[k]; a, b = A[:, i]; hot = i == 1; a.hist(v, 14, density=True, color=PINK if hot else SOFT, rwidth=.93); g = np.linspace(v.min() - v.std() * .6, v.max() + v.std() * .6, 200); a.plot(g, stats.gaussian_kde(v)(g), color=HOT if hot else SUB, lw=2.2)
        bp = b.boxplot(v, vert=False, widths=.55, patch_artist=True, flierprops=dict(marker="o", ms=5, mfc=HOT, mec="white"), medianprops=dict(color=HOT, lw=2.2)); bp["boxes"][0].set(facecolor=SOFT, edgecolor=MUTE); [x.set_color(MUTE) for x in bp["whiskers"] + bp["caps"]]
        for x in (a, b): x.set_xlim(g[0], g[-1]); x.set_yticks([]); x.grid(False)
        a.set_xticks([]); a.spines["bottom"].set_visible(False); b.set_xlabel(f"{NAME[k]}({u})"); tag(a, i + 1, NAME[k], sub=f"평균 {v.mean():,.1f} · 중앙값 {v.median():,.1f}", y=1.17); print(k, v.mean(), v.median(), v.skew(), len(bp["fliers"][0].get_xdata()))
    head(fig, "유동인구는 오른쪽으로 꼬리가 길어요", "막대는 히스토그램, 선은 매끈하게 이은 밀도곡선, 아래는 같은 값의 상자그림", STORE)

@reg("q1-dist-3")
def dist3():
    d = store(); fig, A = canvas(1, 3, 3.8, top=.68, bottom=.24, ws=.3, left=.075)
    for i, (ax, k) in enumerate(zip(A, ("size", "flow", "sales"))):
        z = (d[k] - d[k].mean()) / d[k].std(); (q, v), _ = stats.probplot(z); ax.plot([-3, 3], [-3, 3], color=INK, lw=1.2, ls=DASH); dots(ax, q, v, HOT if i == 1 else GREY, 20); ax.set_xlim(-3, 3); ax.set_ylim(-3, 4); ax.set_xlabel("정규분포라면 있을 자리"); box(ax); tag(ax, i + 1, NAME[k], sub=["선을 거의 따라가요", "양 끝이 위로 휘어요", "오른쪽 끝만 조금 떠요"][i], y=1.2); print(k, stats.shapiro(d[k]).pvalue)
    A[0].set_ylabel("실제 값(표준화)"); head(fig, "점이 선에서 휘어지면 정규분포와 다른 거예요", "Q-Q 그림: 점선 위에 있을수록 정규분포에 가까워요", STORE)

def smat(cols, d, title, src, h, smooth=False, hot=()):
    n = len(cols); fig, A = canvas(n, n, h, top=.86, bottom=.08, left=.03, ws=.08, hs=.08); C = d[cols].corr()
    for i, a in enumerate(cols):
        for j, b in enumerate(cols):
            ax = A[i, j]; ax.set_xticks([]); ax.set_yticks([]); ax.grid(False); box(ax)
            if i == j: ax.text(.5, .5, NAME.get(a, a), transform=ax.transAxes, ha="center", va="center", fontsize=13, fontweight="bold"); ax.set_facecolor("#faf7f8")
            elif i > j:
                H = (a, b) in hot or (b, a) in hot; dots(ax, d[b], d[a], HOT if H else GREY, 12)
                if smooth: s = lowess(d[a], d[b], .7); ax.plot(s[:, 0], s[:, 1], color=INK, lw=1.6)
            else: r = C.iloc[i, j]; ax.set_facecolor(CMAP(max(r, 0) * .75)); ax.text(.5, .5, f"{r:.2f}".replace("-", "−"), transform=ax.transAxes, ha="center", va="center", fontsize=14, fontweight="bold", color="white" if r > .72 else INK)
    head(fig, title, "왼쪽 아래는 산점도, 오른쪽 위는 상관계수(진할수록 강해요)", src); print(C.round(2)); return A
@reg("q1-corr-2")
def corr2():
    A = smat(["sales", "flow", "size", "ad"], store(), "유동인구와 광고비가 매출과 가장 강하게 함께 움직여요", STORE, 5.4, hot=[("sales", "flow"), ("sales", "ad")]); [A[i, j].annotate(str(n), (.12, .87), xycoords="axes fraction", ha="center", va="center", fontsize=9.5, fontweight="bold", color="white", bbox=dict(boxstyle="circle,pad=0.32", fc=INK, ec="white")) for n, (i, j) in enumerate([(1, 0), (0, 1), (3, 1)], 1)]

@reg("q1-corr-3")
def corr3():
    r = np.random.default_rng(3); x = r.normal(0, 1, 100); e = r.normal(0, 1, 100); u = np.linspace(-1, 1, 100)
    P = [("강한 양의 관계", x, .9 * x + .42 * e), ("강한 음의 관계", x, -.92 * x + .32 * e), ("약한 음의 관계", x, -.3 * x + .95 * e), ("관계 없음", x, r.normal(0, 1, 100)), ("U자인데 0에 가까워요", u, u ** 2), ("한쪽만 보면 커요", u[u > -.3], u[u > -.3] ** 2)]
    fig, A = canvas(2, 3, 5.2, top=.75, bottom=.09, left=.03, hs=.55, ws=.1)
    for i, (ax, (t, a, b)) in enumerate(zip(A.flat, P)):
        dots(ax, a, b, HOT if i > 3 else GREY, 16); line(ax, a, b, INK if i > 3 else HOT, 1.8); ax.set_xticks([]); ax.set_yticks([]); ax.grid(False); box(ax); c = np.corrcoef(a, b)[0, 1]; tag(ax, i + 1, t, sub=f"r = {c + 0:.2f}".replace("-0.00", "0.00").replace("-", "−"), y=1.22); print(t, c)
    head(fig, "r은 '직선으로 얼마나 모였나'만 알려 줘요", "점 100개씩 만든 여섯 장면 · 선은 가장 잘 맞는 직선", FAKE)

@reg("q1-corr-4")
def corr4():
    d = store(600, 5); x, y = d.flow, d.sales; m = np.array([x.mean(), y.mean()]); S = np.cov(x, y); w, V = np.linalg.eigh(S); t = np.linspace(0, 2 * np.pi, 200); el = m[:, None] + V @ (np.sqrt(w * stats.chi2.ppf(.95, 2))[:, None] * np.array([np.cos(t), np.sin(t)]))
    same = (x - m[0]) * (y - m[1]) > 0; fig, ax = canvas(1, 1, 4.5, top=.8, left=.1); dots(ax, x[same], y[same], HOT, 16, alpha=.6); dots(ax, x[~same], y[~same], GREY, 16, alpha=.8); ax.plot(*el, color=INK, lw=1.8); ax.axvline(m[0], color=SUB, lw=1, ls=DASH); ax.axhline(m[1], color=SUB, lw=1, ls=DASH); ax.scatter(*m, s=110, color=INK, ec="white", lw=1.5, zorder=6)
    X = ax.get_xlim(); Y = ax.get_ylim(); badge(ax, m[0] + .9, m[1] - 120, 1); badge(ax, X[1] * .92, Y[1] * .9, 2); badge(ax, X[1] * .92, 750, 3); k = el[0].argmax(); badge(ax, el[0][k] + .5, el[1][k], 4)
    ax.set_xlabel("유동인구(천 명/일)"); ax.set_ylabel("매출(만 원/월)"); print(same.mean(), np.corrcoef(x, y)[0, 1]); inside = (np.einsum("ij,jk,ik->i", np.c_[x, y] - m, np.linalg.inv(S), np.c_[x, y] - m) < stats.chi2.ppf(.95, 2)).mean(); print("타원 안", inside)
    head(fig, "평균 십자선의 같은 쪽에 모일수록 r이 커져요", "빨간 점은 둘 다 평균보다 크거나 둘 다 작은 가맹점", "가맹점 600곳 · 교육용 가상 데이터")

@reg("q2-test-2")
def test2():
    df = 28; c = stats.t.ppf(.975, df); g = np.linspace(-4, 4, 400); p = stats.t.pdf(g, df); fig, ax = canvas(1, 1, 3.9, top=.78, bottom=.17, left=.03); ax.plot(g, p, color=INK, lw=2.4); ax.fill_between(g, p, where=abs(g) <= c, color="#f3eeef"); [ax.fill_between(g, p, where=w, color=HOT) for w in (g >= c, g <= -c)]
    for s in (-1, 1): ax.plot([s * c] * 2, [0, .16], color=HOT, lw=1.5); ax.text(s * c, .175, f"{s * c:+.2f}".replace("-", "−"), ha="center", fontweight="bold", color=HOT, fontsize=12.5); ax.text(s * 3.1, .06, "2.5%", ha="center", fontweight="bold", color=HOT, fontsize=12)
    ax.text(0, .17, "95%\n귀무가설을 버리지 않아요", ha="center", va="center", fontsize=11.5, linespacing=1.6); badge(ax, 0, .3, 1); badge(ax, -3.1, .115, 2); badge(ax, 3.1, .115, 3); ax.set_yticks([]); ax.grid(False); ax.set_ylim(0, .43); ax.set_xlabel("검정통계량 t (관계가 없다고 가정했을 때의 분포)"); print(c)
    head(fig, "t가 양 끝 색칠한 곳에 들어가면 귀무가설을 버려요", "자료 30쌍의 상관계수를 검정할 때 · 자유도 28, 유의수준 5%", "t분포로 계산")

@reg("q3-linreg-1")
def lin1():
    r = np.random.default_rng(4); x = np.sort(r.uniform(2, 15, 70)); y = 300 + 16 * x + 4.2 * x ** 2 + r.normal(0, 14 + 9 * x, 70); fig, A = canvas(1, 2, 4.1, top=.73, bottom=.21, left=.1, ws=.12, sharey=True)
    for ax in A: dots(ax, x, y, GREY, 22); ax.set_xlabel("유동인구(천 명/일)")
    line(A[1], x, y); s = lowess(y, x, .6); A[1].plot(s[:, 0], s[:, 1], color=COOL, lw=2.4, ls=DASH); A[0].set_ylabel("매출(만 원/월)"); A[1].text(2.2, 1330, "직선", color=HOT, fontweight="bold"); A[1].text(4.6, 1330, "매끈한 곡선", color=COOL, fontweight="bold"); b = np.polyfit(x, y, 1); print(b, np.corrcoef(x, y)[0, 1] ** 2)
    tag(A[0], 1, "먼저 점만 봐요", sub="방향·모양·튀는 점"); tag(A[1], 2, "선 두 개를 겹쳐 봐요", sub="두 선이 벌어지면 휘어진 관계예요"); head(fig, "식을 만들기 전에 점부터 그려요", "가맹점 한 곳이 점 하나", "가맹점 70곳 · 교육용 가상 데이터")

@reg("q3-linreg-2")
def lin2():
    fig, ax = canvas(1, 1, 4.1, top=.79, bottom=.15, left=.09); g = np.array([0, 16]); ax.plot(g, 500 + 100 * g, color=HOT, lw=2.6); z = np.linspace(-3, 3, 100)
    for i, x in enumerate((3, 7, 11)): m = 500 + 100 * x; ax.plot([x, x], [m - 420, m + 420], color=MUTE, lw=1, ls=DASH); ax.fill_betweenx(m + z * 140, x, x + stats.norm.pdf(z) * 4.4, color=PINK, alpha=.55); ax.plot(x + stats.norm.pdf(z) * 4.4, m + z * 140, color=HOT, lw=1.6); ax.scatter(x, m, s=60, color=INK, ec="white", zorder=5); badge(ax, x - .55, m + 230, i + 1); ax.text(x + 1.95, m - 130, f"평균 {m:,}", fontweight="bold", fontsize=11)
    ax.set_xlim(0, 15.5); ax.set_ylim(300, 2150); ax.set_xlabel("유동인구(천 명/일)"); ax.set_ylabel("매출(만 원/월)"); head(fig, "직선은 '평균'을 잇고, 실제 값은 그 둘레에 퍼져요", "종 모양은 유동인구가 같은 가맹점들의 매출 분포", "모형 설명용 그림")

@reg("q3-linreg-3")
def lin3():
    d = store().iloc[:45]; x, y = d.flow.values, d.sales.values; b = np.polyfit(x, y, 1); h = np.polyval(b, x); e = y - h; fig, ax = canvas(1, 1, 4.2, top=.8, bottom=.15, left=.1)
    for a, u, v in zip(x, y, h): ax.plot([a, a], [u, v], color=PINK, lw=1.6, zorder=1)
    ax.plot([0, x.max() * 1.03], np.polyval(b, [0, x.max() * 1.03]), color=INK, lw=2.4); dots(ax, x, y, HOT, 34, zorder=4); k = e.argmax(); j = e.argmin(); badge(ax, x[k] - .45, h[k] + e[k] * .55, 1); badge(ax, x[j] + .45, h[j] + e[j] * .6, 2); ax.set_xlim(0); ax.set_xlabel("유동인구(천 명/일)"); ax.set_ylabel("매출(만 원/월)"); print(b, e[k], e[j], (e ** 2).sum(), e.sum())
    head(fig, "세로 거리를 제곱해 더한 값이 가장 작은 선이에요", "분홍 세로줄이 잔차: 실제 매출 − 직선이 말하는 매출", "가맹점 45곳 · 교육용 가상 데이터")

@reg("q3-linreg-4")
def lin4():
    d = store().iloc[:40]; m = smf.ols("sales ~ flow + size", d).fit(); fig = plt.figure(figsize=(7.6, 5)); ax = fig.add_axes([.02, .03, .96, .84], projection="3d"); a, b = np.meshgrid(np.linspace(1, 13, 12), np.linspace(30, 105, 12)); P = m.params; ax.plot_surface(a, b, P.Intercept + P.flow * a + P["size"] * b, color=PINK, alpha=.35, edgecolor="#b98a93", lw=.3)
    for u, v, y, h in zip(d.flow, d["size"], d.sales, m.fittedvalues): ax.plot([u, u], [v, v], [h, y], color=HOT if y > h else COOL, lw=1.4); ax.scatter(u, v, y, s=26, color=HOT if y > h else COOL, ec="white", lw=.5, depthshade=False)
    ax.set_xlabel("유동인구(천 명/일)", labelpad=8); ax.set_ylabel("면적(㎡)", labelpad=8); ax.set_zlabel("매출(만 원/월)", labelpad=10); ax.set_yticks([40, 60, 80, 100]); ax.set_zticks([1000, 1500, 2000, 2500]); ax.view_init(16, -58); ax.set_box_aspect((1.25, 1.1, .85), zoom=1.08); [p.set_pane_color((1, 1, 1, 0)) for p in (ax.xaxis, ax.yaxis, ax.zaxis)]; print(P)
    fig.text(.04, .75, "빨간 점: 평면보다 위", color=HOT, fontweight="bold"); fig.text(.04, .705, "파란 점: 평면보다 아래", color=COOL, fontweight="bold"); head(fig, "원인이 두 개면 직선이 아니라 평면을 맞춰요", "막대 하나가 가맹점 한 곳의 잔차", "가맹점 40곳 · 교육용 가상 데이터")

@reg("q5-lsq-c")
def lsq():
    fig, ax = plt.subplots(figsize=(7.6, 4.3)); fig.subplots_adjust(left=.02, right=.98, top=.82, bottom=.08); ax.axis("off"); o = np.array([1, 1]); arr = lambda p, c, lw=2.6: ax.annotate("", p, o, arrowprops=dict(arrowstyle="-|>", color=c, lw=lw, mutation_scale=18, shrinkA=0, shrinkB=0))
    ax.fill([.2, 6.6, 9.4, 3.1], [.55, .1, 2.35, 2.75], color="#f5e6e9"); yh = (5.6, 1.45); y = (5.6, 4.7); arr((6.6, .6), GREY); arr((4.6, 2.35), GREY); arr(yh, HOT, 3); arr(y, INK, 3); ax.plot([5.6, 5.6], [1.45, 4.62], color=HOT, lw=2, ls=DASH); ax.plot([5.3, 5.3, 5.6], [1.42, 1.72, 1.75], color=HOT, lw=1.4)
    ax.text(5.5, 4.85, "y 실제 값", fontweight="bold", ha="center", fontsize=12.5); ax.text(5.8, 1.2, "ŷ 예측값 (y의 그림자)", color=HOT, fontweight="bold", fontsize=12.5); ax.text(5.85, 3.2, "잔차 e = y − ŷ\n평면과 직각", color=HOT, fontweight="bold", fontsize=11.5, va="center", linespacing=1.5); ax.text(6.75, .5, "x₁ 열", color=SUB, va="center"); ax.text(4.55, 2.5, "x₂ 열", color=SUB, ha="right"); ax.text(8.7, 2.05, "X의 열공간", ha="right", color=SUB, fontsize=10.5); badge(ax, 4.75, 1.13, 1); badge(ax, 5.3, 3.2, 2)
    ax.set_xlim(0, 9.6); ax.set_ylim(0, 5.1); head(fig, "예측값은 y를 평면에 곧게 내린 그림자예요", "평면은 설명변수로 만들 수 있는 모든 예측", "정사영 설명용 그림")

@reg("q3-predint-2")
def pred2():
    d = store(40, 9); m = smf.ols("sales ~ flow + size + ad", d).fit(); f = m.get_prediction(d).summary_frame().sort_values("mean").reset_index(drop=True); y = d.sales.values[np.argsort(m.fittedvalues.values)]; x = np.arange(1, 41); fig, ax = canvas(1, 1, 4.1, top=.79, bottom=.15, left=.1)
    ax.vlines(x, f.obs_ci_lower, f.obs_ci_upper, color=SOFT, lw=7); ax.vlines(x, f.mean_ci_lower, f.mean_ci_upper, color=HOT, lw=7); out = (y < f.obs_ci_lower) | (y > f.obs_ci_upper); dots(ax, x, y, INK, 24, zorder=5); w1, w2 = (f.mean_ci_upper - f.mean_ci_lower).mean(), (f.obs_ci_upper - f.obs_ci_lower).mean(); print(w1, w2, out.sum())
    ax.set_ylim(420, 2800); badge(ax, 2, 2660, 1); ax.text(3.1, 2660, "빨강 = 평균 매출의 구간", color=HOT, fontweight="bold", va="center"); badge(ax, 20, 2660, 2); ax.text(21.1, 2660, "회색 = 가맹점 한 곳의 구간", color=SUB, fontweight="bold", va="center"); ax.set_xlabel("예측 매출이 작은 곳부터 줄 세운 가맹점 40곳 (검은 점은 실제 매출)"); ax.set_ylabel("매출(만 원/월)"); ax.set_xticks([1, 10, 20, 30, 40]); head(fig, "한 곳의 매출은 평균보다 훨씬 넓게 봐야 해요", "같은 회귀식에서 나온 두 가지 95% 구간", "교육용 가상 데이터")

@reg("q3-aic-1")
def aic1():
    r = np.random.default_rng(21); x = np.sort(np.clip(r.gamma(3, 4, 300), 1, 36)); y = np.clip(62 * np.exp(-x / 9) + 9 + r.normal(0, 4.2, 300), 4, 60); fig, A = canvas(2, 2, 5.6, top=.78, bottom=.1, hs=.55, ws=.12, left=.085, sharex=True, sharey=True); g = np.linspace(x.min(), x.max(), 300)
    for i, (ax, k) in enumerate(zip(A.flat, (0, 1, 3, 5))):
        dots(ax, x, y, GREY, 13)
        if k: X = np.vander((x - x.mean()) / x.std(), k + 1); f = sm.OLS(y, X).fit(); a = sm.OLS(y, X).fit().aic; ax.plot(g, f.predict(np.vander((g - x.mean()) / x.std(), k + 1)), color=HOT, lw=2.6); print(k, a, f.bic, f.rsquared)
        tag(ax, i + 1, ["점만 보기", "1차: 직선", "3차: 곡선", "5차: 더 굽은 곡선"][i], sub="이미 휘어져 있어요" if not k else f"AIC {a:,.0f} · R² {f.rsquared:.3f}", y=1.2)
    [a.set_xlabel("소득 대비 카드값(%)") for a in A[1]]; [a.set_ylabel("신용 여유 점수") for a in A[:, 0]]; head(fig, "3차면 충분해요. 5차로 올려도 나아지지 않아요", "같은 고객 300명에 차수만 바꿔 맞춘 선 · AIC는 작을수록 좋아요", FAKE)

RES = lambda ax, f, e, c=GREY, s=18: (dots(ax, f, e, c, s), ax.axhline(0, color=INK, lw=1.1, ls=DASH))
def bare(ax): ax.set_xticks([]); ax.set_yticks([]); ax.grid(False); box(ax)
@reg("q3-diag-2")
def diag2():
    r = np.random.default_rng(6); n = 90; x = np.sort(r.uniform(0, 1, n)); e = r.normal(0, 1, n); z = 2 * x - 1
    P = [("고르게 퍼짐", "이대로 써도 돼요", e), ("오른쪽이 벌어짐", "큰 금액일수록 많이 틀려요", e * (.15 + 1.7 * x)), ("왼쪽이 벌어짐", "작은 금액일수록 많이 틀려요", e * (1.85 - 1.7 * x)), ("가운데만 벌어짐", "비율(%) 자료에서 자주 나와요", e * (.2 + 1.7 * np.sin(np.pi * x) ** 2)),
         ("U자", "제곱항이 빠졌어요", 3.2 * (z ** 2 - 1 / 3) + .55 * e), ("S자", "더 굽은 항이 빠졌어요", 5 * (z ** 3 - .6 * z) + .45 * e), ("위로 기움", "넣어야 할 변수가 남았어요", 2.2 * z + .55 * e), ("아래로 기움", "넣어야 할 변수가 남았어요", -2.2 * z + .55 * e)]
    fig, A = canvas(4, 2, 8.6, top=.86, bottom=.055, left=.03, hs=.62, ws=.08)
    for i, (ax, (t, s, y)) in enumerate(zip(A.flat, P)): RES(ax, x, y, GREY if i == 0 else HOT, 18); bare(ax); ax.set_ylim(-4.6, 4.6); tag(ax, i + 1, t, sub=s, y=1.27, c=INK if i == 0 else HOT)
    head(fig, "잔차에 모양이 보이면, 식이 놓친 게 있어요", "가로: ①~⑥은 예측값, ⑦⑧은 아직 안 넣은 변수 · 세로: 잔차 · 점선은 0", "모양을 보여 주려고 만든 점 90개씩")
def band(ax, r, df, c=HOT, seed=0):
    """스튜던트화 잔차 Q-Q와 95% 띠(같은 크기의 t 표본을 2,000번 뽑아 만든다)"""
    n = len(r); q = stats.t.ppf((np.arange(1, n + 1) - .5) / n, df); sim = np.sort(np.random.default_rng(seed).standard_t(df, (2000, n)), axis=1); lo, hi = np.percentile(sim, [2.5, 97.5], axis=0); v = np.sort(r)
    ax.fill_between(q, lo, hi, color="#f3e4e7"); ax.plot(q, q, color=INK, lw=1.2, ls=DASH); out = (v < lo) | (v > hi); dots(ax, q, v, GREY, 24, zorder=4); dots(ax, q[out], v[out], c, 40, zorder=5); return q, v, out
@reg("q3-diag-3")
def diag3():
    r = np.random.default_rng(12); d = store(80, 12); base = 300 + 9 * d["size"] + 110 * d.flow; fig, A = canvas(2, 2, 6, top=.79, bottom=.135, left=.08, hs=.62, ws=.2)
    for i, e in enumerate([r.normal(0, 170, 80), (r.exponential(1, 80) - 1) * 170]):
        m = sm.OLS(base + e, sm.add_constant(d[["size", "flow"]])).fit(); s = m.get_influence().resid_studentized_external; q, v, out = band(A[0, i], s, m.df_resid - 1); A[0, i].set_xlabel("정규분포라면 있을 자리"); box(A[0, i]); print(out.sum(), stats.shapiro(m.resid).pvalue, stats.skew(m.resid))
        g = np.linspace(-4, 6, 200); A[1, i].hist(s, np.arange(-4, 6.1, .5), density=True, color=PINK if i else SOFT, rwidth=.93); A[1, i].plot(g, stats.norm.pdf(g), color=INK, lw=2); A[1, i].set_xlim(-3.6, 5.6); A[1, i].set_yticks([]); A[1, i].grid(False); A[1, i].set_xlabel("스튜던트화 잔차")
        tag(A[0, i], i + 1, ["정규분포에 가까워요", "오른쪽 꼬리가 길어요"][i], sub=["점이 띠 안에 있어요", "빨간 점은 띠를 벗어났어요"][i], y=1.24, c=HOT if i else INK); tag(A[1, i], i + 3, ["종 모양과 잘 겹쳐요", "봉우리가 왼쪽으로 쏠려요"][i], y=1.12, c=HOT if i else INK)
    A[0, 0].set_ylabel("스튜던트화 잔차"); head(fig, "Q-Q 그림은 띠를 벗어난 점부터 봐요", "위: Q-Q 그림과 95% 띠 · 아래: 같은 잔차의 히스토그램과 정규분포 곡선", "가맹점 80곳 · 교육용 가상 데이터")
@reg("q3-diag-4")
def diag4():
    d, m = visit40(); I = m.get_influence(); r = I.resid_studentized_internal; h = I.hat_matrix_diag; f = m.fittedvalues.values; e = m.resid.values; N = d.index.values; p = 3; fig, A = canvas(2, 2, 6.7, top=.81, bottom=.125, left=.1, hs=.64, ws=.26); hot = np.isin(N, [12, 27])
    q = stats.norm.ppf((stats.rankdata(r) - .5) / 40); D = [(f, e, "예측값(만 원)"), (q, r, "정규분포라면 있을 자리"), (f, np.sqrt(abs(r)), "예측값(만 원)"), (h, r, "지렛대")]
    for i, (ax, (a, b, xl)) in enumerate(zip(A.flat, D)):
        dots(ax, a[~hot], b[~hot], GREY, 24, zorder=4); dots(ax, a[hot], b[hot], HOT, 44, zorder=5); ax.set_xlabel(xl); ax.margins(.09, .13)
        for k in np.where(hot)[0]: L = i in (1, 3) and k == 11 and i == 1; ax.annotate(f"{N[k]}번", (a[k], b[k]), xytext=(-9 if L or (i == 3 and k == 26) else 9, 1), textcoords="offset points", ha="right" if L or (i == 3 and k == 26) else "left", va="center", fontweight="bold", color=HOT, fontsize=10.5)
        if i in (0, 2): s = lowess(b, a, .75); ax.plot(s[:, 0], s[:, 1], color=INK, lw=1.8)
        if i in (0, 3): ax.axhline(0, color=MUTE, lw=1, ls=DASH)
        if i == 1: ax.plot([-2.3, 2.3], [-2.3, 2.3], color=INK, lw=1.2, ls=DASH)
    ax = A[1, 1]; Y = ax.get_ylim(); X = ax.get_xlim(); g = np.linspace(.03, .62, 200)
    for c in (.5, 1): [ax.plot(g, s * np.sqrt(c * p * (1 - g) / g), color=PINK, lw=1.3, ls=DASH) for s in (1, -1)]; ax.text(.56, np.sqrt(c * p * .44 / .56) + (.55 if c == 1 else -.6), f"쿡 {c}", color="#a86571", fontsize=9.5, ha="center")
    ax.set_xlim(0, .62); ax.set_ylim(-5.2, 4.8)
    for i, (t, s) in enumerate([("잔차 vs 예측값", "선이 0 근처로 평평하면 좋아요"), ("Q-Q 그림", "점선에서 멀어진 점을 봐요"), ("퍼진 정도 vs 예측값", "선이 평평하면 폭이 고른 거예요"), ("지렛대 vs 잔차", "분홍 선 밖이면 영향이 큰 점이에요")]): tag(A.flat[i], i + 1, t, sub=s, y=1.24)
    for a, l in zip(A.flat, ("잔차(만 원)", "표준화 잔차", "√|표준화 잔차|", "표준화 잔차")): a.set_ylabel(l)
    print("12", r[11], h[11], I.cooks_distance[0][11], "27", r[26], h[26], I.cooks_distance[0][26], "5", r[4], h[4], I.cooks_distance[0][4]); print(m.params); head(fig, "네 장을 함께 보면 12번과 27번이 계속 눈에 띄어요", "회귀 하나를 네 방향에서 본 진단 그림", "가맹점 40곳 · 교육용 가상 데이터")
@reg("q3-diag-5")
def diag5():
    r = np.random.default_rng(15); fig, A = canvas(1, 2, 4.4, top=.68, bottom=.2, left=.1, ws=.22)
    for i, ax in enumerate(A):
        f = np.exp(r.uniform(np.log(200), np.log(3000), 90)); e = r.normal(0, 1, 90) * (f ** .85 / 9 if i else 90); m = sm.OLS(f + e, sm.add_constant(f)).fit(); s = abs(m.get_influence().resid_studentized_external); a = np.log10(m.fittedvalues.clip(150)); b = np.log10(s); ok = b > -1.6; k, c = np.polyfit(a[ok], b[ok], 1); dots(ax, a[ok], b[ok], HOT if i else GREY, 22); g = np.array([a.min(), a.max()]); ax.plot(g, k * g + c, color=INK, lw=2.2); ax.set_xticks(np.log10([200, 500, 1000, 3000]), ["200", "500", "1,000", "3,000"]); ax.set_yticks([-1, 0, np.log10(3)], ["0.1", "1", "3"]); ax.set_ylim(-1.75, .8); ax.set_xlabel("예측값(만 원, 로그 눈금)"); print("기울기", k, "권장 지수", 1 - k); tag(ax, i + 1, ["폭이 고른 모형", "폭이 커지는 모형"][i], sub=f"기울기 {k:.2f} → 권장 지수 {1 - k:.2f}".replace("-", "−"), y=1.17, c=HOT if i else INK)
    A[0].set_ylabel("잔차 크기(로그 눈금)"); head(fig, "선이 올라가면 큰 값에서 더 많이 틀리는 거예요", "퍼짐–수준 그림: 예측이 커질 때 잔차 크기도 커지는지 봐요", "예측값과 잔차를 90개씩 만들었어요 · 교육용 가상 데이터")
@reg("q3-influence-1")
def inf1():
    d, m = visit40(); I = m.get_influence(); a, b = I.resid_studentized_internal, I.resid_studentized_external; o = np.argsort(-abs(b))[:5]; fig, ax = canvas(1, 1, 4, top=.79, bottom=.17, left=.13); y = np.arange(5)[::-1]
    for i, k in zip(y, o): H = k in (11, 26); c = HOT if H else GREY; ax.plot([abs(a[k]), abs(b[k])], [i, i], color=c, lw=3, alpha=.5); ax.scatter(abs(a[k]), i, s=80, fc="white", ec=c, lw=2.2, zorder=4); ax.scatter(abs(b[k]), i, s=90, color=c, zorder=4); ax.text(abs(b[k]) + .1, i, f"{abs(a[k]):.2f} → {abs(b[k]):.2f}", va="center", fontweight="bold", color=c if H else SUB, bbox=dict(fc="white", ec="none", pad=1.5), zorder=3)
    ax.set_yticks(y, [f"{d.index[k]}번" for k in o], fontweight="bold"); ax.grid(False); [ax.axvline(v, color=MUTE, lw=1, ls=DASH) for v in (2, 3)]; ax.text(2, 4.62, "주의 2", ha="center", fontsize=10, color=SUB); ax.text(3, 4.62, "의심 3", ha="center", fontsize=10, color=SUB); ax.set_xlim(1, max(abs(b)) + 1); ax.set_ylim(-.6, 4.95); ax.set_xlabel("잔차 크기(절댓값) · 빈 원은 모두 넣고, 찬 원은 그 점을 빼고 잰 값"); print([(d.index[k], a[k], b[k]) for k in o]); badge(ax, abs(a[o[0]]) - .13, 4, 1); badge(ax, abs(a[o[-1]]) - .13, 0, 2)
    head(fig, "그 점을 빼고 재면 이상한 점이 더 또렷해져요", "잔차가 가장 큰 가맹점 다섯 곳의 스튜던트화 잔차", "가맹점 40곳 · 교육용 가상 데이터")
@reg("q3-influence-2")
def inf2():
    d, m = visit40(); I = m.get_influence(); h, c, f = I.hat_matrix_diag, I.cooks_distance[0], I.dffits[0]; fig, A = canvas(3, 1, 6.2, top=.82, bottom=.09, left=.08, hs=.55, sharex=True); L = [2 * 3 / 40, 4 / 37, 2 * np.sqrt(3 / 40)]
    for i, (ax, v) in enumerate(zip(A, (h, c, f))):
        hot = abs(v) > L[i]; ax.vlines(d.index, 0, v, color=[HOT if z else SOFT for z in hot], lw=5); ax.axhline(L[i], color=INK, lw=1.1, ls=DASH); i == 2 and (ax.axhline(-L[i], color=INK, lw=1.1, ls=DASH), ax.axhline(0, color=MUTE, lw=.8)); ax.grid(False); print([(d.index[k], round(v[k], 3)) for k in np.where(hot)[0]], L[i]); ax.set_ylim(*((min(v) * 1.35, max(max(v), L[i]) * 1.6) if i == 2 else (0, max(v) * 1.28)))
        for k in np.where(hot)[0]: ax.annotate(f"{d.index[k]}번", (d.index[k], v[k] if abs(v[k]) > L[i] * 1.6 else np.sign(v[k]) * L[i]), xytext=(5 if k == 25 else 0, 4 if v[k] > 0 else -4), textcoords="offset points", ha="right" if k == 25 else "center", va="bottom" if v[k] > 0 else "top", fontweight="bold", color=HOT, fontsize=10.5)
        tag(ax, i + 1, ["지렛대", "쿡의 거리", "DFFITS"][i], y=1.14); ax.annotate([f"다른 곳과 동떨어진 정도 · 기준 {L[0]:.2f}", f"빼면 계수가 바뀌는 정도 · 기준 {L[1]:.2f}", f"빼면 자기 예측이 바뀌는 정도 · 기준 ±{L[2]:.2f}"][i], (0, 1.14), xycoords="axes fraction", xytext=(92, 0), textcoords="offset points", va="center", fontsize=9.8, color=SUB)
    A[2].set_xlabel("가맹점 번호"); A[2].set_xticks([1, 10, 20, 30, 40]); head(fig, "5번도 멀리 있지만, 식을 크게 바꾸는 건 27번이에요", "점선(기준)을 넘은 가맹점만 빨갛게 칠했어요", "가맹점 40곳 · 교육용 가상 데이터")
@reg("q3-influence-3")
def inf3():
    d, m = visit40(); I = m.get_influence(); h, r, c = I.hat_matrix_diag, I.resid_studentized_external, I.cooks_distance[0]; fig, ax = canvas(1, 1, 4.6, top=.81, bottom=.15, left=.08); ax.axvline(.15, color=MUTE, lw=1, ls=DASH); [ax.axhline(v, color=MUTE, lw=1, ls=DASH) for v in (2, -2)]; ax.scatter(h, r, s=30 + c * 900, color=[HOT if v > 4 / 37 else GREY for v in c], alpha=.55, ec="white", lw=1)
    for k, n in ((26, 1), (11, 2), (4, 3)): badge(ax, h[k] + .035, r[k] + .1, n); ax.text(h[k] + .055, r[k] + .1, f"{d.index[k]}번", va="center", fontweight="bold", color=HOT if n < 3 else SUB)
    ax.text(.155, -3.95, "지렛대 기준 0.15", fontsize=10, color=SUB); ax.set_ylim(-4.1, 3.3); ax.set_xlim(0, h.max() + .13); ax.set_xlabel("지렛대: 오른쪽일수록 다른 곳과 동떨어져요"); ax.set_ylabel("스튜던트화 잔차"); head(fig, "오른쪽 끝에서 위아래로 벗어난 큰 원이 위험해요", "원 크기는 쿡의 거리: 빼면 식이 얼마나 바뀌는지", "가맹점 40곳 · 교육용 가상 데이터")
@reg("q3-influence-4")
def inf4():
    d, m = visit40(); k = d.drop(27); fig, A = canvas(1, 2, 4.5, top=.69, bottom=.19, left=.1, ws=.28); I = m.get_influence(); h, c, r = I.hat_matrix_diag, I.cooks_distance[0], I.resid_studentized_internal; x = h / (1 - h); ax = A[0]
    for s in (1, 2, 3): e = min(x.max() * 1.1, c.max() * 1.1 * 3 / s ** 2); ax.plot([0, e], [0, e * s ** 2 / 3], color=PINK, lw=1.2, ls=DASH); ax.text(e, e * s ** 2 / 3, f" 잔차 {s}", color="#a86571", fontsize=9.5, va="bottom" if s > 2 else "center", ha="center" if s > 2 else "left")
    H = np.isin(d.index, [12, 27]); dots(ax, x[~H], c[~H], GREY, 24, zorder=4); dots(ax, x[H], c[H], HOT, 48, zorder=5); [ax.annotate(f"{d.index[i]}번", (x[i], c[i]), xytext=(0, 14) if i == 11 else (9, -1), textcoords="offset points", va="center", ha="center" if i == 11 else "left", fontweight="bold", color=HOT if H[i] else SUB) for i in (4, 11, 26)]; ax.set_xlim(-.01, x.max() * 1.32); ax.set_ylim(-.03, c.max() * 1.18); ax.set_xlabel("지렛대 h ÷ (1 − h)"); ax.set_ylabel("쿡의 거리")
    b = smf.ols("sales ~ size + flow", k).fit(); ax = A[1]; g = np.array([30, 132]); fl = d.flow.mean(); y = d.sales - m.params.flow * (d.flow - fl); hot = d.index == 27; dots(ax, d["size"][~hot], y[~hot], GREY, 24); dots(ax, d["size"][hot], y[hot], HOT, 48); ax.plot(g, m.params.Intercept + m.params.flow * fl + m.params["size"] * g, color=HOT, lw=2.4); ax.plot(g, b.params.Intercept + b.params.flow * fl + b.params["size"] * g, color=INK, lw=2.4, ls=DASH); ax.annotate("27번", (d["size"][27], y[27]), xytext=(-9, 0), textcoords="offset points", ha="right", va="center", color=HOT, fontweight="bold"); ax.set_xlabel("면적(㎡)"); ax.set_ylabel("매출(만 원/월)"); w, v = m.params["size"], b.params["size"]; print("기울기", w, v)
    tag(A[0], 1, "멀고 많이 벗어나면 커져요", sub="점선은 표준화 잔차가 같은 곳", y=1.17); tag(A[1], 2, "27번을 빼면 선이 달라져요", sub=f"면적 1㎡당 {w:.1f} → {v:.1f}만 원(점선)", y=1.17); head(fig, "한 곳이 면적의 효과를 3분의 1쯤 깎았어요", "왼쪽은 영향점 찾기, 오른쪽은 빼 보고 확인하기", "가맹점 40곳 · 교육용 가상 데이터")

@reg("q3-transform-1")
def tr1():
    r = np.random.default_rng(8); f = r.uniform(0, 1, 160); y = np.exp(5 + 2.1 * f + r.normal(0, .42, 160)); fig, A = canvas(1, 2, 4.4, top=.68, bottom=.18, left=.1, ws=.22)
    for i, (ax, v) in enumerate(zip(A, (y, np.log(y)))):
        m = sm.OLS(v, sm.add_constant(f)).fit(); e = m.resid; q = m.fittedvalues; RES(ax, q, e, GREY if i else HOT, 20); s = lowess(e, q, .7); ax.plot(s[:, 0], s[:, 1], color=INK, lw=2); lo = e[q < np.median(q)].std(); hi = e[q >= np.median(q)].std(); print(lo, hi, hi / lo); ax.set_xlabel(["예측 결제액(천 원)", "예측 로그 결제액"][i]); tag(ax, i + 1, ["결제액 그대로", "로그를 씌운 뒤"][i], sub=f"오른쪽 절반의 폭이 왼쪽의 {hi / lo:.1f}배", y=1.17, c=INK if i else HOT)
    A[0].set_ylabel("잔차"); head(fig, "로그를 씌우니 깔때기가 사라졌어요", "잔차 그림: 같은 고객 160명, 결과만 로그로 바꿨어요", FAKE)
def money(): r = np.random.default_rng(31); x = r.uniform(1, 10, 60); return x, (3 + .55 * x + r.normal(0, .75, 60)) ** 3
@reg("q3-transform-2")
def tr2():
    x, y = money(); X = sm.add_constant(x); n = 60; L = np.linspace(-.5, 1.3, 181); g = np.exp(np.log(y).mean())
    ll = np.array([-n / 2 * np.log((sm.OLS(((y ** l - 1) / (l * g ** (l - 1)) if abs(l) > 1e-9 else g * np.log(y)), X).fit().resid ** 2).sum() / n) for l in L]); k = ll.argmax(); cut = ll[k] - stats.chi2.ppf(.95, 1) / 2; ci = L[ll >= cut]; print("λ", L[k], ci[0], ci[-1])
    fig, A = canvas(1, 3, 4, top=.7, bottom=.19, left=.045, ws=.3); ax = A[0]; ax.axvspan(ci[0], ci[-1], color="#fbeef0"); ax.plot(L, ll, color=INK, lw=2.4); ax.axhline(cut, color=MUTE, lw=1, ls=DASH); ax.axvline(L[k], color=HOT, lw=1.8); ax.set_yticks([]); ax.grid(False); ax.set_ylim(ll[k] - 45, ll[k] + 4); ax.set_xticks([0, .5, 1]); ax.set_xlabel("λ (0이면 로그, 1이면 그대로)"); tag(ax, 1, "λ 고르기", sub=f"최고점 {L[k]:.2f} · 구간 {ci[0]:.2f}~{ci[-1]:.2f}", y=1.19)
    for i, (ax, v) in enumerate(zip(A[1:], (y, y ** (1 / 3)))):
        m = sm.OLS(v, X).fit(); s = m.get_influence().resid_studentized_internal; p = stats.shapiro(m.resid).pvalue; q, z, o = band(ax, s, m.df_resid); box(ax); ax.set_xlabel("정규분포라면 있을 자리"); print(o.sum(), p); tag(ax, i + 2, ["바꾸기 전", "세제곱근으로"][i], sub=f"띠를 벗어난 점 {o.sum()}개", y=1.19, c=INK if i else HOT)
    head(fig, "λ가 1/3 근처라서 세제곱근으로 바꿨어요", "왼쪽은 Box-Cox로 고른 λ, 오른쪽 두 장은 잔차 Q-Q 그림", "고객 60명 · 교육용 가상 데이터")
@reg("q3-transform-3")
def tr3():
    r = np.random.default_rng(17); n = 130; d = store(n, 17); d["dist"] = r.uniform(.1, 3, n); d["sales"] = 700 + 8 * d["size"] + 100 * d.flow - 520 * np.log(d.dist) + 1.5 * d.ad + r.normal(0, 150, n); m = smf.ols("sales ~ size + flow + ad + dist", d).fit(); fig, A = canvas(2, 2, 6.4, top=.81, bottom=.125, left=.1, hs=.72, ws=.22)
    for i, (ax, (k, u)) in enumerate(zip(A.flat, [("size", "면적(㎡)"), ("flow", "유동인구(천 명/일)"), ("ad", "광고비(만 원)"), ("dist", "역까지 거리(km)")])):
        c = m.params[k] * d[k] + m.resid; c = c - c.mean(); hot = k == "dist"; dots(ax, d[k], c, HOT if hot else GREY, 16); line(ax, d[k], c, MUTE, 2, ls=DASH); s = lowess(c, d[k], .55); ax.plot(s[:, 0], s[:, 1], color=INK, lw=2.4); ax.set_xlabel(u); tag(ax, i + 1, u.split("(")[0], sub="두 선이 갈라져요 → 변환 필요" if hot else "두 선이 거의 겹쳐요", y=1.24, c=HOT if hot else INK)
    f2 = smf.ols("sales ~ size + flow + ad + np.log(dist)", d).fit(); print(m.rsquared, f2.rsquared); [a.set_ylabel("성분 + 잔차") for a in A[:, 0]]; head(fig, "역까지 거리만 휘어져 있어요. 여기에 로그를 써요", "성분+잔차 그림: 점선은 회귀식이 그은 직선, 검은 선은 실제 모양", "가맹점 130곳 · 교육용 가상 데이터")
@reg("q3-transform-4")
def tr4():
    x = np.repeat(np.arange(1, 9), 2); r = np.random.default_rng(2); y = 12 - 1.8 * x + 1.15 * x ** 2 + r.normal(0, 2.2, 16); f = np.polyfit(x, y, 1); q = np.polyfit(x, y, 2); g = np.linspace(1, 8, 100); R = lambda b: 1 - ((y - np.polyval(b, x)) ** 2).sum() / ((y - y.mean()) ** 2).sum(); fig, ax = canvas(1, 1, 3.9, top=.79, bottom=.17, left=.08); ax.plot(g, np.polyval(f, g), color=MUTE, lw=2, ls=DASH); ax.plot(g, np.polyval(q, g), color=HOT, lw=2.8); dots(ax, x, y, INK, 36, zorder=5); print(f, q, R(f), R(q))
    badge(ax, 3.1, 5, 1); ax.text(3.3, 5, f"직선 R² {R(f):.2f}", va="center", color=SUB, fontweight="bold"); badge(ax, 5.8, np.polyval(q, 6.6) + 6, 2); ax.text(5.6, np.polyval(q, 6.6) + 6, f"제곱항 추가 R² {R(q):.2f}", ha="right", va="center", color=HOT, fontweight="bold"); ax.set_xlabel("처리기한을 넘긴 날수"); ax.set_ylabel("재문의율(%)"); head(fig, "늦을수록 재문의가 점점 더 빨리 늘어요", "제곱항 하나를 더하면 직선이 곡선이 돼요", FAKE)

@reg("q3-linreg-5")
def lin5():
    d = store(); m = smf.ols("sales ~ flow + size + ad", d).fit(); fig, A = canvas(1, 3, 4.4, top=.7, bottom=.25, left=.1, ws=.14, sharey=True); C = ["flow", "size", "ad"]
    for i, (ax, k, u) in enumerate(zip(A, C, ("천 명/일", "㎡", "만 원"))):
        o = " + ".join(c for c in C if c != k); a = smf.ols(f"{k} ~ {o}", d).fit().resid; b = smf.ols(f"sales ~ {o}", d).fit().resid; w = np.polyfit(a, b, 1)[0]; assert abs(w - m.params[k]) < 1e-6; dots(ax, a, b, HOT if i == 2 else GREY, 18); line(ax, a, b, INK); ax.set_xlabel(f"{NAME[k]}({u})\n나머지로 설명하고 남은 부분", fontsize=10); s1 = smf.ols(f"sales ~ {k}", d).fit().params[k]; print(k, w, m.pvalues[k], "단독", s1); tag(ax, i + 1, NAME[k], sub=f"기울기 {w:.1f} (혼자 넣으면 {s1:.1f})", y=1.17, c=HOT if i == 2 else INK)
    A[0].set_ylabel("매출에서 남은 부분(만 원)"); head(fig, "유동인구 몫을 빼면 광고비의 기울기가 확 줄어요", "추가변수 그림: 다른 변수로 설명되는 부분을 양쪽에서 뺀 뒤 그려요", STORE)
def four(): d = store(); r = np.random.default_rng(3); d["people"] = np.round(.09 * d["size"] + r.normal(0, .55, 120), 1); d["sales"] = d.sales + 60 * d.people - 330; return d
@reg("q3-collinear-1")
def col1():
    NAME["people"] = "직원 수"; A = smat(["sales", "size", "people", "flow"], four(), "면적과 직원 수는 거의 같은 정보예요", STORE, 5.4, True, [("size", "people")]); [A[i, j].annotate(str(n), (.12, .87), xycoords="axes fraction", ha="center", va="center", fontsize=9.5, fontweight="bold", color="white", bbox=dict(boxstyle="circle,pad=0.32", fc=INK, ec="white")) for n, (i, j) in enumerate([(2, 1), (1, 2), (3, 1)], 1)]
@reg("q3-collinear-2")
def col2():
    r = np.random.default_rng(5); fig, A = canvas(1, 2, 4.1, top=.7, bottom=.12, left=.03, ws=.08); a = r.normal(0, .12, 100)
    for i, (ax, b, p) in enumerate(zip(A, (r.normal(0, .12, 100), 1 - 2 * a + r.normal(0, .09, 100)), ((2.5, 2.5), (2.5, 2.5)))):
        dots(ax, a, b, GREY, 20); ax.scatter(*p, s=80, color=HOT, ec="white", zorder=5); q = np.corrcoef(a, b)[0, 1]; w = np.corrcoef(np.r_[a, p[0]], np.r_[b, p[1]])[0, 1]; bare(ax); ax.set_xlim(-1, 3); ax.set_ylim(-1, 3.2); print(q, w); F = lambda v: f"{v:.2f}".replace("-", "−"); ax.text(.05, .9, f"빨간 점 빼고 r = {F(q)}\n빨간 점 넣고 r = {F(w)}", transform=ax.transAxes, va="top", linespacing=1.6, fontsize=11); tag(ax, i + 1, ["없던 공선성이 생겨요", "있던 공선성이 가려져요"][i], sub=["점 하나가 둘을 엮어 놓았어요", "원래는 강한 음의 관계예요"][i], y=1.15, c=HOT); ax.set_xlabel("설명변수 1 (세로는 설명변수 2)")
    head(fig, "점 하나가 상관을 만들기도, 숨기기도 해요", "VIF를 보기 전에 산점도부터 확인하는 이유예요", FAKE)
@reg("q3-collinear-3")
def col3():
    d = four(); m = smf.ols("sales ~ size + people + flow + ad", d).fit(); K = ["size", "people", "flow", "ad"]; V = m.cov_params().loc[K, K].values; s = np.sqrt(np.diag(V)); R = V / np.outer(s, s); NAME["people"] = "직원 수"; fig, ax = canvas(1, 1, 4.6, top=.78, bottom=.1, left=.14, right=.72); print(R.round(2))
    for i in range(4):
        for j in range(4): v = R[i, j]; ax.scatter(j, i, s=2100 * abs(v) + 25, color=SOFT if i == j else HOT if abs(v) > .6 else PINK, zorder=3); ax.text(j, i + (0 if abs(v) > .25 else .3), f"{v:.2f}".replace("-", "−"), ha="center", va="center", fontweight="bold", color="white" if abs(v) > .6 and i != j else INK, zorder=4, fontsize=11)
    ax.set_xlim(-.6, 3.6); ax.set_ylim(3.6, -.6); L = [NAME[k] for k in K]; ax.set_xticks(range(4), L); ax.set_yticks(range(4), L); ax.grid(False); ax.spines["bottom"].set_visible(False); badge(ax, 1.43, -.43, 1); badge(ax, 3.43, 1.57, 2); fig.text(.745, .66, "① 면적과 직원 수", fontweight="bold", color=HOT); fig.text(.745, .6, "한쪽 계수가 커지면\n다른 쪽은 작아져요", va="top", linespacing=1.6, color=SUB); fig.text(.745, .4, "② 유동인구와 광고비", fontweight="bold", color=HOT); fig.text(.745, .34, "여기도 서로\n몫을 나눠 가져요", va="top", linespacing=1.6, color=SUB)
    head(fig, "두 계수가 시소를 타면 따로 해석하기 어려워요", "계수 추정값끼리의 상관 · 원이 클수록 강해요", STORE)
def ell(m, a, b): V = m.cov_params().loc[[a, b], [a, b]].values; w, U = np.linalg.eigh(V); t = np.linspace(0, 2 * np.pi, 300); return m.params[[a, b]].values[:, None] + U @ (np.sqrt(w * 2 * stats.f.ppf(.95, 2, m.df_resid))[:, None] * np.array([np.cos(t), np.sin(t)]))
@reg("q3-collinear-4")
def col4():
    d = four(); m = smf.ols("sales ~ size + people + flow", d).fit(); ci = m.conf_int(); fig, A = canvas(1, 2, 4.4, top=.7, bottom=.19, left=.1, ws=.3); U = dict(size="면적 계수", people="직원 수 계수", flow="유동인구 계수"); print(m.params, ci)
    for i, (ax, (a, b)) in enumerate(zip(A, [("size", "flow"), ("size", "people")])):
        e = ell(m, a, b); ax.fill(*e, color="#f3e4e7" if i else "#f3eeef"); ax.plot(*e, color=HOT if i else SUB, lw=2.4); ax.scatter(*m.params[[a, b]], color=INK, s=50, zorder=5); [ax.axvline(v, color=MUTE, lw=1, ls=DASH) for v in ci.loc[a]]; [ax.axhline(v, color=MUTE, lw=1, ls=DASH) for v in ci.loc[b]]; ax.set_xlabel(U[a]); ax.set_ylabel(U[b]); ax.grid(False); tag(ax, i + 1, ["둥글면 따로 읽어도 돼요", "길쭉하면 함께 읽어요"][i], sub=["면적과 유동인구", "면적과 직원 수"][i], y=1.17, c=HOT if i else INK)
    head(fig, "공선성이 있으면 신뢰영역이 비스듬히 길어져요", "타원은 두 계수를 함께 본 95% 영역 · 점선은 하나씩 본 95% 구간", STORE)
@reg("q3-interact-1")
def int1():
    r = np.random.default_rng(13); x = np.sort(r.uniform(1, 14, 70)); y = 80 + 14 * x + 62 * np.clip(x - 7, 0, None) + r.normal(0, 45, 70); f = sm.OLS(y, np.c_[np.ones(70), x, np.clip(x - 7, 0, None)]).fit(); print(f.params, np.polyfit(x, y, 1)); b = f.params; h = lambda v: b[0] + b[1] * v + b[2] * np.clip(v - 7, 0, None); fig, ax = canvas(1, 1, 4, top=.79, bottom=.17, left=.09); dots(ax, x, y, GREY, 26); line(ax, x, y, MUTE, 1.8, ls=DASH); g = np.array([1, 7, 14]); ax.plot(g, h(g), color=HOT, lw=2.8); ax.axvline(7, color=INK, lw=1.2, ls=DASH); T = ax.get_ylim()[1]
    badge(ax, 3.2, h(3.2) + 130, 1); ax.text(3.5, h(3.2) + 130, f"하루에 {b[1]:.0f}건씩", fontweight="bold", va="center"); badge(ax, 9.2, h(9.2) + 190, 2); ax.text(8.9, h(9.2) + 190, f"하루에 {b[1] + b[2]:.0f}건씩", ha="right", fontweight="bold", color=HOT, va="center", bbox=dict(fc="white", ec="none", pad=1)); ax.text(7.15, 25, "처리기한 7일", fontsize=10.5); ax.set_ylim(0); ax.set_xlabel("민원 처리에 걸린 날수"); ax.set_ylabel("재문의(건)"); head(fig, "기한 7일을 넘기면 재문의가 가파르게 늘어요", "꺾이는 지점에 변수 하나를 더 넣은 회귀(회색 점선은 직선 하나로 맞춘 것)", FAKE)
@reg("q3-interact-2")
def int2():
    g = np.array([0, 12]); fig, A = canvas(1, 2, 4, top=.69, bottom=.18, left=.1, ws=.12, sharey=True)
    for i, (ax, k, t, s) in enumerate(zip(A, (0, 55), ("평행: 더미만 넣었을 때", "벌어짐: 상호작용까지"), ("차이가 어디서나 300만 원", "차이가 300에서 960만 원으로"))): ax.plot(g, 500 + 90 * g, color=GREY, lw=3); ax.plot(g, 800 + (90 + k) * g, color=HOT, lw=3); ax.plot([1, 1], [590, 890 + k], color=INK, lw=1.4); ax.plot([11, 11], [1490, 1790 + 11 * k], color=INK, lw=1.4); ax.text(11.6, 500 + 90 * 11.4 - 520, "배달 안 함", color=SUB, fontweight="bold", ha="right"); ax.text(5.1, 800 + (90 + k) * 5.1 + 190, "배달함", color=HOT, fontweight="bold", ha="right"); ax.set_xlabel("유동인구(천 명/일)"); ax.set_ylim(0, 2700); tag(ax, i + 1, t, sub=s, y=1.17, c=HOT if i else INK)
    A[0].set_ylabel("기대 매출(만 원/월)"); head(fig, "그룹 차이가 일정하면 평행, 달라지면 벌어져요", "세로 검은 선이 두 그룹의 차이", "모형 설명용 그림")
def deliver(): r = np.random.default_rng(19); d = store(60, 19); d["dv"] = r.integers(0, 2, 60); d["sales"] = 520 + 85 * d.flow + d.dv * (120 + 62 * d.flow) + r.normal(0, 150, 60); return d
@reg("q3-interact-3")
def int3():
    d = deliver(); fig, A = canvas(1, 2, 4.2, top=.69, bottom=.18, left=.1, ws=.12, sharey=True); g = np.array([d.flow.min(), d.flow.max()])
    for i, (ax, F) in enumerate(zip(A, ("sales ~ flow + dv", "sales ~ flow * dv"))):
        m = smf.ols(F, d).fit(); [dots(ax, d.flow[d.dv == k], d.sales[d.dv == k], c, 26) for k, c in ((0, GREY), (1, HOT))]; [ax.plot(g, m.predict(pd.DataFrame(dict(flow=g, dv=k))), color=c, lw=2.6) for k, c in ((0, SUB), (1, HOT))]; print(m.params, m.pvalues, m.aic); ax.set_xlabel("유동인구(천 명/일)"); tag(ax, i + 1, ["평행하다고 보면", "기울기도 다르게 두면"][i], sub=f"AIC {m.aic:.0f} · 조정 R² {m.rsquared_adj:.2f}", y=1.17, c=HOT if i else INK)
    A[0].text(.04, .93, "배달함", color=HOT, fontweight="bold", transform=A[0].transAxes); A[0].text(.04, .85, "배달 안 함", color=SUB, fontweight="bold", transform=A[0].transAxes); A[0].set_ylabel("매출(만 원/월)"); head(fig, "사람이 많은 곳일수록 배달 효과가 더 커요", "같은 가맹점 60곳을 두 가지 식으로 맞춰 봤어요", "가맹점 60곳 · 교육용 가상 데이터")
@reg("q3-interact-4")
def int4():
    r = np.random.default_rng(23); d = store(75, 23); d["type"] = np.repeat(["카페", "음식점", "편의점"], 25); d["sales"] = 400 + 105 * d.flow + d.type.map({"카페": 0, "음식점": 420, "편의점": 190}) + r.normal(0, 130, 75); fig, A = canvas(1, 2, 4.2, top=.69, bottom=.18, left=.1, ws=.12, sharey=True); g = np.array([d.flow.min(), d.flow.max()]); CO = {"음식점": HOT, "편의점": COOL, "카페": MUTE}; from statsmodels.stats.anova import anova_lm; M = []
    for i, (ax, F) in enumerate(zip(A, ("sales ~ flow + C(type)", "sales ~ flow * C(type)"))):
        m = smf.ols(F, d).fit(); M.append(m); [(dots(ax, d.flow[d.type == k], d.sales[d.type == k], c, 24), ax.plot(g, m.predict(pd.DataFrame(dict(flow=g, type=k))), color=c, lw=2.4)) for k, c in CO.items()]; ax.set_xlabel("유동인구(천 명/일)"); tag(ax, i + 1, ["절편만 다르게", "기울기까지 다르게"][i], sub=f"AIC {m.aic:.0f} · 조정 R² {m.rsquared_adj:.2f}", y=1.17, c=INK if i else HOT); print(m.params)
    [A[0].text(.04, .93 - .08 * i, k, color=c, fontweight="bold", transform=A[0].transAxes) for i, (k, c) in enumerate(CO.items())]; print(anova_lm(*M)); A[0].set_ylabel("매출(만 원/월)"); head(fig, "세 업종의 기울기가 비슷하면 평행한 식이 나아요", "업종이 셋이면 더미변수는 둘: 하나는 기준이 돼요", "가맹점 75곳 · 교육용 가상 데이터")
@reg("q3-wls-1")
def wls1():
    r = np.random.default_rng(41); x = np.linspace(1, 10, 10); n = np.array([150, 130, 110, 90, 70, 50, 35, 25, 15, 10]); s = 14 / np.sqrt(n); y = 6 + .2 * x + .32 * x ** 2 + r.normal(0, s); w = 1 / s ** 2; g = np.linspace(1, 10, 100); f1 = sm.WLS(y, np.vander(x, 2), weights=w).fit(); f2 = sm.WLS(y, np.vander(x, 3), weights=w).fit(); fig = plt.figure(figsize=(7.6, 4.8)); ax = fig.add_axes([.08, .16, .5, .54]); B = [fig.add_axes([.68, .5, .3, .2]), fig.add_axes([.68, .16, .3, .2])]
    ax.errorbar(x, y, 1.96 * s, fmt="none", ecolor=SOFT, elinewidth=4, zorder=1); ax.plot(g, f1.predict(np.vander(g, 2)), color=SUB, lw=2, ls=DASH); ax.plot(g, f2.predict(np.vander(g, 3)), color=HOT, lw=2.8); ax.scatter(x, y, s=n * 1.3 + 14, color=INK, ec="white", zorder=5); ax.set_xlabel("연체 일수 구간"); ax.set_ylabel("연체율(%)"); print(f1.aic, f2.aic, f2.params, f2.pvalues); tag(ax, 1, "정확한 점을 더 믿어요", sub="점이 클수록 고객이 많고, 막대는 95% 구간", y=1.16)
    for i, (b, f, c) in enumerate(zip(B, (f1, f2), (SUB, HOT))): RES(b, x, f.wresid, c, 30); b.set_ylim(-3.5, 3.5); b.set_yticks([-2, 0, 2]); tag(b, i + 2, ["직선의 잔차: 조금 휘어요", "곡선의 잔차: 고르게"][i], y=1.22, c=INK if i == 0 else HOT)
    B[1].set_xlabel("연체 일수 구간"); head(fig, "가중회귀에서도 잔차에 모양이 있으면 식을 바꿔요", "회색 점선은 가중 직선, 빨간 선은 가중 곡선 · 오른쪽은 가중 잔차", FAKE)
@reg("q3-wls-2")
def wls2():
    r = np.random.default_rng(44); x = r.uniform(0, 24, 45); n = np.exp(r.uniform(np.log(4), np.log(400), 45)).round(); y = 62 + 1.1 * x + r.normal(0, 26 / np.sqrt(n)); X = sm.add_constant(x); o = sm.OLS(y, X).fit(); w = sm.WLS(y, X, weights=n).fit(); print(o.params, o.bse, w.params, w.bse); g = np.array([0, 24]); fig, ax = canvas(1, 1, 4.3, top=.8, bottom=.16, left=.08); ax.scatter(x, y, s=n * 1.1 + 10, color=PINK, alpha=.6, ec="white", lw=.8); ax.plot(g, o.params[0] + o.params[1] * g, color=INK, lw=2.2, ls=DASH); ax.plot(g, w.params[0] + w.params[1] * g, color=HOT, lw=2.8); badge(ax, 1.2, 100, 1); ax.text(1.9, 100, f"그냥 회귀: 기울기 {o.params[1]:.2f} (표준오차 {o.bse[1]:.2f})", va="center", fontweight="bold"); badge(ax, 1.2, 95, 2); ax.text(1.9, 95, f"가중회귀: 기울기 {w.params[1]:.2f} (표준오차 {w.bse[1]:.2f})", va="center", fontweight="bold", color=HOT); ax.set_xlabel("상담원 근속(개월)"); ax.set_ylabel("평균 만족도(점)"); ax.set_ylim(top=104); head(fig, "사람이 많은 평균을 더 믿으면 기울기가 또렷해져요", "점 하나는 상담팀 하나 · 점이 클수록 응답자가 많아요", "상담팀 45곳 · 교육용 가상 데이터")
@reg("q3-regul-c")
def regc():
    from scipy.optimize import minimize_scalar
    c = np.array([2.2, 1.0]); Q = np.array([[1, 0], [0, .62]]); t = np.linspace(0, 2 * np.pi, 721); L = lambda p: ((p - c[:, None]) ** 2 * np.diag(Q)[:, None]).sum(0); R = 1.2; S = [np.array([R * np.cos(t), R * np.sin(t)]), None]; q = np.linspace(0, 1, 721); V = R * np.array([[1, 0], [0, 1], [-1, 0], [0, -1], [1, 0]]); k = np.linspace(0, 4, 1601); S[1] = np.array([np.interp(k, range(5), V[:, 0]), np.interp(k, range(5), V[:, 1])]); fig, A = canvas(1, 2, 4.5, top=.71, bottom=.13, left=.07, ws=.18)
    for i, (ax, s) in enumerate(zip(A, S)):
        ax.fill(*s, color="#f3e4e7"); ax.plot(*s, color=HOT, lw=2); j = L(s).argmin(); p = s[:, j]; m = L(s).min(); [ax.plot(c[0] + np.sqrt(m * f) * np.cos(t), c[1] + np.sqrt(m * f / .62) * np.sin(t), color=INK if f == 1 else MUTE, lw=2 if f == 1 else 1.1) for f in (.15, .45, 1)]; ax.scatter(*c, color=INK, s=45, zorder=5); ax.text(c[0], c[1] + .17, "벌점 없는 해", ha="center", fontsize=9.8); ax.scatter(*p, color=HOT, s=95, ec="white", lw=1.5, zorder=6); print(p); ax.axhline(0, color=SUB, lw=.8); ax.axvline(0, color=SUB, lw=.8); ax.set_aspect("equal"); ax.set_xlim(-1.6, 3.7); ax.set_ylim(-1.6, 2.7); ax.set_xticks([0]); ax.set_yticks([0]); ax.grid(False); ax.set_xlabel("β₁"); ax.set_ylabel("β₂"); tag(ax, i + 1, ["Ridge: 동그란 울타리", "Lasso: 마름모 울타리"][i], sub=[f"β₁ {p[0]:.2f}, β₂ {p[1]:.2f}: 둘 다 줄어요", "β₂가 정확히 0이 돼요"][i], y=1.16, c=HOT if i else INK)
    head(fig, "울타리 모양 때문에 Lasso는 계수를 0으로 만들어요", "타원은 오차가 같은 곳, 색칠한 곳은 계수가 있을 수 있는 범위", "모형 설명용 그림")
def rich():
    r = np.random.default_rng(52); n = 90; size = r.normal(66, 16, n); P = np.c_[size, .09 * size + r.normal(0, .35, n), r.gamma(4, 1.5, n), r.normal(100, 25, n), r.uniform(1, 20, n), r.normal(0, 1, n)]; y = 9 * P[:, 0] + 110 * P[:, 2] + 1.6 * P[:, 3] + r.normal(0, 260, n); return (P - P.mean(0)) / P.std(0), y - y.mean(), ["면적", "직원 수", "유동인구", "광고비", "영업 연수", "무관한 값"]
@reg("q3-regul-1")
def reg1():
    from sklearn.linear_model import lasso_path
    X, y, N = rich(); n = len(y); C = [HOT, "#d17a88", COOL, "#7fa0b8", MUTE, "#c9bfc1"]; L = np.logspace(-1, 4, 160); a = np.array([np.linalg.solve(X.T @ X + l * np.eye(6), X.T @ y) for l in L]); al, b, _ = lasso_path(X, y, alphas=np.logspace(-.5, 2.6, 160)); b = b.T; fig, A = canvas(1, 2, 4.8, top=.71, bottom=.17, left=.09, right=.86, ws=.12, sharey=True); print(a[0].round(1), a[-1].round(1)); print([(N[j], round(al[np.where(abs(b[:, j]) > 0)[0].min()], 1)) for j in range(6)])
    for i, (ax, u, v) in enumerate(zip(A, (np.log10(L), np.log10(al)), (a, b))):
        [ax.plot(u, v[:, j], color=C[j], lw=2.6) for j in range(6)]; ax.axhline(0, color=INK, lw=1, ls=DASH); ax.set_xlabel("벌점 λ (오른쪽으로 갈수록 세져요)"); T = [0, 2, 4] if i == 0 else [0, 1, 2]; ax.set_xticks(T, [f"{10 ** v:,}" for v in T]); tag(ax, i + 1, ["Ridge", "Lasso"][i], sub=["모두 0에 다가가지만 0은 아니에요", "하나씩 정확히 0이 돼요"][i], y=1.14, c=HOT if i else INK)
    e = np.linspace(.98, .3, 6); [fig.text(.875, .2 + .5 * (e[k] - .3) / .68, N[j], color=C[j] if j < 5 else GREY, fontweight="bold", fontsize=10.5) for k, j in enumerate(np.argsort(-b[-1] if al[0] > al[-1] else -b[0]))]; A[0].set_ylabel("표준화한 계수"); head(fig, "벌점이 세질수록 계수가 0 쪽으로 모여요", "계수 경로: 선 하나가 변수 하나", "가맹점 90곳 · 교육용 가상 데이터")
@reg("q3-regul-2")
def reg2():
    from sklearn.linear_model import Ridge, Lasso, ElasticNet; from sklearn.model_selection import KFold
    r = np.random.default_rng(61); n = 70; X = r.normal(size=(n, 25)); X[:, 1] = .9 * X[:, 0] + .4 * X[:, 1]; X = (X - X.mean(0)) / X.std(0); y = X[:, :4] @ [3, 2, -2.5, 1.5] + r.normal(0, 3, n); y -= y.mean(); F = list(KFold(5, shuffle=True, random_state=1).split(X)); fig, A = canvas(1, 3, 4.4, top=.68, bottom=.19, left=.075, ws=.1, sharey=True)
    for i, (ax, (t, M, L)) in enumerate(zip(A, [("Ridge", lambda l: Ridge(alpha=l * n * .8), np.logspace(-2, 2, 45)), ("Lasso", lambda l: Lasso(alpha=l), np.logspace(-2, .75, 45)), ("엘라스틱넷", lambda l: ElasticNet(alpha=l, l1_ratio=.5), np.logspace(-2, 1.05, 45))])):
        E = np.array([[((y[b] - M(l).fit(X[a], y[a]).predict(X[b])) ** 2).mean() for a, b in F] for l in L]); m, s = E.mean(1), E.std(1, ddof=1) / 5 ** .5; k = m.argmin(); j = np.where(m <= m[k] + s[k])[0].max(); u = np.log10(L); ax.errorbar(u, m, s, fmt="none", ecolor=SOFT, elinewidth=2.5); ax.plot(u, m, color=INK, lw=2); ax.axvline(u[k], color=HOT, lw=1.6); ax.axvline(u[j], color=HOT, lw=1.6, ls=DASH); K = [int((abs(M(L[z]).fit(X, y).coef_) > 1e-8).sum()) for z in (k, j)]; print(t, m[k], L[k], L[j], K); T = [t_ for t_ in (-2, -1, 0, 1, 2) if u[0] <= t_ <= u[-1]]; ax.set_xticks(T, [f"{10.0 ** v:g}" for v in T]); ax.set_xlabel("벌점 λ (로그 눈금)"); tag(ax, i + 1, t, sub=f"남은 변수 {K[0]}개 → {K[1]}개", y=1.18, c=HOT if i else INK)
    A[0].set_ylabel("검증 오차(MSE)"); head(fig, "비슷한 점수라면 더 단순한 쪽을 골라요", "5겹 교차검증 · 실선은 오차가 가장 작은 λ, 점선은 1 표준오차 안에서 가장 센 λ", FAKE)
@reg("q3-cv-1")
def cv1():
    fig, ax = plt.subplots(figsize=(7.6, 6.9)); fig.subplots_adjust(left=.02, right=.98, top=.88, bottom=.06); ax.axis("off"); ax.set_xlim(0, 30); ax.set_ylim(33.2, 0); TR, TE = SOFT, HOT
    def row(y, cells, x0=8.4, txt=None): [ax.add_patch(plt.Rectangle((x0 + i * 1.04, y), .96, .92, fc=c, ec="none")) for i, c in enumerate(cells)]; txt and [ax.text(x0 + i * 1.04 + .48, y + .47, s, ha="center", va="center", fontsize=9, color="white" if c == TE else INK) for i, (s, c) in enumerate(zip(txt, cells))]
    def name(y, n, a, b): badge(ax, .5, y, n); ax.text(1.4, y, a, fontweight="bold", fontsize=12.5, va="center"); ax.text(1.4, y + .95, b, fontsize=9.8, color=SUB, va="top", linespacing=1.5)
    name(1.6, 1, "한 번 나누기", "빠르지만 운에\n흔들려요"); row(1.6, [TR] * 14 + [TE] * 6); name(6, 2, "K겹 교차검증", "K조각이 한 번씩\n시험을 봐요"); [row(5.4 + 1.12 * i, [TE if j // 4 == i else TR for j in range(20)]) for i in range(5)]; name(13.6, 3, "하나 빼기(LOOCV)", "한 줄씩 빼고\nn번 반복해요")
    [row(13 + 1.12 * i, [TE if j == i else TR for j in range(20)]) for i in range(3)]; ax.scatter([18.8] * 3, [16.55, 16.92, 17.29], s=7, color=SUB); row(17.6, [TR] * 19 + [TE]); name(21.2, 4, "부트스트랩", "다시 넣으며 뽑고, 안\n뽑힌 줄로 시험해요"); r = np.random.default_rng(3)
    for i in range(3): c = np.bincount(r.integers(0, 20, 20), minlength=20); row(20.6 + 1.12 * i, [TE if k == 0 else TR for k in c], txt=[str(k) for k in c]); print((c == 0).sum())
    name(26.6, 5, "세 덩어리", "고르기와 마지막\n시험을 나눠요"); row(26.6, [TR] * 12 + [PINK] * 4 + [TE] * 4); ax.text(8.4 + 6 * 1.04, 28.4, "학습", ha="center", color=SUB); ax.text(8.4 + 14 * 1.04, 28.4, "검증(고르기)", ha="center", color="#a86571"); ax.text(8.4 + 18.2 * 1.04, 28.4, "시험", ha="center", color=HOT, fontweight="bold"); ax.add_patch(plt.Rectangle((8.4, 30.6), .96, .92, fc=TR)); ax.text(9.8, 31.1, "배우는 데 쓴 줄", va="center"); ax.add_patch(plt.Rectangle((16, 30.6), .96, .92, fc=TE)); ax.text(17.4, 31.1, "점수를 매기는 데 쓴 줄", va="center")
    head(fig, "나누는 방법은 달라도, 배운 줄로 시험 보지 않아요", "칸 하나가 데이터 한 줄 · 부트스트랩의 숫자는 뽑힌 횟수", "분할 방식 설명용 그림")

def main():
    for n in sys.argv[1:] or FIG: print("==", n); FIG[n](); save(plt.gcf(), n + ".png")
if __name__ == "__main__": main()
