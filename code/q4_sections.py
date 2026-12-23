"""4권 '데이터 분석에서는 이렇게 써요' 절: K카드(고객·거래·민원), K1 카드소비 집계(가상 지역화폐 정책), K2 보증."""
import json, os
PD = 'warnings.simplefilter("ignore"); pd.set_option("display.unicode.east_asian_width", True); pd.set_option("display.width", 110)'
HK = '''import pandas as pd, numpy as np, warnings
import statsmodels.formula.api as smf
from kdata import make_kcard
''' + PD + '''
T = make_kcard(seed=2026); txns, cards, customers, complaints = (T[k] for k in ("txns", "cards", "customers", "complaints"))
ok = txns[(txns.txn_type == "승인") & ~txns.txn_id.isin(txns.orig_txn_id) & (txns.approved_at < "2025-08-31")]   # 취소 안 된 승인, 적재 중단 전
ok = ok.merge(cards[["card_id", "person_id", "issue_channel", "product"]], on="card_id")'''
PC = '''
ref = pd.Timestamp("2025-08-31")
c = ok.groupby("person_id").agg(first=("approved_at", "min"), last=("approved_at", "max"), n=("txn_id", "size"), money=("amount", "sum")).join(customers.set_index("person_id"))'''
HQ = '''import pandas as pd, numpy as np, warnings
import statsmodels.formula.api as smf
from kdata import make_kcard
''' + PD + '''
T = make_kcard(seed=2026); q = T["complaints"]
cs = q[q.status == "처리완료"].drop_duplicates("complaint_id").merge(T["cards"][["card_id", "person_id"]], on="card_id").merge(T["customers"][["person_id", "sido"]], on="person_id")
cs["days"] = (cs.resolved_at - cs.received_at).dt.total_seconds() / 86400; cs = cs[cs.days >= 0].copy()
cs["late"] = cs.resolved_at > cs.due_at                                      # 처리기한 초과'''
HR = '''import pandas as pd, numpy as np, warnings
import statsmodels.formula.api as smf
from kdata import make_card_region
''' + PD + '''
R = make_card_region(seed=2026)                       # K1: 월 × 시도 × 업종 × 성별 × 연령대 카드 이용 집계
R = R[(R.기준년월 >= "202201") & (R.기준년월 <= "202412")].assign(tind=lambda d: d.업종대분류.isin(["음식", "유통"]).astype(int))
x = R.groupby(["시도명", "tind", "기준년월"], as_index=False).이용금액.sum().rename(columns={"시도명": "sido", "이용금액": "amt"})
x["treated"] = x.sido.isin(["강원", "전북", "전남", "경북"]).astype(int)    # 가상 정책: 지역화폐 할인 확대 (실제 정책 아님)
x["post"] = (x.기준년월 >= "202307").astype(int); x["ym"] = pd.PeriodIndex(x.기준년월, freq="M")
w = x[x.tind == 1].copy()                                                   # 정책 업종(음식·유통)만'''
HG = '''import pandas as pd, numpy as np, warnings
import statsmodels.formula.api as smf
from kdata import make_guarantee
''' + PD + '''
g = make_guarantee(seed=2026)'''
HS = '''import pandas as pd, numpy as np, warnings
''' + PD


def sec(intro, code, read="{READ}"):
    return f"\n### 데이터 분석에서는 이렇게 써요\n{intro}\n```python\n{code}\n```\n```output\n<<OUT>>\n```\n\n**읽기**: {read}\n"


