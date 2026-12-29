"""4~8권 필수 절 그림. 실행: FONT_DIR=<Pretendard otf 폴더> python kdata/figs_q48.py [이름 …]
숫자는 v92(41441f8) 교재의 코드 블록을 그대로 실행하거나 실행 결과 표를 읽어서 얻는다(출처에 '설명용'이 적힌 그림만 따로 만든다)."""
import figs_q3
from figs_q3 import *
from matplotlib.patches import FancyBboxPatch, Ellipse
F = {}
def reg(name):
    def d(f): F[name] = f; return f
    return d
for q in (5, 6, 7, 8): BOOK.update(json.loads(subprocess.check_output(["git", "show", f"41441f8:site/book/q{q}.json"], cwd=ROOT)))
BG, IDEA = "#fbeef0", "설명용으로 만든 그림"
def upto(sec, key):
    """앞 코드를 이어 쓰는 절: 처음부터 key가 든 블록까지 차례로 실행"""
    ns = {}
    for c in re.findall(r"^```python\n(.*?)^```", BOOK[sec]["body"], re.S | re.M):
        with contextlib.redirect_stdout(io.StringIO()): exec(c, ns)
        if key in c: return ns
def out(sec, key): return next(c for c in re.findall(r"^```output\n(.*?)^```", BOOK[sec]["body"], re.S | re.M) if key in c)
def box(a, x, y, w, h, t, fc="white", ec=MUTE, c=INK, fs=10.5, fw="bold", ls="-"):
    a.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=.09", fc=fc, ec=ec, lw=1.1, ls=ls)); a.text(x, y, t, ha="center", va="center", color=c, fontsize=fs, fontweight=fw, linespacing=1.5)
def arr(a, p, q, c=INK, ls="-", lw=1.5, s=6): a.annotate("", q, p, arrowprops=dict(arrowstyle="-|>", color=c, lw=lw, ls=ls, shrinkA=s, shrinkB=s))
def blank(w, h, W=7.6, top=.84, bottom=.06):
    """단위가 인치인 빈 판"""
    fig, a = plt.subplots(figsize=(W, h)); fig.subplots_adjust(left=0, right=1, top=1, bottom=0); a.set_xlim(0, W); a.set_ylim(0, h); a.axis("off"); return fig, a

@reg("q4-causal-c")
def dag():
    fig, a = blank(0, 4.2); P = [("교란", "과거 구매 성향", "Z", "통제해요", [("Z", "T"), ("Z", "Y")], "Z를 맞춰서 비교하면\n가짜 관계가 사라져요"), ("매개", "멤버십 할인 이용", "M", "그대로 둬요", [("T", "M"), ("M", "Y")], "M을 통제하면\n효과가 지나는 길이 막혀요"), ("충돌", "VIP 상담 대상", "C", "거르지 않아요", [("T", "C"), ("Y", "C")], "C인 사람만 보면\n없던 관계가 생겨요")]
    for i, (n, w, k, do, E, why) in enumerate(P):
        x = 1.35 + i * 2.45; pos = {"T": (x - .72, 1.62), "Y": (x + .72, 1.62), k: (x, 2.6)}
        for u, v in E: arr(a, pos[u], pos[v], s=17)
        arr(a, pos["T"], pos["Y"], MUTE, (0, (3, 3)), 1.2, 17)
        for l, (px, py) in pos.items(): a.add_patch(plt.Circle((px, py), .22, fc=HOT if l == k else "white", ec=HOT if l == k else INK, lw=1.4, zorder=3)); a.text(px, py, l, ha="center", va="center", fontweight="bold", color="white" if l == k else INK, zorder=4)
        a.text(x, 2.95, w, ha="center", fontsize=10, color=HOT); a.text(x - .72, 1.26, "멤버십", ha="center", fontsize=9.5, color=SUB); a.text(x + .72, 1.26, "구매액", ha="center", fontsize=9.5, color=SUB)
        badge(a, x - .5, 3.3, i + 1); a.text(x - .28, 3.3, f"{n}: {do}", va="center", fontweight="bold", fontsize=11.5); a.text(x, .72, why, ha="center", va="center", fontsize=10, color=SUB, linespacing=1.5)
    head(fig, "화살표 방향을 보면 통제할지 말지 정해져요", "화살표는 '원인 → 결과' · 점선이 알고 싶은 효과예요", IDEA); save(fig, "q4-causal-c.png")

@reg("q4-causal-1")
def four():
    t = run("q4-causal", "+ 매개 변수 통제"); R = [(n, v, *map(float, ci.strip("()").split(", "))) for n, v, ci in t["rows"]]; N = ["그냥 비교", "충성도까지 맞춤", "+ 방문도 넣음", "+ 설문 응답도 넣음"]
    fig, a = plt.subplots(figsize=(7.6, 3.9)); fig.subplots_adjust(left=.24, right=.95, top=.73, bottom=.17); a.plot([2, 2], [-.45, 3.5], color=INK, lw=1.4, ls=(0, (4, 3))); a.text(2, -.72, "진짜 효과 2", ha="center", fontweight="bold")
    for i, (_, v, lo, hi) in enumerate(R): c = HOT if i == 1 else MUTE; a.plot([lo, hi], [i, i], color=c, lw=5, solid_capstyle="round"); a.scatter(v, i, s=70, color=c, ec="white", zorder=3); a.text(hi + .22, i, f"{v:.2f}", va="center", color=c if i == 1 else SUB, fontweight="bold"); badge(a, 8.95, i, i + 1)
    a.set_yticks(range(4), N); a.set_ylim(3.5, -.95); a.set_xlim(-.6, 9.2); a.grid(False); a.set_xlabel("푸시 알림의 효과로 나온 값"); head(fig, "더 많이 넣는다고 정답에 가까워지지 않아요", "막대는 95% 구간 · 네 가지 회귀로 잰 푸시 알림의 효과", FAKE); save(fig, "q4-causal-1.png")

