"""4권 실습 탭 코드 2: 시계열 ML, 신용 평가(스코어카드·판별력·빈티지·모니터링), LLM 리뷰 노트북."""
from q4_code import KD, KC, G12, NEW, EDIT

NEW["q4-tsml"] = ("K카드 일별 승인 건수(교육용 가상)로 LightGBM 예측을 계절 naive와 비교해요. 준비: pip install lightgbm. 2024년 11월 초 세일 주간 급증이 심어져 있어요.", [
 (KC + '''
import lightgbm as lgb
s = ok.set_index("approved_at").resample("D").size().rename("cnt")
df = s.to_frame()
for k in [7, 14, 21, 28]:
    df[f"lag{k}"] = df["cnt"].shift(k)              # k일 전 값
df["roll7"] = df["cnt"].shift(7).rolling(7).mean()  # 7일 전까지의 일주일 평균
df["dow"] = df.index.day_of_week
df["month"] = df.index.month
df["sale"] = ((df.index >= "2024-11-01") & (df.index <= "2024-11-15")).astype(int)   # 미리 아는 행사 달력
df = df.dropna()
print(df.shape, df.cnt.describe().round(1).to_dict())''',
  "7일 앞까지 예측한다고 정하면, 예측하는 순간 알 수 있는 건 7일 전 값까지예요. 그래서 lag는 7 이상만 쓰고 이동평균도 7일 밀어서 계산해요. 요일·달·세일 기간은 미리 아는 달력 정보라 써도 돼요."),
 ('''from sklearn.model_selection import TimeSeriesSplit
X, y = df.drop(columns="cnt"), df["cnt"]
cv = TimeSeriesSplit(n_splits=8, test_size=7)       # 마지막 8주를 한 주씩 예측
rows = []
for tr, te in cv.split(X):
    m = lgb.LGBMRegressor(n_estimators=300, learning_rate=0.05, num_leaves=15, min_child_samples=10, verbose=-1)
    m.fit(X.iloc[tr], y.iloc[tr])
    rows.append({"week_end": X.index[te[-1]].date(),
                 "snaive": np.mean(np.abs(y.iloc[te] - X["lag7"].iloc[te])),
                 "lgbm": np.mean(np.abs(y.iloc[te] - m.predict(X.iloc[te])))})
bt = pd.DataFrame(rows).set_index("week_end")
print(bt.round(1))
print(bt.mean().round(1).to_dict(), "| LightGBM이 이긴 주 비율", (bt.lgbm < bt.snaive).mean())''',
  "백테스트(rolling origin)예요. 매번 '그 주 이전 데이터'로만 학습하고 다음 7일을 맞혀요. 계절 naive는 lag7 그 자체라 따로 만들 필요가 없어요. 평균 MAE만 보지 말고 주마다 몇 번 이겼는지도 봐요. 8주 중 몇 주는 기준선에 지는 게 흔해요."),
 ('''rows = []
for tr, te in cv.split(X):
    m = lgb.LGBMRegressor(n_estimators=300, learning_rate=0.05, num_leaves=15, min_child_samples=10, verbose=-1)
    m.fit(X.iloc[tr], (y - X["roll7"]).iloc[tr])   # '최근 평균 대비 차이'를 목표로
    pred = X["roll7"].iloc[te] + m.predict(X.iloc[te])
    rows.append(np.mean(np.abs(y.iloc[te] - pred)))
bt["lgbm_diff"] = rows
print(bt.mean().round(1).to_dict())''',
  "트리 모형은 학습 때 본 값의 범위 밖으로 예측을 늘리지 못해요(외삽 불가). 이용량이 꾸준히 커지는 데이터라면 '최근 평균 대비 차이'를 맞히게 바꾸면 추세를 따라갈 수 있어요. 다만 항상 좋아지는 건 아니라서, 같은 백테스트로 숫자를 비교해 고르는 게 원칙이에요."),
 ('''m = lgb.LGBMRegressor(n_estimators=300, learning_rate=0.05, num_leaves=15, min_child_samples=10, verbose=-1).fit(X, y)
print(pd.Series(m.feature_importances_, index=X.columns).sort_values(ascending=False))''',
  "어떤 특성을 많이 썼는지 봐요. 가맹점·지역이 여러 개라면 unique_id 같은 열을 범주형 특성으로 넣고 모든 시계열을 한 모형에 학습해요(글로벌 모형). 이게 수요예측 실무에서 LightGBM이 강한 이유예요."),
])

