S = [
("""-- 패턴 1. 그룹별 상위 N개: 업종 대분류별 이용액 상위 3개 가맹점
SELECT *
FROM (
  SELECT m.industry_l, t.merchant_id, SUM(t.amount) AS spend,
         ROW_NUMBER() OVER (PARTITION BY m.industry_l
                            ORDER BY SUM(t.amount) DESC) AS rn
  FROM txns t JOIN merchants m USING (merchant_id)
  WHERE t.txn_type = '승인'
  GROUP BY 1, 2
) s
WHERE rn <= 3
ORDER BY industry_l, rn;""",
"먼저 묶어서 합계를 내고, 그 합계로 그룹 안 순위를 매긴 뒤, 바깥에서 거르는 3단 구조예요. 동점을 모두 포함하라는 조건이면 ROW_NUMBER 대신 RANK나 DENSE_RANK를 써요. BigQuery·DuckDB는 바깥 쿼리 대신 QUALIFY rn <= 3 한 줄로도 돼요."),
("""-- 패턴 2. 날짜 뼈대(date spine): 거래가 0건인 날도 0으로 보여 주기
WITH days AS (
  SELECT CAST(d AS DATE) AS d
  FROM generate_series(DATE '2025-08-20', DATE '2025-09-10', INTERVAL 1 DAY) g(d)
), daily AS (
  SELECT CAST(approved_at AS DATE) AS d, COUNT(*) AS n
  FROM txns WHERE txn_type = '승인' GROUP BY 1
)
SELECT days.d, COALESCE(daily.n, 0) AS n
FROM days LEFT JOIN daily USING (d)
ORDER BY d;""",
"GROUP BY 결과에는 거래가 없던 날이 행으로 나오지 않아요. 날짜 목록을 먼저 만들고 LEFT JOIN한 뒤 NULL을 0으로 바꿔야 일별 추이와 이동평균이 맞아요. K카드는 8월 31일부터 0건인 날이 보여요(적재 중단). generate_series는 DuckDB·PostgreSQL 문법이고, BigQuery는 UNNEST(GENERATE_DATE_ARRAY(...))를 써요."),
("""-- 패턴 3. 연속 구간(gaps and islands): 3일 이상 연속으로 카드를 쓴 고객
WITH d AS (
  SELECT DISTINCT c.person_id, CAST(t.approved_at AS DATE) AS day
  FROM txns t JOIN cards c USING (card_id)
  WHERE t.txn_type = '승인'
), g AS (
  SELECT person_id, day,
         day - CAST(ROW_NUMBER() OVER (PARTITION BY person_id ORDER BY day) AS INTEGER) AS grp
  FROM d
)
SELECT person_id, MIN(day) AS start_day, COUNT(*) AS streak
FROM g
GROUP BY person_id, grp
HAVING COUNT(*) >= 3
ORDER BY streak DESC, person_id;""",
"날짜에서 '그 고객의 몇 번째 이용일인지'를 빼면, 연속된 날끼리는 같은 값(grp)이 나와요. 하루라도 끊기면 값이 바뀌어요. 이 값으로 묶으면 연속 구간 하나가 한 그룹이 돼요. 고객이 카드를 여러 장 가질 수 있어서 card_id가 아니라 person_id로 묶었어요. BigQuery에서는 DATE_SUB(day, INTERVAL rn DAY)로 써요."),
("""-- 패턴 4. NULL 함정: 같은 질문, 다른 답
SELECT
  COUNT(*)                                  AS all_complaints,
  COUNT(resolved_at)                        AS resolved_known,
  COUNT(*) FILTER (WHERE status != '처리완료') AS not_done,
  COUNT(satisfaction)                       AS rated,
  AVG(satisfaction)                         AS avg_sat
FROM complaints;""",
"COUNT(열)은 NULL을 세지 않고, AVG도 NULL을 빼고 평균을 내요. 만족도는 응답한 사람만의 평균이라 불만이 큰 사람 쪽으로 치우칠 수 있어요. 조건 != '처리완료'는 상태가 NULL인 행을 조용히 빼요. 답이 예상과 다르면 먼저 NULL이 어디에 몇 개 있는지 세어 봐요. 코딩 테스트의 '숨은 테스트 케이스'는 대부분 NULL·동점·빈 그룹이에요."),
]
