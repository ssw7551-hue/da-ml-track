"""3권 필수 13절 그림. 실행: FONT_DIR=<Pretendard otf 폴더> python kdata/figs_q3.py [이름 …]
숫자는 v92(41441f8) 교재의 코드 블록을 그대로 실행해서 얻는다(이름에 '설명용'이 붙은 그림만 따로 만든다)."""
import contextlib, io, json, os, re, subprocess, sys, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from matplotlib.patches import Rectangle, FancyArrowPatch
from figstyle import *
warnings.simplefilter("ignore")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = {}
for q in (3, 4): BOOK.update(json.loads(subprocess.check_output(["git", "show", f"41441f8:site/book/q{q}.json"], cwd=ROOT)))
FAKE, KG, PINK = "교육용 가상 데이터", "보증 데이터 · 교육용 가상 데이터", "#c99aa3"
F = {}
def reg(name):
    def d(f): F[name] = f; return f
    return d
def run(sec, key):
    ns = {}; code = next(c for c in re.findall(r"^```python\n(.*?)^```", BOOK[sec]["body"], re.S | re.M) if key in c)
    with contextlib.redirect_stdout(io.StringIO()): exec(code, ns)
    return ns
def sub(ax, n, t, s="", c=INK, y=1.09):
    """작은 그림의 번호와 제목. 제목 밑에 작은 설명 한 줄"""
    W = ax.get_position().width * ax.figure.get_figwidth(); H = ax.get_position().height * ax.figure.get_figheight()
    ax.annotate(str(n), (.13 / W, 1 + .42 / H), xycoords="axes fraction", ha="center", va="center", fontsize=9.5, fontweight="bold", color="white", bbox=dict(boxstyle="circle,pad=0.32", fc=INK, ec="white"), annotation_clip=False)
    ax.text(.33 / W, 1 + .42 / H, t, transform=ax.transAxes, fontweight="bold", va="center", fontsize=11.5, color=c)
    if s: ax.text(.33 / W, 1 + .2 / H, s, transform=ax.transAxes, va="center", fontsize=9.8, color=SUB)

@reg("q3-linreg-6")
def ovb():
    t = run("q3-linreg", "season = r.normal"); ad, s, y = t["ad"], t["season"], t["sales"]; k = np.arange(0, 2000, 3)
    b1 = np.polyfit(ad, y, 1); fig, A = plt.subplots(1, 2, figsize=(7.6, 4), sharey=True); fig.subplots_adjust(left=.075, right=.98, top=.66, bottom=.2, wspace=.1)
    G = [(s < -.7, "비수기", COOL), ((s > -.35) & (s < .35), "보통", MUTE), (s > .7, "성수기", HOT)]; xs = np.array([-1.2, 5.2])
    A[0].scatter(ad[k], y[k], s=8, color=SOFT, lw=0); A[0].plot(xs, np.polyval(b1, xs), color=INK, lw=2.4); A[0].text(5.3, np.polyval(b1, 5.2) - 9.5, f"기울기 {b1[0]:.2f}", ha="right", fontweight="bold", fontsize=12)
    for m, n, c in G:
        q = np.where(m)[0][::4]; A[1].scatter(ad[q], y[q], s=8, color=c, alpha=.28, lw=0); x0 = np.percentile(ad[m], [3, 97]); f = lambda v: t["beta"][0] + t["beta"][1] * v + t["beta"][2] * s[m].mean(); A[1].plot(x0, f(x0), color=c, lw=2.6); A[1].text(x0[1] + .12, f(x0[1]), n, color=c, fontweight="bold", va="center")
    for a in A: a.set_xlim(-2, 6.4); a.set_xlabel("광고비"); a.set_ylim(-3, 28); a.set_xticks([-2, 0, 2, 4, 6])
    A[0].set_ylabel("매출"); sub(A[0], 1, "성수기를 빼먹으면", "모두 한 줄로 이어 보게 돼요"); sub(A[1], 2, f"성수기를 넣으면 기울기 {t['beta'][1]:.2f}", "비슷한 때끼리 비교해요", HOT)
    head(fig, "성수기를 빼면 광고 효과가 2.4배로 부풀어요", "가맹점 매출과 광고비 · 정답 기울기는 1.0이에요", FAKE); save(fig, "q3-linreg-6.png"); print(b1, t["beta"])

