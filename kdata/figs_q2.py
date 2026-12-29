"""2권 필수 9절 그림. 실행: FONT_DIR=<Pretendard otf 폴더> python kdata/figs_q2.py [이름 …]
숫자는 v92(41441f8) 교재의 코드 블록을 그대로 실행해서 얻는다."""
import contextlib, io, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import stats
from figstyle import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = json.loads(subprocess.check_output(["git", "show", "41441f8:site/book/q2.json"], cwd=ROOT))
FAKE = "교육용 가상 데이터"
def run(sec, key):
    ns = {}; code = next(c for c in re.findall(r"^```python\n(.*?)^```", BOOK[sec]["body"], re.S | re.M) if key in c)
    with contextlib.redirect_stdout(io.StringIO()): exec(code, ns)
    return ns

def prob():
    k = np.arange(0, 9); p = stats.binom.pmf(k, 100, .02) * 100; more = stats.binom.sf(4, 100, .02) * 100
    fig, ax = plt.subplots(figsize=(7.6, 4)); fig.subplots_adjust(left=.03, right=.98, top=.76, bottom=.19)
    ax.bar(k, p, width=.74, color=[HOT] + [SOFT] * 4 + ["#c99aa3"] * 4)
    for i in (0, 3): ax.text(i, p[i] + .7, f"{p[i]:.1f}%", ha="center", fontweight="bold", fontsize=12.5, color=HOT if i == 0 else INK)
    ax.plot([4.65, 8.35], [6.2, 6.2], color=SUB, lw=1); ax.text(6.72, 7, f"5명 이상은 모두 더해 {more:.1f}%", ha="center", fontweight="bold", color=SUB)
    ax.set_xticks(k, [f"{i}명" for i in k]); ax.set_yticks([]); ax.grid(False); ax.set_ylim(0, 31); ax.set_xlim(-.6, 8.6); ax.set_xlabel("방문자 100명 중 구매한 사람 수")
    badge(ax, 0, p[0] + 5, 1); badge(ax, 3, p[3] + 5, 2); badge(ax, 4.75, 7.5, 3)
    head(fig, "100명이 와도 아무도 안 사는 날이 13%나 돼요", "한 사람이 살 확률이 2%일 때, 구매자 수마다 나올 확률", "이항분포로 계산"); save(fig, "q2-prob-1.png")

def sampling():
    pop = np.random.default_rng(0).lognormal(4, 0.9, 200_000); rng = np.random.default_rng(0); pop = rng.lognormal(4, 0.9, 200_000)
    fig, A = plt.subplots(3, 1, figsize=(7.6, 4.6), sharex=True); fig.subplots_adjust(left=.17, right=.97, top=.8, bottom=.15, hspace=.12); B = np.arange(0, 221, 4)
    for i, (n, ax) in enumerate(zip([5, 30, 200], A)):
        m = rng.choice(pop, size=(5000, n)).mean(axis=1); ax.hist(m, bins=B, color=[SOFT, "#c99aa3", HOT][i], rwidth=.92); ax.axvline(pop.mean(), color=INK, lw=1.2, ls=(0, (4, 3)))
        ax.set_yticks([]); ax.grid(False); ax.set_xlim(0, 220); h = ax.get_ylim()[1]; ax.set_ylim(0, h * 1.12)
        ax.text(-.02, .42, f"{n}건씩 뽑아\n평균 내기", transform=ax.transAxes, ha="right", va="center", fontsize=11, fontweight="bold", color=HOT if i == 2 else INK, linespacing=1.4)
        ax.text(.99, .62, f"흔들림 {m.std():.2f}", transform=ax.transAxes, ha="right", va="center", fontsize=12, fontweight="bold", color=HOT if i == 2 else SUB); badge(ax, 163, h * .7, i + 1); print(n, m.std())
    A[2].set_xlabel("표본의 평균 (점선은 전체의 진짜 평균)")
    head(fig, "많이 뽑을수록 평균이 진짜 값 근처로 모여요", "표본의 평균을 5,000번씩 구해 쌓은 모양 · 흔들림은 평균들의 표준편차", FAKE); save(fig, "q2-sampling-1.png")