@reg("q4-did-c")
def twice():
    fig, a = plt.subplots(figsize=(7.6, 4.3)); fig.subplots_adjust(left=.05, right=.95, top=.8, bottom=.13); a.plot([0, 1], [50, 60], "-o", color=MUTE, lw=2.4, ms=8); a.plot([0, 1], [70, 95], "-o", color=HOT, lw=2.8, ms=8); a.plot([0, 1], [70, 80], "--", color=HOT, lw=1.6); a.scatter(1, 80, s=60, fc="white", ec=HOT, zorder=3)
    for x, lo, hi, n, t, c in ((1.1, 70, 95, 1, "정책을 한 곳의 변화", HOT), (1.1, 50, 60, 2, "안 한 곳의 변화", SUB)): a.plot([.02, x], [lo, lo], color=GRID, lw=1, zorder=0); a.annotate("", (x, hi), (x, lo), arrowprops=dict(arrowstyle="<->", color=c, lw=1.4)); badge(a, x + .08, (lo + hi) / 2, n); a.text(x + .14, (lo + hi) / 2, t, va="center", color=c, fontweight="bold")
    a.annotate("", (.955, 95), (.955, 80), arrowprops=dict(arrowstyle="<->", color=INK, lw=1.8)); badge(a, .89, 88.5, 3); a.text(.45, 92, "① − ② = 정책 효과", fontweight="bold", ha="center", fontsize=12); a.text(.72, 71.6, "정책이 없었다면 갔을 길", color=HOT, fontsize=10, ha="center"); a.text(.04, 79, "정책을 한 곳", color=HOT, fontweight="bold"); a.text(.04, 53.5, "안 한 곳", color=SUB, fontweight="bold")
    a.set_xlim(-.08, 1.62); a.set_ylim(44, 99); a.set_xticks([0, 1], ["정책 전", "정책 후"]); a.set_yticks([]); a.grid(False); head(fig, "두 번 빼면 모두에게 생긴 변화가 지워져요", "점선은 볼 수 없는 길이라, 두 곳이 나란히 움직였다고 믿고 그어요", IDEA); save(fig, "q4-did-c.png")

@reg("q4-did-1")
def event():
    t = run("q4-did", "e{k + 8}"); d = t["t"]; import statsmodels.formula.api as smf; e = t["d"].copy(); e["sales"] += np.where(e.treated == 1, .6 * (e.week + 1), 0); m = smf.ols(t["ev"].model.formula, data=e).fit(cov_type="cluster", cov_kwds={"groups": e.store}); K = [c for c in m.params.index if c.startswith("e")]; ci = m.conf_int().loc[K]; W = [int(c[1:]) - 8 for c in K]
    fig, A = plt.subplots(1, 2, figsize=(7.6, 4.1), sharey=True); fig.subplots_adjust(left=.08, right=.98, top=.67, bottom=.18, wspace=.08)
    for i, (a, w, v, lo, hi) in enumerate(((A[0], d["주"], d["계수"], d["하한"], d["상한"]), (A[1], W, m.params[K], ci[0], ci[1]))):
        w = np.array(w); v, lo, hi = map(np.asarray, (v, lo, hi)); a.axhline(0, color=INK, lw=1); a.axvspan(-.5, 7.6, color="#faf6f7", zorder=0); a.axvline(-.5, color=MUTE, lw=1.2, ls=(0, (4, 3)))
        for x, y, l, h in zip(w, v, lo, hi): c = HOT if x >= 0 else MUTE; a.plot([x, x], [l, h], color=c, lw=2, alpha=.55); a.scatter(x, y, s=30, color=c, zorder=3)
        a.scatter(-1, 0, s=34, fc="white", ec=INK, zorder=4); a.set_xlim(-8.6, 7.6); a.set_xticks([-8, -4, 0, 4], ["8주 전", "4주 전", "도입", "4주 뒤"]); a.set_ylim(-9, 13)
    A[0].set_ylabel("두 그룹의 차이"); badge(A[0], -4.8, 4.2, 1); badge(A[0], 5.6, 10.2, 2); badge(A[1], -5.4, 2.4, 3);
    for a, n, s, c in ((A[0], "괜찮아요", "도입 전에는 0 근처예요", INK), (A[1], "의심해요", "도입 전부터 이미 올라가요", HOT)): a.text(0, 1.17, n, transform=a.transAxes, fontweight="bold", fontsize=11.5, color=c); a.text(0, 1.07, s, transform=a.transAxes, fontsize=9.8, color=SUB)
    head(fig, "도입 전에 0 근처면 공정한 비교예요", "주마다 잰 두 그룹의 차이와 95% 구간 · 흰 점은 비교 기준인 한 주 전", "교육용 가상 데이터 · 오른쪽은 설명용으로 추세를 더한 자료"); save(fig, "q4-did-1.png")

@reg("q4-cluster-1")
def clus():
    t = run("q4-cluster", "재표본 ARI"); X, L, p = t["X"], t["km"].labels_, t["prof"]; k = np.random.default_rng(0).choice(3000, 1200, replace=False); fig, a = plt.subplots(figsize=(7.6, 4.4)); fig.subplots_adjust(left=.09, right=.97, top=.8, bottom=.14)
    names = {p.freq.idxmax(): ("자주 사는 고객", COOL, 2), p.discount.idxmax(): ("할인에 반응하는 고객", HOT, 3)}; names.update({i: ("가끔 조금 사는 고객", MUTE, 1) for i in range(3) if i not in names}); pos = {1: (.15, 1.0), 2: (11.4, .66), 3: (7.4, 1.0)}
    for g, (n, c, b) in names.items(): q = k[L[k] == g]; a.scatter(X.freq[q], X.discount[q], s=11, color=c, alpha=.38, lw=0); a.scatter(p.freq[g], p.discount[g], s=170, color=c, ec="white", lw=2, zorder=4); x, y = pos[b]; badge(a, x + .15, y + .055, b); a.text(x + .55, y + .055, f"{n} {p['비율'][g]:.0%}", color=c if c != MUTE else SUB, fontweight="bold", va="center")
    a.set_xlim(-.4, 17.5); a.set_ylim(0, 1.13); a.set_yticks([0, .25, .5, .75, 1], ["0%", "25%", "50%", "75%", "100%"]); a.set_xlabel("한 달 구매 횟수"); a.set_ylabel("할인 사용률"); head(fig, "세 묶음으로 나누면 이름을 붙일 수 있어요", "작은 점은 고객 한 명, 큰 점은 묶음의 평균", FAKE); save(fig, "q4-cluster-1.png"); print(p)