@reg("q3-diag-1")
def diag():
    import statsmodels.api as sm; from scipy import stats
    t = run("q3-diag", "default_rng(3)"); r = np.random.default_rng(11); x = t["x"]; ok = 5 + 2 * x + r.normal(0, 2, 300); m0 = sm.OLS(ok, t["X"]).fit(); m1 = t["ols"]
    fig, A = plt.subplots(2, 2, figsize=(7.6, 6.3)); fig.subplots_adjust(left=.08, right=.98, top=.78, bottom=.11, hspace=.72, wspace=.2)
    for a, m, c in ((A[0, 0], m0, MUTE), (A[0, 1], m1, HOT)): a.axhline(0, color=INK, lw=1); a.scatter(m.fittedvalues, m.resid, s=11, color=c, alpha=.6, lw=0); a.set_ylim(-17, 17); a.set_xlabel("예측값"); a.set_yticks([-10, 0, 10])
    u = np.linspace(7, 25, 50); [A[0, 1].plot(u, g * (u - 5) / 2 * .6 * 2, color=INK, lw=1, ls=(0, (4, 3))) for g in (1, -1)]; A[0, 0].set_ylabel("잔차")
    q, z = stats.probplot((m1.resid - m1.resid.mean()) / m1.resid.std())[0]; a = A[1, 0]; a.plot([-3, 3], [-3, 3], color=INK, lw=1.2); bad = (abs(z - q) > .25) & (abs(q) > 1.8); a.scatter(q, z, s=12, color=MUTE, lw=0); a.scatter(q[bad], z[bad], s=18, color=HOT, lw=0, zorder=3); a.set_xlabel("정규분포라면"); a.set_ylabel("실제 잔차(표준화)")
    x2 = r.uniform(1, 10, 60); y2 = 5 + 2 * x2 + r.normal(0, 2, 60); x2[-1], y2[-1] = 20, 12; d = sm.OLS(y2, sm.add_constant(x2)).fit().get_influence().cooks_distance[0]; a = A[1, 1]; a.bar(range(1, 61), d, color=[HOT if v > 1 else SOFT for v in d], width=.8); a.set_xlabel("관측 번호"); a.set_ylabel("쿡의 거리"); a.text(57.5, d[-1] * .93, f"60번 {d[-1]:.1f}\n나머지는 {np.sort(d)[-2]:.2f} 이하", ha="right", va="top", color=HOT, fontweight="bold", fontsize=10.5)
    sub(A[0, 0], 1, "괜찮은 잔차", "폭이 고르고 무늬가 없어요"); sub(A[0, 1], 2, "깔때기 잔차", "오른쪽으로 갈수록 벌어져요", HOT); sub(A[1, 0], 3, "Q-Q 그림", "끝이 선에서 벗어나요"); sub(A[1, 1], 4, "쿡의 거리", "한 점만 혼자 솟았어요", HOT)
    head(fig, "잔차에 무늬가 있으면 모형이 놓친 게 있어요", "회귀를 맞춘 다음 보는 그림 네 가지", FAKE); save(fig, "q3-diag-1.png"); print(np.sort(d)[-3:], t["lm_p"], z[:2], z[-2:])

@reg("q3-biasvar-1")
def learn():
    t = run("q3-biasvar", "learning_curve(est"); from sklearn.model_selection import learning_curve; from sklearn.tree import DecisionTreeClassifier; from sklearn.linear_model import LogisticRegression
    fig, A = plt.subplots(1, 2, figsize=(7.6, 4), sharey=True); fig.subplots_adjust(left=.09, right=.98, top=.66, bottom=.19, wspace=.1)
    for i, (a, e, n, s) in enumerate(((A[0], DecisionTreeClassifier(random_state=0), "깊은 나무", "외웠어요: 간격이 넓어요"), (A[1], LogisticRegression(max_iter=1000), "로지스틱", "붙었어요: 둘 다 낮게 멈춰요"))):
        z, tr, va = learning_curve(e, t["X"], t["y"], cv=5, train_sizes=[.1, .25, .4, .6, .8, 1.], scoring="accuracy"); tr, va = tr.mean(1), va.mean(1)
        a.fill_between(z, va, tr, color="#fbeef0", lw=0); a.plot(z, tr, "-o", color=MUTE, lw=2, ms=5); a.plot(z, va, "-o", color=HOT, lw=2.4, ms=5); a.set_xlabel("배운 자료 수(건)"); a.set_xticks([500, 1500, 2500, 3200], ["500", "1,500", "2,500", "3,200"]); a.set_ylim(.74, 1.03); a.set_xlim(200, 3350); sub(a, i + 1, n, s)
        if i == 0: a.text(3200, .975, "학습 1.00", ha="right", color=SUB, fontweight="bold"); a.text(3200, va[-1] - .032, f"검증 {va[-1]:.2f}", ha="right", color=HOT, fontweight="bold"); a.text(1900, .905, f"간격 {tr[-1] - va[-1]:.2f}", ha="center", color=HOT)
        else: a.text(3200, tr[-1] + .015, f"학습 {tr[-1]:.2f}", ha="right", color=SUB, fontweight="bold"); a.text(3200, va[-1] - .032, f"검증 {va[-1]:.2f}", ha="right", color=HOT, fontweight="bold")
    A[0].set_ylabel("정확도"); A[0].set_yticks([.75, .8, .85, .9, .95, 1])
    head(fig, "간격이 넓으면 외운 거고, 낮게 붙으면 단순한 거예요", "자료를 늘려 가며 잰 학습 점수와 검증 점수", FAKE); save(fig, "q3-biasvar-1.png")

@reg("q3-biasvar-2")
def depth():
    t = run("q3-biasvar", "DecisionTreeClassifier(max_depth=d"); from sklearn.tree import DecisionTreeClassifier; from sklearn.metrics import roc_auc_score as auc
    D = (1, 3, 6, 12, None); R = [(auc(t["ytr"], m.predict_proba(t["Xtr"])[:, 1]), auc(t["yte"], m.predict_proba(t["Xte"])[:, 1])) for m in (DecisionTreeClassifier(max_depth=d, min_samples_leaf=5, random_state=0).fit(t["Xtr"], t["ytr"]) for d in D)]; R = np.array(R); x = np.arange(5)
    fig, a = plt.subplots(figsize=(7.6, 4)); fig.subplots_adjust(left=.08, right=.9, top=.77, bottom=.17)
    a.fill_between(x, R[:, 1], R[:, 0], color="#fbeef0", lw=0); a.plot(x, R[:, 0], "-o", color=MUTE, lw=2, ms=6); a.plot(x, R[:, 1], "-o", color=HOT, lw=2.6, ms=6)
    a.text(4.12, R[4, 0], f"학습\n{R[4, 0]:.3f}", va="center", color=SUB, fontweight="bold"); a.text(4.12, R[4, 1], f"검증\n{R[4, 1]:.3f}", va="center", color=HOT, fontweight="bold")
    a.text(1, R[1, 1] - .075, f"검증 최고 {R[1, 1]:.3f}", ha="center", color=HOT, fontweight="bold"); badge(a, 0, R[0, 0] + .05, 1); badge(a, 1, R[1, 0] + .05, 2); badge(a, 3, R[3, 1] - .05, 3)
    a.set_xticks(x, ["깊이 1", "깊이 3", "깊이 6", "깊이 12", "제한 없음"]); a.set_ylim(.5, 1.02); a.set_xlim(-.25, 4.1); a.set_ylabel("AUC")
    head(fig, "학습 점수는 계속 오르는데 검증 점수는 꺾여요", "나무의 깊이를 늘리며 잰 AUC", KG); save(fig, "q3-biasvar-2.png"); print(R.round(3))

