#### agg
import numpy as np, pandas as pd
r = np.random.default_rng(1)
pay = pd.DataFrame({"업종": r.choice(["음식", "교통", "교육"], 1000, p=[.6, .3, .1]),
                    "카드": r.integers(1, 301, 1000)})
pay["금액"] = (pay.업종.map({"음식": 15, "교통": 8, "교육": 200}) * r.lognormal(0, .5, 1000)).round(1)   # 천 원
t = pay.groupby("업종").agg(건수=("금액", "size"), 카드수=("카드", "nunique"), 합계=("금액", "sum"), 중앙값=("금액", "median"))
t["비중(%)"] = t.합계 / t.합계.sum() * 100
print(t.sort_values("합계", ascending=False).round(1).to_string())
#### join
import pandas as pd
card = pd.DataFrame({"카드": ["A", "B", "C"], "지역": ["서울", "부산", "부산"]})
pay = pd.DataFrame({"카드": ["A", "A", "B"], "금액": [10, 20, 30]})
voc = pd.DataFrame({"카드": ["A", "A", "C"], "민원": ["오류", "환불", "문의"]})
wrong = card.merge(pay, on="카드", how="left").merge(voc, on="카드", how="left")
p1 = pay.groupby("카드", as_index=False).금액.sum()
v1 = voc.groupby("카드", as_index=False).민원.size().rename(columns={"size": "민원수"})
right = card.merge(p1, on="카드", how="left", validate="1:1").merge(v1, on="카드", how="left", validate="1:1").fillna({"금액": 0, "민원수": 0})
print("그냥 붙인 합계", wrong.금액.sum(), "| 먼저 묶고 붙인 합계", right.금액.sum(), "| 원래 합계", pay.금액.sum())
print(right.to_string(index=False))
#### window
import pandas as pd
d = pd.DataFrame({"고객": ["가"] * 4 + ["나"] * 3,
                  "월": pd.to_datetime(["2025-01", "2025-02", "2025-03", "2025-05", "2025-01", "2025-02", "2025-03"]),
                  "금액": [10, 12, 6, 20, 30, 30, 45]}).sort_values(["고객", "월"])
g = d.groupby("고객")
d["지난금액"] = g.금액.shift(1)
d["누적"] = g.금액.cumsum()
d["최근2회평균"] = g.금액.transform(lambda x: x.rolling(2).mean())
d["큰순위"] = g.금액.rank(ascending=False, method="min").astype(int)
gap = d.월.dt.year * 12 + d.월.dt.month
d["바로전달인가"] = gap - gap.groupby(d.고객).shift(1) == 1
print(d.assign(월=d.월.dt.strftime("%Y-%m")).to_string(index=False))
#### missing
import numpy as np, pandas as pd
r = np.random.default_rng(3)
n = 2000
d = pd.DataFrame({"나이": r.integers(20, 70, n), "소득": (r.lognormal(8, .4, n)).round()})
miss = r.random(n) < np.where(d.나이 < 35, .40, .05)          # 젊은 층이 소득을 덜 적음
d["적은소득"] = d.소득.where(~miss)
print("전체 결측률", round(d.적은소득.isna().mean(), 3))
print("나이대별", d.groupby(pd.cut(d.나이, [19, 34, 49, 70], labels=["20~34", "35~49", "50~69"]), observed=True).적은소득.apply(lambda x: round(x.isna().mean(), 3)).to_dict())
d["소득_비었음"] = d.적은소득.isna().astype(int)                # 비었다는 사실도 정보로 남김
d["소득_채움"] = d.적은소득.fillna(d.적은소득.median())
print("표준편차: 원래", round(d.소득.std()), "| 중앙값으로 채운 뒤", round(d.소득_채움.std()))
#### outlier
import numpy as np, pandas as pd
r = np.random.default_rng(8)
x = pd.Series(r.lognormal(3.5, .5, 300)).round(1)
x.iloc[[10, 200]] = [2500, 0.1]                               # 일부러 심은 이상값 두 개
def fence(v):
    q1, q3 = v.quantile([.25, .75])
    return q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