@reg("q4-report-1")
def title():
    t = run("q4-report", "low_late"); a_, b_ = t["a"], t["b"]; fig, A = plt.subplots(1, 2, figsize=(7.6, 4.3)); fig.subplots_adjust(left=.05, right=.97, top=.62, bottom=.13, wspace=.12)
    for i, a in enumerate(A):
        c = [HOT, SOFT] if i else [COOL, MUTE]; a.bar([0, 1], [a_, b_], color=c, width=.55); a.set_xticks([0, 1], ["기한 초과", "기한 준수"]); a.set_xlim(-.6, 1.6); a.set_ylim(0, 5)
        if i: a.set_yticks([]); a.grid(False); a.text(0, a_ + .12, f"{a_:.2f}점", ha="center", fontweight="bold", color=HOT, fontsize=13); a.text(1, b_ + .12, f"{b_:.2f}점", ha="center", fontweight="bold", color=SUB, fontsize=13)
        a.text(0, 1.12, ["기한 준수 여부별 만족도", "기한을 넘기면 만족도가\n0.7점 낮아요"][i], transform=a.transAxes, fontweight="bold", fontsize=12.5, color=[SUB, HOT][i], va="center", linespacing=1.4)
        a.annotate(str(i + 1), (.045, 1.34), xycoords="axes fraction", ha="center", va="center", fontsize=9.5, fontweight="bold", color="white", bbox=dict(boxstyle="circle,pad=0.32", fc=INK, ec="white"), annotation_clip=False); a.text(.105, 1.34, ["무엇을 그렸는지만 말해요", "무엇을 알았는지 말해요"][i], transform=a.transAxes, fontsize=10.5, va="center", color=SUB)
    head(fig, "같은 숫자라도 제목이 결론이면 바로 읽혀요", "처리기한과 민원 만족도(5점 만점, 답한 사람만)", "K카드 · 교육용 가상 데이터"); save(fig, "q4-report-1.png"); print(a_, b_, b_ - a_)

@reg("q4-pubdata-1")
def join():
    fig, a = blank(0, 3.9); L = ["서울", "강원", "전북"]; G = ["서울특별시", "강원특별자치도", "전북특별자치도"]
    for i, (x0, n, s, ok) in enumerate(((0, "이름 그대로 붙이면", "17곳 중 0곳이 붙어요", 0), (3.85, "이름을 맞추고 붙이면", "17곳 중 17곳이 붙어요", 1))):
        badge(a, x0 + .32, 2.98, i + 1); a.text(x0 + .55, 2.98, n, fontweight="bold", va="center", fontsize=12, color=HOT if ok else INK); a.text(x0 + .55, 2.7, s, va="center", fontsize=10.3, color=SUB); a.text(x0 + .72, 2.32, "고객 표", ha="center", fontsize=9.8, color=SUB); a.text(x0 + 2.65, 2.32, "인구 표", ha="center", fontsize=9.8, color=SUB)
        for j in range(3):
            y = 1.95 - j * .56; box(a, x0 + .72, y, .85, .4, L[j], fc=BG if ok else "white", ec=HOT if ok else MUTE); box(a, x0 + 2.65, y, 1.5, .4, L[j] if ok else G[j], fc=BG if ok else "white", ec=HOT if ok else MUTE)
            if ok: a.plot([x0 + 1.17, x0 + 1.88], [y, y], color=HOT, lw=2.2)
            else: a.text(x0 + 1.52, y, "×", ha="center", va="center", fontsize=16, color=MUTE)
    a.plot([3.8, 3.8], [.55, 3.1], color=GRID, lw=1); head(fig, "사람 눈에는 같은 곳인데 컴퓨터는 몰라요", "시도별 고객 수에 인구를 붙이는 장면 · 17개 시도 중 3곳만 그렸어요", "K카드 고객은 교육용 가상 데이터"); save(fig, "q4-pubdata-1.png")

@reg("q4-story-1")
def chain():
    t = run("q4-story", "for cut in"); g, m, l = t["gap"], t["monthly"], t["cs"].late.mean(); fig, a = blank(0, 4.4)
    for i, (x, w, big, s) in enumerate(((1.02, 1.6, f"{m * l:.0f}건", "한 달에 기한을\n넘긴 민원"), (2.95, 1.3, "50%", "줄어드는 비율\n(목표)"), (4.72, 1.4, f"{g:.2f}점", "기한을 지킬 때\n만족도 차이"), (6.6, 1.5, f"+{l * .5 * g:.3f}점", "전체 평균\n만족도 변화"))): box(a, x, 2.98, w, .62, big, fc=HOT if i == 3 else "white", ec=HOT if i == 3 else MUTE, c="white" if i == 3 else INK, fs=14); a.text(x, 2.38, s, ha="center", va="center", fontsize=9.8, color=SUB, linespacing=1.45)
    for x, s in ((2.06, "×"), (3.81, "×"), (5.63, "→")): a.text(x, 2.98, s, ha="center", va="center", fontsize=15, color=SUB)
    badge(a, .22, 3.42, 1); badge(a, .22, 1.62, 2); a.text(.46, 1.62, "가장 자신 없는 칸을 바꿔 봐요", va="center", fontweight="bold")
    for i, c in enumerate((.3, .5, .7)): y = 1.22 - i * .33; v = l * c * g; a.text(1.55, y, f"{c:.0%} 줄이면", ha="right", va="center", fontsize=10.5); a.add_patch(Rectangle((1.7, y - .11), v * 22, .22, color=HOT if i == 1 else SOFT)); a.text(1.78 + v * 22, y, f"+{v:.3f}점", va="center", fontweight="bold", color=HOT if i == 1 else SUB)
    head(fig, "효과는 쪼개서 곱하고, 범위로 말해요", "민원 처리기한 초과를 줄이자는 제안의 기대효과(민원 수로 나눈 평균)", "K카드 · 교육용 가상 데이터"); save(fig, "q4-story-1.png"); print(m, l, m * l, g)