@reg("q3-logit-c")
def scurve():
    fig, A = plt.subplots(1, 2, figsize=(7.6, 3.9), sharey=True); fig.subplots_adjust(left=.09, right=.98, top=.65, bottom=.2, wspace=.1); r = np.random.default_rng(4); x = r.uniform(400, 950, 160); p = 1 / (1 + np.exp((x - 640) / 45)); y = (r.random(160) < p).astype(float); b = np.polyfit(x, y, 1); u = np.linspace(380, 970, 200)
    for a in A: a.scatter(x, y + r.normal(0, .012, 160), s=12, color=MUTE, alpha=.5, lw=0); a.axhspan(1.0, 1.4, color="#fbeef0", lw=0); a.axhspan(-.45, 0, color="#fbeef0", lw=0); a.set_ylim(-.35, 1.35); a.set_xlim(380, 970); a.set_xlabel("신용점수"); a.set_yticks([0, .5, 1], ["0%", "50%", "100%"])
    A[0].plot(u, np.polyval(b, u), color=INK, lw=2.4); A[0].text(395, -.18, "확률이 0% 아래로?", va="center", color=HOT, fontweight="bold"); 
    from sklearn.linear_model import LogisticRegression; m = LogisticRegression(C=1e6, max_iter=5000).fit((x[:, None] - 650) / 100, y); A[1].plot(u, m.predict_proba((u[:, None] - 650) / 100)[:, 1], color=HOT, lw=2.6); A[1].text(960, .1, "0%와 100% 사이", ha="right", color=HOT, fontweight="bold")
    A[0].set_ylabel("사고가 날 확률"); sub(A[0], 1, "직선으로 그으면", "분홍 칸은 말이 안 되는 확률이에요"); sub(A[1], 2, "S자로 구부리면", "늘 0과 100% 사이에 있어요", HOT)
    head(fig, "확률은 직선보다 S자가 잘 맞아요", "점 하나가 기업 하나 · 위에 있으면 사고, 아래에 있으면 정상", "설명용으로 만든 그림"); save(fig, "q3-logit-c.png"); print(np.polyval(b, [950]))

@reg("q3-logit-1")
def forest():
    o = run("q3-logit", "Treatment('제조업')")["out"]; P = [("log_debt", "부채비율(로그) +1"), ("young", "업력 2년 미만"), ("업종:숙박및음식점업", "숙박·음식점업"), ("업종:건설업", "건설업"), ("업종:도매및소매업", "도소매업"), ("old", "업력 30년 초과"), ("업종:정보통신업", "정보통신업"), ("credit", "신용점수 +100점")]
    fig, a = plt.subplots(figsize=(7.6, 4.8)); fig.subplots_adjust(left=.235, right=.9, top=.77, bottom=.14); a.set_xscale("log"); a.axvline(1, color=INK, lw=1.3)
    for i, (k, n) in enumerate(P):
        v, l, h = o.loc[k, ["오즈비", "95% 하한", "95% 상한"]]; c = MUTE if l < 1 < h else HOT if v > 1 else COOL
        a.plot([l, h], [i, i], color=c, lw=4, solid_capstyle="round"); a.scatter(v, i, s=85, color=c, ec="white", lw=1.4, zorder=4); a.text(3.35, i, f"{v:.2f}배", va="center", fontweight="bold", color=c, clip_on=False); a.text(.355, i, n, ha="right", va="center", fontsize=11)
    a.set_xlim(.38, 3.2); a.set_ylim(len(P) - .5, -.7); a.set_yticks([]); a.grid(False); a.set_xticks([.5, 1, 2, 3], ["0.5배", "1배(차이 없음)", "2배", "3배"]); a.minorticks_off(); a.xaxis.set_minor_formatter(lambda *_: "")
    badge(a, 1.35, 0, 1); badge(a, 1.95, 5, 2); badge(a, .62, 7, 3)
    head(fig, "빚이 많고 어린 기업일수록 사고 가능성이 커요", "사고 오즈가 몇 배가 되는지와 95% 구간 · 업종은 제조업과 비교 · 회색은 1에 걸쳐 있어요", KG); save(fig, "q3-logit-1.png")