lo, hi = fence(x); raw = x[(x < lo) | (x > hi)]
llo, lhi = np.exp(fence(np.log(x))); logged = x[(x < llo) | (x > lhi)]
print(f"원래 눈금 울타리 {lo:.1f}~{hi:.1f} → {len(raw)}건")
print(f"로그 눈금 울타리 {llo:.1f}~{lhi:.1f} → {len(logged)}건: {sorted(logged.tolist())}")
print("평균", round(x.mean(), 1), "→ 두 건 빼면", round(x.drop([10, 200]).mean(), 1), "| 중앙값", round(x.median(), 1))
#### dist
import numpy as np, pandas as pd
r = np.random.default_rng(5)
day = pd.Series(np.concatenate([r.gamma(9, .3, 700), r.gamma(30, .3, 300)]), name="심사일")
print(day.describe(percentiles=[.1, .25, .5, .75, .9]).round(2).to_string())
print("왜도", round(day.skew(), 2))
bins = pd.cut(day, range(0, 17, 2)).value_counts(sort=False)
for k, v in bins.items(): print(f"{k.left:>2}~{k.right:<2}일 {'■' * int(v // 10)} {v}")
#### kpi
import numpy as np
#            활성카드  건수   금액(백만 원)
jun = dict(card=2000, n=5000, amt=250)
jul = dict(card=2100, n=5040, amt=282)
def tree(x): return x["card"], x["n"] / x["card"], x["amt"] / x["n"] * 1000
a, b = tree(jun), tree(jul)
total = np.log(jul["amt"] / jun["amt"])
print(f"이용액 {jul['amt'] / jun['amt'] - 1:+.1%}")
for name, x, y in zip(["활성 카드", "카드당 건수", "한 건 금액(천 원)"], a, b):
    part = np.log(y / x)
    print(f"{name:12s} {x:8.2f} → {y:8.2f} | 변화의 {part / total:+.0%}")
#### funnel
import pandas as pd
from statsmodels.stats.proportion import proportion_confint
step = ["상세", "신청", "인증", "완료"]
app, web = [4200, 880, 515, 425], [1800, 470, 195, 150]
rows = []
for dev, v in (("앱", app), ("웹", web)):
    for i in range(3):
        lo, hi = proportion_confint(v[i + 1], v[i], method="wilson")
        rows.append([dev, f"{step[i]}→{step[i + 1]}", v[i], v[i + 1] / v[i], lo, hi])
t = pd.DataFrame(rows, columns=["기기", "단계", "들어온 사람", "전환율", "하한", "상한"])
print(t.round(3).to_string(index=False))
print("끝까지 간 비율", {"앱": round(app[-1] / app[0], 3), "웹": round(web[-1] / web[0], 3)})
#### cohort
import numpy as np, pandas as pd
r = np.random.default_rng(4)
rows = []
for m, start in enumerate(["1월", "2월", "3월", "4월"]):
    n = 500; keep = .30 if m < 2 else .40                      # 3월에 가입 안내를 바꿈
    for k in range(4 - m):
        p = 1 if k == 0 else keep * .8 ** (k - 1)
        rows.append([start, k, n, r.binomial(n, p)])
d = pd.DataFrame(rows, columns=["가입월", "개월째", "가입", "남음"])
d["리텐션"] = d.남음 / d.가입
print(d.pivot(index="가입월", columns="개월째", values="리텐션").round(2).to_string(na_rep="-"))
#### rfm
import numpy as np, pandas as pd
r = np.random.default_rng(6)
d = pd.DataFrame({"고객": r.integers(1, 401, 3000), "며칠전": r.integers(1, 366, 3000), "금액": r.lognormal(3, .8, 3000)})
f = d.groupby("고객").agg(R=("며칠전", "min"), F=("금액", "size"), M=("금액", "sum"))
f["R점"] = pd.qcut(f.R.rank(method="first"), 3, labels=[3, 2, 1]).astype(int)      # 최근일수록 3점
f["F점"] = pd.qcut(f.F.rank(method="first"), 3, labels=[1, 2, 3]).astype(int)
f["그룹"] = np.select([(f.R점 == 3) & (f.F점 == 3), (f.R점 == 1) & (f.F점 >= 2), f.R점 == 1], ["단골", "멀어지는 단골", "잠든 고객"], "보통")
t = f.groupby("그룹").agg(고객수=("M", "size"), 마지막이용_일전=("R", "median"), 횟수=("F", "mean"), 금액비중=("M", "sum"))
t["금액비중"] = t.금액비중 / t.금액비중.sum()
print(t.sort_values("금액비중", ascending=False).round(2).to_string())
#### standard
import pandas as pd
d = pd.DataFrame({"지점": ["가", "가", "나", "나"], "고객": ["젊은 층", "고령층"] * 2,
                  "상담": [800, 200, 200, 800], "만족": [720, 150, 184, 624]})
