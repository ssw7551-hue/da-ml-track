"""2권 '데이터 분석에서는 이렇게 써요' 절을 K카드 버전으로 교체. READ 자리는 출력 확인 뒤 채운다."""
HEAD = '''import pandas as pd, numpy as np
from scipy import stats
from kdata import make_kcard
pd.set_option("display.unicode.east_asian_width", True); pd.set_option("display.width", 110)
T = make_kcard(seed=2026); txns, cards, customers, merchants, complaints = (T[k] for k in ("txns", "cards", "customers", "merchants", "complaints"))
ok = txns[(txns.txn_type == "승인") & ~txns.txn_id.isin(txns.orig_txn_id)]   # 취소되지 않은 승인'''
CP = '''cq = (complaints[complaints.status == "처리완료"].drop_duplicates("complaint_id")
      .merge(cards[["card_id", "person_id"]], on="card_id").merge(customers[["person_id", "sido"]], on="person_id")
      .assign(days=lambda d: (d.resolved_at - d.received_at).dt.total_seconds() / 86400, late=lambda d: d.resolved_at > d.due_at))
cq = cq[cq.days >= 0]                                                        # 완료일 < 접수일인 오류 행 제외'''


def sec(intro, code, read):
    return f"\n### 데이터 분석에서는 이렇게 써요\n{intro}\n```python\n{code}\n```\n```output\n<<OUT>>\n```\n\n**읽기**: {read}\n"