def ci():
    R = [("실험 1", "차이도 있고, 클 수도 있어요", 3.1, .4, 5.8, HOT), ("실험 2", "차이는 있는데 너무 작아요", .3, .1, .5, HOT), ("실험 3", "넓어서 아직 몰라요", 2.0, -1.5, 5.5, MUTE)]
    fig, ax = plt.subplots(figsize=(7.6, 4.2)); fig.subplots_adjust(left=.03, right=.98, top=.7, bottom=.16)
    ax.axvspan(1, 7, color="#fbeef0", lw=0, zorder=0); ax.axvline(0, color=INK, lw=1.3); ax.axvline(1, color=HOT, lw=1.3, ls=(0, (4, 3)))
    for i, (n, t, m, a, b, c) in enumerate(R):
        ax.plot([a, b], [i, i], color=c, lw=5, solid_capstyle="round", zorder=3); ax.scatter(m, i, s=110, color=c, ec="white", lw=1.5, zorder=4)
        ax.text(-5.9, i - .13, n, fontweight="bold", va="center", fontsize=12); ax.text(-5.9, i + .17, t, va="center", fontsize=10.2, color=SUB); badge(ax, 1.4 if i == 1 else b + .45, i, i + 2)
    ax.text(-.12, -.72, "차이 없음(0)", ha="right", va="center", fontsize=10); ax.text(1.12, -.72, "의미 있는 최소 효과 +1.0%p", va="center", fontsize=10, color=HOT, fontweight="bold"); badge(ax, 0, -1.02, 1)
    ax.set_ylim(2.5, -.95); ax.set_xlim(-6, 7); ax.set_yticks([]); ax.grid(False); ax.set_xticks(range(-1, 7), [f"{x:+d}%p" if x else "0" for x in range(-1, 7)])
    head(fig, "구간이 0을 넘는지, 기준선을 넘는지 따로 봐요", "B에서 A를 뺀 전환율 차이 · 점은 추정값, 선은 95% 구간", "교육용 가상 실험"); save(fig, "q2-ci-1.png")

def test():
    k = np.arange(34, 67); p = stats.binom.pmf(k, 100, .5) * 100; one = stats.binom.sf(59, 100, .5) * 100
    fig, ax = plt.subplots(figsize=(7.6, 4)); fig.subplots_adjust(left=.03, right=.98, top=.76, bottom=.19)
    ax.bar(k, p, width=.82, color=[HOT if i >= 60 else "#c99aa3" if i <= 40 else SOFT for i in k])
    ax.annotate(f"60번 이상\n{one:.1f}%", (61, 1.15), (63.4, 3.6), ha="center", fontweight="bold", color=HOT, fontsize=12, arrowprops=dict(arrowstyle="-", color=HOT, lw=1)); ax.annotate(f"40번 이하\n{one:.1f}%", (39, 1.15), (36.6, 3.6), ha="center", fontweight="bold", color="#a86571", fontsize=12, arrowprops=dict(arrowstyle="-", color="#c99aa3", lw=1))
    badge(ax, 50, 8.6, 1); badge(ax, 63.4, 5.5, 2); badge(ax, 36.6, 5.5, 3)
    ax.set_ylim(0, 9.2); ax.set_yticks([]); ax.grid(False); ax.set_xticks([40, 50, 60], ["40번", "50번", "60번"]); ax.set_xlabel("공정한 동전을 100번 던졌을 때 앞면이 나온 횟수")
    head(fig, "공정한 동전도 이만큼 쏠리는 일이 5.7%는 있어요", "막대 높이는 그 횟수가 나올 확률 · 색칠한 양쪽을 더하면 p-value", "이항분포로 계산"); save(fig, "q2-test-1.png"); print(one * 2)

def ttest():
    fig, A = plt.subplots(1, 2, figsize=(7.6, 4)); fig.subplots_adjust(left=.03, right=.98, top=.6, bottom=.17, wspace=.08)
    for i, (ax, t, B, name) in enumerate([(A[0], run("q2-ttest", "gamma(2.0, 15.0, 400)"), np.arange(0, 121, 6), "400명씩"), (A[1], run("q2-ttest", "400_000"), np.arange(-20, 121, 4), "40만 명씩")]):
        a, b, d = t["a"], t["b"], t["d"]
        ax.hist(a, bins=B, density=True, color=SOFT); ax.hist(b, bins=B, density=True, histtype="step", color=HOT, lw=2)
        for v, c in [(a.mean(), SUB), (b.mean(), HOT)]: ax.axvline(v, color=c, lw=1.5, ls=(0, (4, 3)))
        ax.set_yticks([]); ax.grid(False); ax.set_xlim(B[0], B[-1]); ax.set_xticks([0, 50, 100]); ax.set_xlabel("1인당 결제액(천 원)" if i == 0 else "값")
        ax.annotate(str(i + 1), (.03, 1.24), xycoords="axes fraction", ha="center", va="center", fontsize=9.5, fontweight="bold", color="white", bbox=dict(boxstyle="circle,pad=0.32", fc=INK, ec="white"))
        ax.text(.08, 1.24, f"{name} · 효과 크기 d = {d:.2f}", transform=ax.transAxes, fontweight="bold", va="center", fontsize=12, color=HOT if i == 0 else INK); ax.text(.08, 1.11, ["평균이 눈에 보이게 옮겨 갔어요", "두 모양이 거의 똑같이 겹쳐요"][i], transform=ax.transAxes, va="center", fontsize=10.5, color=SUB); print(d, t["res"].pvalue)
    head(fig, "둘 다 p는 아주 작지만, 차이의 크기는 달라요", "회색은 A, 빨간 선은 B · 점선은 각 평균", FAKE); save(fig, "q2-ttest-1.png")