@reg("q4-score-1")
def woe():
    t = upto("q4-score", "pts = {c:"); w = t["woe_table"](t["dev"], "dti", t["coarse"]); pt = t["pts"]["dti"].values; iv = t["iv"]; fig, A = plt.subplots(1, 2, figsize=(7.6, 4.5), gridspec_kw=dict(width_ratios=[1.25, 1])); fig.subplots_adjust(left=.03, right=.95, top=.68, bottom=.15, wspace=.42)
    a = A[0]; v = w.WoE.values; a.axhline(0, color=INK, lw=1); a.bar(range(5), v, color=[COOL if q > 0 else HOT for q in v], width=.66); a.set_ylim(-.95, .85); a.set_yticks([]); a.grid(False); a.set_xticks(range(5), ["24 이하", "24~30", "30~35", "35~46.5", "46.5 초과"], fontsize=9.6); a.set_xlabel("DTI(소득 대비 갚는 돈, %)")
    for i in range(5): up = v[i] > 0; a.text(i, v[i] + (.04 if up else -.04), f"부도율\n{w.bad_rate.iloc[i]:.1%}", ha="center", va="bottom" if up else "top", fontsize=9.8, fontweight="bold", color=COOL if up else HOT)
    a = A[1]; N = {"collect_call": "추심 전화 여부", "dti": "DTI", "delinq_2y": "과거 연체", "income": "소득", "inquiry_6m": "최근 조회", "emp_years": "재직 연수"}; y = np.arange(6); a.barh(y, iv.clip(upper=.62), color=[HOT] + [SOFT] * 5, height=.6); a.set_yticks(y, [N[k] for k in iv.index]); a.invert_yaxis(); a.set_xlim(0, .72); a.set_xticks([]); a.grid(False); a.axvline(.5, color=INK, lw=1.2, ls=(0, (4, 3))); a.text(.5, 5.95, "0.5 넘으면 의심", ha="center", fontsize=9.6, va="center", color=INK)
    for i, q in enumerate(iv): a.text(min(q, .62) + (.015 if i else -.02), i, f"{q:.3f}" if i else f"{q:.2f} ≫", va="center", ha="left" if i else "right", color="white" if i == 0 else SUB, fontweight="bold")
    sub(A[0], 1, "WoE는 한 방향으로 내려가요", "위는 안전한 구간, 아래는 위험한 구간"); sub(A[1], 2, "IV가 너무 커요", "연체한 뒤에 생기는 정보예요", HOT); head(fig, "한 방향이면 좋은 변수, 너무 세면 누수예요", "2023년 대출 약 2만 건", FAKE); save(fig, "q4-score-1.png")

@reg("q4-score-2")
def card():
    t = upto("q4-score", "pts = {c:"); r = t["row"]; N = ["소득 3,600만 원", "DTI 48%", "연체 1번", "최근 조회 3번", "재직 4년"]; best = [int(t["pts"][c].max()) for c in t["feats"]]; fig, a = plt.subplots(figsize=(7.6, 3.9)); fig.subplots_adjust(left=.2, right=.73, top=.8, bottom=.09); v = list(r.values()); y = np.arange(5); a.barh(y, best, color="#f3eeef", height=.6); a.barh(y, v, color=[HOT if i == 1 else SOFT for i in y], height=.6); a.set_yticks(y, N, fontsize=11.5); a.invert_yaxis(); a.set_xticks([]); a.grid(False); a.set_xlim(0, max(best) + 4)
    for i in y: a.text(v[i] - 3, i, f"{v[i]}점", ha="right", va="center", fontweight="bold", color="white" if i == 1 else INK); a.text(best[i] + 1.5, i, f"최고 {best[i]}", va="center", fontsize=9.3, color=MUTE, clip_on=False)
    badge(a, 4, 1, 1); fig.text(.892, .53, f"{sum(v)}점", ha="center", fontsize=25, fontweight="bold", color=HOT); fig.text(.892, .45, "다섯 칸을 더한 점수", ha="center", fontsize=9.8, color=SUB); fig.text(.892, .37, f"부도 확률 약 {1 / (1 + 50 * 2 ** ((sum(v) - 600) / 20)):.1%}", ha="center", fontsize=10.8, fontweight="bold"); a.annotate("2", (.892, .67), xycoords="figure fraction", ha="center", va="center", fontsize=9.5, fontweight="bold", color="white", bbox=dict(boxstyle="circle,pad=0.32", fc=INK, ec="white"), annotation_clip=False)
    head(fig, "칸마다 점수를 더하면 왜 이 점수인지 보여요", "한 신청자의 점수표 · 옅은 막대는 그 칸에서 받을 수 있는 최고 점수", FAKE); save(fig, "q4-score-2.png"); print(r, best, sum(v))

@reg("q4-discrim-1")
def ks():
    t = upto("q4-discrim", "grade_table(dev)"); d = t["dev"].sort_values("score"); x = np.arange(1, len(d) + 1) / len(d); cb = d.bad.cumsum() / d.bad.sum(); cg = (1 - d.bad).cumsum() / (1 - d.bad).sum(); g = t["grade_table"](t["dev"]); kt = t["ks_table"](t["dev"]); fig, A = plt.subplots(1, 2, figsize=(7.6, 4.4)); fig.subplots_adjust(left=.115, right=.98, top=.68, bottom=.16, wspace=.24); a = A[0]; a.plot(x, cb, color=HOT, lw=2.6); a.plot(x, cg, color=MUTE, lw=2.2); k = 3; q = [.3, .3]; y1, y0 = kt["cum_bad%"].iloc[2], kt["cum_good%"].iloc[2]; a.annotate("", (.3, y1), (.3, y0), arrowprops=dict(arrowstyle="<->", color=INK, lw=1.8, shrinkA=0, shrinkB=0)); a.text(.34, .14, "KS 0.298", fontweight="bold", va="center"); a.text(.5, .87, "나쁜 고객", color=HOT, fontweight="bold", ha="right"); a.text(.72, .55, "좋은 고객", color=SUB, fontweight="bold")
    a.set_xticks([0, .3, .5, 1], ["0%", "30%", "50%", "100%"]); a.set_yticks([0, .5, 1], ["0%", "50%", "100%"]); a.set_xlabel("점수가 낮은 순서로 센 고객"); a.set_ylabel("쌓인 비율"); a = A[1]; G = np.arange(1, 8); v = g["부도율"].values * 100; lo, hi = g["95% 하한"].values * 100, g["95% 상한"].values * 100; a.bar(G, v, color=[SOFT] * 6 + [HOT], width=.66); a.vlines(G, lo, hi, color=INK, lw=1.4); a.scatter(G, g["예측 PD"] * 100, marker="_", s=230, color=COOL, lw=2.4, zorder=4)
    for i in (0, 3, 6): a.text(G[i], hi[i] + .8, f"{v[i]:.1f}%", ha="center", fontweight="bold", color=HOT if i == 6 else SUB)
    a.text(.6, 27.5, "파란 선 = 모형이 예상한 값", color=COOL, fontsize=9.8, fontweight="bold"); a.set_xticks(G); a.set_xlabel("등급 (7등급이 가장 위험)"); a.set_ylim(0, 35); a.set_yticks([0, 10, 20, 30], ["0%", "10%", "20%", "30%"]); badge(A[1], 6.2, 29 - 5, 3); sub(A[0], 1, "가장 벌어진 곳이 KS예요", "낮은 점수 30%에서 가장 벌어져요"); sub(A[1], 2, "등급마다 부도율이 올라요", "검은 세로선은 95% 구간", HOT); head(fig, "위험한 고객이 낮은 점수에 모여 있어요", "2023년 대출로 만든 점수", FAKE); save(fig, "q4-discrim-1.png"); print(kt.KS.max())

