@@ q1-bq | body | WHERE FORMAT_DATE('%Y-%m', event_date) = '2024-01'
import pandas as pd
# events/ 폴더: event_date=2024-01-01/ 처럼 날짜별로 나눠 저장한 Parquet
day = [("event_date", ">=", "2024-01-01"), ("event_date", "<", "2024-02-01")]
jan = pd.read_parquet("events", columns=["user_id", "event"], filters=day)   # 1월 폴더, 두 열만 읽어요

# 느린 방법: 전부 읽은 다음에 거르면 파티션이 소용없어요
# every = pd.read_parquet("events"); jan = every[every.event_date.astype(str).str[:7] == "2024-01"]

@@ q1-bigdata | ex5 | FROM project.ds.events
import pandas as pd
cond = [("event_date", ">=", "2025-06-01"), ("event_date", "<=", "2025-06-30"), ("event", "==", "purchase")]
total = pd.read_parquet("events", columns=["amount"], filters=cond).amount.sum()   # 6월 폴더의 amount 열만 읽어요

@@ q4-dbt | body | -- models/marts/fct_orders.sql
def build_fct_orders(stg_orders, stg_payments):    # 모델 하나 = 표를 받아 표를 돌려주는 함수 하나
    pays = stg_payments.groupby("order_id", as_index=False).agg(paid=("payment_value", "sum"))
    return (stg_orders[["order_id", "customer_id", "purchased_at"]]
            .merge(pays, on="order_id", how="left", validate="1:1"))
fct_orders = build_fct_orders(stg_orders, stg_payments)

@@ q4-dbt | body | {% if is_incremental() %}
def add_new(this, stg_events):                     # this: 어제까지 만들어 둔 표
    if this is None: return stg_events             # 처음엔 전부 만들고
    new = stg_events[stg_events["event_date"] > this["event_date"].max()]
    return pd.concat([this, new], ignore_index=True)   # 다음부터는 새 날짜만 이어 붙여요

@@ q8-bigml | body | CREATE OR REPLACE MODEL `ds.tip_model`
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_squared_error, r2_score
# trips: 표본만 내려받은 택시 표(전체는 노트북 메모리에 안 들어가요)
d = trips[trips.tip_amount.between(0, 100)]
X = d[["trip_distance", "passenger_count"]].assign(hour=d.pickup_datetime.dt.hour)
is_eval = d.pickup_datetime >= "2022-11-01"        # 11월부터는 평가용
model = HistGradientBoostingRegressor(random_state=0).fit(X[~is_eval], d.tip_amount[~is_eval])
pred = model.predict(X[is_eval])
print(mean_squared_error(d.tip_amount[is_eval], pred), r2_score(d.tip_amount[is_eval], pred))

@@ q2-sqldrill | ex1 | QUALIFY RANK() OVER (PARTITION BY industry_l ORDER BY spend DESC) <= 2
ok = txns[(txns.txn_type == "승인") & ~txns.txn_id.isin(txns.orig_txn_id)
          & (txns.approved_at >= "2025-01-01") & (txns.approved_at < "2026-01-01")]
s = (ok.merge(merchants[["merchant_id", "industry_l"]], on="merchant_id")
       .groupby(["industry_l", "merchant_id"], as_index=False).agg(spend=("amount", "sum")))
rank = s.groupby("industry_l").spend.rank(method="min", ascending=False)     # RANK와 같은 동점 처리
result = s[rank <= 2].sort_values(["industry_l", "spend"], ascending=[True, False])

@@ q2-sqldrill | ex4 | COUNT(*) AS orders, SUM(amount) AS revenue
ok = approvals[approvals.status != "canceled"]
result = (ok.groupby(ok.approved_date.dt.to_period("M").rename("month"))
            .agg(orders=("amount", "size"), revenue=("amount", "sum")).reset_index())

@@ q2-sqldrill | ex5 | COUNTIF(o.customer_id IS NULL) AS never_used
never = ~customers.customer_id.isin(approvals.customer_id)      # 붙이지 않고 '있는지'만 봐서 행이 늘 일이 없어요
result = (customers.assign(never=never).groupby("region")
                   .agg(customers=("customer_id", "size"), never_used=("never", "sum")).reset_index())

@@ q2-sqldrill | ex6 | amount AS first_amount
result = (approvals[approvals.status != "canceled"]
          .sort_values(["customer_id", "approved_date", "approval_id"])
          .drop_duplicates("customer_id")                       # 정렬한 뒤 고객마다 첫 행만
          .rename(columns={"approved_date": "first_date", "amount": "first_amount"})
          [["customer_id", "first_date", "first_amount"]])

@@ q2-sqldrill | ex7 | FROM card.settlements_raw
result = (settlements_raw.sort_values("settled_at")
          .drop_duplicates("approval_id", keep="last")          # 가장 나중 행만 남겨요
          .sort_values("approval_id")[["approval_id", "settled_at", "amount"]])