def chisq():
    V = [180, 210, 260]; E = 650 / 3; fig, ax = plt.subplots(figsize=(7.6, 3.9)); fig.subplots_adjust(left=.03, right=.97, top=.76, bottom=.14)
    ax.bar(range(3), V, width=.5, color=["#c99aa3", SOFT, HOT]); ax.plot([-.5, 2.5], [E, E], color=INK, lw=1.4, ls=(0, (4, 3))); ax.text(2.55, E, f"관계가 없다면\n모두 {E:.0f}명", va="center", fontsize=10.5, linespacing=1.4)
    for i, v in enumerate(V):
        r = (v - E) / np.sqrt(E); ax.text(i, v / 2, f"{v}명", ha="center", va="center", fontsize=14, fontweight="bold", color="white" if i == 2 else INK); ax.text(i, max(v, E) + 12, f"잔차 {r:+.2f}".replace("-", "−"), ha="center", fontweight="bold", color=[SUB, MUTE, HOT][i], fontsize=11.5)
    badge(ax, 2.62, E + 42, 1); badge(ax, 1.68, 285 - 6, 2); badge(ax, -.33, E + 19, 3)
    ax.set_xlim(-.55, 3.1); ax.set_ylim(0, 300); ax.set_yticks([]); ax.grid(False); ax.set_xticks(range(3), ["무료", "베이직", "프로"], fontsize=12)
    head(fig, "프로는 예상보다 많이, 무료는 적게 남았어요", "요금제마다 1,000명 중 3개월 뒤에도 남은 사람 수", FAKE); save(fig, "q2-chisq-1.png")

def power():
    from statsmodels.stats.power import NormalIndPower as P
    from statsmodels.stats.proportion import proportion_effectsize as es
    n = np.linspace(500, 200_000, 300); fig, ax = plt.subplots(figsize=(7.6, 4.3)); fig.subplots_adjust(left=.075, right=.98, top=.77, bottom=.17)
    ax.axhline(80, color=INK, lw=1.2, ls=(0, (4, 3))); ax.text(97, 82.5, "목표 80%", ha="center", fontsize=10.5, fontweight="bold")
    for i, (p1, c) in enumerate([(.044, HOT), (.042, "#8b8083")]):
        h = es(p1, .04); ax.plot(n / 1e3, P().power(h, n, .05) * 100, color=c, lw=2.8); x = P().solve_power(h, alpha=.05, power=.8) / 1e3; ax.plot([x, x], [0, 80], color=c, lw=1.2, ls=":"); ax.scatter(x, 80, s=80, color=c, ec="white", zorder=5)
        ax.text(x - 2, 6, f"{x * 1000:,.0f}명", ha="right" if i else "left", fontweight="bold", color=c if c == HOT else SUB, fontsize=12) if i else ax.text(x + 2, 6, f"{x * 1000:,.0f}명", fontweight="bold", color=c, fontsize=12); badge(ax, x, 89, i + 1)
    ax.text(44, 66, "4.0% → 4.4%", color=HOT, fontweight="bold", fontsize=11.5); ax.text(106, 55, "4.0% → 4.2%", color=SUB, fontweight="bold", fontsize=11.5)
    y = P().power(es(.044, .04), 5000, .05) * 100; ax.scatter(5, y, s=70, color=INK, ec="white", zorder=6); badge(ax, 11.5, y - 2, 3)
    ax.set_ylim(0, 104); ax.set_xlim(-2, 201); ax.set_yticks([0, 50, 100], ["0", "50", "100%"]); ax.set_xticks([0, 50, 100, 150, 200], ["0", "5만", "10만", "15만", "20만"]); ax.set_xlabel("그룹당 사람 수(명)")
    head(fig, "찾으려는 차이가 절반이면 사람은 네 배 필요해요", "검정력: 진짜 차이가 있을 때 그걸 찾아낼 확률(%)", "정규 근사로 계산"); save(fig, "q2-power-1.png"); print(y)