@reg("q4-scoremon-1")
def mon():
    t = upto("q4-scoremon", "binomtest(int"); p = t["psi_table"](t["dev"].score, t["recent"].score, t["edges"]); R = t["rows"]; fig, A = plt.subplots(1, 2, figsize=(7.6, 4.5)); fig.subplots_adjust(left=.05, right=.98, top=.68, bottom=.16, wspace=.18); a = A[0]; x = np.arange(10); a.bar(x - .2, p["기준%"] * 100, width=.38, color=SOFT); a.bar(x + .2, p["최근%"] * 100, width=.38, color=[HOT if i in (0, 9) else "#c99aa3" for i in x]); a.set_xticks([0, 9], ["가장 낮은\n점수", "가장 높은\n점수"]); a.set_yticks([]); a.grid(False); a.set_ylim(0, 17); [a.text(i + .2, p["최근%"].iloc[i] * 100 + .3, f"{p['최근%'].iloc[i]:.1%}", ha="center", color=HOT, fontweight="bold", fontsize=10) for i in (0, 9)]; a.text(2.2, 15.7, "회색 2023년  ", color=SUB, fontweight="bold", fontsize=10); a.text(5.5, 15.7, "빨강 최근 6개월", color=HOT, fontweight="bold", fontsize=10)
    a = A[1]; R = sorted(R, key=lambda q: q[0]); G = np.array([int(q[0]) for q in R]); e = np.array([q[2] for q in R]) * 100; o = np.array([q[3] for q in R]) * 100; order = np.argsort(G); G, e, o = G[order], e[order], o[order]
    for g_, u, v in zip(G, e, o): a.plot([u, v], [g_, g_], color="#c99aa3", lw=3, zorder=1)
    a.scatter(e, G, s=60, color=COOL, zorder=3); a.scatter(o, G, s=60, color=HOT, zorder=3); a.set_yticks(G, [f"{q}등급" for q in G]); a.invert_yaxis(); a.grid(False); a.set_xticks([0, 10, 20, 30, 40], ["0%", "10%", "20%", "30%", "40%"]); a.set_xlim(-1, 44); a.grid(True, axis="x"); a.text(40, 5.9, "실제 부도율", color=HOT, fontweight="bold", ha="center", fontsize=10); a.text(24.5, 7.02, "예상", color=COOL, fontweight="bold", ha="center", va="center", fontsize=10); a.set_ylim(7.5, .5); badge(a, 7, 1, 3)
    sub(A[0], 1, "고객 구성은 조금 변했어요", "점수 PSI 0.048"); sub(A[1], 2, "부도율은 모두 예상보다 높아요", "실제가 예상의 1.46배", HOT); head(fig, "점수 분포는 멀쩡한데 예상 부도율이 틀렸어요", "2023년에 만든 모형을 2024년에 점검한 결과", FAKE); save(fig, "q4-scoremon-1.png"); print(p.round(3), R)

@reg("q5-py-1")
def look():
    fig, a = blank(0, 4.05); badge(a, .32, 3.12, 1); a.text(.55, 3.12, "list: 앞에서부터 하나씩 열어요", va="center", fontweight="bold", fontsize=12); badge(a, .32, 1.62, 2); a.text(.55, 1.62, "dict: 번호표를 보고 바로 열어요", va="center", fontweight="bold", fontsize=12, color=HOT)
    for i in range(8): last = i == 7; x = .62 + i * .66; box(a, x, 2.5, .54, .46, f"T{i + 1}", fc=HOT if last else "#f3eeef", ec=HOT if last else MUTE, c="white" if last else SUB); box(a, x, .92, .54, .46, f"T{i + 1}", fc=HOT if last else "white", ec=HOT if last else SOFT, c="white" if last else MUTE)
    for i in range(7): arr(a, (.62 + i * .66, 2.84), (1.28 + i * .66, 2.84), MUTE, lw=1.1, s=2)
    a.annotate("", (5.24, 1.2), (3.6, 1.42), arrowprops=dict(arrowstyle="-|>", color=HOT, lw=2, connectionstyle="arc3,rad=-.18")); a.text(6.62, 2.58, "1,499,500번", ha="center", fontsize=15, fontweight="bold", va="center"); a.text(6.62, 2.3, "비교해요", ha="center", fontsize=10, color=SUB, va="center"); a.text(6.62, 1.0, "1,000번", ha="center", fontsize=15, fontweight="bold", color=HOT, va="center"); a.text(6.62, .72, "바로 찾아요", ha="center", fontsize=10, color=SUB, va="center"); head(fig, "찾을 일이 많으면 dict에 담아요", "거래 ID 3,000개에서 1,000번 찾을 때 드는 횟수", "그림은 8개만 그렸어요 · K카드 교육용 가상 데이터"); save(fig, "q5-py-1.png")

@reg("q5-numpy-1")
def broad():
    fig, a = blank(0, 4.6)
    def g(x, y, r, c, fc, ec=None, ls="-", s=.27):
        for i in range(r):
            for j in range(c): a.add_patch(Rectangle((x + j * s, y - (i + 1) * s), s, s, fc=fc(i, j), ec="white" if ec is None else ec, lw=1.4 if ec is None else .9, ls=ls))
    P3 = [HOT, "#c0717f", "#e3bcc3"]; P4 = ["#35566f", "#6d8798", "#a3b4bf", "#d3dce1"]; s = .27
    for k, (yy, n, t, c) in enumerate(((3.62, 1, "(1000, 3)과 (3,): 열마다 다른 값", INK), (2.28, 2, "(1000, 3)과 (1000, 1): 줄마다 다른 값", INK), (.94, 3, "(1000, 3)과 (1000,): 오류예요", HOT))):
        badge(a, .3, yy, n); a.text(.53, yy, t, va="center", fontweight="bold", fontsize=11.5, color=c)
    for k, y in enumerate((3.4, 2.06)):
        g(.6, y, 3, 3, lambda i, j: "#e6dfe1"); a.text(1.72, y - .4, "−", fontsize=16, ha="center", va="center"); f = (lambda i, j: P3[j]) if k == 0 else (lambda i, j: P4[i]); g(2.05, y if k == 0 else y, 1 if k == 0 else 3, 3 if k == 0 else 1, f); arr(a, (3.05, y - .4), (3.75, y - .4), SUB, s=0); a.text(3.4, y - .22, "늘려서", ha="center", fontsize=9.5, color=SUB); g(3.95, y, 3, 3, f); a.text(5.05, y - .4, "맞춰서 한 번에 계산해요", va="center", fontsize=10.5, color=SUB)
    a.text(.62, .5, "뒤에서부터 맞춰 보면 3과 1000이라 짝이 안 맞아요. (1000, 1)로 모양을 바꿔요.", fontsize=10.5, color=SUB, va="center"); head(fig, "작은 쪽을 늘려서 짝을 맞춰 줘요", "큰 배열의 크기는 1,000줄 3열 · 그림은 3줄만 그렸어요", IDEA); save(fig, "q5-numpy-1.png")