@@ q2-sqldrill | ex8 | QUALIFY RANK() OVER (PARTITION BY region ORDER BY revenue DESC) <= 2
s = (approvals[approvals.status != "canceled"]
     .groupby("customer_id", as_index=False).agg(revenue=("amount", "sum"))   # 먼저 줄이고
     .merge(customers[["customer_id", "region"]], on="customer_id"))          # 나중에 붙이면 더 빨라요
rank = s.groupby("region").revenue.rank(method="min", ascending=False)
result = (s.loc[rank <= 2, ["region", "customer_id", "revenue"]]
           .sort_values(["region", "revenue", "customer_id"], ascending=[True, False, True]))

@@ q2-sqldrill | ex9 | COUNT(*) OVER (ORDER BY cal.d ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS days_in_window
cal = pd.date_range("2024-01-01", "2024-01-14", name="d")
daily = approvals[approvals.status != "canceled"].groupby("approved_date").amount.sum()
result = daily.reindex(cal, fill_value=0).to_frame("revenue")       # 빈 날을 0으로 채워요
w = result.revenue.rolling(7, min_periods=1)
result["ma7"], result["days_in_window"] = w.mean(), w.count().astype(int)
result = result.reset_index()

@@ q2-sqldrill | ex10 | SUM(revenue) OVER (ORDER BY month) AS cum_revenue
ok = approvals[approvals.status != "canceled"]
result = ok.groupby(ok.approved_date.dt.to_period("M").rename("month")).amount.sum().to_frame("revenue")
result["cum_revenue"] = result.revenue.cumsum()
result["mom_growth"] = result.revenue.pct_change()                  # 첫 달은 NaN
result = result.reset_index()

@@ q2-sqldrill | ex11 | AND act.month = DATE_ADD(c.cohort, INTERVAL 1 MONTH)
def ym(s): return s.dt.year * 12 + s.dt.month                       # 달을 숫자로 바꾸면 '다음 달'은 +1이에요
act = (approvals[approvals.status != "canceled"].assign(month=lambda d: ym(d.approved_date))
       [["customer_id", "month"]].drop_duplicates())
c = customers.assign(cohort=customers.issue_date.dt.to_period("M"), month=ym(customers.issue_date) + 1)
m = c.merge(act, on=["customer_id", "month"], how="left", indicator="hit")
result = (m.assign(hit=m.hit == "both").groupby("cohort")
           .agg(cohort_size=("hit", "size"), retained_m1=("hit", "sum"), retention_m1=("hit", "mean")).reset_index())

@@ q2-sqldrill | ex12 | HAVING COUNT(*) >= 3
days = (approvals.loc[approvals.status != "canceled", ["customer_id", "approved_date"]]
        .drop_duplicates().sort_values(["customer_id", "approved_date"]).rename(columns={"approved_date": "d"}))
days["grp"] = days.d - pd.to_timedelta(days.groupby("customer_id").cumcount(), unit="D")   # 날짜 − 순번
result = (days.groupby(["customer_id", "grp"]).d.agg(start_d="min", end_d="max", streak="size")
              .query("streak >= 3").reset_index().drop(columns="grp").sort_values(["customer_id", "start_d"]))

@@ q2-sqldrill | ex13 | WHERE e.event = 'issue' AND e.event_ts > c.t_apply
def first_after(event, prev):                       # 앞 단계 시각(prev) 뒤에 처음 일어난 시각, 사용자마다 하나
    e = app_events[app_events.event == event]
    if prev is not None: e = e[e.event_ts > e.user_id.map(prev)]
    return e.groupby("user_id").event_ts.min()
v = first_after("view", None); a = first_after("apply", v); p = first_after("issue", a)
result = pd.DataFrame([{"viewed": len(v), "applied": len(a), "issued": len(p),
                        "view_to_apply": len(a) / len(v), "apply_to_issue": len(p) / len(a)}])

@@ q2-sqldrill | ex14 | repeat_rate_30d
o = approvals[approvals.status != "canceled"].sort_values(["customer_id", "approved_date", "approval_id"])
o["next_date"] = o.groupby("customer_id").approved_date.shift(-1)    # 바로 다음 결제일(LEAD)
f = o.drop_duplicates("customer_id")                                 # 고객마다 첫 결제 행
repeat = (f.next_date - f.approved_date).dt.days <= 30               # 두 번째가 없으면 False
result = pd.DataFrame([{"buyers": len(f), "repeat_30d": repeat.sum(), "repeat_rate_30d": repeat.mean()}])

@@ q2-sqldrill | ex15 | WHERE cum_revenue - revenue < 0.8 * total
s = (approvals[approvals.status != "canceled"].groupby("customer_id", as_index=False).agg(revenue=("amount", "sum"))
     .sort_values(["revenue", "customer_id"], ascending=[False, True]))
cum = s.revenue.cumsum()
s["cum_share"] = (cum / s.revenue.sum()).round(3)
result = s[cum - s.revenue < 0.8 * s.revenue.sum()]                  # 80%를 넘기는 순간의 고객까지