d["만족률"] = d.만족 / d.상담
total = d.groupby("지점")[["만족", "상담"]].sum()
print(d.round(3).to_string(index=False))
print("그냥 비교", (total.만족 / total.상담).round(3).to_dict())
w = d.groupby("고객").상담.sum() / d.상담.sum()                  # 두 지점을 합친 고객 구성
print("고객 구성을 맞춘 비교", d.pivot(index="고객", columns="지점", values="만족률").mul(w, axis=0).sum().round(3).to_dict())
#### ttest
import numpy as np
from scipy import stats
r = np.random.default_rng(10)
a = r.normal(32, 9, 80)                                      # 기존 창구 대기 시간(분)
b = r.normal(28, 7, 75)                                      # 새 예약제
t = stats.ttest_ind(b, a, equal_var=False)
ci = t.confidence_interval(.95)
d = (b.mean() - a.mean()) / np.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2)
print(f"평균: 기존 {a.mean():.1f}분, 예약제 {b.mean():.1f}분")
print(f"차이 {b.mean() - a.mean():.1f}분, 95% 구간 ({ci.low:.1f}, {ci.high:.1f}), p = {t.pvalue:.4f}, 효과 크기 d = {d:.2f}")
#### paired
import numpy as np
from scipy import stats
r = np.random.default_rng(11)
base = r.normal(60, 15, 30)                                  # 지점 30곳의 원래 수준
before = base + r.normal(0, 4, 30)
after = base - 3 + r.normal(0, 4, 30)                        # 모든 지점이 평균 3건 줄어듦
p = stats.ttest_rel(after, before); ci = p.confidence_interval(.95)
u = stats.ttest_ind(after, before, equal_var=False)
print(f"짝지은 차이 평균 {np.mean(after - before):.2f}건, 95% 구간 ({ci.low:.2f}, {ci.high:.2f}), p = {p.pvalue:.4f}")
print(f"짝을 무시하면 p = {u.pvalue:.4f}")
#### ztest
import numpy as np
from statsmodels.stats.proportion import proportions_ztest, confint_proportions_2indep
ok, n = np.array([468, 540]), np.array([6000, 6000])         # 신청 완료: 기존, 새 화면
z, p = proportions_ztest(ok, n)
lo, hi = confint_proportions_2indep(ok[1], n[1], ok[0], n[0], method="wald")
r1, r2 = ok / n
print(f"완료율 {r1:.2%} → {r2:.2%} | 차이 {r2 - r1:+.2%}p, 95% 구간 ({lo:+.2%}p, {hi:+.2%}p) | p = {p:.4f}")
#### chisq
import numpy as np, pandas as pd
from scipy import stats
t = pd.DataFrame([[120, 60, 20], [90, 80, 30], [60, 90, 50]], index=["20~30대", "40~50대", "60대 이상"], columns=["앱", "전화", "창구"])
chi2, p, dof, exp = stats.chi2_contingency(t)
v = np.sqrt(chi2 / (t.values.sum() * (min(t.shape) - 1)))
print(t.div(t.sum(axis=1), axis=0).round(2).to_string())
print(f"카이제곱 {chi2:.1f}, 자유도 {dof}, p = {p:.1e}, 크래머 V = {v:.2f}, 가장 작은 기대빈도 {exp.min():.1f}")
resid = (t - exp) / np.sqrt(exp * (1 - t.sum(axis=1).values[:, None] / t.values.sum()) * (1 - t.sum(axis=0).values / t.values.sum()))
print(resid.round(1).to_string())
#### mannw
import numpy as np
from scipy import stats
r = np.random.default_rng(12)
a = r.lognormal(1.6, .8, 40); b = r.lognormal(1.1, .8, 40)   # 민원 처리일: 기존, 새 절차
b[0] = 90                                                    # 아주 오래 걸린 한 건
u = stats.mannwhitneyu(a, b); t = stats.ttest_ind(a, b, equal_var=False)
print(f"평균 {a.mean():.1f} vs {b.mean():.1f}일 | 중앙값 {np.median(a):.1f} vs {np.median(b):.1f}일")
print(f"순위 검정 p = {u.pvalue:.4f} | t 검정 p = {t.pvalue:.4f}")
print(f"아무나 한 건씩 뽑았을 때 새 절차가 더 빠를 확률 {u.statistic / (len(a) * len(b)):.2f}")
#### bootstrap
import numpy as np
r = np.random.default_rng(13)
a = r.lognormal(3.4, .9, 200); b = r.lognormal(3.6, .9, 200)   # 고객별 이용액(천 원)
def gap(x, y): return np.median(y) - np.median(x)
sims = np.array([gap(r.choice(a, len(a)), r.choice(b, len(b))) for _ in range(5000)])
lo, hi = np.percentile(sims, [2.5, 97.5])
print(f"중앙값 {np.median(a):.1f} vs {np.median(b):.1f} | 차이 {gap(a, b):.1f}, 95% 구간 ({lo:.1f}, {hi:.1f})")
#### anova
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multicomp import pairwise_tukeyhsd
r = np.random.default_rng(14)
d = pd.DataFrame({"지점": np.repeat(["가", "나", "다"], 50),
                  "점수": np.concatenate([r.normal(75, 8, 50), r.normal(76, 8, 50), r.normal(82, 8, 50)])})