@reg("q6-sklearn-1")
def cheat():
    t = run("q6-sklearn", "size=(200, 5000)"); fig, a = plt.subplots(figsize=(7.6, 3.5)); fig.subplots_adjust(left=.27, right=.95, top=.72, bottom=.19); a.plot([.5, .5], [-.4, 1.65], color=INK, lw=1.2, ls=(0, (4, 3))); a.text(.5, -.62, "진짜 실력 0.5", ha="center", fontweight="bold")
    for i, (v, c) in enumerate(((t["leak"], HOT), (t["safe"], MUTE))): a.scatter(v, [i] * 5, s=60, color=c, alpha=.45, lw=0); a.plot([v.mean()] * 2, [i - .24, i + .24], color=c, lw=3.5); a.text(v.mean() + (.012 if i else 0), i + .45, f"평균 {v.mean():.3f}", ha="left" if i else "center", color=c if c == HOT else SUB, fontweight="bold"); badge(a, .99 if i == 0 else .7, i, i + 1)
    a.set_yticks([0, 1], ["먼저 고르고 나눔\n(정답을 미리 봄)", "Pipeline 안에서\n조각마다 고름"], linespacing=1.5); a.set_ylim(1.65, -.85); a.set_xlim(.38, 1.02); a.set_xlabel("AUC · 점 하나가 조각 하나"); head(fig, "아무 뜻 없는 숫자로도 0.904가 나와요", "잡음 변수 5,000개에서 20개를 고른 뒤 채점한 결과", FAKE); save(fig, "q6-sklearn-1.png")

@reg("q6-boost-1")
def early():
    t = run("q6-boost", "record_evaluation(hist)"); tr, va, b = np.array(t["tr"]), np.array(t["va"]), t["m"].best_iteration; x = np.arange(1, len(tr) + 1); fig, a = plt.subplots(figsize=(7.6, 4.2)); fig.subplots_adjust(left=.08, right=.88, top=.79, bottom=.15); a.axvspan(b, len(tr), color="#faf6f7", zorder=0); a.plot(x, tr, color=MUTE, lw=2.2); a.plot(x, va, color=HOT, lw=2.8); a.scatter(b, va[b - 1], s=80, color=HOT, ec="white", zorder=4); a.plot([b, b], [0, va[b - 1]], color=HOT, lw=1.2, ls=(0, (4, 3)))
    a.text(b, va[b - 1] + .07, "53번째에서 가장 좋아요", ha="center", fontweight="bold", color=HOT); a.text(len(tr) + 2, va[-1], f"검증\n{va[-1]:.3f}", va="center", color=HOT, fontweight="bold"); a.text(len(tr) + 2, tr[-1] + .01, f"학습\n{tr[-1]:.3f}", va="center", color=SUB, fontweight="bold"); badge(a, 13, .5, 1); badge(a, b, va[b - 1] + .16, 2); badge(a, 85, .09, 3); a.set_xlim(0, 103); a.set_ylim(-.02, .68); a.set_xticks([1, 25, 53, 75, 103]); a.set_xlabel("나무 수"); a.set_ylabel("틀린 정도(logloss)"); head(fig, "검증 점수가 멈추면 나무도 그만 심어요", "나무를 한 그루씩 더하며 잰 손실 · 낮을수록 좋아요", FAKE); save(fig, "q6-boost-1.png")

@reg("q6-tune-1")
def rnd():
    fig, A = plt.subplots(1, 2, figsize=(7.6, 4.5)); fig.subplots_adjust(left=.06, right=.97, top=.7, bottom=.12, wspace=.14); r = np.random.default_rng(12); gx = np.repeat([.18, .5, .82], 3); gy = np.tile([.18, .5, .82], 3); rx = (np.arange(9) + r.uniform(.2, .8, 9)) / 9; ry = r.permutation((np.arange(9) + .5) / 9); f = lambda u: .16 * np.exp(-((u - .64) / .1) ** 2)
    for i, (a, x, y) in enumerate(((A[0], gx, gy), (A[1], rx, ry))): u = np.linspace(0, 1, 200); a.fill_between(u, 1.04, 1.04 + f(u), color=SOFT, lw=0); b = np.argmax(f(x)); [a.plot([q, q], [z, 1.04 + f(q)], color=GRID, lw=1, zorder=0) for q, z in zip(x, y)]; a.scatter(x, y, s=70, color=[HOT if f(q) > .1 else MUTE for q in x], ec="white", zorder=3); a.scatter(x, 1.04 + f(x), s=26, color=[HOT if f(q) > .1 else MUTE for q in x], zorder=4); a.set_xlim(0, 1); a.set_ylim(0, 1.24); a.set_xticks([]); a.set_yticks([]); a.grid(False); a.add_patch(Rectangle((0, 0), 1, 1, fc="none", ec=MUTE, lw=1)); a.set_xlabel("점수를 크게 바꾸는 설정")
    A[0].set_ylabel("별 영향 없는 설정", y=.4); sub(A[0], 1, "격자: 값 3개만 봐요", "봉우리를 놓쳤어요"); sub(A[1], 2, "무작위: 값 9개를 봐요", "봉우리를 찾았어요", HOT); head(fig, "똑같이 9번 해도 무작위가 더 넓게 봐요", "위쪽 언덕은 그 설정의 점수 · 높을수록 좋아요", IDEA); save(fig, "q6-tune-1.png")

