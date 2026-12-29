@@ q1-frame | body | cp["late"] = cp.resolved_at > cp.due_at
SELECT DATE_TRUNC(DATE(received_at), MONTH)                 AS month,
       ROUND(AVG(satisfaction), 3)                          AS avg_satis,   -- 빈칸(미응답)은 AVG가 빼고 계산해요
       ROUND(AVG(IF(resolved_at > due_at, 1, 0)), 3)        AS late_rate,
       COUNT(*)                                             AS n_complaints,
       COUNT(satisfaction)                                  AS n_answers
FROM complaints
WHERE received_at >= '2024-08-01' AND received_at < '2025-02-01'
GROUP BY month
ORDER BY month;

@@ q1-olist | body | print(f"대사한 거래 {len(chk):,}건
WITH b AS (
  SELECT txn_id, SUM(bill_amount) AS billed, SUM(discount) AS disc
  FROM billing GROUP BY txn_id
), c AS (
  SELECT DISTINCT orig_txn_id AS txn_id FROM txns WHERE orig_txn_id IS NOT NULL
)
SELECT COUNTIF(b.txn_id IS NOT NULL)                                              AS checked,     -- 결과: 53672
       COUNTIF(ABS(t.amount - b.disc - b.billed) > GREATEST(t.installment, 1))    AS off,         -- 결과: 551
       COUNTIF(b.txn_id IS NULL)                                                  AS no_bill,     -- 결과: 1376
       COUNTIF(b.txn_id IS NULL AND c.txn_id IS NOT NULL)                         AS no_bill_canceled   -- 결과: 1376
FROM txns t
LEFT JOIN b ON b.txn_id = t.txn_id
LEFT JOIN c ON c.txn_id = t.txn_id
WHERE t.txn_type = '승인';

@@ q1-model | body | wrong = tm.merge(billing, on="txn_id")
WITH tm AS (
  SELECT t.txn_id, m.industry_l, t.amount
  FROM txns t JOIN merchants m USING (merchant_id)
  WHERE t.txn_type = '승인'
), wrong AS (                       -- 거래 행 × 청구 회차 행
  SELECT industry_l, SUM(amount) AS amt FROM tm JOIN billing USING (txn_id) GROUP BY industry_l
), good AS (                        -- 거래 grain의 숫자만
  SELECT industry_l, SUM(amount) AS amt FROM tm GROUP BY industry_l
)
SELECT industry_l,
       ROUND(wrong.amt / 1e6, 2)      AS wrong_m,
       ROUND(good.amt / 1e6, 2)       AS good_m,
       ROUND(wrong.amt / good.amt, 2) AS inflated
FROM good JOIN wrong USING (industry_l)
ORDER BY good_m DESC;

@@ q1-select | body | print(f"7월 접수·처리완료
SELECT complaint_id, complaint_type, received_at, due_at, resolved_at
FROM complaints
WHERE status = '처리완료'
  AND received_at >= '2025-07-01' AND received_at < '2025-08-01'
  AND (resolved_at IS NULL OR resolved_at > due_at)     -- 괄호를 빼면 OR 때문에 다른 달까지 섞여요
ORDER BY received_at;                                   -- 결과: 164행

@@ q1-agg | body | per_card = ok.groupby("card_id").amount.sum()
SELECT ROUND(AVG(amount))                                 AS per_txn,       -- 결과: 50322
       ROUND(SUM(amount) / COUNT(DISTINCT card_id))       AS per_card,      -- 결과: 197203
       ROUND(COUNT(*) / COUNT(DISTINCT card_id), 2)       AS txns_per_card  -- 결과: 3.92
FROM txns
WHERE txn_type = '승인';

@@ q1-agg | body | band = pd.cut(late, [-60, 0, 2, 5, 10, 60]
WITH q AS (
  SELECT satisfaction, DATETIME_DIFF(resolved_at, due_at, SECOND) / 86400 AS late
  FROM complaints
  WHERE satisfaction IS NOT NULL AND resolved_at IS NOT NULL
)
SELECT CASE WHEN late <= 0  THEN '1. 기한 내'
            WHEN late <= 2  THEN '2. 1~2일 늦음'
            WHEN late <= 5  THEN '3. 3~5일 늦음'
            WHEN late <= 10 THEN '4. 6~10일 늦음'
            ELSE '5. 10일 넘게 늦음' END AS band,         -- 앞의 번호는 정렬용이에요
       COUNT(*) AS n, ROUND(AVG(satisfaction), 2) AS avg_satis
FROM q
GROUP BY band
ORDER BY band;

@@ q1-agg | body | print(g[g.고객 >= 400].sort_values("만족도").round(2))
WITH c2s AS (
  SELECT card_id, person_id, sido FROM cards JOIN customers USING (person_id)
), t AS (                           -- 거래는 거래끼리 먼저 묶고
  SELECT sido, COUNT(DISTINCT person_id) AS n_people, COUNT(*) AS n_txns, AVG(amount) AS per_txn
  FROM txns JOIN c2s USING (card_id)
  WHERE txn_type = '승인'
  GROUP BY sido
), q AS (                           -- 민원은 민원끼리 묶은 다음
  SELECT sido, AVG(satisfaction) AS avg_satis, COUNT(satisfaction) AS n_answers
  FROM (SELECT * FROM complaints  -- 번호가 겹치면 한 줄만. 어느 줄을 남기느냐로 1~2건 달라질 수 있어요
        QUALIFY ROW_NUMBER() OVER (PARTITION BY complaint_id ORDER BY received_at) = 1)
  JOIN c2s USING (card_id)
  GROUP BY sido
)
SELECT sido, n_people, n_txns, ROUND(per_txn, 2) AS per_txn, ROUND(avg_satis, 2) AS avg_satis, n_answers
FROM t JOIN q USING (sido)          -- 시도 한 줄씩 붙이니 행이 늘지 않아요
WHERE n_people >= 400
ORDER BY q.avg_satis;

@@ q1-join | body | wrong = j.complaint_id.notna().sum()
SELECT COUNT(*) AS n_rows, COUNT(q.complaint_id) AS wrong      -- 결과: 20918, 9000 (2건이면 두 번 셈)
FROM cards c LEFT JOIN complaints q USING (card_id);

SELECT COUNT(*) AS n_cards                                     -- 결과: 5839 (카드 하나는 한 번)
FROM cards c
WHERE EXISTS (SELECT 1 FROM complaints q WHERE q.card_id = c.card_id);

@@ q1-pandas | body | .merge(cancel_by_txn, left_on="txn_id"
WITH cancel AS (
  SELECT orig_txn_id AS txn_id, SUM(amount) AS canceled
  FROM txns WHERE txn_type = '취소' GROUP BY orig_txn_id
)
SELECT DATE_TRUNC(DATE(t.approved_at), MONTH)                                    AS month,
       COUNT(*)                                                                  AS n,
       COUNT(DISTINCT t.card_id)                                                 AS cards,
       SUM(t.amount + COALESCE(c.canceled, 0))                                   AS net,
       ROUND(SUM(t.amount + COALESCE(c.canceled, 0)) / COUNT(DISTINCT t.card_id)) AS per_card
FROM txns t LEFT JOIN cancel c USING (txn_id)
WHERE t.txn_type = '승인'
GROUP BY month
ORDER BY month;

@@ q1-pandas | body | 증감=lambda d: d.순이용액.pct_change()
WITH cancel AS (
  SELECT orig_txn_id AS txn_id, SUM(amount) AS canceled
  FROM txns WHERE txn_type = '취소' GROUP BY orig_txn_id
), m AS (
  SELECT DATE_TRUNC(DATE(t.approved_at), MONTH) AS month, COUNT(*) AS n,
         SUM(t.amount + COALESCE(c.canceled, 0)) AS net
  FROM txns t LEFT JOIN cancel c USING (txn_id)
  WHERE t.txn_type = '승인' GROUP BY month
)
SELECT month, n, ROUND(net / 1e6, 3) AS net_m, ROUND(net / n, 3) AS per_txn,
       ROUND(net / LAG(net) OVER (ORDER BY month) - 1, 3) AS growth   -- pct_change()와 같아요
FROM m
ORDER BY month;

@@ q1-quality | body | bad = q[q.resolved_at < q.received_at]
SELECT status,
       ROUND(AVG(IF(resolved_at IS NULL, 1, 0)), 3)  AS resolved_null,
       ROUND(AVG(IF(satisfaction IS NULL, 1, 0)), 3) AS satis_null
FROM complaints
GROUP BY status;

SELECT COUNT(*) FROM complaints WHERE resolved_at < received_at;   -- 결과: 5

@@ q1-spread | body | t = pd.DataFrame({"중앙값": g.median()
WITH u AS (                         -- 번호가 겹치면 한 줄만. 어느 줄을 남기느냐로 1~2건 달라질 수 있어요
  SELECT * FROM complaints
  QUALIFY ROW_NUMBER() OVER (PARTITION BY complaint_id ORDER BY received_at) = 1
), d AS (
  SELECT complaint_type, DATETIME_DIFF(resolved_at, received_at, SECOND) / 86400 AS days
  FROM u
  WHERE status = '처리완료' AND resolved_at >= received_at
), q AS (
  SELECT complaint_type, days,
         PERCENTILE_CONT(days, 0.25) OVER (PARTITION BY complaint_type) AS q1,
         PERCENTILE_CONT(days, 0.50) OVER (PARTITION BY complaint_type) AS q2,
         PERCENTILE_CONT(days, 0.75) OVER (PARTITION BY complaint_type) AS q3
  FROM d
)
SELECT complaint_type,
       ROUND(ANY_VALUE(q2), 1)      AS med,
       ROUND(STDDEV(days), 1)       AS sd,
       ROUND(ANY_VALUE(q3 - q1), 1) AS iqr,
       COUNT(*)                     AS n
FROM q
GROUP BY complaint_type
ORDER BY iqr DESC;

@@ q1-outlier | body | q1, q3 = x.quantile([.25, .75]); hi = q3
WITH ok AS (
  SELECT t.amount, t.installment, m.industry_l
  FROM txns t JOIN merchants m USING (merchant_id)
  WHERE t.txn_type = '승인' AND t.amount > 0
), lim AS (
  SELECT DISTINCT PERCENTILE_CONT(amount, 0.75) OVER ()
         + 1.5 * (PERCENTILE_CONT(amount, 0.75) OVER () - PERCENTILE_CONT(amount, 0.25) OVER ()) AS hi
  FROM ok
)
SELECT ANY_VALUE(hi)                                                                  AS hi,           -- 결과: 118100
       COUNTIF(amount > hi)                                                           AS n_out,        -- 결과: 4355
       ROUND(COUNTIF(amount > hi) / COUNT(*), 3)                                      AS out_rate,     -- 결과: 0.079
       ROUND(COUNTIF(amount > hi AND installment > 0) / COUNTIF(amount > hi), 3)      AS inst_out,     -- 결과: 0.278
       ROUND(COUNTIF(installment > 0) / COUNT(*), 3)                                  AS inst_all      -- 결과: 0.086
FROM ok CROSS JOIN lim;

@@ q1-corr | body | method='spearman'):.3f}")
WITH u AS (                         -- 중복을 먼저 지우고, 그다음에 조건으로 걸러요
  SELECT * FROM complaints
  QUALIFY ROW_NUMBER() OVER (PARTITION BY complaint_id ORDER BY received_at) = 1
), d AS (
  SELECT satisfaction, DATETIME_DIFF(resolved_at, received_at, SECOND) / 86400 AS days
  FROM u
  WHERE status = '처리완료' AND resolved_at >= received_at AND satisfaction IS NOT NULL
)
SELECT COUNT(*) AS n, ROUND(CORR(days, satisfaction), 3) AS pearson   -- 결과: 약 2,200건, -0.53
FROM d;
-- 스피어만은 SQL에 바로 쓰는 함수가 없어요. 동점의 평균 순위까지 맞춰야 해서 파이썬이 편해요

@@ q1-event | body | print(f"세션 {len(s):,}개
WITH g AS (                         -- 30분 넘게 쉬었거나 첫 이벤트면 새 세션
  SELECT user_pseudo_id, event_name, event_timestamp,
         IF(event_timestamp - LAG(event_timestamp) OVER (PARTITION BY user_pseudo_id ORDER BY event_timestamp)
            <= 30 * 60 * 1000000, 0, 1) AS is_new        -- 단위가 마이크로초(100만분의 1초)예요
  FROM ev
), s AS (
  SELECT user_pseudo_id, event_name,
         SUM(is_new) OVER (PARTITION BY user_pseudo_id ORDER BY event_timestamp) AS session_no
  FROM g
), t AS (
  SELECT user_pseudo_id, session_no, COUNT(*) AS n,
         MAX(IF(event_name = 'apply_submit', 1, 0)) AS buy
  FROM s GROUP BY user_pseudo_id, session_no
)
SELECT buy, COUNT(*) AS sessions, ROUND(AVG(n), 1) AS avg_events   -- 결과: 0 → 9718, 3.4 / 1 → 400, 7.0
FROM t
GROUP BY buy
ORDER BY buy;

@@ q1-funnel | body | rows.append((dev, f"{a}→{b}"
WITH u AS (
  SELECT device_category,
         COUNT(DISTINCT IF(event_name = 'card_detail_view', user_pseudo_id, NULL)) AS viewed,
         COUNT(DISTINCT IF(event_name = 'apply_start',      user_pseudo_id, NULL)) AS started,
         COUNT(DISTINCT IF(event_name = 'identity_verify',  user_pseudo_id, NULL)) AS verified,
         COUNT(DISTINCT IF(event_name = 'apply_submit',     user_pseudo_id, NULL)) AS done
  FROM ev
  GROUP BY device_category
)
SELECT device_category, viewed, started, verified, done,
       ROUND(started / viewed, 3)   AS view_to_start,
       ROUND(verified / started, 3) AS start_to_verify,
       ROUND(done / verified, 3)    AS verify_to_done     -- 95% 구간은 파이썬에서 구해요
FROM u
ORDER BY device_category;

@@ q1-bias | body | alive = c.card_id.isin(later).values
WITH c AS (
  SELECT card_id, issue_date FROM cards
  WHERE issue_date >= '2024-01-01' AND issue_date < '2024-07-01'
), t AS (
  SELECT x.card_id, x.amount, DATE_DIFF(DATE(x.approved_at), DATE(c.issue_date), DAY) AS age
  FROM txns x JOIN c USING (card_id)
  WHERE x.txn_type = '승인'
), per AS (                         -- 카드 한 장이 한 줄. 한 번도 안 쓴 카드도 남아요
  SELECT c.card_id,
         COALESCE(SUM(IF(t.age < 90, t.amount, 0)), 0)                   AS first3,
         COALESCE(MAX(IF(t.age >= 180 AND t.age < 365, 1, 0)), 0)        AS alive
  FROM c LEFT JOIN t USING (card_id)
  GROUP BY c.card_id
)
SELECT alive, COUNT(*) AS n_cards, ROUND(AVG(first3)) AS avg_first3   -- 결과: 0 → 836, 39835 / 1 → 590, 75612
FROM per
GROUP BY alive
ORDER BY alive;

@@ q1-metric | body | lg = np.log(t.iloc[1] / t.iloc[0])
WITH m AS (
  SELECT DATE_TRUNC(DATE(approved_at), MONTH) AS month,
         COUNT(DISTINCT card_id) AS cards, COUNT(*) AS n, SUM(amount) AS amt
  FROM txns
  WHERE txn_type = '승인'
    AND approved_at >= '2025-06-01' AND approved_at < '2025-08-01'
    AND txn_id NOT IN (SELECT orig_txn_id FROM txns WHERE orig_txn_id IS NOT NULL)
  GROUP BY month
)
SELECT month, cards, n, amt,        -- 7월 줄 결과: +0.0187 + 0.0069 + 0.0524 = +0.0780
       ROUND(LN(cards)     - LAG(LN(cards))     OVER (ORDER BY month), 4) AS d_cards,
       ROUND(LN(n / cards) - LAG(LN(n / cards)) OVER (ORDER BY month), 4) AS d_freq,
       ROUND(LN(amt / n)   - LAG(LN(amt / n))   OVER (ORDER BY month), 4) AS d_avg,
       ROUND(LN(amt)       - LAG(LN(amt))       OVER (ORDER BY month), 4) AS d_amt
FROM m
ORDER BY month;

@@ q1-unit | body | per = t.groupby("card_id").amount.sum().reindex(c.card_id
WITH c AS (
  SELECT card_id, issue_date FROM cards
  WHERE issue_date >= '2024-01-01' AND issue_date < '2024-04-01'
), per AS (                         -- 카드마다 12개월 순이용액. 취소는 음수라 그대로 더하면 돼요
  SELECT c.card_id,
         COALESCE(SUM(t.amount), 0) AS net,
         MAX(IF(DATE_DIFF(DATE(t.approved_at), DATE(c.issue_date), DAY) >= 330, 1, 0)) AS m12
  FROM c LEFT JOIN txns t
    ON t.card_id = c.card_id
   AND DATE_DIFF(DATE(t.approved_at), DATE(c.issue_date), DAY) < 360     -- 30일 × 12
  GROUP BY c.card_id
)
SELECT COUNT(*)                              AS n_cards,     -- 결과: 664
       ROUND(AVG(net))                       AS avg_net,     -- 결과: 107689
       ROUND(AVG(IF(net <= 0, 1, 0)), 3)     AS zero_rate,   -- 결과: 0.166
       ROUND(AVG(m12), 3)                    AS active_m12   -- 결과: 0.13
FROM per;

@@ q1-simpson | body | mix = pd.crosstab(d.industry_l, d.channel
WITH g AS (
  SELECT m.industry_l,
         AVG(IF(t.channel = '간편결제', t.amount, NULL)) AS easy_avg,
         AVG(IF(t.channel = '오프라인', t.amount, NULL)) AS off_avg,
         COUNTIF(t.channel = '간편결제') AS n_easy, COUNTIF(t.channel = '오프라인') AS n_off
  FROM txns t JOIN merchants m USING (merchant_id)
  WHERE t.txn_type = '승인' AND t.amount > 0 AND t.channel IN ('간편결제', '오프라인')
  GROUP BY m.industry_l
)
SELECT industry_l, ROUND(easy_avg) AS easy_avg, ROUND(off_avg) AS off_avg,
       ROUND(n_easy / SUM(n_easy) OVER (), 2) AS easy_mix,
       ROUND(n_off  / SUM(n_off)  OVER (), 2) AS off_mix,
       -- 오프라인의 업종 구성으로 맞춘 건단가(두 채널에 다 있는 업종만): 48900, 49782
       ROUND(SUM(IF(easy_avg IS NOT NULL AND off_avg IS NOT NULL, easy_avg * n_off, 0)) OVER ()
             / SUM(n_off) OVER ()) AS easy_adj,
       ROUND(SUM(IF(easy_avg IS NOT NULL AND off_avg IS NOT NULL, off_avg * n_off, 0)) OVER ()
             / SUM(n_off) OVER ()) AS off_adj
FROM g
ORDER BY easy_mix DESC;

@@ q1-askdrill | body | overall = (d.txn_type == "취소").sum()
WITH s AS (
  SELECT merchant_id, COUNTIF(txn_type = '승인') AS ok, COUNTIF(txn_type = '취소') AS cancel
  FROM txns
  WHERE approved_at >= '2024-09-01' AND approved_at < '2025-09-01'
  GROUP BY merchant_id
  HAVING COUNTIF(txn_type = '승인') >= 30          -- 표본이 작은 가맹점은 빼요
)
SELECT merchant_id, s.ok, s.cancel, ROUND(s.cancel / s.ok, 3) AS rate, m.industry_l
FROM s JOIN merchants m USING (merchant_id)
ORDER BY s.cancel / s.ok DESC
LIMIT 3;

@@ q1-pffirst | body | me, rest = growth(d[d.시도명 == ME])
WITH t AS (                         -- d: 위에서 만든 시도·업종·연도별 이용금액 표
  SELECT `업종대분류` AS industry,
         SUM(IF(`시도명` =  '부산' AND `연도` = 2023, `이용금액`, 0)) AS me23,
         SUM(IF(`시도명` =  '부산' AND `연도` = 2024, `이용금액`, 0)) AS me24,
         SUM(IF(`시도명` != '부산' AND `연도` = 2023, `이용금액`, 0)) AS rest23,
         SUM(IF(`시도명` != '부산' AND `연도` = 2024, `이용금액`, 0)) AS rest24
  FROM d
  GROUP BY industry
)
SELECT industry,
       ROUND(me23 / 1e5, 1)                             AS y2023, ROUND(me24 / 1e5, 1) AS y2024,
       ROUND((me24 / me23 - 1) * 100, 1)                AS me_growth,
       ROUND((rest24 / rest23 - 1) * 100, 1)            AS rest_growth,
       ROUND((me24 - me23) / SUM(me23) OVER () * 100, 1) AS contrib   -- 다 더하면 전체 증가율
FROM t
ORDER BY (me24 - me23) DESC;

@@ q1-privacy | body | for cols in (["sido", "age_band", "gender", "join_date"]
WITH k AS (                         -- 시도 + 연령대 + 성별 + 가입 연도 조합마다 몇 명인지
  SELECT sido, age_band, gender, EXTRACT(YEAR FROM join_date) AS join_y,
         COUNT(DISTINCT person_id) AS people
  FROM customers
  GROUP BY sido, age_band, gender, join_y
)
SELECT COUNT(*)                        AS combos,         -- 결과: 1761
       COUNTIF(people < 5)             AS risky_combos,   -- 결과: 730
       SUM(IF(people < 5, people, 0))  AS risky_people    -- 결과: 1892
FROM k;

@@ q2-ab | body | g = ab.groupby("group").convert.agg(["sum", "size", "mean"])
SELECT `group`, SUM(`convert`) AS converted, COUNT(*) AS n, ROUND(AVG(`convert`), 4) AS rate
FROM ab
GROUP BY `group`
ORDER BY `group`;
-- 여기까지가 SQL의 일이에요. 이 두 줄만 가져와서 검정과 구간은 파이썬으로 계산해요

@@ q2-ratio | body | var_delta = (Y.var() - 2 * R * np.cov(X, Y)[0, 1]
WITH g AS (                         -- ev: 위에서 만든 앱 이벤트 표
  SELECT user_pseudo_id, event_name,
         IF(event_timestamp - LAG(event_timestamp) OVER (PARTITION BY user_pseudo_id ORDER BY event_timestamp)
            <= 30 * 60 * 1000000, 0, 1) AS is_new
  FROM ev
), u AS (                           -- 사용자 한 명이 한 줄: 세션 수 x, 신청 완료 수 y
  SELECT user_pseudo_id, SUM(is_new) AS x, COUNTIF(event_name = 'apply_submit') AS y
  FROM g GROUP BY user_pseudo_id
), a AS (
  SELECT COUNT(*) AS n, AVG(x) AS mx, SUM(y) / SUM(x) AS r,
         VAR_SAMP(x) AS vx, VAR_SAMP(y) AS vy, COVAR_SAMP(x, y) AS cxy
  FROM u
)
SELECT n, ROUND(mx, 2) AS avg_sessions, ROUND(r, 4) AS rate,                             -- 결과: 6000, 1.69, 0.0395
       ROUND(SQRT((vy - 2 * r * cxy + r * r * vx) / (n * mx * mx)), 5) AS se_delta        -- 결과: 0.00194
FROM a;

@@ q4-rfm | body | c["seg"] = np.select([(c.R >= 3) & (c.F >= 3)
WITH c AS (                         -- ok: 위에서 만든 '취소 안 된 승인' 표
  SELECT person_id, MAX(approved_at) AS last_at, COUNT(*) AS n, SUM(amount) AS money
  FROM ok GROUP BY person_id
), s AS (
  SELECT *, NTILE(4) OVER (ORDER BY DATE(last_at), person_id DESC) AS r,   -- 최근일수록 4점
            NTILE(4) OVER (ORDER BY n, person_id)                  AS f,
            NTILE(4) OVER (ORDER BY money, person_id)              AS m
  FROM c
)
SELECT CASE WHEN r >= 3 AND f >= 3 AND m >= 3 THEN '핵심'
            WHEN r >= 3 AND m >= 3            THEN '최근·고액'
            WHEN r = 1                        THEN '이탈 위험'
            ELSE '일반' END                             AS seg,
       COUNT(*) AS people, SUM(money) AS money,
       ROUND(SUM(money) / SUM(SUM(money)) OVER (), 3) AS money_share
FROM s
GROUP BY seg
ORDER BY money DESC;
-- 네 덩어리로 나누는 경계가 pandas와 한 명쯤 달라서 사람 수가 1~2명 다를 수 있어요

@@ q4-ltv | body | past["최근성"] = pd.cut(
WITH p AS (                         -- ok: 위에서 만든 '취소 안 된 승인' 표
  SELECT person_id,
         MAX(IF(approved_at < '2025-03-01', approved_at, NULL)) AS last_at,
         COUNTIF(approved_at <  '2025-03-01')                   AS n_past,
         COUNTIF(approved_at >= '2025-03-01')                   AS n_future
  FROM ok
  GROUP BY person_id
  HAVING COUNTIF(approved_at < '2025-03-01') > 0
), d AS (
  SELECT n_past, IF(n_future > 0, 1, 0) AS future,
         DATE_DIFF(DATE '2025-02-28', DATE(last_at), DAY) AS rest_days   -- 3월 1일 0시까지 꽉 찬 날 수
  FROM p
)
SELECT CASE WHEN rest_days <= 60 THEN '1. 60일 이내'
            WHEN rest_days <= 180 THEN '2. 60~180일' ELSE '3. 180일 넘음' END AS recency,
       IF(n_past >= 5, '5건 이상', '1~4건') AS freq,
       COUNT(*) AS n, ROUND(AVG(future), 3) AS future_rate
FROM d
GROUP BY recency, freq
ORDER BY recency, freq;

@@ q4-attr | body | last = pd.Series([p[-1] for p in paths])
-- touch(path_id, step, ch): 접점 한 번이 한 줄인 표
WITH t AS (
  SELECT ch,
         COUNT(*)     OVER (PARTITION BY path_id)                    AS len,        -- 그 경로의 접점 수
         ROW_NUMBER() OVER (PARTITION BY path_id ORDER BY step DESC) AS from_end    -- 1이면 마지막 접점
  FROM touch
)
SELECT ch,
       ROUND(COUNTIF(from_end = 1) / SUM(COUNTIF(from_end = 1)) OVER (), 3) AS last_click,
       ROUND(SUM(1 / len) / SUM(SUM(1 / len)) OVER (), 3)                   AS even_split
FROM t
GROUP BY ch
ORDER BY ch;

@@ q4-vintage | body | ok_ = (g.v.dt.end_time + pd.DateOffset(months=k)) <= end
WITH a AS (                         -- g: 위에서 만든 보증 표
  SELECT DATE_TRUNC(DATE(`보증일자`), QUARTER) AS v,
         DATE_DIFF(DATE(`사고일자`), DATE(`보증일자`), DAY) / 30.4 AS age,
         DATE_ADD(DATE_TRUNC(DATE(`보증일자`), QUARTER), INTERVAL 1 QUARTER) AS next_q
  FROM g
)
SELECT v,                           -- 끝까지 지켜보지 못한 칸은 NULL로 남겨요
       ROUND(100 * AVG(IF(DATE_ADD(next_q, INTERVAL 3  MONTH) <= '2025-06-30', IF(age <= 3,  1, 0), NULL)), 2) AS m3,
       ROUND(100 * AVG(IF(DATE_ADD(next_q, INTERVAL 6  MONTH) <= '2025-06-30', IF(age <= 6,  1, 0), NULL)), 2) AS m6,
       ROUND(100 * AVG(IF(DATE_ADD(next_q, INTERVAL 12 MONTH) <= '2025-06-30', IF(age <= 12, 1, 0), NULL)), 2) AS m12
FROM a
WHERE v BETWEEN '2021-07-01' AND '2024-10-01'
GROUP BY v
ORDER BY v;

@@ q4-score | body | t["IV"] = (t.good / t.good.sum()
WITH b AS (                         -- dev: 위에서 만든 2023년 대출 표
  SELECT bad, CASE WHEN dti <= 23.6 THEN 1 WHEN dti <= 30.0 THEN 2 WHEN dti <= 35.1 THEN 3
                   WHEN dti <= 40.1 THEN 4 WHEN dti <= 46.5 THEN 5 ELSE 6 END AS bin
  FROM dev
), t AS (
  SELECT bin, COUNT(*) AS n, SUM(bad) AS bad_n,
         (COUNT(*) - SUM(bad)) / SUM(COUNT(*) - SUM(bad)) OVER () AS good_share,
         SUM(bad) / SUM(SUM(bad)) OVER ()                         AS bad_share
  FROM b GROUP BY bin
)
SELECT bin, n, bad_n, ROUND(bad_n / n, 4) AS bad_rate,
       ROUND(LN(good_share / bad_share), 4)                                       AS woe,
       ROUND((good_share - bad_share) * LN(good_share / bad_share), 4)            AS iv,
       ROUND(SUM((good_share - bad_share) * LN(good_share / bad_share)) OVER (), 4) AS iv_total   -- 결과: 0.159
FROM t
ORDER BY bin;

@@ q4-discrim | body | t["KS"] = t["cum_bad%"] - t["cum_good%"]
WITH d AS (                         -- dev: 위에서 점수를 매긴 개발 표본
  SELECT score, bad, NTILE(10) OVER (ORDER BY score) AS decile FROM dev
), t AS (
  SELECT decile, MIN(score) AS min_score, COUNT(*) AS n, SUM(bad) AS bad_n
  FROM d GROUP BY decile
), k AS (
  SELECT decile, min_score, n, bad_n,
         SUM(bad_n)     OVER (ORDER BY decile) / SUM(bad_n)     OVER () AS cum_bad,
         SUM(n - bad_n) OVER (ORDER BY decile) / SUM(n - bad_n) OVER () AS cum_good
  FROM t
)
SELECT decile, min_score, n, bad_n, ROUND(cum_bad - cum_good, 3) AS ks,
       ROUND(MAX(cum_bad - cum_good) OVER (), 3) AS ks_max
FROM k
ORDER BY decile;
-- 점수가 같은 사람을 어느 구간에 넣느냐에 따라 KS가 조금 달라요(파이썬 0.298, SQL 0.294)

@@ q4-intake | body | ch = cards.sort_values("issue_date").drop_duplicates("person_id")
WITH c AS (                         -- ok: 위에서 만든 '취소 안 된 승인' 표
  SELECT person_id, MIN(approved_at) AS first_at, MAX(approved_at) AS last_at
  FROM ok
  GROUP BY person_id
  HAVING MIN(approved_at) >= '2024-01-01' AND MIN(approved_at) < '2025-01-01'
), f AS (                           -- 사람마다 처음 발급한 카드 한 장
  SELECT person_id, issue_channel FROM cards
  QUALIFY ROW_NUMBER() OVER (PARTITION BY person_id ORDER BY issue_date, card_id) = 1
)
SELECT f.issue_channel, COUNT(*) AS n,
       ROUND(AVG(IF(DATE_DIFF(DATE '2025-08-30', DATE(c.last_at), DAY) > 90, 1, 0)), 3) AS dormant   -- 8월 31일 0시 기준
FROM c JOIN f USING (person_id)
GROUP BY f.issue_channel
ORDER BY dormant;

@@ q4-ifrs9 | body | lifetime_pd = 1 - (1 - loans.pd12) ** loans.years_left
WITH s AS (                         -- loans: 위에서 만든 대출 표
  SELECT ead, lgd, pd12, years_left,
         CASE WHEN dpd > 90 THEN 3 WHEN dpd > 30 OR pd12 >= 2 * pd0 THEN 2 ELSE 1 END AS stage
  FROM loans
), e AS (
  SELECT stage, ead,
         ead * lgd * CASE stage WHEN 3 THEN 1 WHEN 2 THEN 1 - POWER(1 - pd12, years_left) ELSE pd12 END AS ecl,
         ead * lgd * IF(stage = 3, 1, pd12) AS ecl_12m
  FROM s
)
SELECT stage, ROUND(SUM(ead) / 1e8, 1) AS ead_100m, ROUND(SUM(ecl) / 1e8, 1) AS ecl_100m,
       ROUND(SUM(ecl_12m) / 1e8, 1) AS ecl_12m_100m, ROUND(SUM(ecl) / SUM(ead), 4) AS coverage
FROM e
GROUP BY stage
ORDER BY stage;

@@ q4-supervise | body | total = book.bal.sum(); npl = book.bal[
SELECT ROUND(SUM(IF(dpd >= 30, bal, 0)) / SUM(bal), 4) AS delinq_rate,   -- 결과: 0.0104
       ROUND(SUM(IF(dpd >= 90, bal, 0)) / SUM(bal), 4) AS npl_rate,      -- 결과: 0.0036 (고정 이하 = 90일 이상)
       ROUND(SUM(bal * CASE WHEN dpd < 30 THEN 0.0085 WHEN dpd < 90 THEN 0.07 WHEN dpd < 180 THEN 0.2
                            WHEN dpd < 365 THEN 0.5 ELSE 1 END)
             / SUM(IF(dpd >= 90, bal, 0)), 3)          AS coverage       -- 결과: 2.875
FROM book;

SELECT seg, ROUND(SUM(bal) / 1e8) AS bal_100m, ROUND(SUM(IF(dpd >= 30, bal, 0)) / SUM(bal), 4) AS delinq_rate
FROM book
GROUP BY seg
ORDER BY seg;

@@ q4-case | body | t["이용액 증감(만원)"] =
SELECT c.sido,                      -- ok: 위에서 만든 '취소 안 된 승인' 표
       ROUND((SUM(IF(o.approved_at >= '2025-07-01', o.amount, 0))
              - SUM(IF(o.approved_at < '2025-07-01', o.amount, 0))) / 1e4)              AS d_amt,   -- 만 원
       COUNTIF(o.approved_at >= '2025-07-01') - COUNTIF(o.approved_at < '2025-07-01')   AS d_n
FROM ok o JOIN customers c USING (person_id)
WHERE o.approved_at >= '2025-06-01' AND o.approved_at < '2025-08-01'
GROUP BY c.sido
ORDER BY d_amt DESC;

@@ q3-feature | body | df["leaky"] =
-- tx(cust, seq, amt): 고객 a의 거래 5건, seq가 거래 순서
SELECT seq, amt,
       AVG(amt) OVER (PARTITION BY cust ORDER BY seq ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS leaky,  -- 결과: 10, 15, 20, 30, 40
       AVG(amt) OVER (PARTITION BY cust ORDER BY seq ROWS BETWEEN 3 PRECEDING AND 1 PRECEDING) AS safe    -- 결과: NULL, 10, 15, 20, 30
FROM tx
ORDER BY seq;

@@ q3-leak | ex6 | df["prev_orders"] =
SELECT *,
       ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_ts) - 1 AS prev_orders,
       AVG(amt)     OVER (PARTITION BY customer_id ORDER BY order_ts
                          ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING) AS prev_amt_mean   -- 지금 결제는 빼요
FROM df;

@@ q1-pandas | ex5 | txns["diff"] =
SELECT *, amount - AVG(amount) OVER (PARTITION BY card_id) AS diff
FROM txns;

@@ q1-quality | ex2 | dup_rate = 1 -
SELECT ROUND(1 - COUNT(DISTINCT complaint_id) / COUNT(*), 4) AS dup_rate   -- 결과: 0.0033
FROM complaints;

SELECT * FROM complaints
QUALIFY COUNT(*) OVER (PARTITION BY complaint_id) > 1
ORDER BY complaint_id
LIMIT 3;

@@ q1-quality | ex6 | dup = df[df.duplicated("txn_id"
SELECT * FROM df
QUALIFY COUNT(*) OVER (PARTITION BY txn_id) > 1
ORDER BY txn_id;

@@ q1-simpson | ex3 | seg["share"] =
SELECT `group`, segment, conv / n AS rate,
       n / SUM(n) OVER (PARTITION BY `group`)                              AS share,
       SUM(conv) OVER (PARTITION BY `group`) / SUM(n) OVER (PARTITION BY `group`) AS total_rate
FROM df
ORDER BY `group`, segment;

@@ q1-metric | ex3 | m["d_amount"] =
SELECT month,
       LN(amount)     - LAG(LN(amount))     OVER (ORDER BY month) AS d_amount,
       LN(cards)      - LAG(LN(cards))      OVER (ORDER BY month) AS d_cards,
       LN(n / cards)  - LAG(LN(n / cards))  OVER (ORDER BY month) AS d_freq,
       LN(amount / n) - LAG(LN(amount / n)) OVER (ORDER BY month) AS d_avg
FROM m
ORDER BY month;

@@ q1-spread | ex3 | summary = g.quantile(
SELECT DISTINCT category,
       PERCENTILE_CONT(aov, 0.5)  OVER (PARTITION BY category) AS median,
       PERCENTILE_CONT(aov, 0.75) OVER (PARTITION BY category)
         - PERCENTILE_CONT(aov, 0.25) OVER (PARTITION BY category) AS iqr
FROM df;