@reg("q3-classeval-1")
def roc():
    from sklearn.metrics import roc_curve, precision_recall_curve; t = run("q3-classeval", "classification_report(y_te"); y, p = t["y_te"], t["p"]; f, r, _ = roc_curve(y, p); pr, rc, _ = precision_recall_curve(y, p)
    fig, A = plt.subplots(1, 2, figsize=(7.6, 4.5)); fig.subplots_adjust(left=.08, right=.98, top=.69, bottom=.17, wspace=.25); A[0].plot([0, 1], [0, 1], color=MUTE, lw=1.2, ls=(0, (4, 3))); A[0].plot(f, r, color=PINK, lw=2.6); A[1].plot(rc[:-1], pr[:-1], color=PINK, lw=2.6); A[1].axhline(y.mean(), color=MUTE, lw=1.2, ls=(0, (4, 3)))
    for i, c in enumerate((.5, .25)):
        q = p >= c; tp = (q & (y == 1)).sum(); R, P_, FP = tp / y.sum(), tp / q.sum(), (q & (y == 0)).sum() / (y == 0).sum(); A[0].scatter(FP, R, s=70, color=HOT, zorder=4); A[1].scatter(R, P_, s=70, color=HOT, zorder=4)
        badge(A[0], FP + .07, R - .06, i + 1); badge(A[1], R + .06, P_ + .06, i + 1); print(c, R, P_, FP); A[1].text(R - .05, P_ - .07, f"정밀도 {P_:.2f}\n재현율 {R:.2f}", ha="right", va="top", fontsize=10, fontweight="bold", color=HOT)
    A[0].text(.62, .5, "아무렇게나 찍으면", fontsize=9.8, color=SUB, rotation=0); A[1].text(.02, y.mean() - .035, f"아무렇게나 찍으면 {y.mean():.3f}", fontsize=9.8, color=SUB, va="top")
    A[0].set_xlabel("거짓 양성률(헛경보 비율)"); A[0].set_ylabel("재현율"); A[1].set_xlabel("재현율"); A[1].set_ylabel("정밀도")
    for a, s in zip(A, ("ROC 곡선 · AUC 0.862", "정밀도-재현율 곡선 · AUC 0.676")): a.set_xlim(-.02, 1.02); a.set_ylim(0, 1.03); a.text(0, 1.06, s, transform=a.transAxes, fontweight="bold", fontsize=11.5)
    head(fig, "기준을 낮추면 같은 곡선 위에서 점만 옮겨 가요", "①은 임계값 0.5, ②는 0.25예요. 모형은 똑같아요", FAKE); save(fig, "q3-classeval-1.png")

@reg("q3-cv-c")
def cvkind():
    fig, a = plt.subplots(figsize=(7.6, 6.2)); fig.subplots_adjust(0, 0, 1, 1); a.set_xlim(0, 760); a.set_ylim(620, 0); a.axis("off"); W, X0 = 29, 118
    def row(y, val, use=20, lab="", txt=None):
        a.text(X0 - 12, y + 9, lab, ha="right", va="center", fontsize=10.5, color=SUB)
        for i in range(20):
            on = i in val; a.add_patch(Rectangle((X0 + i * W, y), W - 3, 18, fc=HOT if on else SOFT if i < use else "white", ec="none" if i < use else "#d9cfd1", lw=.8))
            if txt: a.text(X0 + i * W + 13, y + 9.5, txt[i], ha="center", va="center", fontsize=9.5, color="white" if on else SUB)
    def cap(y, n, t, s): badge(a, 22, y, n); a.text(40, y, t, fontweight="bold", fontsize=12, va="center"); a.text(40, y + 20, s, fontsize=10.3, color=SUB, va="center")
    cap(92, 1, "보통 나누기 (KFold)", "다섯 조각이 한 번씩 시험을 봐요")
    for k in range(5): row(126 + k * 23, range(k * 4, k * 4 + 4), lab=f"{k + 1}번째")
    cap(272, 2, "고객끼리 묶기 (GroupKFold)", "같은 글자는 같은 고객이에요. 한쪽에만 있어야 해요"); g = list("AABBBCCDDDEEFFFGGHHH"); row(306, range(7, 12), lab="묶어서", txt=g); row(331, (2, 7, 12, 17), lab="그냥 섞으면", txt=g); a.text(X0 + 20 * W + 2, 315, "좋아요", fontsize=10, color=SUB, fontweight="bold", va="center"); a.text(X0 + 20 * W + 2, 340, "외워요", fontsize=10, color=HOT, fontweight="bold", va="center")
    cap(388, 3, "시간 순서로 나누기 (TimeSeriesSplit)", "과거로 배우고 바로 다음 기간을 맞혀요. 흰 칸은 아직 오지 않은 미래예요")
    for k in range(4): row(422 + k * 23, range(6 + k * 3, 9 + k * 3), 9 + k * 3, f"{k + 1}번째")
    a.annotate("", (X0 + 20 * W, 528), (X0, 528), arrowprops=dict(arrowstyle="->", color=MUTE, lw=1.2)); a.text(X0, 543, "예전", fontsize=10, color=SUB, va="center"); a.text(X0 + 20 * W, 543, "최근", ha="right", fontsize=10, color=SUB, va="center")
    for x, c, n in ((X0, SOFT, "학습"), (X0 + 80, HOT, "검증")): a.add_patch(Rectangle((x, 580), 26, 18, fc=c)); a.text(x + 33, 589, n, va="center", fontsize=10.5)
    head(fig, "실제로 쓸 상황과 똑같이 나눠요", "한 줄이 한 번의 시험이에요", ""); save(fig, "q3-cv-c.png")