NEW["q4-score"] = ("K2 정책금융 보증(교육용 가상)으로 스코어카드의 WoE·IV를 만들어요. 나쁨(bad=1)은 보증 후 12개월 안의 사고예요. 공개 보증 데이터는 보통 집계·비식별이라, 건 단위 신용 모델링은 실무에서 사내 데이터로 해요.", [
 (G12 + '''
print(g.shape, g.bad.mean().round(4))
print(g[["신용점수", "부채비율", "업력", "매출액", "대표자연령"]].describe().round(1))''',
  "먼저 사고율과 각 변수의 분포를 봐요. 부채비율은 오른쪽 꼬리가 길고 음수(자본잠식)도 있어요. 결측이 있으면 지우지 않고 '결측' 구간으로 따로 둬요."),
 ('''def woe_table(df, col, bins):
    cut = pd.cut(df[col], bins, include_lowest=True).cat.add_categories("결측").fillna("결측")
    t = df.groupby(cut, observed=True).bad.agg(n="size", bad="sum")
    t["good"] = t.n - t.bad
    t["WoE"] = np.log((t.good / t.good.sum()) / (t.bad / t.bad.sum()))
    t["IV"] = (t.good / t.good.sum() - t.bad / t.bad.sum()) * t.WoE
    return t

print(woe_table(g, "신용점수", [-np.inf, 650, 700, 750, 800, 850, np.inf]).round(3))
print(woe_table(g, "업력", [-np.inf, 1, 3, 7, 15, np.inf]).round(3))''',
  "신용점수는 구간이 오를수록 WoE가 단조로 커지는지(위험이 줄어드는지) 확인해요. 업력은 U자 모양(갓 창업한 기업과 아주 오래된 기업이 위험)이 심어져 있어서, WoE가 단조가 아니어도 설명할 수 있으면 그대로 써요."),
 ('''bins = {"신용점수": [-np.inf, 650, 700, 750, 800, 850, np.inf], "업력": [-np.inf, 1, 3, 7, 15, np.inf],
        "부채비율": [-np.inf, 0, 50, 100, 200, np.inf], "매출액": [-np.inf, 500, 1500, 5000, np.inf],
        "대표자연령": [-np.inf, 35, 45, 55, np.inf]}
iv = {c: woe_table(g, c, b).IV.sum() for c, b in bins.items()}
print(pd.Series(iv).sort_values(ascending=False).round(3))''',
  "변수별 IV로 1차 선별을 해요. 0.02 미만은 거의 쓸모없어요(매출액, 대표자연령). 0.5를 넘는 변수(여기선 신용점수)는 정의를 다시 읽어 성과 기간(보증 후 12개월)의 정보가 새어 들어가지 않았는지 확인해요. 보증 시점에 이미 정해진 외부 신용점수라 누수가 아니라면 그대로 써요."),
])