S = {}
S["q2-prob"] = sec('"하루 승인 건수"는 어떤 분포를 따를까요? 포아송이라면 평균과 분산이 비슷해야 해요. K카드의 일별 승인 건수로 확인해요.',
HEAD + '''
d = ok[(ok.approved_at >= "2025-05-01") & (ok.approved_at < "2025-08-01")]
daily = d.groupby(d.approved_at.dt.date).size()
print(f"일수 {len(daily)} | 평균 {daily.mean():.1f} | 분산 {daily.var():.1f} | 분산/평균 {daily.var() / daily.mean():.2f}")
lam = daily.mean(); print(f"포아송이면 하루 125건 이상일 확률 {stats.poisson.sf(124, lam):.3f} | 실제 비율 {(daily >= 125).mean():.3f}")''',
"{READ}")
S["q2-sampling"] = sec('"건당 결제액"을 표본 200건으로 추정하면 얼마나 흔들릴까요? 표본을 여러 번 뽑아 표준오차 공식과 비교해요.',
HEAD + '''
x = ok.amount.values
r = np.random.default_rng(1); n = 200
means = np.array([r.choice(x, n).mean() for _ in range(2000)])
print(f"모집단 평균 {x.mean():,.0f}원 | 표본평균 2,000개의 표준편차 {means.std():,.0f}원 | 공식 σ/√n {x.std() / np.sqrt(n):,.0f}원")
print(f"표본평균 분포 왜도 {stats.skew(means):.2f} (원자료 왜도 {stats.skew(x):.2f})")''', "{READ}")
S["q2-ci"] = sec('"7월 민원 처리기한 초과율"을 보고할 때 점 하나 대신 95% 구간으로 말해요.',
HEAD + "\n" + CP + '''
d = cq[(cq.received_at >= "2025-07-01") & (cq.received_at < "2025-08-01")]
p, n = d.late.mean(), len(d); se = np.sqrt(p * (1 - p) / n)
print(f"기한 초과율 {p:.4f} (n={n}) | 95% 구간 {p - 1.96 * se:.4f} ~ {p + 1.96 * se:.4f}")
print(f"표본이 4배라면 구간 폭 {2 * 1.96 * se:.4f} → {2 * 1.96 * se / 2:.4f}")''', "{READ}")
S["q2-bootstrap"] = sec("건당 결제액 '중앙값'에는 간단한 공식이 없어요. 부트스트랩으로 95% 구간을 만들어요.",
HEAD + '''
x = ok.amount.values
r = np.random.default_rng(3)
boot = np.array([np.median(r.choice(x, len(x))) for _ in range(2000)])
lo, hi = np.percentile(boot, [2.5, 97.5])
print(f"중앙값 {np.median(x):,.0f}원 | 부트스트랩 95% 구간 {lo:,.0f} ~ {hi:,.0f}원 | 재표본 표준오차 {boot.std():,.1f}원")''', "{READ}")
S["q2-test"] = sec('"먼 지역(강원·제주·전남·경북) 고객의 민원은 처리가 더 오래 걸린다"는 가설을 검정의 네 단계로 확인해요.',
HEAD + "\n" + CP + '''
far = cq.sido.isin(["강원", "제주", "전남", "경북"])
a, b = cq.days[far], cq.days[~far]
t, p = stats.ttest_ind(a, b, equal_var=False)
print(f"먼 지역 {a.mean():.2f}일 (n={len(a)}) vs 나머지 {b.mean():.2f}일 (n={len(b)}) | 차이 {a.mean() - b.mean():+.2f}일 | t {t:.2f} | p {p:.2e}")''', "{READ}")
S["q2-chisq"] = sec('"결제 채널별로 취소 비율이 다른가"를 분할표와 카이제곱 검정으로 봐요.',
HEAD + '''
tab = pd.crosstab(txns.channel, txns.txn_type)
chi2, p, dof, exp = stats.chi2_contingency(tab)
print(tab.assign(취소비율=lambda t: (t["취소"] / t.sum(1)).round(4)))
print(f"χ² {chi2:.2f} | 자유도 {dof} | p {p:.3f} | 최소 기대빈도 {exp.min():.1f}")''', "{READ}")
S["q2-nonpar"] = sec("민원 만족도는 1~5 순서형이라 평균 대신 순위로 비교해요. 처리기한을 넘긴 민원과 기한 안에 끝난 민원을 Mann-Whitney로 비교해요.",
HEAD + "\n" + CP + '''
s = cq.dropna(subset=["satisfaction"])
a, b = s.satisfaction[s.late], s.satisfaction[~s.late]
u, p = stats.mannwhitneyu(a, b)
print(f"기한 초과 n={len(a)} 중앙값 {a.median()} | 기한 내 n={len(b)} 중앙값 {b.median()} | P(초과 민원 점수 > 기한 내 점수) = {u / (len(a) * len(b)):.3f} | p {p:.2e}")''', "{READ}")
S["q2-power"] = sec("민원 처리기한 초과율을 34%에서 31%로 낮추는 새 배정 방식을 실험하려면, 그룹당 몇 건이 필요하고 K카드 민원량으로 며칠 걸릴까요?",
HEAD + '''
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize
h = proportion_effectsize(0.34, 0.31)
n = NormalIndPower().solve_power(h, alpha=0.05, power=0.8)
c = complaints[(complaints.received_at >= "2025-01-01") & (complaints.received_at < "2025-08-01")]
per_day = c.groupby(c.received_at.dt.date).size().mean()
print(f"그룹당 {n:,.0f}건 | 하루 민원 {per_day:.1f}건을 반반 나누면 약 {2 * n / per_day:.0f}일")''', "{READ}")
S["q2-multi"] = sec("17개 시도 각각을 '나머지 시도'와 비교해 민원 만족도 차이를 검정하면 우연히 유의한 곳이 나올 수 있어요. 보정 전후를 비교해요.",
HEAD + "\n" + CP + '''
from statsmodels.stats.multitest import multipletests
s = cq.dropna(subset=["satisfaction"])
ps = {g: stats.ttest_ind(s.satisfaction[s.sido == g], s.satisfaction[s.sido != g], equal_var=False).pvalue for g in sorted(s.sido.unique())}
p = pd.Series(ps); out = pd.DataFrame({"p": p, "Holm": multipletests(p, method="holm")[1], "BH": multipletests(p, method="fdr_bh")[1]}).round(3)
print(out.sort_values("p").head(6)); print("p<0.05 개수: 보정 전", (out.p < .05).sum(), "| Holm", (out.Holm < .05).sum(), "| BH", (out.BH < .05).sum())''', "{READ}")
S["q2-ratio"] = sec('"세션당 신청 완료율"처럼 사용자에게 배정했는데 세션 단위로 계산한 비율은 분산을 사용자 단위로 구해야 해요(델타 방법). K카드 앱 로그로 계산해요.',
'''import pandas as pd, numpy as np
from kdata import make_app_events
ev = make_app_events(seed=2026).assign(ts=lambda d: pd.to_datetime(d.event_timestamp, unit="us")).sort_values(["user_pseudo_id", "ts"])
gap = ev.groupby("user_pseudo_id").ts.diff(); ev["s"] = (gap.isna() | (gap > pd.Timedelta(minutes=30))).groupby(ev.user_pseudo_id).cumsum()
u = ev.groupby("user_pseudo_id").agg(sess=("s", "max"), done=("event_name", lambda x: (x == "apply_submit").sum()))
n = len(u); X, Y = u.sess, u.done; R = Y.sum() / X.sum()
var_delta = (Y.var() - 2 * R * np.cov(X, Y)[0, 1] + R ** 2 * X.var()) / (n * X.mean() ** 2)
naive = R * (1 - R) / X.sum()
print(f"사용자 {n:,}명 | 사용자당 평균 세션 {X.mean():.2f} | 세션당 신청 완료율 {R:.4f} | 표준오차: 세션을 독립으로 본 값 {np.sqrt(naive):.5f} vs 델타 방법 {np.sqrt(var_delta):.5f}")''',
"{READ}")