f, p = stats.f_oneway(*[g.점수 for _, g in d.groupby("지점")])
print(d.groupby("지점").점수.mean().round(1).to_dict(), f"| F = {f:.1f}, p = {p:.1e}")
t = pairwise_tukeyhsd(d.점수, d.지점)
for (a, b), m, c, pv in zip([("가", "나"), ("가", "다"), ("나", "다")], t.meandiffs, t.confint, t.pvalues):
    print(f"{b} - {a}: {m:+.1f}점, 구간 ({c[0]:+.1f}, {c[1]:+.1f}), 보정 p = {pv:.4f}")
#### power
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize
import math
base, day = .08, 1200                                        # 지금 완료율, 하루 방문자(두 화면 합계)
for lift in (.005, .01, .02):
    es = proportion_effectsize(base + lift, base)
    n = math.ceil(NormalIndPower().solve_power(es, alpha=.05, power=.8))
    print(f"{base:.0%} → {base + lift:.1%}를 찾으려면 한쪽 {n:,}명, 약 {math.ceil(2 * n / day)}일")
#### abtest
import numpy as np
from scipy import stats
from statsmodels.stats.proportion import proportions_ztest, confint_proportions_2indep
n = np.array([10050, 9950]); apply_ = np.array([804, 915]); voc = np.array([121, 126])   # 기존, 새 화면
srm = stats.chisquare(n).pvalue
print(f"① 배정이 반반인가: {n[0]:,} vs {n[1]:,}, p = {srm:.2f} →", "정상" if srm > .001 else "멈추고 원인 찾기")
def compare(name, x):
    lo, hi = confint_proportions_2indep(x[1], n[1], x[0], n[0], method="wald")
    print(f"{name}: {x[0] / n[0]:.2%} → {x[1] / n[1]:.2%}, 차이 구간 ({lo:+.2%}p, {hi:+.2%}p), p = {proportions_ztest(x, n)[1]:.4f}")
compare("② 목표 지표 신청률", apply_)
compare("③ 지켜야 할 지표 민원율", voc)
#### multi
import numpy as np
from scipy import stats
from statsmodels.stats.multitest import multipletests
r = np.random.default_rng(15)
p = []
for i in range(20):                                          # 지표 20개, 진짜 효과는 앞의 3개만
    eff = .6 if i < 3 else 0
    p.append(stats.ttest_ind(r.normal(0, 1, 100), r.normal(eff, 1, 100)).pvalue)
p = np.array(p)
print("그냥 0.05로 자르면", np.flatnonzero(p < .05).tolist())
print("본페로니", np.flatnonzero(multipletests(p, method="bonferroni")[0]).tolist())
print("FDR(BH)", np.flatnonzero(multipletests(p, method="fdr_bh")[0]).tolist())