@reg("q6-tune-2")
def tie():
    o = out("q6-tune", "mean_test_score").splitlines()[1:6]; V = [(float(l.split()[3]), float(l.split()[4]), l.split()) for l in o]; fig, a = plt.subplots(figsize=(7.6, 3.9)); fig.subplots_adjust(left=.27, right=.93, top=.79, bottom=.16)
    for i, (m, s, l) in enumerate(V): a.plot([m - s, m + s], [i, i], color=SOFT, lw=9, solid_capstyle="round"); a.scatter(m, i, s=70, color=HOT, zorder=3); a.text(m + s + .0012, i, f"{m:.4f}", va="center", fontweight="bold", color=SUB)
    a.axvline(.9179, color=INK, lw=1.3, ls=(0, (4, 3))); a.text(.9175, 4.75, "중첩 CV 0.9179", ha="right", fontweight="bold", va="center"); badge(a, .9042, -.05, 1); badge(a, .9042, 4.75, 2); a.set_yticks(range(5), [f"{i + 1}위 · 학습률 {float(l[0]):.3f}, 잎 {l[1]}" for i, (_, _, l) in enumerate(V)]); a.set_ylim(5.15, -.6); a.set_xlim(.9025, .9405); a.set_xticks([.91, .92, .93]); a.set_xlabel("AUC · 회색 띠는 조각마다 흔들린 정도"); a.grid(True, axis="x"); a.grid(False, axis="y"); head(fig, "1위부터 5위까지 사실은 동점이에요", "설정 40가지를 시험한 결과의 윗부분", FAKE); save(fig, "q6-tune-2.png")

@reg("q6-error-1")
def seg():
    t = run("q6-error", "신규 앱(v5)"); R = [(g, n, a, *map(float, ci.split("~")), pos) for g, n, a, ci, pos in t["rows"]]; R = [R[3], R[0], R[1], R[2]]; fig, a = plt.subplots(figsize=(7.6, 3.9)); fig.subplots_adjust(left=.2, right=.94, top=.74, bottom=.17)
    a.axvline(R[0][2], color=INK, lw=1.1, ls=(0, (4, 3)))
    for i, (g, n, v, lo, hi, p) in enumerate(R): c = HOT if i == 3 else (INK if i == 0 else MUTE); a.plot([lo, hi], [i, i], color=c, lw=5, alpha=.45, solid_capstyle="round"); a.scatter(v, i, s=75, color=c, zorder=3); a.text(hi + .008, i, f"{v:.1%}", va="center", color=c, fontweight="bold"); a.scatter(max(p, 1 - p), i, marker="|", s=190, color=COOL, lw=2.6)
    a.text(max(R[0][5], 1 - R[0][5]), -.58, "모두 '아니요'라고 찍으면", color=COOL, fontsize=9.8, ha="center", fontweight="bold"); badge(a, .775, 2, 1); badge(a, .815, 3, 2); a.set_yticks(range(4), [f"{q[0]}\n{q[1]:,}명" for q in R], linespacing=1.4); a.set_ylim(3.6, -.85); a.set_xlim(.54, .91); a.set_xticks([.6, .7, .8, .9], ["60%", "70%", "80%", "90%"]); a.set_xlabel("정확도와 95% 구간"); a.grid(True, axis="x"); a.grid(False, axis="y"); head(fig, "전체는 84%인데 새 앱에서는 72%예요", "이용 방법별로 나눠 본 정확도", FAKE); save(fig, "q6-error-1.png")

@reg("q6-choose-1")
def terrain():
    M = ["로지스틱", "랜덤포레스트", "부스팅", "kNN", "MLP"]; t = run("q6-choose", "시드 3개 표준편차"); mean, sd = t["mean"][M].values, t["sd"].loc[t["mean"].index, M].values; N = list(t["mean"].index); gap = mean - mean.max(1, keepdims=True); same = -gap < np.take_along_axis(sd, mean.argmax(1)[:, None], 1)
    fig, a = plt.subplots(figsize=(7.6, 5)); fig.subplots_adjust(left=.215, right=.985, top=.75, bottom=.06); a.imshow(np.clip(-gap, 0, .2), cmap=LinearSegmentedColormap.from_list("r", ["#ffffff", "#ddd5d7", "#8b8083"]), aspect="auto", vmin=0, vmax=.22); a.grid(False); a.set_xticks(range(5), M, fontweight="bold"); a.xaxis.tick_top(); a.set_yticks(range(7), N, fontsize=11.5); a.spines[:].set_visible(False)
    for i in range(7):
        for j in range(5):
            w = gap[i, j] == 0
            if w: a.add_patch(Rectangle((j - .47, i - .44), .94, .88, fc=HOT, ec="none"))
            elif same[i, j]: a.add_patch(Rectangle((j - .46, i - .43), .92, .86, fc="none", ec=HOT, lw=1.6, ls=(0, (3, 2))))
            a.text(j, i, f"1위\n{mean[i, j]:.3f}" if w else f"{gap[i, j]:.3f}" + ("\n동점" if same[i, j] else ""), ha="center", va="center", fontsize=10.5, linespacing=1.35, fontweight="bold" if w or same[i, j] else "normal", color="white" if w or gap[i, j] < -.16 else (HOT if same[i, j] else INK))
    [a.axhline(i + .5, color="white", lw=3) for i in range(6)]; [a.axvline(i + .5, color="white", lw=3) for i in range(4)]; badge(a, -.4, -.36, 1); badge(a, .6, -.36, 2); badge(a, 1.6, 1.64, 3); head(fig, "자료가 바뀌면 1위도 바뀌어요", "숫자는 1위와의 점수 차이 · 점선 칸은 흔들림보다 차이가 작아 사실상 동점", FAKE); save(fig, "q6-choose-1.png"); print(same)

@reg("q6-choose-2")
def lc():
    L = out("q6-choose", "학습 행 수").splitlines(); D = np.array([[float(q) for q in l.split()] for l in L if re.match(r"\d", l)]); fig, A = plt.subplots(1, 2, figsize=(7.6, 4), sharey=True); fig.subplots_adjust(left=.08, right=.98, top=.66, bottom=.18, wspace=.08); x = np.arange(4)
    for a, v, tr in ((A[0], 2, 5), (A[1], 3, 6)): a.fill_between(x, D[:, v], D[:, tr], color=BG, lw=0); a.plot(x, D[:, tr], "-o", color=MUTE, lw=2); a.plot(x, D[:, v], "-o", color=HOT, lw=2.6); a.set_xticks(x, [f"{int(q):,}" for q in D[:, 0]]); a.set_xlabel("배운 자료 수(건)"); a.set_ylim(.6, 1.03); a.set_xlim(-.2, 3.25); a.text(3, D[-1, v] - .05, f"검증 {D[-1, v]:.3f}", ha="right", color=HOT, fontweight="bold")
    A[0].text(1.3, .735, "학습", color=SUB, fontweight="bold"); A[1].text(1.3, .945, "학습", color=SUB, fontweight="bold"); A[0].set_ylabel("AUC"); sub(A[0], 1, "로지스틱은 멈췄어요", "모형을 바꿀 때예요"); sub(A[1], 2, "부스팅은 아직 올라요", "자료를 더 모을 때예요", HOT); head(fig, "자료를 더 모을까, 모형을 바꿀까", "계단과 상호작용이 있는 자료에서 잰 AUC", FAKE); save(fig, "q6-choose-2.png"); print(D)

