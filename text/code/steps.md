@@ q2-sqldrill | -- 패턴 1. 그룹별 상위 N개
# 패턴 1. 그룹별 상위 N개: 업종 대분류별 이용액 상위 3개 가맹점
s = (txns[txns.txn_type == "승인"].merge(merchants[["merchant_id", "industry_l"]], on="merchant_id")
     .groupby(["industry_l", "merchant_id"], as_index=False).agg(spend=("amount", "sum"))
     .sort_values(["industry_l", "spend"], ascending=[True, False]))
s["rn"] = s.groupby("industry_l").cumcount() + 1        # 정렬한 순서대로 1, 2, 3번
print(s[s.rn <= 3])

@@ q2-sqldrill | -- 패턴 2. 날짜 뼈대(date spine)
# 패턴 2. 날짜 뼈대(date spine): 거래가 0건인 날도 0으로 보여 주기
days = pd.date_range("2025-08-20", "2025-09-10", name="d")
daily = txns.loc[txns.txn_type == "승인", "approved_at"].dt.normalize().value_counts()
print(daily.reindex(days, fill_value=0).rename("n").reset_index())

@@ q2-sqldrill | -- 패턴 3. 연속 구간(gaps and islands)
# 패턴 3. 연속 구간(gaps and islands): 3일 이상 연속으로 카드를 쓴 고객
d = (txns[txns.txn_type == "승인"].merge(cards[["card_id", "person_id"]], on="card_id")
     .assign(day=lambda x: x.approved_at.dt.normalize())[["person_id", "day"]]
     .drop_duplicates().sort_values(["person_id", "day"]))
d["grp"] = d.day - pd.to_timedelta(d.groupby("person_id").cumcount(), unit="D")     # 날짜 − 순번
g = d.groupby(["person_id", "grp"]).day.agg(start_day="min", streak="size").reset_index()
print(g[g.streak >= 3].drop(columns="grp").sort_values(["streak", "person_id"], ascending=[False, True]))

@@ q2-sqldrill | -- 패턴 4. NULL 함정
# 패턴 4. NULL 함정: 같은 질문, 다른 답
print(pd.Series({"all_complaints": len(complaints),
                 "resolved_known": complaints.resolved_at.count(),       # count는 빈칸을 빼고 세요
                 "not_done": (complaints.status != "처리완료").sum(),
                 "rated": complaints.satisfaction.count(),
                 "avg_sat": complaints.satisfaction.mean()}))            # mean도 빈칸을 빼요

@@ q8-bigml | CREATE OR REPLACE MODEL `my_ds.region_amt_model`
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
# card_region: 노트북 메모리에 들어가는 만큼만 내려받은 표
CAT = ["시도명", "업종대분류", "성별", "연령대"]
d = card_region[card_region.이용금액 > 0]
X = d[CAT].astype("category").assign(month=d.기준년월.str[4:6].astype(int))
y, is_eval = np.log(d.이용금액), d.기준년월 >= "202501"          # 2025년은 평가용
model = HistGradientBoostingRegressor(categorical_features="from_dtype", random_state=0).fit(X[~is_eval], y[~is_eval])

@@ q8-bigml | SELECT * FROM ML.EVALUATE(MODEL `my_ds.region_amt_model`)
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.inspection import permutation_importance
pred, yt = model.predict(X[is_eval]), y[is_eval]
print("MAE", mean_absolute_error(yt, pred), "MSE", mean_squared_error(yt, pred), "R2", r2_score(yt, pred))
imp = permutation_importance(model, X[is_eval], yt, n_repeats=5, random_state=0)   # BigQuery의 gain과 재는 법은 달라요
print(dict(sorted(zip(X.columns, imp.importances_mean.round(3)), key=lambda t: -t[1])))