def multi():
    m = np.arange(1, 21); f = (1 - .95 ** m) * 100; fig, ax = plt.subplots(figsize=(7.6, 3.9)); fig.subplots_adjust(left=.03, right=.98, top=.76, bottom=.18)
    ax.bar(m, f, width=.72, color=["#c99aa3"] + [SOFT] * 18 + [HOT]); ax.text(1, f[0] + 2.5, f"{f[0]:.0f}%", ha="center", fontweight="bold", fontsize=13); ax.text(20, f[-1] + 2.5, f"{f[-1]:.0f}%", ha="center", fontweight="bold", fontsize=13, color=HOT)
    badge(ax, 1, f[0] + 14, 1); badge(ax, 20, f[-1] + 14, 2); ax.set_xticks([1, 5, 10, 15, 20], ["1번", "5번", "10번", "15번", "20번"]); ax.set_yticks([]); ax.grid(False); ax.set_ylim(0, 85); ax.set_xlim(.3, 20.7); ax.set_xlabel("검정한 횟수")
    head(fig, "효과가 전혀 없어도, 20번 보면 하나쯤 걸려요", "하나라도 우연히 '유의'가 나올 확률 · 한 번에 5%씩 틀릴 때", "서로 독립인 검정으로 계산"); save(fig, "q2-multi-1.png")

def ab():
    nA, nB = 40_210, 40_088; R = [("구매 전환율", "주 지표", 1520 / nA, 1641 / nB, None), ("1인당 매출", "보조 지표", 31.2, 32.0, (88.0, 90.5)), ("환불률", "가드레일", 152 / nA, 197 / nB, None), ("페이지 로딩", "가드레일", 1.82, 1.84, (.9, .9))]
    fig, ax = plt.subplots(figsize=(7.6, 4.3)); fig.subplots_adjust(left=.2, right=.98, top=.77, bottom=.13); ax.axvline(0, color=INK, lw=1.3)
    for i, (n, k, a, b, s) in enumerate(R):
        se = np.sqrt(a * (1 - a) / nA + b * (1 - b) / nB) if s is None else np.sqrt(s[0] ** 2 / nA + s[1] ** 2 / nB); m, w = (b - a) / a * 100, 1.96 * se / a * 100; c = [INK, MUTE, HOT, MUTE][i]; print(n, m, m - w, m + w)
        ax.plot([m - w, m + w], [i, i], color=c, lw=5, solid_capstyle="round", zorder=3); ax.scatter(m, i, s=110, color=c, ec="white", lw=1.5, zorder=4); ax.text(m + w + 1.6, i, f"+{m:.1f}%", va="center", fontweight="bold", fontsize=12.5, color=c if i in (0, 2) else SUB)
        ax.text(-.125, i - .13, n, transform=ax.get_yaxis_transform(), fontweight="bold", va="center", ha="center", fontsize=12); ax.text(-.125, i + .2, k, transform=ax.get_yaxis_transform(), va="center", ha="center", fontsize=10, color=SUB)
        ax.annotate(str(i + 1), (-.02, i), xycoords=("axes fraction", "data"), ha="center", va="center", fontsize=9.5, fontweight="bold", color="white", annotation_clip=False, bbox=dict(boxstyle="circle,pad=0.32", fc=INK, ec="white"))
    ax.set_ylim(3.5, -.6); ax.set_xlim(-6, 64); ax.set_yticks([]); ax.grid(False); ax.set_xticks([0, 20, 40, 60], ["변화 없음", "+20%", "+40%", "+60%"])
    head(fig, "구매는 늘었지만 환불이 더 크게 늘었어요", "A와 견준 B의 변화(%) · 점은 추정값, 선은 95% 구간", "교육용 가상 실험"); save(fig, "q2-ab-1.png")

ALL = dict(prob=prob, sampling=sampling, ci=ci, test=test, ttest=ttest, chisq=chisq, power=power, multi=multi, ab=ab)
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