NEW["q4-discrim"] = ("앞 절의 K2 보증 데이터. 간단히 로지스틱 확률로 점수를 만들고, 기간으로 나눈 검증(OOT)으로 판별력 표를 만들어요.", [
 (G12 + '''
from sklearn.linear_model import LogisticRegression
g["neg"] = (g.부채비율 < 0).astype(int); g["log_debt"] = np.log(g.부채비율.clip(lower=1))
cols = ["신용점수", "log_debt", "neg", "업력", "대표자연령"]
tr, te = g[g.보증일자 < "2022-01-01"], g[g.보증일자 >= "2022-01-01"]      # 2019~2021 개발, 2022~2023 검증(OOT)
p = LogisticRegression(max_iter=2000).fit(tr[cols], tr.bad).predict_proba(te[cols])[:, 1]
score = 600 + 20 / np.log(2) * (np.log((1 - p) / p) - np.log(50))
print(len(tr), len(te), tr.bad.mean().round(4), te.bad.mean().round(4))''',
  "날짜가 있으니 무작위 홀드아웃 대신 기간으로 나눠요(OOT). 검증 기간에는 2022년 하반기~2023년 상반기의 사고 충격이 심어져 있어서 사고율이 개발 기간보다 높아요. 점수는 앞 절과 같은 척도(50:1 = 600점, PDO 20)예요."),
 ('''d = pd.DataFrame({"score": score, "bad": te.bad.values})
d["decile"] = pd.qcut(d.score.rank(method="first"), 10, labels=range(1, 11))
t = d.groupby("decile", observed=True).agg(n=("bad", "size"), bad=("bad", "sum"))
t["cum_bad%"] = t.bad.cumsum() / t.bad.sum()
t["cum_good%"] = (t.n - t.bad).cumsum() / (t.n - t.bad).sum()
t["KS"] = t["cum_bad%"] - t["cum_good%"]
print(t.round(3), "\\nKS", t.KS.max().round(3))''',
  "KS 표를 만들어 하위 몇 구간에 나쁜 건이 얼마나 모이는지 봐요. 같은 표를 SQL로도 만들 수 있어요(SQL 탭)."),
 ('''from sklearn.metrics import roc_auc_score
auc = roc_auc_score(d.bad, -d.score)
print(f"AUC {auc:.3f}  Gini {2 * auc - 1:.3f}")
cuts = d.score.quantile([0.05, 0.15, 0.3, 0.5, 0.7, 0.85]).values
d["grade"] = 7 - np.searchsorted(cuts, d.score)
print(d.groupby("grade").bad.agg(["size", "mean"]).round(4))''',
  "점수 분위로 7개 등급을 만들고 등급별 사고율이 단조로 오르는지 봐요. 순위(판별력)는 유지돼도 검증 기간의 사고율 수준 자체가 오르면, 개발 기간의 등급별 PD를 그대로 쓸 때 과소추정이 돼요. 판별력과 보정(calibration)은 따로 점검해요."),
])

NEW["q4-vintage"] = ("K2 보증(교육용 가상)의 보증 월이 빈티지예요. 관측 끝은 2024년 12월이라 최근 빈티지일수록 볼 수 있는 기간(MOB)이 짧아요.", [
 ('''import numpy as np, pandas as pd
from kdata import make_guarantee                      ''' + KD + '''
g = make_guarantee(seed=2026)
g["issue"] = g.보증일자.dt.to_period("M")
g["mob_bad"] = np.where(g.사고여부 == 1, (g.사고일자.dt.to_period("M") - g.issue).apply(lambda x: x.n if pd.notna(x) else np.nan), np.nan)
end = pd.Period("2024-12", "M")
g["mob_seen"] = (end - g.issue).apply(lambda x: x.n)
print(g.shape, g.사고여부.mean().round(4), pd.Series(g.mob_bad).describe().round(1).to_dict())''',
  "보증 월과 사고 월의 차이가 '사고가 난 MOB'예요. 사고가 없으면 NaN으로 둬요. mob_seen은 그 빈티지를 관측 끝까지 몇 달 지켜봤는지예요."),
 ('''g["cohort"] = g.issue.dt.asfreq("Q")
rows = {}
for k in (6, 12, 18, 24, 36):
    ok = g[g.mob_seen >= k]
    rows[f"MOB{k}"] = ok.groupby("cohort").apply(lambda x: (x.mob_bad <= k).mean())
print(pd.DataFrame(rows).round(4).to_string(na_rep="·"))''',
  "관측 가능한 보증만 분모에 넣어 삼각형 빈티지 표를 만들어요. 2022년 3분기~2023년 2분기 빈티지가 같은 MOB에서 다른 분기보다 높은지 확인해 봐요(심어 둔 충격, 약 1.6배). 이 생성기는 사고를 보증 후 12개월 안에만 만들어서 MOB12 이후 줄이 평평해요. 실제 보증은 MOB가 길어질수록 누적 사고율이 계속 올라요."),
 ('''g["grade"] = pd.cut(g.신용점수, [0, 650, 700, 750, 800, 850, 1000], labels=list("GFEDCB"))
by_grade = g[g.mob_seen >= 24].groupby("grade", observed=True).apply(lambda x: (x.mob_bad <= 24).mean()).round(4)
print(by_grade)''',
  "신용점수 구간을 등급처럼 만들어 24개월 누적 사고율이 단조로 오르는지 봐요. 같은 MOB 조건(24개월 이상 관측)을 걸어야 등급끼리 공정하게 비교돼요."),
])