@reg("q3-cv-2")
def cvwob():
    t = run("q3-cv", "one = [roc_auc_score"); fig, a = plt.subplots(figsize=(7.6, 3.6)); fig.subplots_adjust(left=.2, right=.97, top=.74, bottom=.2); o, c = np.array(t["one"]), np.array(t["cvs"]); r = np.random.default_rng(1)
    a.scatter(o, r.uniform(-.13, .13, 10), s=70, color=PINK, ec="white", zorder=3); a.scatter(c, 1 + r.uniform(-.1, .1, 5), s=70, color=SOFT, ec=MUTE, zorder=3); a.plot([c.mean()] * 2, [.72, 1.28], color=HOT, lw=2.4, zorder=2); a.text(c.mean(), .6, f"다섯 점수의 평균 {c.mean():.3f}", ha="center", color=HOT, fontweight="bold", va="center")
    a.text(o.min(), .32, f"{o.min():.3f}", ha="center", va="center", fontweight="bold"); a.text(o.max(), .32, f"{o.max():.3f}", ha="center", va="center", fontweight="bold")
    a.set_yticks([0, 1], ["한 번만 나누기\n(열 가지 시드)", "5겹 교차검증\n(다섯 조각)"]); a.set_ylim(1.45, -.5); a.grid(True, axis="x"); a.grid(False, axis="y"); a.set_xlabel("AUC"); badge(a, o.max() + .006, 0, 1); badge(a, c.max() + .006, 1, 2); a.tick_params(axis="y", labelsize=11)
    head(fig, "같은 모형인데 나누는 운에 따라 점수가 움직여요", "점 하나가 시험 한 번의 점수", KG); save(fig, "q3-cv-2.png"); print(o.min(), o.max(), c)

@reg("q3-leak-c")
def leak():
    fig, a = plt.subplots(figsize=(7.6, 4.6)); fig.subplots_adjust(0, 0, 1, 1); a.set_xlim(0, 760); a.set_ylim(460, 0); a.axis("off"); X = 430
    a.add_patch(Rectangle((X, 98), 318, 268, fc="#fbeef0", lw=0)); a.plot([X, X], [98, 366], color=INK, lw=2); a.text(X - 10, 82, "여기서 예측해요 (3월 1일)", ha="center", va="center", fontweight="bold", fontsize=11.5)
    a.text(X - 14, 117, "이미 아는 것 (2월까지)", ha="right", va="center", color=SUB, fontsize=10.5); a.text(X + 14, 117, "아직 모르는 것 (3월)", va="center", color=HOT, fontsize=10.5, fontweight="bold")
    def bar(y, x0, x1, t, c, tc, n, s): 
        a.add_patch(Rectangle((x0, y), x1 - x0, 38, fc=c, lw=0)); a.text(x0 + 12, y + 19, t, va="center", color=tc, fontweight="bold", fontsize=11)
        a.text(12, y + 19, s, va="center", fontsize=10.8, color=tc if tc != "white" else HOT, fontweight="bold"); badge(a, x1, y, n)
    bar(142, 130, 415, "최근 30일 접속 수", SOFT, INK, 1, "써도 돼요"); bar(212, 130, 610, "3월 말까지의 이용량", HOT, "white", 2, "시간 누수"); bar(282, 505, 690, "해지 신청 사유", HOT, "white", 3, "타깃 누수")
    a.annotate("", (748, 366), (12, 366), arrowprops=dict(arrowstyle="->", color=MUTE, lw=1.3)); a.text(740, 383, "시간", ha="right", va="center", color=SUB, fontsize=10)
    badge(a, 22, 410, 4); a.text(40, 410, "전처리 누수는 이 그림에 안 보여요. 나누기 전에 전체로 눈금을 맞췄는지 코드 순서를 봐요", va="center", fontsize=10.8)
    head(fig, "예측하는 날보다 늦게 정해지는 값은 못 써요", "3월에 이탈할 고객을 3월 1일에 맞히는 상황", ""); save(fig, "q3-leak-c.png")

@reg("q3-leak-1")
def leakimp():
    t = run("q3-leak", "retention_offer_sent"); v = t["pi"].importances_mean; N = {"retention_offer_sent": "혜택 발송 여부", "tenure": "가입 기간", "complaints": "불만 건수", "usage": "이용량"}; o = np.argsort(-v); C = list(t["X"].columns)
    from sklearn.metrics import roc_auc_score as auc; fig, A = plt.subplots(1, 2, figsize=(7.6, 3.9), gridspec_kw=dict(width_ratios=[1.45, 1], wspace=.2)); fig.subplots_adjust(left=.17, right=.98, top=.65, bottom=.1)
    A[0].barh(range(4), v[o], color=[HOT] + [SOFT] * 3, height=.62); [A[0].text(v[j] + .008, i, f"{v[j]:.3f}", va="center", fontweight="bold", color=HOT if i == 0 else SUB) for i, j in enumerate(o)]; A[0].set_yticks(range(4), [N[C[j]] for j in o], fontsize=11); A[0].set_ylim(3.6, -.6); A[0].set_xlim(0, .43); A[0].set_xticks([]); A[0].grid(False)
    A[1].bar([0, 1], [.932, .624], color=[SOFT, HOT], width=.6); [A[1].text(i, h + .015, f"{h:.3f}", ha="center", fontweight="bold", fontsize=13, color=c) for i, h, c in ((0, .932, SUB), (1, .624, HOT))]; A[1].set_xticks([0, 1], ["넣으면", "빼면"], fontsize=11); A[1].set_ylim(.4, 1.02); A[1].set_yticks([]); A[1].grid(False); A[1].axhline(.5, color=INK, lw=1, ls=(0, (4, 3))); A[1].text(1.36, .52, "찍기 0.5", ha="left", va="center", fontsize=9.8, color=SUB); A[1].set_xlim(-.5, 2)
    sub(A[0], 1, "변수 하나가 혼자 다 해요", "뒤섞었을 때 AUC가 떨어진 정도"); sub(A[1], 2, "빼 보면 진짜 실력이에요", "테스트 AUC", HOT)
    head(fig, "점수가 너무 좋으면 범인은 대개 변수 하나예요", "이탈 예측 · 혜택은 해지 신청 뒤에 보냈어요", FAKE); save(fig, "q3-leak-1.png"); print(v)

