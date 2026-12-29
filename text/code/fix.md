@@ q1-event | body | 설명도 맞춤
<<<
방문마다 이벤트 수와 신청을 끝냈는지(`any`)를 구해, 신청한 방문과 아닌 방문을 비교해요.
===
신청 완료 이벤트에 참 표시를 해 두고, 방문마다 `max`를 구해요. 하나라도 참이면 신청한 방문이에요.
신청한 방문과 아닌 방문의 이벤트 수를 비교해요.
>>>
@@ q2-seq | body | 설명도 맞춤
<<<
매일 그때까지의 자료로 z를 구하고, 1.96을 넘으면 바로 멈추고 '유의'로 세요. `break`가 멈추는 부분이에요.
===
매일 그때까지의 자료로 z를 구해요. 날마다 처음부터 다시 더하지 않고 `cumsum`으로 20일치를 한 번에 쌓아요.
하루라도 1.96을 넘으면 그날 멈춘 셈이라 '유의'로 세요.
>>>
@@ q2-seq | body | 설명도 맞춤
<<<
?? break = 반복을 그 자리에서 끝내요 ;; b[:d] = 처음부터 d일째까지만 잘라요 ;; 
===
?? cumsum = 위에서부터 차례로 더해 나가요 ;; .any( = 하나라도 참이면 참이에요 ;; 
>>>
@@ q2-seq | body | 설명도 맞춤
<<<
날마다 그때까지의 자료로 t 검정을 해서 p-value 14개를 모아요.
===
날마다 쌓인 전환율과 표준편차를 누적합으로 구해요.
이 요약 숫자만 넣어 t 검정 14번을 한 번에 해요. 원본을 다시 읽지 않아서 훨씬 빨라요.
>>>
@@ q2-seq | body | 설명도 맞춤
<<<
?? .ravel( = 표를 한 줄로 쭉 펴요 ;; stats.ttest_ind = 두 집단의 평균이 다른지 검정해요
===
?? cumsum = 위에서부터 차례로 더해 나가요 ;; stats.ttest_ind_from_stats = 평균, 표준편차, 사람 수만으로 두 집단을 검정해요
>>>
@@ q6-knn | body | 설명도 맞춤
<<<
?? KNeighborsRegressor( = 가까운 k개의 평균으로 숫자를 예측해요 ;; fit = 데이터에 맞춰 계산(학습)을 실제로 해요 ;; predict = 배운 모델로 새 값을 예측해요 ;; 
===
?? np.argpartition( = 가장 작은 k개를 앞쪽으로 모아요. 전체를 정렬하지 않아 빨라요 ;; 
>>>
@@ q2-sqldrill | body | 진짜 pandas 풀이로
<<<
show(duckdb.sql("""
WITH s AS (
  SELECT m.industry_l, t.merchant_id, SUM(t.amount) AS spend
  FROM txns t JOIN merchants m USING (merchant_id)
  GROUP BY m.industry_l, t.merchant_id
)
SELECT * FROM (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY industry_l ORDER BY spend DESC, merchant_id) AS rn FROM s
) WHERE rn <= 3 ORDER BY industry_l, rn""").df())
===
s = (txns.merge(merchants[["merchant_id", "industry_l"]], on="merchant_id")
         .groupby(["industry_l", "merchant_id"], as_index=False).agg(spend=("amount", "sum"))
         .sort_values(["industry_l", "spend", "merchant_id"], ascending=[True, False, True]))
s["rn"] = s.groupby("industry_l").cumcount() + 1       # 정렬한 순서대로 업종마다 1번부터
show(s[s.rn <= 3])
>>>
@@ q2-sqldrill | body | 위와 같음
<<<
r = duckdb.sql("""
WITH cal AS (SELECT CAST(d AS DATE) AS d FROM generate_series(DATE '2025-08-27', DATE '2025-09-10', INTERVAL 1 DAY) g(d)),
daily AS (SELECT CAST(approved_at AS DATE) AS d, COUNT(*) AS n_txns FROM txns WHERE txn_type = '승인' GROUP BY 1)
SELECT cal.d, COALESCE(daily.n_txns, 0) AS n_txns FROM cal LEFT JOIN daily USING (d) ORDER BY cal.d""").df()
r["d"] = r.d.astype(str).str[5:]                    # MM-DD만
print(r.set_index("d").T.to_string())
===
cal = pd.date_range("2025-08-27", "2025-09-10")
day = txns.loc[txns.txn_type == "승인", "approved_at"].dt.normalize()     # 시각을 떼고 날짜만
r = day.value_counts().reindex(cal, fill_value=0).to_frame("n_txns")      # 달력에 맞추고 빈 날은 0
r.index = r.index.strftime("%m-%d").rename("d")
print(r.T.rename_axis(columns="d").to_string())
>>>
@@ q2-sqldrill | body | 위와 같음
<<<
show(duckdb.sql("""
WITH days AS (SELECT DISTINCT c.person_id AS pid, CAST(t.approved_at AS DATE) AS d
              FROM txns t JOIN cards c USING (card_id) WHERE t.txn_type = '승인'),
g AS (SELECT pid, d, d - CAST(ROW_NUMBER() OVER (PARTITION BY pid ORDER BY d) AS INTEGER) AS grp FROM days)
SELECT pid, MIN(d) AS start_d, MAX(d) AS end_d, COUNT(*) AS streak
FROM g GROUP BY pid, grp HAVING COUNT(*) >= 3 ORDER BY start_d""").df(), 5)
===
days = (txns[txns.txn_type == "승인"].merge(cards[["card_id", "person_id"]], on="card_id")
        .assign(pid=lambda x: x.person_id, d=lambda x: x.approved_at.dt.normalize())[["pid", "d"]]
        .drop_duplicates().sort_values(["pid", "d"]))
days["grp"] = days.d - pd.to_timedelta(days.groupby("pid").cumcount(), unit="D")   # 날짜 − 순번
s = days.groupby(["pid", "grp"]).d.agg(start_d="min", end_d="max", streak="size").reset_index()
show(s[s.streak >= 3].drop(columns="grp").sort_values("start_d"), 5)
>>>
@@ q2-sqldrill | body | 설명도 맞춤
<<<
같은 결과를 DuckDB로 확인하는 파이썬 탭을 붙였어요.
===
바로 아래에 같은 일을 하는 pandas 코드를 붙였어요.
>>>
@@ q2-sqldrill | ex14 | 같은 표를 두 번 붙이지 않고 LEAD로 한 번에
<<<
WITH o AS (
  SELECT customer_id, approved_date,
         ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY approved_date, approval_id) AS rn
  FROM card.approvals WHERE status != 'canceled'
), f AS (
  SELECT a.customer_id, DATE_DIFF(b.approved_date, a.approved_date, DAY) AS days_to_second
  FROM o a LEFT JOIN o b ON b.customer_id = a.customer_id AND b.rn = 2
  WHERE a.rn = 1
)
===
WITH o AS (                         -- 표를 두 번 붙이지 않고 LEAD로 다음 결제일을 옆에 적어요
  SELECT customer_id, approved_date,
         LEAD(approved_date) OVER (PARTITION BY customer_id ORDER BY approved_date, approval_id) AS next_date,
         ROW_NUMBER()        OVER (PARTITION BY customer_id ORDER BY approved_date, approval_id) AS rn
  FROM card.approvals WHERE status != 'canceled'
), f AS (
  SELECT customer_id, DATE_DIFF(next_date, approved_date, DAY) AS days_to_second
  FROM o WHERE rn = 1
)
>>>
@@ q1-quality | body | 묶음마다 파이썬 함수 부르기 → 참/거짓 표를 한 번에 평균
<<<
print(q.groupby("status")[["resolved_at", "satisfaction"]].agg(lambda s: s.isna().mean()).round(3))
===
print(q[["resolved_at", "satisfaction"]].isna().groupby(q.status).mean().round(3))
>>>
@@ q1-quality | body | 위와 같음
<<<
q.groupby("status").resolved_at.apply(lambda s: s.isna().mean()).plot.bar(
===
q.resolved_at.isna().groupby(q.status).mean().plot.bar(
>>>
@@ q1-quality | body | 위와 같음
<<<
q.assign(band=band).groupby("band", observed=True).satisfaction.apply(lambda s: s.notna().mean()).plot.bar(
===
q.satisfaction.notna().groupby(band, observed=True).mean().plot.bar(
>>>
@@ q1-event | body | 세션 1만 개마다 lambda → 참/거짓 열의 max
<<<
s = ev.groupby(["user_pseudo_id", "session"]).agg(n=("event_name", "size"), buy=("event_name", lambda x: (x == "apply_submit").any()))
===
ev["is_buy"] = ev.event_name == "apply_submit"
s = ev.groupby(["user_pseudo_id", "session"]).agg(n=("event_name", "size"), buy=("is_buy", "max"))
>>>
@@ q2-ratio | body | 사용자 6천 명마다 lambda → 참/거짓 열의 합
<<<
u = ev.groupby("user_pseudo_id").agg(sess=("s", "max"), done=("event_name", lambda x: (x == "apply_submit").sum()))
===
ev["is_done"] = ev.event_name == "apply_submit"
u = ev.groupby("user_pseudo_id").agg(sess=("s", "max"), done=("is_done", "sum"))
>>>
@@ q1-cohort | body | 행마다 .n 꺼내기 → 달을 숫자로 바꿔 한 번에 빼기
<<<
a["k"] = (a.m - a.cohort).apply(lambda x: x.n)                           # 발급 후 몇 개월째
===
a["k"] = (a.m.dt.year - a.cohort.dt.year) * 12 + a.m.dt.month - a.cohort.dt.month   # 발급 후 몇 개월째
>>>
@@ q1-cohort | ex3 | 위와 같음
<<<
o["k"] = (o["m"] - o["cohort"]).apply(lambda x: x.n)
===
o["k"] = (o["m"].dt.year - o["cohort"].dt.year) * 12 + o["m"].dt.month - o["cohort"].dt.month
>>>
@@ q1-spread | ex3 | 분위수는 한 번에
<<<
summary = g.agg(median="median",
                q1=lambda s: s.quantile(0.25),
                q3=lambda s: s.quantile(0.75))
summary["iqr"] = summary.q3 - summary.q1
===
summary = g.quantile([0.25, 0.5, 0.75]).unstack().set_axis(["q1", "median", "q3"], axis=1)
summary["iqr"] = summary.q3 - summary.q1
>>>
@@ q4-vintage | body | 행마다 .n → 달 숫자로 한 번에 빼기
<<<
loans["mob_seen"] = (pd.Period("2025-06", "M") - loans.orig).apply(lambda x: x.n)   # 관측 가능한 경과 개월
===
loans["mob_seen"] = (2025 - loans.orig.dt.year) * 12 + 6 - loans.orig.dt.month      # 관측 가능한 경과 개월
>>>
@@ q4-vintage | body | 묶음마다 apply → 참/거짓 평균
<<<
        out[f"MOB{k}"] = ok.groupby("cohort").apply(lambda g: (g.mob_bad <= k).mean() if len(g) else np.nan)
===
        out[f"MOB{k}"] = (ok.mob_bad <= k).groupby(ok.cohort).mean()
>>>
@@ q4-vintage | body | 위와 같음
<<<
    tab[f"{k}개월"] = g[ok_].groupby("v").age.apply(lambda s: (s <= k).mean())
===
    tab[f"{k}개월"] = (g.age[ok_] <= k).groupby(g.v[ok_]).mean()
>>>
@@ q4-pfpolicy | body | 행마다 .n → 달 숫자로 한 번에 빼기
<<<
d["k"] = ((d.m - pd.Period("2023-07", "M")).apply(lambda x: x.n) // 3).clip(-6, 5)    # 분기 단위 상대 시점
===
d["k"] = (((d.m.dt.year - 2023) * 12 + d.m.dt.month - 7) // 3).clip(-6, 5)            # 분기 단위 상대 시점
>>>
@@ q4-ifrs9 | body | 합은 lambda 없이
<<<
st = loans.groupby("stage").agg(건수=("ead", "size"), 노출_억=("ead", lambda x: x.sum() / 1e8))
===
st = loans.groupby("stage").ead.agg(건수="size", 노출_억="sum"); st["노출_억"] /= 1e8
>>>
@@ q4-ifrs9 | body | 위와 같음
<<<
t = loans.groupby("stage").agg(노출_억=("ead", lambda x: x.sum() / 1e8), ECL_억=("ecl", lambda x: x.sum() / 1e8),
                                 만약12개월_억=("ecl_if_12m", lambda x: x.sum() / 1e8))
===
t = (loans.groupby("stage")[["ead", "ecl", "ecl_if_12m"]].sum() / 1e8).set_axis(["노출_억", "ECL_억", "만약12개월_억"], axis=1)
>>>
@@ q3-leak | ex6 | 고객마다 lambda → 누적합 ÷ 앞 건수
<<<
df["prev_amt_mean"] = (df.groupby("customer_id")["amt"]
                         .transform(lambda s: s.shift(1).expanding().mean()))
===
prev_sum = df.groupby("customer_id")["amt"].cumsum() - df["amt"]    # 지금 결제를 뺀 앞의 합
df["prev_amt_mean"] = prev_sum / df["prev_orders"].where(df["prev_orders"] > 0)   # 첫 결제는 NaN
>>>
@@ q2-seq | body | 날마다 처음부터 다시 평균 → 누적합으로 한 번에
<<<
    for d in range(1, days + 1):
        z = (b[:d].mean() - a[:d].mean()) / np.sqrt(2 / (d * 200))
        if abs(z) > 1.96:
            hits_peek += 1; break
    z = (b.mean() - a.mean()) / np.sqrt(2 / (days * 200))
    hits_end += abs(z) > 1.96
===
    n = 200 * np.arange(1, days + 1)                                  # 날마다 쌓인 사람 수
    z = (b - a).sum(axis=1).cumsum() / n / np.sqrt(2 / n)             # 날마다의 z를 누적합으로 한 번에
    hits_peek += (abs(z) > 1.96).any()
    hits_end += abs(z[-1]) > 1.96
>>>
@@ q2-seq | body | 검정 1만 4천 번 → 누적 평균으로 14번을 한 번에
<<<
    ps = [stats.ttest_ind(a[:d + 1].ravel(), b[:d + 1].ravel()).pvalue for d in range(14)]
===
    k = 300 * np.arange(1, 15); ma, mb = a.sum(1).cumsum() / k, b.sum(1).cumsum() / k      # 날마다의 누적 전환율
    sa, sb = (np.sqrt(m * (1 - m) * k / (k - 1)) for m in (ma, mb))                        # 0/1 자료의 표준편차
    ps = stats.ttest_ind_from_stats(ma, sa, k, mb, sb, k).pvalue                           # 14일치 검정을 한 번에
>>>
@@ q2-seq | body | 배열의 최솟값
<<<
    stop_any += min(ps) < 0.05; stop_end += ps[-1] < 0.05
===
    stop_any += ps.min() < 0.05; stop_end += ps[-1] < 0.05
>>>
@@ q8-mixed | body | 재표본마다 영업점 찾기 50번 → 번호 계산
<<<
    idx = np.concatenate([np.where(store == j)[0] for j in pick])
===
    idx = (pick[:, None] * m + np.arange(m)).ravel()            # 영업점 j의 행은 j*m부터 m개예요
>>>
@@ q8-mixed | body | 같은 모형을 두 번 만들지 않기
<<<
    fp_ols += smf.ols("y ~ promo", df).fit().pvalues["promo"] < 0.05
    fp_cl += smf.ols("y ~ promo", df).fit(cov_type="cluster", cov_kwds={"groups": df.store}).pvalues["promo"] < 0.05
===
    mod = smf.ols("y ~ promo", df)                                            # 모형은 한 번만 만들고
    fp_ols += mod.fit().pvalues["promo"] < 0.05
    fp_cl += mod.fit(cov_type="cluster", cov_kwds={"groups": df.store}).pvalues["promo"] < 0.05
>>>
@@ q6-tune | body | 후보 1,200번 학습을 코어에 나눠 맡기기
<<<
s = RandomizedSearchCV(HistGradientBoostingClassifier(random_state=0), space, n_iter=40, cv=inner, scoring="roc_auc", random_state=0).fit(X, y)
===
search = RandomizedSearchCV(HistGradientBoostingClassifier(random_state=0), space, n_iter=40, cv=inner,
                            scoring="roc_auc", random_state=0, n_jobs=-1)       # n_jobs=-1: 코어를 모두 써요
s = search.fit(X, y)                                                            # 40조합 × 5폴드 = 200번 학습
>>>
@@ q6-tune | body | 위와 같음
<<<
nested = cross_val_score(RandomizedSearchCV(HistGradientBoostingClassifier(random_state=0), space, n_iter=40, cv=inner, scoring="roc_auc", random_state=0), X, y, cv=outer, scoring="roc_auc")
===
nested = cross_val_score(search, X, y, cv=outer, scoring="roc_auc")             # 바깥 5폴드마다 200번씩, 1,000번 더
>>>
@@ q6-tune | body | 위와 같음
<<<
rs = RandomizedSearchCV(HistGradientBoostingClassifier(random_state=0), space, n_iter=8, cv=inner, scoring="roc_auc", random_state=0)
===
rs = RandomizedSearchCV(HistGradientBoostingClassifier(random_state=0), space, n_iter=8, cv=inner, scoring="roc_auc", random_state=0, n_jobs=-1)
>>>
@@ q8-dml | body* | 나무를 코어에 나눠 키우기
<<<
min_samples_leaf=20, random_state=0)
===
min_samples_leaf=20, random_state=0, n_jobs=-1)
>>>
@@ q8-dml | body* | 위와 같음
<<<
min_samples_leaf=5, random_state=0)
===
min_samples_leaf=5, random_state=0, n_jobs=-1)
>>>
@@ q3-tree | body | 위와 같음
<<<
rf = RandomForestClassifier(n_estimators=300, oob_score=True, random_state=0).fit(X, y)
print(round(rf.oob_score_, 3), round(cross_val_score(RandomForestClassifier(n_estimators=300, random_state=0), X, y, cv=5).mean(), 3))
===
rf = RandomForestClassifier(n_estimators=300, oob_score=True, random_state=0, n_jobs=-1).fit(X, y)
print(round(rf.oob_score_, 3), round(cross_val_score(RandomForestClassifier(n_estimators=300, random_state=0, n_jobs=-1), X, y, cv=5).mean(), 3))
>>>
@@ q6-knn | body | 모형 8천 번 만들기 → 가까운 k개만 고르기
<<<
        preds.append(KNeighborsRegressor(k).fit(x[:, None], y).predict(x0)[0])
===
        preds.append(y[np.argpartition(abs(x - x0), k - 1)[:k]].mean())   # 가까운 k개만 골라 평균(전체 정렬은 안 해요)
>>>
@@ q6-knn | body | 위와 같음
<<<
from sklearn.neighbors import KNeighborsRegressor
f = lambda x: np.sin(2 * np.pi * x); x0 = np.array([[0.25]])
===
f = lambda x: np.sin(2 * np.pi * x); x0 = 0.25
>>>
@@ q6-recsys | body | 고객마다 표를 더하고 정렬 → 행렬 곱 한 번
<<<
def by_co(u): return C.loc[list(hist[u])].sum().sort_values(ascending=False).index
===
rank = pd.DataFrame(np.argsort(-(co.values @ C.values), axis=1, kind="stable"), index=co.index)   # 고객 × 업종 점수를 한 번에
def by_co(u): return C.columns[rank.loc[u]]
>>>
@@ q6-recsys | body | 반복문을 목록 안에 숨기지 않기
<<<
R = np.zeros((U, I)); [R.__setitem__((u, train[u]), 1) for u in range(U)]
===
R = np.zeros((U, I)); R[np.repeat(np.arange(U), n_hist), np.concatenate(train)] = 1     # 고객 번호, 상품 번호를 한 번에
>>>
@@ q4-tsfm | body | 영업점마다 전체 표를 다시 거르기 → 60×156 배열로 한 번만
<<<
pred_e, pred_n = [], []
for s in range(S):
    y = D[D.store == s].y.values
===
pred_e, pred_n = [], []; Yw = D.y.values.reshape(S, Tn)          # 영업점 × 주. 매번 표를 거르지 않아요
for y in Yw:
>>>
@@ q4-tsfm | body | 위와 같음
<<<
scale = np.mean([np.mean(np.abs(D[D.store == s].y.values[52:cut] - D[D.store == s].y.values[:cut - 52])) for s in range(S)])
===
scale = np.abs(Yw[:, 52:cut] - Yw[:, :cut - 52]).mean()
>>>
@@ q3-leak | ex6 | 설명도 맞춤
<<<
`shift(1)`로 현재 행을 빼고 그 이전 값만으로 평균을 내요. 첫 결제는 결측으로 남아요.
===
누적합에서 지금 결제를 빼고 앞 건수로 나눠 평균을 내요. 고객마다 함수를 부르지 않아 고객이 많아도 빨라요. 첫 결제는 결측으로 남아요.
>>>
@@ q4-ltv | body | 0일 고객 45명이 표에서 빠지던 오류: pd.cut은 왼쪽 끝을 넣지 않는다
<<<
.dt.days, [0, 60, 180, 800],
===
.dt.days, [-1, 60, 180, 800],
>>>
@@ q4-ltv | body | 고친 결과
<<<
60일 이내  1~4건     2190  0.637
           5건 이상  1718  0.923
===
60일 이내  1~4건     2235  0.639
           5건 이상  1766  0.924
>>>
@@ q4-ltv | body | 고친 결과
<<<
5건 이상 쓴 고객은 92.3%가
===
5건 이상 쓴 고객은 92.4%가
>>>
@@ q2-sqldrill | body | 금액이 정수로 나온다(숫자는 같음)
<<<
industry_l merchant_id       spend  rn
      교육    M1974169 183970700.0   1
      교육    M5208549  92151400.0   2
      교육    M0010497  28836400.0   3
      교통    M4857639   9586400.0   1
      교통    M5518533   6935200.0   2
      교통    M6780285   6565300.0   3
생활서비스    M1852122  62707800.0   1
생활서비스    M1425612  22300500.0   2
===
industry_l merchant_id     spend  rn
      교육    M1974169 183970700   1
      교육    M5208549  92151400   2
      교육    M0010497  28836400   3
      교통    M4857639   9586400   1
      교통    M5518533   6935200   2
      교통    M6780285   6565300   3
생활서비스    M1852122  62707800   1
생활서비스    M1425612  22300500   2
>>>
@@ q1-frame | body | 민원 중복을 진짜 복사본으로 바꾼 뒤의 결과
<<<
         만족도  기한초과  민원  응답
month                                
2024-08   3.812     0.274   419   101
2024-09   3.845     0.310   407    84
2024-10   3.792     0.338   420   101
2024-11   2.962     0.733   404   132
2024-12   3.882     0.357   443   119
2025-01   3.792     0.319   395   101
===
         만족도  기한초과  민원  응답
month                                
2024-08   3.800     0.273   421   100
2024-09   3.812     0.313   409    85
2024-10   3.794     0.337   421   102
2024-11   2.962     0.735   404   132
2024-12   3.882     0.357   443   119
2025-01   3.792     0.317   394   101
>>>
@@ q1-select | body | 민원 중복을 진짜 복사본으로 바꾼 뒤의 결과
<<<
7월 접수·처리완료 501건 중 문제 민원 164건 (32.7%), 그중 완료일 결측 0건
complaint_id complaint_type         received_at              due_at         resolved_at
   Q84135496       결제오류 2025-07-01 08:31:42 2025-07-06 18:00:00 2025-07-13 12:58:11
   Q27079345       결제오류 2025-07-01 08:54:15 2025-07-06 18:00:00 2025-07-07 07:26:48
   Q60271987    혜택·포인트 2025-07-01 14:39:44 2025-07-08 18:00:00 2025-07-13 10:34:49
===
7월 접수·처리완료 501건 중 문제 민원 163건 (32.5%), 그중 완료일 결측 0건
complaint_id complaint_type         received_at              due_at         resolved_at
   Q84135496       결제오류 2025-07-01 08:31:42 2025-07-06 18:00:00 2025-07-13 12:58:11
   Q27079345       결제오류 2025-07-01 08:54:15 2025-07-06 18:00:00 2025-07-07 07:26:48
   Q60271987    혜택·포인트 2025-07-01 14:39:44 2025-07-08 18:00:00 2025-07-13 10:34:49
>>>
@@ q1-agg | body | 민원 중복을 진짜 복사본으로 바꾼 뒤의 결과
<<<
           size  mean
기한 내       1325  4.08
1~2일 늦음     295  3.94
3~5일 늦음     286  3.58
6~10일 늦음    194  2.96
10일 넘게 늦음   106  1.81
===
           size  mean
기한 내       1327  4.08
1~2일 늦음     293  3.95
3~5일 늦음     286  3.58
6~10일 늦음    194  2.96
10일 넘게 늦음   107  1.80
>>>
@@ q1-join | body | 민원 중복을 진짜 복사본으로 바꾼 뒤의 결과
<<<
2,839,610,100  vs  1,516,238,700  (1.87배)
===
2,838,234,600  vs  1,513,846,200  (1.87배)
>>>
@@ q1-join | body | 민원 중복을 진짜 복사본으로 바꾼 뒤의 결과
<<<
56376 30066 2,839,610,100
===
56350 30029 2,838,234,600
>>>
@@ q1-join | body | 민원 중복을 진짜 복사본으로 바꾼 뒤의 결과
<<<
카드 수 17757 | 붙인 뒤 행 수 20918 | 고유 카드 17757
민원 있는 카드: JOIN 행으로 세면 9,000 | 세미 조인 5,839 | 과다 계산 3,161건
민원 카드 비율: JOIN 행 기준 50.7% | 올바른 값 32.9%
===
카드 수 17757 | 붙인 뒤 행 수 20927 | 고유 카드 17757
민원 있는 카드: JOIN 행으로 세면 9,000 | 세미 조인 5,830 | 과다 계산 3,170건
민원 카드 비율: JOIN 행 기준 50.7% | 올바른 값 32.8%
>>>
@@ q1-join | body | 민원 중복을 진짜 복사본으로 바꾼 뒤의 결과
<<<
5839 11918 True 9000
===
5830 11927 True 9000
>>>
@@ q1-quality | body | 민원 중복을 진짜 복사본으로 바꾼 뒤의 결과
<<<
                결측률  고유값 수  행수  키중복
complaint_id    0.0000       8970  9000      30
card_id         0.0000       5839  9000      30
complaint_type  0.0000          5  9000      30
received_at     0.0000       9000  9000      30
due_at          0.0000        734  9000      30
resolved_at     0.0158       8858  9000      30
status          0.0000          2  9000      30
satisfaction    0.7548          5  9000      30

범위 점검: 승인 금액<=0 6 | 완료일<접수일 5
===
                결측률  고유값 수  행수  키중복
complaint_id    0.0000       8970  9000      30
card_id         0.0000       5830  9000      30
complaint_type  0.0000          5  9000      30
received_at     0.0000       8970  9000      30
due_at          0.0000        734  9000      30
resolved_at     0.0158       8828  9000      30
status          0.0000          2  9000      30
satisfaction    0.7547          5  9000      30

범위 점검: 승인 금액<=0 6 | 완료일<접수일 5
>>>
@@ q2-power | body | 민원 중복을 진짜 복사본으로 바꾼 뒤의 결과
<<<
그룹당 3,824건 | 하루 민원 15.0건을 반반 나누면 약 509일
===
그룹당 3,824건 | 하루 민원 15.0건을 반반 나누면 약 510일
>>>
@@ q4-causal | body | 민원 중복을 진짜 복사본으로 바꾼 뒤의 결과
<<<
            고객  평균이용액  평균건수
complained                            
민원 없음   7054    150398.0       3.0
민원 있음   5056    323231.0       6.0
로그 이용액 차이: 통제 전 0.832 | 이용 건수 통제 후 0.000
===
            고객  평균이용액  평균건수
complained                            
민원 없음   7062    150514.0       3.0
민원 있음   5048    323342.0       6.0
로그 이용액 차이: 통제 전 0.832 | 이용 건수 통제 후 -0.001
>>>
@@ q8-mixed | body | 민원 중복을 진짜 복사본으로 바꾼 뒤의 결과
<<<
시도 17곳, 응답 2,206건 | OLS 지연 계수 -0.1495 (SE 0.0048) | 혼합모형 -0.1497 (SE 0.0048) | 시도 분산 0.0057
===
시도 17곳, 응답 2,207건 | OLS 지연 계수 -0.1494 (SE 0.0048) | 혼합모형 -0.1496 (SE 0.0048) | 시도 분산 0.0044
>>>
@@ q1-frame | body | 민원 중복 설명과 바뀐 숫자
<<<
2024년 11월만 2.962점으로 0.9점 가까이 떨어졌어요. 같은 달 기한을 넘긴 비율도 0.733으로
===
2024년 11월만 2.962점으로 0.9점 가까이 떨어졌어요. 같은 달 기한을 넘긴 비율도 0.735로
>>>
@@ q1-select | body | 민원 중복 설명과 바뀐 숫자
<<<
501건 중 164건(32.7%)이
===
501건 중 163건(32.5%)이
>>>
@@ q1-select | body | 민원 중복 설명과 바뀐 숫자
<<<
0건이니, 164건은
===
0건이니, 163건은
>>>
@@ q1-agg | body | 민원 중복 설명과 바뀐 숫자
<<<
많이 늦은 구간은 106건뿐이라
===
많이 늦은 구간은 107건뿐이라
>>>
@@ q1-join | body | 민원 중복 설명과 바뀐 숫자
<<<
위 결과는 56,376줄인데 서로 다른 거래는 30,066개뿐이에요.
===
위 결과는 56,350줄인데 서로 다른 거래는 30,029개뿐이에요.
>>>
@@ q1-join | body | 민원 중복 설명과 바뀐 숫자
<<<
17,757줄이 20,918줄이 됐어요.
===
17,757줄이 20,927줄이 됐어요.
>>>
@@ q1-join | body | 민원 중복 설명과 바뀐 숫자
<<<
3,161건을 더 세서, 비율이 32.9%에서
===
3,170건을 더 세서, 비율이 32.8%에서
>>>
@@ q2-power | body | 민원 중복 설명과 바뀐 숫자
<<<
약 509일이 걸려요
===
약 510일이 걸려요
>>>
@@ q4-causal | body | 민원 중복 설명과 바뀐 숫자
<<<
평균 323,231원, 안 넣은 고객은 150,398원을
===
평균 323,342원, 안 넣은 고객은 150,514원을
>>>
@@ q4-causal | body | 민원 중복 설명과 바뀐 숫자
<<<
이용 건수를 맞추면 0.000으로 사라져요
===
이용 건수를 맞추면 −0.001로 거의 사라져요
>>>
@@ q8-mixed | body | 민원 중복 설명과 바뀐 숫자
<<<
응답 2,206건에서 시도 무작위 절편 분산은 0.0057로 아주 작아요. 그래서 혼합모형(−0.1497)과 OLS(−0.1495)의
===
응답 2,207건에서 시도 무작위 절편 분산은 0.0044로 아주 작아요. 그래서 혼합모형(−0.1496)과 OLS(−0.1494)의
>>>
@@ q1-quality | body | 민원 중복 설명과 바뀐 숫자
<<<
print({"complaint_id 중복 행": int(dup_cp), "0원 승인 행": int(zero),
===
print({"complaint_id 중복 행": int(dup_cp), "그중 모든 칸이 같은 행": int(complaints.duplicated().sum()), "0원 승인 행": int(zero),
>>>
@@ q1-quality | body | 민원 중복 설명과 바뀐 숫자
<<<
{'complaint_id 중복 행': 30, '0원 승인 행': 6,
===
{'complaint_id 중복 행': 30, '그중 모든 칸이 같은 행': 30, '0원 승인 행': 6,
>>>
@@ q1-quality | body | 민원 중복 설명과 바뀐 숫자
<<<
- **중복**: `complaint_id`가 30건 겹쳐요. 지우고 시작해야 해요.
===
- **중복**: `complaint_id`가 30건 겹쳐요. 앞에서 세어 보니 30건 모두 다른 칸까지 똑같았죠. 같은 민원이 두 번 들어온 거라 하나만 남기고 지워요. 번호만 같고 내용이 다르면 서로 다른 민원일 수 있으니, 지우지 말고 왜 겹쳤는지부터 확인해요.
>>>
@@ q1-model | ex2 | 민원 중복 설명과 바뀐 숫자
<<<
K카드에는 이런 중복이 30행 심어져 있어요.
===
K카드의 중복 30행은 모든 칸이 똑같은 적재 중복이에요.
>>>
@@ q4-dbt | body | 민원 중복 설명과 바뀐 숫자
<<<
같은 민원이 두 번 적재된 거예요.
===
다른 칸까지 똑같은 줄이라, 같은 민원이 두 번 적재된 거예요.
>>>