NEW["q4-scoremon"] = ("K2 보증(교육용 가상). 2020년 보증분을 '개발', 2023년 보증분을 '최근'으로 두고 분포 변화와 등급별 사고율을 재요.", [
 (G12 + '''
g["year"] = g.보증일자.dt.year
g["grade"] = pd.cut(g.신용점수, [0, 650, 700, 750, 800, 850, 1000], labels=list("GFEDCB"))
base, cur = g[g.year == 2020], g[g.year == 2023]
print(len(base), len(cur))''',
  "두 기간의 보증을 나눠요. 실무에서는 '개발 기간'과 '최근 분기'예요. 둘 다 보증 후 12개월을 다 지켜본 건이에요."),
 ('''def psi(b, c, k=10):
    edges = np.unique(np.r_[-np.inf, b.quantile(np.linspace(0.1, 0.9, k - 1)).values, np.inf])
    e = pd.cut(b, edges).value_counts(normalize=True, sort=False) + 1e-6
    a = pd.cut(c, edges).value_counts(normalize=True, sort=False) + 1e-6
    return float(((a - e) * np.log(a / e)).sum())
for col in ["신용점수", "부채비율", "업력", "대표자연령"]:
    print(col, round(psi(base[col].dropna(), cur[col].dropna()), 4))''',
  "변수별 CSI예요. 0.1 미만이면 안정, 0.25 이상이면 큰 변화로 보는 게 흔한 경험칙이에요. 신청자 구성이 거의 그대로라도 사고율은 바뀔 수 있다는 걸 다음 단계에서 봐요."),
 ('''from scipy.stats import binomtest
ref = base.groupby("grade", observed=True).bad.mean()          # 2020년 등급별 사고율을 '예측 PD'로 사용
for gr, s in cur.groupby("grade", observed=True):
    p = binomtest(int(s.bad.sum()), len(s), ref[gr], alternative="greater").pvalue
    print(gr, len(s), round(ref[gr], 4), round(s.bad.mean(), 4), f"{p:.1e}")''',
  "2020년 등급별 사고율을 예측값으로 두고 2023년 실제와 비교하는 간이 백테스트예요. 입력 분포(CSI)는 안정적인데 사고율이 오른 등급이 있다면, 신청자가 아니라 경기(외부 충격)가 바뀐 거예요. 2023년 상반기 빈티지 충격이 여기서 잡혀요."),
])

EDIT += [
 ("q4-review", "reviews는 Olist 리뷰(review_comment_message)가 있는 DataFrame", "reviews는 민원 메모(memo 열)가 있는 DataFrame(텍스트 분석 절 실습 탭의 q와 같은 모양)"),
 ("q4-review", "EVAL[\"llm\"] = EVAL.review_comment_message.map(label)", "EVAL[\"llm\"] = EVAL.memo.map(label)"),
 ("q4-review", "print(\"배송 불만 비율:\", round((EVAL.llm == \"배송\").mean(), 3))", "print(\"처리 지연 불만 비율:\", round((EVAL.llm == \"지연\").mean(), 3))"),
 ("q4-review", "이 '배송 불만 비율'이 맞는지 무엇으로 알 수 있을까요? 출력이 '배송'이 아니라 '배송 지연'이나 '배송.'으로 오면", "이 '처리 지연 불만 비율'이 맞는지 무엇으로 알 수 있을까요? 출력이 '지연'이 아니라 '처리 지연'이나 '지연.'으로 오면"),
]