@reg("q3-tree-1")
def imp():
    t = run("q3-tree", "customer_no"); g, pm, sd = t["rf"].feature_importances_, t["perm"].importances_mean, t["perm"].importances_std; N = ["마지막 구매 후 일수\n(recency)", "구매 횟수\n(frequency)", "앱 고객\n(is_app)", "고객 번호\n(아무 뜻 없음)"]
    fig, A = plt.subplots(1, 2, figsize=(7.6, 4.2), sharey=True); fig.subplots_adjust(left=.215, right=.98, top=.67, bottom=.06, wspace=.08)
    for a, v, mx in ((A[0], g, .62), (A[1], pm, .175)):
        a.barh(range(4), v, height=.6, color=[SOFT] * 3 + [HOT]); [a.text(v[i] + mx * .02 + (sd[i] if a is A[1] else 0), i, f"{v[i]:.3f}", va="center", fontweight="bold", color=HOT if i == 3 else SUB) for i in range(4)]; a.set_xlim(0, mx); a.set_xticks([]); a.grid(False); a.set_ylim(3.6, -.6)
    A[1].errorbar(pm, range(4), xerr=sd, fmt="none", ecolor=INK, lw=1.2); A[0].set_yticks(range(4), N, fontsize=10.8)
    sub(A[0], 1, "나무가 스스로 매긴 점수", "불순도 중요도 · 학습 자료로 계산"); sub(A[1], 2, "뒤섞어서 잰 점수", "순열 중요도 · 시험 자료로 계산")
    head(fig, "아무 뜻 없는 고객 번호가 2등이 됐어요", "같은 랜덤포레스트의 변수 중요도를 두 방법으로 쟀어요", FAKE); save(fig, "q3-tree-1.png")

@reg("q3-tree-c")
def treec():
    fig, a = plt.subplots(figsize=(7.6, 4.7)); fig.subplots_adjust(0, 0, 1, 1); a.set_xlim(0, 760); a.set_ylim(470, 0); a.axis("off")
    def box(x, y, w, h, t, s="", c="white", tc=INK): a.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc=c, ec=MUTE if c == "white" else c, lw=1)); a.text(x, y - (11 if s else 0), t, ha="center", va="center", fontweight="bold", color=tc, fontsize=11.5); s and a.text(x, y + 12, s, ha="center", va="center", color=tc, fontsize=10)
    L = [(2395, 258, 105), (1197, 364, 290), (16381, 504, 475), (3574, 338, 655)]
    for (x0, y0, x1, y1, t, d) in ((380, 122, 197, 192, "예", -1), (380, 122, 565, 192, "아니요", 1), (197, 232, 105, 312, "예", -1), (197, 232, 290, 312, "아니요", 1), (565, 232, 475, 312, "예", -1), (565, 232, 655, 312, "아니요", 1)): a.plot([x0, x1], [y0, y1], color=MUTE, lw=1.2, zorder=0); a.text((x0 + x1) / 2 + d * 12, (y0 + y1) / 2 - 4, t, ha="right" if d < 0 else "left", va="center", fontsize=10, color=SUB)
    box(380, 108, 250, 40, "신용점수가 649점 이하인가요?"); box(197, 212, 230, 40, "부채비율이 약 200% 이하?"); box(565, 212, 230, 40, "부채비율이 약 240% 이하?")
    for ok, bad, x in L: r = bad / (ok + bad); hot = r > .2; box(x, 350, 160, 76, f"사고 {r:.0%}", f"{ok + bad:,}건 중 {bad}건", HOT if hot else "#ead9dc" if r > .05 else SOFT, "white" if hot else INK)
    badge(a, 255, 92, 1); badge(a, 210, 312, 2); badge(a, 395, 312, 3); head(fig, "질문 두 개로 위험한 칸을 찾아냈어요", "나무가 고른 질문과, 마지막 칸마다 사고 난 비율", KG); a.text(12, 420, "칸 색이 진할수록 사고 비율이 높아요", fontsize=10, color=SUB, va="center"); save(fig, "q3-tree-c.png"); print([b / (o + b) for o, b, _ in L], np.exp([5.29, 5.47]))