@reg("q7-mlp-c")
def xor():
    t = run("q7-mlp", "(X[:, 0] > 0) ^"); X, y = t["X"], t["y"].ravel(); g = np.linspace(-1, 1, 220); xx, yy = np.meshgrid(g, g); Z = np.c_[xx.ravel(), yy.ravel()]; nn = 1 / (1 + np.exp(-(np.maximum(Z @ t["W1"] + t["b1"], 0) @ t["W2"] + t["b2"]))); from sklearn.linear_model import LogisticRegression; lr = LogisticRegression().fit(X, y); P = [lr.predict_proba(Z)[:, 1], nn.ravel()]
    fig, A = plt.subplots(1, 2, figsize=(7.6, 4.5)); fig.subplots_adjust(left=.03, right=.97, top=.71, bottom=.07, wspace=.08); cm = LinearSegmentedColormap.from_list("b", ["#e3eaee", "#f7dfe3"])
    for a, p in zip(A, P): a.contourf(xx, yy, p.reshape(xx.shape), levels=[0, .5, 1], cmap=cm); a.contour(xx, yy, p.reshape(xx.shape), levels=[.5], colors=INK, linewidths=1.8); a.scatter(*X[y == 1].T, s=15, color=HOT, lw=0); a.scatter(*X[y == 0].T, s=15, color=COOL, lw=0); a.set_xticks([]); a.set_yticks([]); a.grid(False); a.spines[:].set_visible(False)
    sub(A[0], 1, f"직선 하나로 나누면 {lr.score(X, y):.1%}", "동전 던지기와 비슷해요"); sub(A[1], 2, f"은닉층을 넣으면 {t['acc']:.1%}", "경계가 꺾여서 네 칸을 나눠요", HOT); head(fig, "직선으로 안 되면 꺾어서 나눠요", "빨강과 파랑이 대각선으로 섞인 자료(XOR) · 검은 선이 경계", FAKE); save(fig, "q7-mlp-c.png")

@reg("q7-mlp-1")
def logs():
    t = run("q7-mlp", "make_moons"); R = list(t["runs"].values()); fig, A = plt.subplots(1, 3, figsize=(7.6, 4), sharey=True); fig.subplots_adjust(left=.1, right=.985, top=.65, bottom=.17, wspace=.1)
    for a, l in zip(A, R): l = np.array(l); a.plot(l[:, 0], l[:, 1], color=MUTE, lw=2); a.plot(l[:, 0], l[:, 2], color=HOT, lw=2.5); a.set_ylim(0, 1); a.set_xlim(0, 61); a.set_xticks([1, 20, 40, 60]); a.set_xlabel("에폭(반복 횟수)"); a.set_yticks([0, .25, .5, .75, 1])
    A[0].text(58, .29, "학습과 검증이 붙음", ha="right", color=SUB, fontsize=10); A[1].text(33, .7, "검증", color=HOT, fontweight="bold", ha="right"); A[1].text(33, .1, "학습", color=SUB, fontweight="bold"); A[2].text(30, .5, "nan\n(숫자가 아님)", ha="center", va="center", color=HOT, fontweight="bold", fontsize=13, linespacing=1.6); A[0].set_ylabel("틀린 정도(손실)"); sub(A[0], 1, "정상", "같이 내려가 멈춰요"); sub(A[1], 2, "외우는 중", "검증만 다시 올라가요", HOT); sub(A[2], 3, "망가짐", "학습률이 너무 커요"); head(fig, "손실 곡선 모양만 봐도 문제를 알 수 있어요", "같은 신경망을 세 가지 설정으로 학습한 기록", FAKE); save(fig, "q7-mlp-1.png"); print([r[-1] for r in R], min(R[1], key=lambda q: q[2]))

@reg("q8-llm-1")
def pipe():
    fig, a = blank(0, 4.3); a.text(1.35, 3.28, "LLM이 준 답 4개", ha="center", fontweight="bold", fontsize=11); a.text(3.93, 3.28, "양식 검사", ha="center", fontweight="bold", fontsize=11); T = [("주제: 지연 (양식 맞음)", 1), ("주제: 앱오류 (목록에 없음)", 0), ("그냥 문장 (양식 아님)", 0), ("주제: 수수료 (양식 맞음)", 1)]
    a.add_patch(FancyBboxPatch((3.38, .62), 1.1, 2.4, boxstyle="round,pad=0,rounding_size=.12", fc="#f3eeef", ec=MUTE, lw=1)); a.text(3.93, 1.82, "정한 칸에\n정한 값만\n있나?", ha="center", va="center", fontsize=10.5, linespacing=1.7)
    for i, (s, ok) in enumerate(T): y = 2.78 - i * .64; box(a, 1.4, y, 2.4, .46, s, fc="white", ec=SOFT if ok else HOT, c=INK if ok else HOT, fs=10, fw="normal"); arr(a, (2.62, y), (3.36, y), MUTE, s=1)
    box(a, 6.4, 2.45, 1.75, .72, "저장\n모델·프롬프트 버전도 같이", ec=INK, fs=9.6); box(a, 6.4, 1.15, 1.75, .72, "다시 요청하거나\n사람이 확인", fc=BG, ec=HOT, c=HOT, fs=10.3); arr(a, (4.5, 2.45), (5.5, 2.45), INK, s=1); arr(a, (4.5, 1.15), (5.5, 1.15), HOT, s=1); a.text(5, 2.6, "통과 2개", ha="center", fontsize=10, fontweight="bold"); a.text(5, 1.3, "거절 2개", ha="center", fontsize=10, fontweight="bold", color=HOT); badge(a, 3.38, 3.02, 1); badge(a, 5.52, 2.81, 2); badge(a, 5.52, 1.51, 3); head(fig, "양식에 안 맞는 답은 저장하기 전에 걸러요", "카드 민원 분류를 맡긴 장면", "가상으로 만든 응답"); save(fig, "q8-llm-1.png")

if __name__ == "__main__":
    for n in sys.argv[1:] or F: F[n]()