S = {}
S["q4-causal"] = sec('"민원을 넣은 고객이 카드를 두 배 넘게 쓴다 → 민원 응대를 잘하면 이용이 는다?" 이 연관이 인과인지, 교란 후보(이용 건수: 많이 쓸수록 민원 낼 일도 많음)를 통제하면 어떻게 되는지 봐요.',
HK + PC + '''
c["complained"] = c.index.isin(complaints.merge(cards[["card_id", "person_id"]], on="card_id").person_id).astype(int)
print(c.groupby("complained").agg(고객=("n", "size"), 평균이용액=("money", "mean"), 평균건수=("n", "mean")).round(0).rename({0: "민원 없음", 1: "민원 있음"}).to_string())
a = smf.ols("np.log1p(money) ~ complained", c).fit().params["complained"]; b = smf.ols("np.log1p(money) ~ complained + np.log(n)", c).fit().params["complained"]
print(f"로그 이용액 차이: 통제 전 {a:.3f} | 이용 건수 통제 후 {b:.3f}")''')
S["q4-did"] = sec("2023년 7월부터 강원·전북·전남·경북의 음식·유통 업종에 '지역화폐 할인 확대'를 했다고 가정한 가상 정책이에요(K1 생성기에 숨은 효과 +6%). 먼저 지역끼리 이중차분을 하고, 평행 추세를 점검한 뒤, 같은 지역 안의 다른 업종까지 비교하는 삼중차분으로 넘어가요.",
HR + '''
m = smf.ols("np.log(amt) ~ treated * post + C(sido) + C(기준년월)", w).fit(cov_type="cluster", cov_kwds={"groups": w.sido})
b = m.params["treated:post"]; lo, hi = m.conf_int().loc["treated:post"]
print(f"① 지역 DiD(음식·유통만) {np.exp(b) - 1:+.1%} (95% {np.exp(lo) - 1:+.1%} ~ {np.exp(hi) - 1:+.1%}) | 시도 {w.sido.nunique()}개, 월 {w.ym.nunique()}개")
pre = w[w.post == 0]; slope = pre.groupby("sido").apply(lambda d: np.polyfit(d.ym.astype(int), np.log(d.amt), 1)[0] * 12)
print(f"② 사전 기간 시도별 연간 추세: {slope.min():+.1%} ~ {slope.max():+.1%} (처리 4개 도 {', '.join(f'{k} {v:+.1%}' for k, v in slope[['강원', '전북', '전남', '경북']].items())})")
m3 = smf.ols("np.log(amt) ~ treated:tind:post + C(sido):C(tind) + C(sido):C(기준년월) + C(tind):C(기준년월)", x).fit(cov_type="cluster", cov_kwds={"groups": x.sido})
b = m3.params["treated:tind:post"]; lo, hi = m3.conf_int().loc["treated:tind:post"]
print(f"③ 삼중차분(같은 시도의 다른 업종과 비교) {np.exp(b) - 1:+.1%} (95% {np.exp(lo) - 1:+.1%} ~ {np.exp(hi) - 1:+.1%})")''')
S["q4-psm"] = sec("할부(3개월 이상) 거래가 건당 이용액이 더 큰지, 연령대·카드 상품·결제 채널·업종이 비슷한 거래끼리 가중해 비교해요(성향점수 가중).",
HK + '''
d = ok.merge(customers[["person_id", "age_band"]], on="person_id").merge(T["merchants"][["merchant_id", "industry_l"]], on="merchant_id")
d = d[d["product"] == "신용"].assign(treat=lambda x: (x.installment >= 3).astype(int))          # 할부는 신용카드만
ps = smf.logit("treat ~ C(age_band) + C(channel) + C(industry_l)", d).fit(disp=0).predict(d)
wgt = np.where(d.treat == 1, 1 / ps, 1 / (1 - ps))
naive = d.groupby("treat").amount.mean(); ipw = d.assign(w=wgt).groupby("treat").apply(lambda x: np.average(x.amount, weights=x.w))
print(f"할부 비율 {d.treat.mean():.3f} | 단순 차이 {naive[1] - naive[0]:+,.0f}원 | 성향점수 가중 차이 {ipw[1] - ipw[0]:+,.0f}원 | 성향점수 범위 {ps.min():.3f} ~ {ps.max():.3f}")''')
S["q4-rdd"] = sec("가상 정책: 신용점수 700점 이상 기업은 보증 한도를 우대해 줬다고 해요(숨은 효과 +10%). 700점 바로 위·아래 보증의 '매출 대비 보증금액'을 비교해 우대 효과를 봐요. 데이터는 K2 정책금융 보증이에요.",
HG + '''
d = g.dropna(subset=["매출액"]).copy(); r = np.random.default_rng(8)
d["x"] = d.신용점수 - 700
d["y"] = np.log(d.보증금액 / d.매출액) + np.log(1.10) * (d.x >= 0) + r.normal(0, 0.01, len(d))   # 가상 우대 효과 심기
for h in (20, 40, 80):
    s = d[d.x.abs() <= h]; m = smf.ols("y ~ I(x >= 0) * x", s).fit()
    e = m.params["I(x >= 0)[T.True]"]; se = m.bse["I(x >= 0)[T.True]"]
    print(f"대역폭 ±{h:3d}점 | n {len(s):5d} | 효과 {np.exp(e) - 1:+.1%} (SE {se:.3f})")''')