@reg("q3-feature-1")
def clock():
    t = run("q3-feature", "hour_sin"); h, y = t["hour"], t["y"]; p = np.array([y[h == i].mean() for i in range(24)]); fig = plt.figure(figsize=(7.6, 4.5)); a = fig.add_axes([.07, .2, .42, .46]); b = fig.add_axes([.56, .04, .42, .66], projection="polar")
    from matplotlib.colors import Normalize; col = CMAP(Normalize(p.min() - .05, p.max())(p)); a.bar(range(24), p * 100, color=col, width=.82); a.set_xticks([0, 6, 12, 18, 23], ["0시", "6시", "12시", "18시", "23시"]); a.set_ylabel("이상 거래 비율(%)"); a.set_xlim(-.7, 23.7)
    b.set_theta_zero_location("N"); b.set_theta_direction(-1); th = 2 * np.pi * np.arange(24) / 24; b.bar(th, [1] * 24, width=2 * np.pi / 24 * .92, bottom=1.6, color=col); b.set_ylim(0, 3.2); b.axis("off"); [b.text(2 * np.pi * i / 24, 2.95, f"{i}시", ha="center", va="center", fontsize=11, fontweight="bold" if i in (0, 23) else "normal", color=HOT if i in (0, 23) else SUB) for i in (0, 6, 12, 18, 23)]; b.text(0, 0, "23시 옆이\n바로 0시", ha="center", va="center", fontweight="bold", color=HOT)
    sub(a, 1, "숫자로 놓으면", "23시와 0시가 양 끝으로 갈라져요"); fig.text(.63, .765, "시계 위에 놓으면", fontweight="bold", fontsize=11.5, va="center", color=HOT); fig.text(.63, .716, "이웃한 시간이 이어져요", fontsize=9.8, color=SUB, va="center"); fig.text(.606, .765, "2", ha="center", va="center", fontsize=9.5, fontweight="bold", color="white", bbox=dict(boxstyle="circle,pad=0.32", fc=INK, ec="white"))
    head(fig, "시각은 자가 아니라 시계 위에 놓아요", "시각마다의 이상 거래 비율 · 색이 진할수록 높아요", FAKE); save(fig, "q3-feature-1.png"); print(p.round(2))