READ = {
"q2-prob": "일별 승인 건수는 평균 105.7, 분산 103.0으로 분산/평균이 0.97이에요. 포아송(1.0)에 가까워요. 포아송으로 계산한 '하루 125건 이상' 확률은 0.036인데 실제로는 92일 중 1일(0.011)이에요. 이 정도 차이는 92일짜리 표본에서 흔히 나요. 그래서 '오늘 125건이 넘었다'는 드물지만 이상한 일은 아니에요. 분산/평균이 1보다 훨씬 크면(과산포: 요일·월급날 효과) 음이항을 써요. 실제 카드 데이터는 요일·월말 패턴이 뚜렷해서 과산포가 흔해요.",
"q2-sampling": "200건짜리 표본평균 2,000개의 표준편차 4,526원이 공식 σ/√n 4,615원과 거의 같아요. 원자료는 왜도 5.91로 심하게 치우쳤지만(할부 가전·학원비 같은 큰 결제), 표본평균의 분포는 왜도 0.34로 거의 대칭이에요. 이게 중심극한정리가 실무에서 하는 일이에요. 다만 원자료가 이렇게 치우치면 n = 200에서도 약간의 비대칭(0.34)이 남아요.",
"q2-ci": "7월 처리기한 초과율은 0.3267이고 95% 구간은 0.2855 ~ 0.3678이에요. 보고서에는 \"약 33%(29~37%)\"처럼 구간을 함께 써요. 한 달 민원이 499건뿐이라 구간 폭이 8%p나 돼요. 표본이 4배가 되면 구간 폭이 0.0823에서 0.0411로 절반이 돼요(√4 = 2). 그래서 월별 초과율이 몇 %p 오르내리는 걸 바로 '악화'로 읽으면 안 돼요.",
"q2-bootstrap": "건당 결제액 중앙값 31,700원의 95% 구간은 31,400 ~ 31,900원이에요. 중앙값에는 간단한 표준오차 공식이 없지만, 부트스트랩으로 같은 방식의 구간을 만들 수 있어요. 결제액이 100원 단위라 중앙값이 몇 개 값에만 놓이고, 그래서 구간 끝도 100원 단위로 끊겨요.",
"q2-test": "먼 지역 민원은 평균 7.41일, 나머지는 5.42일로 1.98일 더 걸리고 p는 사실상 0이에요. 가설이 맞아요. 그런데 표본이 9천 건 가까우면 0.2일 같은 작은 차이도 유의하게 나와요. 그래서 '유의한가'와 별개로 '이틀이 업무상 큰 차이인가'(처리기한이 3~10일이라 크다)를 함께 판단해요. 원인(현장 확인 필요, 담당 인력)은 이 검정이 알려 주지 않아요.",
"q2-chisq": "결제 채널별 취소 비율은 0.0237 ~ 0.0265로 비슷하고, χ² 1.02, p = 0.601이에요. 채널과 취소는 관련이 보이지 않아요. 최소 기대빈도가 102.1로 5보다 커서 카이제곱 근사를 써도 돼요. '관련이 없다'를 증명한 건 아니고, 이 표본으로는 차이를 찾지 못했다는 뜻이에요.",
"q2-nonpar": "기한을 넘긴 민원은 만족도 중앙값이 3점, 기한 안에 끝난 민원은 4점이에요. 초과 민원 점수가 기한 내 점수보다 높을 확률은 0.319로 0.5보다 훨씬 낮아요. 순서형 점수라 평균 차이 대신 이 확률(효과 크기)로 보고해요. 단, 만족도는 설문에 답한 민원만 있어서(응답률 약 25%, 불만 고객이 더 많이 답함) 전체 고객의 만족도로 일반화하면 안 돼요.",
"q2-power": "초과율 34% → 31%(3%p 개선)를 검정력 80%로 잡으려면 그룹당 3,824건이 필요해요. K카드 하루 민원 15건으로는 약 509일이 걸려요. 이 실험은 현실적으로 못 해요. 목표 효과를 키우거나(34% → 28%), 민원이 더 많은 기간·채널로 범위를 넓히거나, 처리일수처럼 연속형이라 검정력이 높은 지표로 바꿔야 해요.",
"q2-multi": "보정 전에는 세종·광주·경북 세 곳이 '유의'(p < 0.05)예요. Holm·BH로 보정하면 하나도 남지 않아요. 17번 검정하면 우연히 한두 곳은 걸리기 쉬워요. 더구나 세종은 응답이 18건뿐이에요. 시도별 결과를 보고할 땐 보정한 값과 표본 수를 함께 적어요.",
"q2-ratio": "사용자당 세션이 평균 1.69뿐이라 이 데이터에서는 두 표준오차가 0.00194로 같아요. 사용자당 세션이 많고 사용자마다 신청 성향이 크게 다르면 델타 방법의 표준오차가 커져요. 그래서 계산은 늘 사용자 단위로 해 두고, 차이가 없으면 그걸 확인한 것으로 기록해요.",
}
for _k in S: S[_k] = S[_k].replace("{READ}", READ[_k])