S["q4-synth"] = sec("지역화폐 할인 확대를 강원 한 곳만 봤다고 하고, 정책이 없던 다른 시도를 섞어 '강원의 쌍둥이'를 만들어 비교해요(합성 대조군).",
HR + '''
from scipy.optimize import nnls
P = w.pivot(index="ym", columns="sido", values="amt") / 1e6; pre = P.index < pd.Period("2023-07", "M")   # 백만 천원 = 10억 원
donors = [s for s in P.columns if s not in ("강원", "전북", "전남", "경북")]
wt, _ = nnls(P.loc[pre, donors].values, P.loc[pre, "강원"].values)
synth = P[donors].values @ wt; gap = P["강원"] - synth
print("가중치:", {d: round(float(v), 3) for d, v in zip(donors, wt) if v > 0.001}, "| 합", round(float(wt.sum()), 3))
print(f"사전 기간 평균 오차 {gap[pre].mean():+.2f} | 사후 평균 차이 {gap[~pre].mean():+.2f} ({gap[~pre].mean() / synth[~pre].mean():+.1%})")''')
S["q4-uplift"] = sec("가상 캐시백 쿠폰 실험: 쿠폰이 '다음 달 카드 사용'을 늘리는 정도가 최근에 카드를 쓴 고객에게서 더 크도록 심어 두고, T-러너로 누구에게 줄지 골라요.",
HS + '''
from sklearn.ensemble import HistGradientBoostingClassifier
r = np.random.default_rng(11); n = 20000
x = pd.DataFrame({"recency": r.integers(1, 365, n), "spent": r.gamma(2, 50, n)}); t = r.integers(0, 2, n)   # 마지막 이용 후 일수, 지난 1년 이용액(만 원)
base = 0.05 + 0.04 * (x.recency < 90); lift = 0.06 * (x.recency < 90) + 0.005
y = (r.random(n) < base + t * lift).astype(int)                                                     # 다음 달 카드 사용 여부
m1 = HistGradientBoostingClassifier(random_state=0).fit(x[t == 1], y[t == 1]); m0 = HistGradientBoostingClassifier(random_state=0).fit(x[t == 0], y[t == 0])
u = m1.predict_proba(x)[:, 1] - m0.predict_proba(x)[:, 1]; top = u >= np.quantile(u, 0.7)
print(f"상위 30%의 실제 효과 {y[top & (t == 1)].mean() - y[top & (t == 0)].mean():+.3f} | 나머지 {y[~top & (t == 1)].mean() - y[~top & (t == 0)].mean():+.3f} | 상위 30% 중 최근 고객 비율 {(x.recency[top] < 90).mean():.2f}")''')
S["q4-survey"] = sec("민원 처리 만족도 설문 5문항(1~5점)을 가상으로 만들고, 문항들이 같은 것을 재는지 크론바흐 알파로 확인해요.",
HS + '''
r = np.random.default_rng(3); n = 600
true = r.normal(0, 1, n)                                              # 숨은 '처리 만족' 수준
items = pd.DataFrame({f"Q{k}": np.clip(np.round(3 + 0.9 * true + r.normal(0, 0.8, n)), 1, 5) for k in range(1, 5)})
items["Q5"] = np.clip(np.round(3 + r.normal(0, 1, n)), 1, 5)            # 엉뚱한 것(앱 디자인 선호)을 재는 문항
def alpha(df): k = df.shape[1]; return k / (k - 1) * (1 - df.var().sum() / df.sum(axis=1).var())
print(f"5문항 알파 {alpha(items):.3f} | Q5 빼면 {alpha(items.drop(columns='Q5')):.3f}")
print("문항-총점 상관:", items.apply(lambda s: s.corr(items.drop(columns=s.name).sum(axis=1))).round(2).to_dict())''')
S["q3-ts"] = sec("다음 4주 주간 승인 건수를 예측해요. Naive(지난주와 같음)와 ETS를 같은 기간에 비교해요.",
HK + '''
from statsmodels.tsa.holtwinters import ExponentialSmoothing
s = ok.set_index("approved_at").resample("W").size()["2023-09-10":"2025-08-24"].astype(float)
tr, te = s[:-4], s[-4:]
naive = np.repeat(tr.iloc[-1], 4); ets = ExponentialSmoothing(tr, trend="add").fit().forecast(4)
mae = lambda p: np.mean(np.abs(te.values - np.asarray(p)))
print(f"실제 {te.astype(int).tolist()} | 직전 주 {int(tr.iloc[-1])}"); print(f"Naive MAE {mae(naive):.1f} | ETS(추세) MAE {mae(ets):.1f} | ETS 예측 {np.round(ets.values).astype(int).tolist()}")''')
S["q3-surv"] = sec('"카드를 발급받고 첫 결제까지 걸리는 시간"은 아직 한 번도 안 쓴 카드(중도절단)가 섞여 있어요. 카플란-마이어로 발급 채널별 첫 사용 곡선을 봐요.',
HK + '''
from statsmodels.duration.survfunc import SurvfuncRight
end = pd.Timestamp("2025-08-31")
new = cards[(cards.issue_date >= "2023-09-01") & (cards.issue_date < "2025-06-01")].copy()       # 관측 기간 안에 발급된 카드
first = ok.groupby("card_id").approved_at.min()
new["event"] = new.card_id.isin(first.index).astype(int)
new["t"] = np.where(new.event == 1, (new.card_id.map(first) - new.issue_date).dt.days, (end - new.issue_date).dt.days).clip(1)
for ch, s in new.groupby("issue_channel"):
    sf = SurvfuncRight(s.t, s.event); p30 = 1 - sf.surv_prob[np.searchsorted(sf.surv_times, 30, side="right") - 1]
    print(f"{ch:3s}: 30일 안 첫 사용 {p30:.1%} | 중앙값 {sf.quantile(0.5):.0f}일 | n={len(s):,} (끝까지 안 씀 {1 - s.event.mean():.1%})")''')