@reg("q3-imbal-1")
def dots():
    fig, A = plt.subplots(1, 2, figsize=(7.6, 4.5)); fig.subplots_adjust(left=.03, right=.97, top=.67, bottom=.09, wspace=.12)
    for a, k in ((A[0], 2), (A[1], 22)):
        i = np.arange(100); r = np.random.default_rng(3).permutation(100)[:k]; on = np.isin(i, r); a.scatter(i % 20, i // 20, s=62, color=[HOT if o else SOFT for o in on]); a.set_xlim(-.8, 19.8); a.set_ylim(5.6, -.6); a.axis("off"); 
    A[0].text(0, 5.4, "100명에 2명쯤 (2.3%)", fontweight="bold", va="center", fontsize=12.5); A[1].text(0, 5.4, "100명에 22명쯤 (22.3%)", fontweight="bold", color=HOT, va="center", fontsize=12.5)
    sub(A[0], 1, "아무나 100명 고르면", "빨간 점이 찾는 사람이에요"); sub(A[1], 2, "점수 상위 5%에서 100명", "10배쯤 자주 나와요", HOT)
    head(fig, "드문 사람도 점수 높은 쪽에 모여 있어요", "시험 자료 6,000명, 찾는 사람 136명 · 상위 300명 안에 67명", FAKE); save(fig, "q3-imbal-1.png")

@reg("q3-explain-1")
def shapfig():
    t = run("q3-explain", "TreeExplainer"); sv, X = np.asarray(t["sv"]), t["X"]; C = ["recency", "discount_use", "frequency", "tenure"]; N = ["마지막 구매 후 일수\n(recency)", "할인 사용률\n(discount_use)", "구매 횟수\n(frequency)", "가입 기간\n(tenure)"]
    fig, a = plt.subplots(figsize=(7.6, 4.8)); fig.subplots_adjust(left=.215, right=.97, top=.73, bottom=.13); r = np.random.default_rng(0); a.axvline(0, color=INK, lw=1.1)
    from matplotlib.colors import LinearSegmentedColormap as L; cm = L.from_list("d", [COOL, "#c9c3c6", HOT])
    for i, c in enumerate(C):
        k = r.permutation(len(X))[:1500]; v = sv[k, list(X.columns).index(c)]; q = X[c].rank(pct=True).values[k]; d, e = np.histogram(v, 60); w = d[np.clip(np.digitize(v, e) - 1, 0, 59)] / d.max(); a.scatter(v, i + r.uniform(-.36, .36, len(k)) * w, c=q, cmap=cm, s=9, lw=0, alpha=.85)
    a.set_yticks(range(4), N, fontsize=10.8); a.set_ylim(3.6, -.7); a.grid(False); a.set_xlabel("SHAP 값(로짓) · 오른쪽일수록 이탈 예측을 올려요"); a.set_xlim(-3.4, 6.3)
    badge(a, 5.7, -.36, 1); badge(a, 2.55, .64, 2); badge(a, 2.35, 1.7, 3); x = 4.55; [fig.text(p, .775, s, color=c, fontweight="bold", fontsize=10.5) for p, s, c in ((.215, "● 값이 낮은 고객", COOL), (.42, "● 값이 높은 고객", HOT))]
    head(fig, "오래 안 온 고객일수록 이탈 예측이 크게 올라가요", "점 하나가 고객 한 명 · 가로 위치는 예측을 올리거나 내린 몫", FAKE); save(fig, "q3-explain-1.png"); print(sv.min(0), sv.max(0), list(X.columns))

@reg("q3-explain-2")
def one():
    t = run("q3-explain", "TreeExplainer"); s = dict(zip(t["X"].columns, t["sv"][7])); O = [("discount_use", "할인 사용률 0.73"), ("frequency", "구매 횟수 3회"), ("tenure", "가입 14개월"), ("recency", "마지막 구매 후 23일")]; b = t["base"]; sg = lambda v: 1 / (1 + np.exp(-v))
    fig, a = plt.subplots(figsize=(7.6, 4)); fig.subplots_adjust(left=.225, right=.97, top=.77, bottom=.16); a.barh(0, .025, left=b - .012, color=INK, height=.6); a.text(b + .06, 0, f"기준값 {b:.2f} (확률 {sg(b):.0%})", va="center", fontweight="bold"); x = b
    for i, (k, n) in enumerate(O): a.barh(i + 1, s[k], left=x, color=HOT if i < 2 else PINK, height=.6); a.text(x + s[k] / 2, i + 1, f"+{s[k]:.2f}", ha="center", va="center", color="white" if s[k] > .25 else INK, fontweight="bold") if s[k] > .25 else a.text(x - .04, i + 1, f"+{s[k]:.2f}", ha="right", va="center", fontweight="bold", color=SUB); a.plot([x + s[k]] * 2, [i + .7, i + 2.3], color=MUTE, lw=1); x += s[k]
    a.barh(5, .025, left=x - .012, color=INK, height=.6); a.text(x - .06, 5, f"이 고객 {x:.2f} (확률 {sg(x):.0%})", ha="right", va="center", fontweight="bold", color=HOT); a.set_yticks(range(6), ["모두의 평균"] + [n for _, n in O] + ["예측"], fontsize=11); a.set_ylim(5.6, -.6); a.set_xlim(-1.3, 1.7); a.grid(False); a.set_xlabel("로짓(오른쪽일수록 이탈 위험이 커요)"); badge(a, -1.2, 0, 1); badge(a, .29 + .13, 1, 2); badge(a, x + .1, 5, 3)
    head(fig, "평균에서 시작해 몫을 하나씩 더하면 예측이 돼요", "한 고객의 이탈 예측을 변수별로 나눈 그림", FAKE); save(fig, "q3-explain-2.png"); print(s, b, x)

@reg("q3-ts-1")
def ts():
    t = run("q3-ts", "acorr_ljungbox"); y = t["y"]; E = t["ExponentialSmoothing"]; fig, A = plt.subplots(1, 2, figsize=(7.6, 4), sharey=True); fig.subplots_adjust(left=.08, right=.98, top=.66, bottom=.19, wspace=.08)
    for i, (a, c) in enumerate(((A[0], 364), (A[1], 392))):
        m = E(y[:c], trend="add", seasonal="add", seasonal_periods=7).fit(); f = m.forecast(28); w = 1.282 * m.resid.std(); d = np.arange(-21, 28); a.axvspan(0, 27, color="#faf7f8", lw=0); a.fill_between(range(28), f - w, f + w, color="#ecd3d8", lw=0); a.plot(d, y[c - 21:c + 28], color=INK, lw=1.7); a.plot(range(28), f, color=HOT, lw=2.2); a.axvline(0, color=MUTE, lw=1.1, ls=(0, (4, 3))); a.set_xticks([-14, 0, 14, 27], ["2주 전", "예측 시작", "2주 뒤", "4주 뒤"], fontsize=10); a.set_ylim(205, 330); a.set_xlim(-21, 28); print(c, np.mean(y[c:c + 28] - f))
    A[0].set_ylabel("일별 건수"); A[1].text(5, 314, "실제", fontweight="bold", va="center", ha="right"); A[1].text(18, 211, "예측과 80% 구간", ha="center", color=HOT, fontweight="bold", va="center"); sub(A[0], 1, "두 번째 시험", "실제가 예측 띠 안에서 움직여요"); sub(A[1], 2, "세 번째 시험", "실제가 띠 위로 계속 벗어나요", HOT)
    head(fig, "갑자기 수준이 바뀌면 좋은 모형도 빗나가요", "검은 선은 실제, 빨간 선은 ETS 예측", FAKE); save(fig, "q3-ts-1.png")

@reg("q3-ts-2")
def decomp():
    t = run("q3-ts", "np.repeat(train[-1], 28)"); from statsmodels.tsa.seasonal import STL; y = t["y"]; s = STL(y, period=7).fit(); k = slice(0, 84); fig, A = plt.subplots(4, 1, figsize=(7.6, 5.4), sharex=True); fig.subplots_adjust(left=.2, right=.97, top=.84, bottom=.11, hspace=.2)
    for i, (a, v, n, c) in enumerate(zip(A, (y, s.trend, s.seasonal, s.resid), ("하루 건수", "추세\n천천히 늘어요", "계절\n7일마다 되풀이돼요", "나머지\n들쭉날쭉해요"), (INK, HOT, HOT, MUTE))): a.plot(np.arange(84), v[k], color=c, lw=1.8); mid = v[k].mean(); a.set_ylim(mid - 32, mid + 32); a.set_yticks([]); a.grid(False); a.text(-.03, .5, n, transform=a.transAxes, ha="right", va="center", fontweight="bold", fontsize=10.5, linespacing=1.5, color=c if c != MUTE else SUB); a.annotate(str(i + 1), (.985, .87), xycoords="axes fraction", ha="center", va="center", fontsize=9.5, fontweight="bold", color="white", bbox=dict(boxstyle="circle,pad=0.32", fc=INK, ec="white")); [a.axvline(q, color=GRID, lw=.8, zorder=0) for q in range(0, 85, 7)]
    A[3].set_xticks(range(0, 85, 14), [f"{q // 7}주" if q else "시작" for q in range(0, 85, 14)]); A[3].set_xlim(0, 84); head(fig, "위의 한 줄은 아래 세 줄을 더한 값이에요", "처음 12주만 확대 · 네 칸의 눈금 간격은 모두 같아요", FAKE); save(fig, "q3-ts-2.png")

if __name__ == "__main__":
    for n in sys.argv[1:] or F: F[n]()