S["q3-anom"] = sec("일별 승인 건수에서 이상한 날을 찾아요. 전날 대비가 아니라 '같은 요일 평소 대비' 잔차로 봐요.",
HK.replace(' & (txns.approved_at < "2025-08-31")', '') + '''
d = ok.set_index("approved_at").resample("D").size()["2024-09-01":"2025-09-10"].rename("n").to_frame()
d["dow"] = d.index.dayofweek; d["base"] = d.groupby("dow").n.transform(lambda s: s.rolling(4, min_periods=2).median().shift(1))
d["z"] = (d.n - d.base) / d.n["2024-09-01":"2025-08-30"].std()
naive = (d.n.pct_change().abs() > 0.3).sum()
al = d[d.z.abs() > 2.5]; sale = al.index.to_series().between("2024-11-01", "2024-11-15"); stop = al.index >= "2025-08-31"
print(f"전날 대비 ±30% 경보 {naive}일 | 같은 요일 기준 |z|>2.5 경보 {len(al)}일 (세일 주간 {sale.sum()}일, 적재 중단 뒤 {stop.sum()}일, 그 밖 {len(al) - sale.sum() - stop.sum()}일)")
print(al[["n", "base", "z"]].round(1).iloc[[0, 1, 2, -2, -1]])''')
S["q4-rfm"] = sec("고객을 최근성(R)·빈도(F)·금액(M) 점수로 나눠 세그먼트별 규모와 이용액 비중을 봐요(2025-08-31 기준).",
HK + PC + '''
c["R"] = pd.qcut((ref - c["last"]).dt.days.rank(method="first"), 4, labels=[4, 3, 2, 1]).astype(int)
c["F"] = pd.qcut(c.n.rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int); c["M"] = pd.qcut(c.money.rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
c["seg"] = np.select([(c.R >= 3) & (c.F >= 3) & (c.M >= 3), (c.R >= 3) & (c.M >= 3), c.R == 1], ["핵심", "최근·고액", "이탈 위험"], "일반")
s = c.groupby("seg").agg(고객=("n", "size"), 이용액=("money", "sum")); s["이용액비중"] = (s.이용액 / s.이용액.sum()).round(3)
print(s.sort_values("이용액", ascending=False))''')
S["q4-cluster"] = sec("고객을 이용액·이용 건수·최근성으로 k-means 군집화하고, k를 실루엣으로 고른 뒤 군집에 이름을 붙여요.",
HK + PC + '''
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
X = StandardScaler().fit_transform(np.c_[np.log1p(c.money), np.log(c.n), (ref - c["last"]).dt.days])
sub = np.random.default_rng(0).choice(len(X), 4000, replace=False)
for k in (2, 3, 4, 5): print(f"k={k} 실루엣 {silhouette_score(X[sub], KMeans(k, n_init=5, random_state=0).fit_predict(X[sub])):.3f}")
c["k"] = KMeans(3, n_init=5, random_state=0).fit_predict(X)
print(c.groupby("k").agg(고객=("n", "size"), 평균이용액=("money", "mean"), 평균건수=("n", "mean"), 최근성일=("last", lambda s: (ref - s).dt.days.mean())).round(1))''')
S["q4-report"] = sec("한 장 보고서의 '근거 숫자 3개'를 코드로 뽑아 문장 틀에 그대로 넣어요. 숫자와 문장이 어긋나지 않게 하는 방법이에요.",
HQ + '''
r = cs.dropna(subset=["satisfaction"])
a, b = r.satisfaction[r.late].mean(), r.satisfaction[~r.late].mean()
share = cs.late.mean(); low_late = r.late[r.satisfaction <= 2].mean()
print("결론: 처리기한 초과가 낮은 만족도의 가장 큰 원인 후보예요.")
print(f"근거 ① 기한 초과 비율 {share:.1%} ② 기한 넘기면 평균 만족도 {a:.2f}, 기한 안이면 {b:.2f} ③ 1~2점 응답의 {low_late:.0%}가 기한 초과")''')
S["q4-text"] = sec("가상 민원 메모에서 TF-IDF로 '불만족(1~2점) 민원에 유독 많은 단어'를 뽑아요.",
HS + '''
from sklearn.feature_extraction.text import TfidfVectorizer
r = np.random.default_rng(1)
good = ["바로 처리됐어요", "안내 친절해요", "포인트 바로 들어왔어요", "앱에서 쉽게 됐어요"]; bad = ["처리 너무 늦어요", "상담 연결 안 돼요", "결제 두 번 됐어요", "답변 다시 없어요"]
y = (r.random(3000) < 0.2).astype(int)
docs = [" ".join(r.choice(bad if t else good, 2)) + " " + r.choice(["이번", "그냥", "정말"]) for t in y]
V = TfidfVectorizer(token_pattern=r"\\S+"); X = V.fit_transform(docs)
diff = np.asarray(X[y == 1].mean(0) - X[y == 0].mean(0)).ravel()
print("불만족 쪽 단어:", [V.get_feature_names_out()[i] for i in diff.argsort()[::-1][:5]]); print("만족 쪽 단어:", [V.get_feature_names_out()[i] for i in diff.argsort()[:5]])''')
S["q4-qual"] = sec("카드 민원 300건을 두 사람이 '결제·혜택·부정사용' 코드로 나눴다고 가정하고, 일치도(Cohen's kappa)를 재요.",
HS + '''
from sklearn.metrics import cohen_kappa_score
r = np.random.default_rng(2); true = r.choice(["결제", "혜택", "부정사용"], 300, p=[.5, .3, .2])
a = np.where(r.random(300) < 0.9, true, r.choice(["결제", "혜택", "부정사용"], 300)); b = np.where(r.random(300) < 0.8, true, r.choice(["결제", "혜택", "부정사용"], 300))
print(f"단순 일치율 {(a == b).mean():.3f} | Cohen's kappa {cohen_kappa_score(a, b):.3f}"); print(pd.crosstab(a, b, rownames=["코더 A"], colnames=["코더 B"]))''')
S["q4-ltv"] = sec("이용 건수가 같아도 '언제 마지막으로 썼나'에 따라 앞으로의 가치가 다르다는 BG/NBD의 직관을, 실제 다음 기간 이용 여부로 확인해요.",
HK + '''
cut = pd.Timestamp("2025-03-01")
past = ok[ok.approved_at < cut].groupby("person_id").approved_at.agg(["min", "max", "size"])
fut = ok[ok.approved_at >= cut].groupby("person_id").size()                      # 2025-03 ~ 08 이용
past["future"] = fut.reindex(past.index).fillna(0) > 0
past["최근성"] = pd.cut((cut - past["max"]).dt.days, [0, 60, 180, 800], labels=["60일 이내", "60~180일", "180일 넘음"])
past["빈도"] = np.where(past["size"] >= 5, "5건 이상", "1~4건")
print(past.groupby(["최근성", "빈도"], observed=True).future.agg(["size", "mean"]).round(3))''')
S["q4-attr"] = sec("가상 카드 발급 신청 경로 데이터에서 마지막 클릭 기준과 균등 배분 기준의 채널 기여가 얼마나 다른지 비교해요.",
HS + '''
r = np.random.default_rng(6); ch = ["검색광고", "SNS", "제휴사 앱", "직접방문"]
paths = [list(r.choice(ch, r.integers(1, 4), p=[.3, .35, .15, .2])) + (["직접방문"] if r.random() < .5 else []) for _ in range(5000)]
last = pd.Series([p[-1] for p in paths]).value_counts(normalize=True)
even = pd.Series(np.concatenate([[1 / len(p)] * len(p) for p in paths]), index=np.concatenate(paths)).groupby(level=0).sum() / len(paths)
print(pd.DataFrame({"마지막 클릭": last, "균등 배분": even}).round(3))''')
S["q4-case"] = sec('케이스 면접 "7월 카드 이용액이 왜 늘었나"를 데이터로 분해(지역 × 이용 건수 × 건당 금액)해서 답의 뼈대를 만들어요.',
HK + '''
d = ok.merge(customers[["person_id", "sido"]], on="person_id")
d["m"] = d.approved_at.dt.to_period("M"); d = d[d.m.isin([pd.Period("2025-06"), pd.Period("2025-07")])]
t = d.groupby(["sido", "m"]).amount.agg(["size", "sum"]).unstack()
t["이용액 증감(만원)"] = (t[("sum", pd.Period("2025-07"))] - t[("sum", pd.Period("2025-06"))]) / 1e4
t["건수 증감"] = t[("size", pd.Period("2025-07"))] - t[("size", pd.Period("2025-06"))]
out = t[["이용액 증감(만원)", "건수 증감"]].droplevel(1, axis=1).sort_values("이용액 증감(만원)", ascending=False)
tot = d.groupby("m").amount.agg(["size", "sum", "mean"])
print(out.round(0).head(5).to_string()); print("…"); print(out.round(0).tail(3).to_string())
print(f"전체: 이용액 {tot['sum'].iloc[1] / tot['sum'].iloc[0] - 1:+.1%} = 건수 {tot['size'].iloc[1] / tot['size'].iloc[0] - 1:+.1%} × 건당 금액 {tot['mean'].iloc[1] / tot['mean'].iloc[0] - 1:+.1%} | 상위 2개 시도 몫 {out.iloc[:2, 0].sum() / out.iloc[:, 0].sum():.0%}")''')
S["q4-llm"] = sec("LLM이 분류한 민원 라벨을 그대로 쓰기 전에, 사람 라벨 200건과의 일치도와 오류 유형을 먼저 재요(가상 라벨).",
HS + '''
from sklearn.metrics import cohen_kappa_score
r = np.random.default_rng(7); human = r.choice(["결제", "혜택", "기타"], 200, p=[.45, .35, .2])
llm = np.where(r.random(200) < .85, human, np.where(human == "기타", "혜택", "기타"))   # 기타를 혜택으로 자주 헷갈림
print(f"kappa {cohen_kappa_score(human, llm):.3f}"); print(pd.crosstab(human, llm, rownames=["사람"], colnames=["LLM"]))''')
S["q4-spark"] = sec("같은 집계를 DuckDB의 '지연 실행(관계 객체)'으로 짜 보고, 실행 계획에서 필터가 먼저 내려가는지 확인해요. Spark의 사고방식과 같아요.",
HK + '''
import duckdb
rel = duckdb.sql("SELECT * FROM txns").filter("txn_type = '승인'").aggregate("date_trunc('month', approved_at) AS m, COUNT(*) AS n", "m")
plan = duckdb.sql("EXPLAIN " + rel.sql_query()).df().iloc[0, 1]
print("필터가 스캔에 붙었나:", "Filters" in plan or "FILTER" in plan.upper()); print(rel.order("m DESC").limit(4).df().to_string(index=False))''')
S["q4-dbt"] = sec("dbt의 '모델 = SELECT 하나 + 테스트'를 흉내 내요. 거래·민원 모델을 만들고 unique·관계 테스트를 돌려요.",
HK + '''
import duckdb
duckdb.sql("CREATE OR REPLACE VIEW stg_txns AS SELECT txn_id, card_id, merchant_id, approved_at, amount, txn_type FROM txns")
duckdb.sql("CREATE OR REPLACE VIEW fct_complaints AS SELECT complaint_id, card_id, complaint_type, received_at, satisfaction FROM complaints")
tests = {"stg_txns.txn_id unique": "SELECT COUNT(*) - COUNT(DISTINCT txn_id) FROM stg_txns",
         "fct_complaints.complaint_id unique": "SELECT COUNT(*) - COUNT(DISTINCT complaint_id) FROM fct_complaints",
         "fct_complaints.card_id → cards": "SELECT COUNT(*) FROM fct_complaints f LEFT JOIN cards c USING (card_id) WHERE c.card_id IS NULL"}
for name, q in tests.items(): n = duckdb.sql(q).fetchall()[0][0]; print(f"{'PASS' if n == 0 else 'FAIL'} {name} ({n}건)")''')
S["q4-intake"] = sec('요청 "휴면 고객 분석해 줘"를 범위 합의서로 바꾼 뒤, 합의한 정의로 휴면 규모부터 재요.',
HK + PC + '''
scope = "휴면 = 마지막 이용 후 90일 넘게 이용 없음(2025-08-31 기준) · 대상 = 2024년에 처음 이용한 고객 · 결과물 = 휴면 규모와 발급 채널 차이 한 장"
print(scope)
ch = cards.sort_values("issue_date").drop_duplicates("person_id").set_index("person_id").issue_channel   # 첫 카드의 발급 채널
s = c[(c["first"] >= "2024-01-01") & (c["first"] < "2025-01-01")].assign(dormant=lambda d: (ref - d["last"]).dt.days > 90, ch=lambda d: d.index.map(ch))
print(f"대상 {len(s):,}명 | 휴면 {s.dormant.mean():.1%}"); print(s.groupby("ch").dormant.agg(["mean", "size"]).round(3).sort_values("mean").to_string())''')
S["q4-tsml"] = sec("주간 승인 건수를 lag 피처 + 부스팅으로 예측하고, 12주 롤링 백테스트로 Naive와 비교해요.",
HK + '''
from sklearn.ensemble import HistGradientBoostingRegressor
s = ok.set_index("approved_at").resample("W").size()["2023-09-10":"2025-08-24"].rename("y").to_frame()
for k in (1, 2, 4): s[f"lag{k}"] = s.y.shift(k)
s = s.dropna(); f = ["lag1", "lag2", "lag4"]
err_m, err_n = [], []
for i in range(len(s) - 12, len(s)):
    tr = s.iloc[:i]; m = HistGradientBoostingRegressor(max_depth=2, random_state=0).fit(tr[f], tr.y - tr.lag1)
    err_m.append(abs(s.y.iloc[i] - (s.lag1.iloc[i] + m.predict(s[f].iloc[[i]])[0]))); err_n.append(abs(s.y.iloc[i] - s.lag1.iloc[i]))
print(f"학습 주 수 {len(s) - 12}~{len(s) - 1} | 최근 12주 1주 앞 예측 MAE: 부스팅(변화 예측) {np.mean(err_m):.1f} | Naive {np.mean(err_n):.1f}")''')
S["q4-pubdata"] = sec("시도별 인구(KOSIS 주민등록인구 형식의 교육용 대략값)를 붙여 '인구 1만 명당 K카드 고객 수'를 만들고, 결합 전후 키 일치를 확인해요.",
HK + '''
pop = pd.DataFrame({"행정구역(시군구)별": ["서울특별시", "부산광역시", "대구광역시", "인천광역시", "광주광역시", "대전광역시", "울산광역시", "세종특별자치시", "경기도",
                     "강원특별자치도", "충청북도", "충청남도", "전북특별자치도", "전라남도", "경상북도", "경상남도", "제주특별자치도"],
                    "인구_만": [935, 326, 236, 302, 141, 144, 110, 39, 1369, 152, 159, 213, 174, 179, 254, 324, 67]})   # 대략값: 실제 분석은 KOSIS에서 받아요
d = customers.groupby("sido").size().rename("고객").reset_index()
print("이름 그대로 결합:", d.merge(pop, left_on="sido", right_on="행정구역(시군구)별", how="outer", indicator=True)._merge.value_counts().to_dict())
short = {"서울특별시": "서울", "부산광역시": "부산", "대구광역시": "대구", "인천광역시": "인천", "광주광역시": "광주", "대전광역시": "대전", "울산광역시": "울산", "세종특별자치시": "세종",
         "경기도": "경기", "강원특별자치도": "강원", "충청북도": "충북", "충청남도": "충남", "전북특별자치도": "전북", "전라남도": "전남", "경상북도": "경북", "경상남도": "경남", "제주특별자치도": "제주"}
j = d.merge(pop.assign(sido=pop.iloc[:, 0].map(short)), on="sido", how="outer", indicator=True)
print("약칭으로 바꾼 뒤:", j._merge.value_counts().to_dict())
j = j.assign(만명당=lambda x: (x.고객 / x.인구_만).round(2)).sort_values("만명당", ascending=False)
print(j[["sido", "고객", "인구_만", "만명당"]].iloc[[0, 1, 2, -3, -2, -1]].to_string(index=False))''')
S["q4-story"] = sec("'민원 처리기한 초과 절반 줄이기'를 제안할 때 영향을 곱셈 사슬로 추정하고 민감도를 붙여요.",
HQ + '''
r = cs.dropna(subset=["satisfaction"])
monthly = cs[cs.received_at >= "2025-03-01"].shape[0] / 6
gap = r.satisfaction[~r.late].mean() - r.satisfaction[r.late].mean()
for cut in (0.3, 0.5, 0.7):
    fixed = monthly * cs.late.mean() * cut
    print(f"기한 초과 {cut:.0%} 감소 → 월 {fixed:.0f}건 개선 × 만족도 차이 {gap:.2f} → 전체 평균 만족도 +{fixed * gap / monthly:.3f}점")''')
S["q4-score"] = sec("스코어카드의 첫 단계인 WoE·IV를 K2 보증 사고에 적용해, 어떤 변수가 사고를 잘 가르는지 순위를 매겨요.",
HG + '''
d = g[g.보증일자 < "2024-01-01"].assign(bad=lambda x: x.사고여부)               # 12개월 관측이 끝난 보증만
def iv(x, bins):
    t = d.groupby(pd.cut(x, bins), observed=True).bad.agg(["sum", "size"]); t["good"] = t["size"] - t["sum"]
    pb, pg = t["sum"] / t["sum"].sum(), t.good / t.good.sum(); return ((pg - pb) * np.log(pg / pb)).sum()
out = {"신용점수": iv(d.신용점수, [0, 600, 650, 700, 750, 800, 1001]), "부채비율": iv(d.부채비율, [-1e4, 0, 100, 200, 300, 500, 1e5]),
       "업력": iv(d.업력, [0, 2, 5, 10, 30, 99]), "보증비율": iv(d.보증비율, [0, 85, 90, 101]), "대표자연령": iv(d.대표자연령, [0, 40, 50, 60, 99])}
print(" | ".join(f"IV {k} {v:.3f}" for k, v in sorted(out.items(), key=lambda kv: -kv[1])))''')
S["q4-discrim"] = sec("간단한 사고 위험 점수(신용점수를 뒤집은 값)의 KS와 지니를 구하고, 점수 10분위별 실제 사고율표를 만들어요.",
HG + '''
from sklearn.metrics import roc_auc_score
d = g[g.보증일자 < "2024-01-01"].assign(bad=lambda x: x.사고여부)
score = -d.신용점수                                              # 높을수록 위험
auc = roc_auc_score(d.bad, score); r = d.assign(s=score).sort_values("s")
ks = (r.bad.cumsum() / r.bad.sum() - (1 - r.bad).cumsum() / (1 - r.bad).sum()).abs().max()
print(f"AUC {auc:.3f} | 지니 {2 * auc - 1:.3f} | KS {ks:.3f}")
print(d.groupby(pd.qcut(score.rank(method="first"), 10, labels=range(1, 11))).bad.mean().round(3).to_dict())''')
S["q4-vintage"] = sec("보증 분기(빈티지)별로 '보증 후 k개월 안 누적 사고율'을 만들어, 어떤 빈티지가 나빴는지 같은 나이(k)끼리 비교해요.",
HG + '''
end = pd.Timestamp("2025-06-30")                                      # 관측 끝
g["v"] = g.보증일자.dt.to_period("Q"); g["age"] = (g.사고일자 - g.보증일자).dt.days / 30.4
tab = {}
for k in (3, 6, 12):
    ok_ = (g.v.dt.end_time + pd.DateOffset(months=k)) <= end              # k개월을 다 지켜본 빈티지만
    tab[f"{k}개월"] = g[ok_].groupby("v").age.apply(lambda s: (s <= k).mean())
print((pd.DataFrame(tab).loc["2021Q3":"2024Q4"] * 100).round(2))''')
S["q4-scoremon"] = sec("신용점수 분포가 2019~21년 보증과 2022~23년 보증 사이에 달라졌는지 PSI로 감시해요. 사고율도 함께 봐요.",
HG + '''
a, b = g[g.보증일자 < "2022-01-01"], g[(g.보증일자 >= "2022-01-01") & (g.보증일자 < "2024-01-01")]
def psi(x, y):
    e = np.unique(np.quantile(x, np.linspace(0, 1, 11))); e[0], e[-1] = -np.inf, np.inf
    pa, pb = np.histogram(x, e)[0] / len(x), np.histogram(y, e)[0] / len(y); return np.sum((pb - pa) * np.log(pb / pa))
print(f"PSI 신용점수 {psi(a.신용점수, b.신용점수):.4f} | PSI 부채비율 {psi(a.부채비율, b.부채비율):.4f} (0.1 미만 안정, 0.25 이상 큰 변화)")
print(f"평균 신용점수 {a.신용점수.mean():.1f} → {b.신용점수.mean():.1f} | 사고율 {a.사고여부.mean():.4f} → {b.사고여부.mean():.4f}")''')
S["q4-arima"] = sec("주간 승인 건수가 단위근을 갖는지 ADF로 보고, 차분한 계열로 ARIMA를 맞춰 4주를 예측해요.",
HK + '''
from statsmodels.tsa.stattools import adfuller
from statsmodels.tsa.arima.model import ARIMA
s = ok.set_index("approved_at").resample("W").size()["2023-09-10":"2025-08-24"].astype(float)
s.index.freq = "W-SUN"
print(f"ADF p: 수준 {adfuller(s)[1]:.3f} | 1차 차분 {adfuller(s.diff().dropna())[1]:.4f}")
f = ARIMA(s[:-4], order=(1, 1, 1)).fit().get_forecast(4)
print(pd.DataFrame({"실제": s[-4:].values, "예측": f.predicted_mean.values.round(0), "95% 하한": f.conf_int().iloc[:, 0].values.round(0), "95% 상한": f.conf_int().iloc[:, 1].values.round(0)}))''')
S["q4-panel"] = sec("시도 × 분기 패널로 '처리기한 초과 비율이 높으면 평균 만족도가 낮다'를 시도 고정효과로 추정해요(시도마다 다른 기본 성향 제거).",
HQ + '''
r = cs.dropna(subset=["satisfaction"]).assign(qtr=lambda d: d.received_at.dt.to_period("Q").astype(str))
p = r.groupby(["sido", "qtr"]).agg(late=("late", "mean"), score=("satisfaction", "mean"), n=("satisfaction", "size")).reset_index().query("n >= 10")
pool = smf.ols("score ~ late", p).fit(); fe = smf.ols("score ~ late + C(sido) + C(qtr)", p).fit()
print(f"패널 {len(p)}칸 | 통합 OLS 계수 {pool.params['late']:.3f} (SE {pool.bse['late']:.3f}) | 시도·분기 고정효과 {fe.params['late']:.3f} (SE {fe.bse['late']:.3f})")''')
S["q4-realloan"] = sec("실데이터에서 배운 순서(품질 점검 → 통제 변수 바꿔 보기)를 K2 보증 '사고 ~ 비수도권 도 지역'에 그대로 적용해요.",
HG + '''
d = g[g.보증일자 < "2024-01-01"].copy()
d["far"] = d.시도.isin(["강원", "전북", "전남", "경북", "경남", "충북", "충남", "제주"]).astype(int)
d["log_debt"] = np.log(d.부채비율.clip(lower=1)); d["credit"] = d.신용점수 / 100
for f in ("사고여부 ~ far", "사고여부 ~ far + C(업종)", "사고여부 ~ far + C(업종) + credit + log_debt"):
    m = smf.logit(f, d).fit(disp=0); print(f"{f:40s} far 오즈비 {np.exp(m.params['far']):.3f} (p {m.pvalues['far']:.3f})")''')
S["q4-realmacro"] = sec("두 추세 계열을 회귀하면 가짜 관계가 나오는 문제를, K1 전국 월별 카드 이용액과 '관계없는 랜덤워크'로 직접 재현해요.",
HR.split("R = R[")[0] + '''s = R.groupby("기준년월").이용금액.sum().astype(float) / 1e9           # 조 원
rw = np.random.default_rng(9).normal(0.5, 3, len(s)).cumsum()            # 카드 이용과 무관한 추세 계열
lv = smf.ols("y ~ x", pd.DataFrame({"y": s.values, "x": rw})).fit(); df_ = smf.ols("y ~ x", pd.DataFrame({"y": np.diff(s.values), "x": np.diff(rw)})).fit()
print(f"월 {len(s)}개 | 수준끼리 R² {lv.rsquared:.3f} (p {lv.pvalues['x']:.2e}) | 차분끼리 R² {df_.rsquared:.3f} (p {df_.pvalues['x']:.3f})")''')
S["q4-realpanel"] = sec("시도가 17개, 처리 시도가 4개뿐일 때 군집 표준오차가 얼마나 달라지는지, 지역화폐 DiD 데이터에서 보통·군집 SE를 비교해요.",
HR + '''
f = "np.log(amt) ~ treated * post + C(sido) + C(기준년월)"
a = smf.ols(f, w).fit(); b = smf.ols(f, w).fit(cov_type="cluster", cov_kwds={"groups": w.sido})
print(f"계수 {a.params['treated:post']:.4f} | 보통 SE {a.bse['treated:post']:.4f} | 시도 군집 SE {b.bse['treated:post']:.4f} (군집 {w.sido.nunique()}개, 처리 {w[w.treated == 1].sido.nunique()}개)")''')
S["q4-readcap"] = sec("출력 묶음을 한 장 리포트로 옮길 때, 숫자를 손으로 옮기지 않고 코드에서 문장으로 바로 채워 넣어요.",
HQ + '''
r = cs.dropna(subset=["satisfaction"])
fraud = cs.complaint_type == "부정사용"; sale = cs.received_at.between("2024-11-01", "2024-11-15")
nums = {"a": cs.late[fraud].mean(), "b": cs.late[~fraud].mean(), "s": cs.late[sale].mean(), "o": cs.late[~sale].mean(),
        "gap": r.satisfaction[~r.late].mean() - r.satisfaction[r.late].mean()}
def word(x, y, end=False):                                                   # 비교 단어도 숫자에서 정해요(1%p 안이면 '비슷')
    k = 0 if x > y + 0.01 else (1 if x < y - 0.01 else 2)
    return (["높아요", "낮아요", "비슷해요"] if end else ["높고", "낮고", "비슷하고"])[k]
print("결론 1: 부정사용 민원의 기한 초과율은 {a:.1%}로 다른 민원({b:.1%})과 ".format(**nums) + word(nums["a"], nums["b"]) + ", 세일 주간 접수 민원은 {s:.1%}로 평소({o:.1%})보다 ".format(**nums) + word(nums["s"], nums["o"], end=True) + ".")
print("결론 2: 기한을 넘긴 민원은 만족도가 {gap:.2f}점 낮아요.".format(**nums))''')
R_ = os.path.join(os.path.dirname(__file__), "q4_read.json")
if os.path.exists(R_):
    for k, v in json.load(open(R_, encoding="utf-8")).items(): S[k] = S[k].replace("{READ}", v)
