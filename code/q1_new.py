"""1권 실습 탭(CODE) K카드 버전. NEW[id] = {lang, note, steps}"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))


def S(code, ex, lang="python", note="", alt=None):
    d = {"code": code.strip("\n"), "ex": ex, "lang": lang, "note": note}
    if alt:
        d["alt"] = {"lang": alt[0], "code": alt[1].strip("\n")}
    return d


KFULL_SRC = open(os.path.join(HERE, "..", "kdata", "kdata.py"), encoding="utf-8").read()
KFULL = S(KFULL_SRC, "이 파일을 kdata.py로 저장해요. K카드(가상 카드사 DB)·카드 앱 로그·지역 카드소비 집계·정책금융 보증·거시지표·데이터랩·Steam 동접 로그를 모두 이 파일 하나가 만들어요. 시드가 같으면 누구나 같은 숫자를 얻어요. 맨 아래 check_kcard()가 심어 둔 성질이 들어갔는지 숫자로 보여 줘요.",
          note="0단계 · K-데이터 생성 코드 (kdata.py)")
LOAD = S('''
# kdata.py는 '데이터 카드' 절의 실습 탭 0단계에 있어요. 같은 폴더에 저장한 뒤:
import pandas as pd, numpy as np
from kdata import make_kcard
globals().update(make_kcard(seed=2026))   # customers, cards, merchants, txns, billing, complaints
# SQL로 연습하려면: import duckdb; duckdb.sql("SELECT COUNT(*) FROM txns").df()
''', "1권 실습은 모두 같은 가상 카드사 데이터 K카드로 돌아가요. SQL 단계는 DuckDB에서 표 이름(txns, billing …)을 그대로 쓰면 실행돼요.",
         note="0단계 · K카드 불러오기")
EV0 = S('''
# kdata.py는 '데이터 카드' 절의 실습 탭 0단계에 있어요.
import pandas as pd
from kdata import make_app_events
events = make_app_events(seed=2026)      # GA4·Firebase 내보내기 형식 가상 카드 앱 로그(2024-11 ~ 2025-01)
print(events.head())
''', "GA4·Firebase의 BigQuery 내보내기와 같은 모양의 가상 카드 앱 로그예요. BigQuery 문법 쿼리는 pandas 단계로 따라 하거나, DuckDB에서 날짜 분할 테이블 대신 events 표 하나로 바꿔 실행해요.",
        note="0단계 · 카드 앱 로그 만들기")
OK = 'ok = txns[(txns.txn_type == "승인") & ~txns.txn_id.isin(txns.orig_txn_id)]   # 취소되지 않은 승인'

NEW = {}

NEW["q1-kdata"] = {"lang": "python", "note": "kdata.py 하나로 1~8권의 모든 실습 데이터를 만들어요. pip install numpy pandas", "steps": [
    KFULL,
    S('''
from kdata import make_kcard, check_kcard
T = make_kcard(seed=2026)
print({k: v.shape for k, v in T.items()})
print(check_kcard(T))
''', "K카드 여섯 표의 크기와, 일부러 심어 둔 성질(카드 여러 장, 할부 청구, 취소, 결측·중복, 적재 중단)이 들어갔는지 숫자로 확인해요."),
    S('''
from kdata import make_card_region, make_guarantee, make_macro
for name, df in [("카드소비 집계", make_card_region()), ("정책금융 보증", make_guarantee()), ("거시지표", make_macro())]:
    print(name, df.shape, list(df.columns)[:8])
''', "2권부터 쓰는 데이터들이에요. 열 이름은 실제 공개 데이터(공공데이터포털·KOSIS·ECOS)의 응답 형식을 본떴어요. 진짜 데이터로 바꿀 때는 이 열 이름에 맞춰 이름만 바꾸면 같은 코드가 돌아가요."),
]}

NEW["q1-olist"] = {"lang": "python", "note": "준비: '데이터 카드' 절 실습 탭 0단계의 kdata.py를 같은 폴더에 저장해요.", "steps": [
    S('''
import pandas as pd
from kdata import make_kcard
T = make_kcard(seed=2026)
customers, cards, txns, billing = T["customers"], T["cards"], T["txns"], T["billing"]
print(customers.shape, cards.shape, txns.shape, billing.shape)
''', "표를 불러오고 행·열 수부터 찍어요. 사람(customers) < 카드(cards) < 거래(txns) < 청구(billing) 순으로 행이 많아지는 게 보이면 구조를 반쯤 이해한 거예요."),
    S('''
print(txns["txn_id"].is_unique)              # True: 거래 표는 거래 1건 = 1행
print(billing.duplicated(["txn_id"]).any())  # True: 할부 거래는 청구 행이 회차마다
''', "키가 유일한지 확인하는 게 첫 단계예요. txns는 txn_id가 유일하고, billing은 같은 txn_id가 여러 줄이에요. 이게 1:N 관계예요."),
    S('''
print(cards["card_id"].nunique(), cards["person_id"].nunique(), len(customers))   # 카드 수 > 사람 수
''', "한 사람이 카드를 여러 장 가질 수 있어서 card_id 수가 person_id 수보다 많아요. 고객 수·고객당 지표를 card_id로 세면 부풀어요."),
    S('''
ok = txns[(txns.txn_type == "승인") & ~txns.txn_id.isin(txns.orig_txn_id)]   # 취소되지 않은 승인
due = billing.groupby("txn_id").agg(billed=("bill_amount", "sum"), disc=("discount", "sum"))
chk = ok.set_index("txn_id")[["amount"]].join(due, how="inner")
off = (chk.amount - chk.disc - chk.billed).abs() > chk.amount * 0.01 + 10   # 할부 반올림 허용
print(len(chk), off.sum(), round(off.mean(), 3))
''', "승인 금액 − 할인 = 청구 합계인지 거래 단위로 대사해요. 테이블마다 grain이 달라서 billing을 거래 단위로 먼저 줄인 뒤 비교해요. 어긋난 비율과 이유를 적어 두는 게 목표예요."),
]}

NEW["q1-model"] = {"lang": "sql", "note": "", "steps": [
    S('''
-- 각 테이블의 grain(한 행이 무엇인지)을 숫자로 확인
SELECT COUNT(*) AS n_rows,
       COUNT(DISTINCT txn_id) AS n_txns
FROM billing;
''', "행 수가 거래 수보다 많으면 이 테이블의 grain은 '거래'가 아니라 '거래의 청구 1회차'예요. JOIN하기 전에 늘 이렇게 확인해요.", "sql",
      alt=("python", '''
# 각 표의 grain(한 행이 무엇인지)을 숫자로 확인
n_rows = len(billing)
n_txns = billing["txn_id"].nunique()
print(n_rows, n_txns)
''')),
    S('''
-- fact(사건)와 dimension(설명) 구분: 가맹점 설명은 가맹점당 1행이어야 한다
SELECT merchant_id, COUNT(*) AS n
FROM merchants
GROUP BY merchant_id
HAVING COUNT(*) > 1;
''', "dimension 테이블은 키당 1행이어야 해요. 결과가 비어 있으면 안전하게 붙일 수 있어요. 한 줄이라도 나오면 JOIN할 때 행이 불어나요.", "sql",
      alt=("python", '''
# dimension은 키당 1행이어야 한다: 비어 있으면 안전
n = merchants.groupby("merchant_id").size()
dup = n[n > 1]
print(len(dup))
''')),
]}

NEW["q1-git"] = {"lang": "bash", "note": "", "steps": [
    S('''
git init kcard-analysis && cd kcard-analysis
mkdir -p sql notebooks data
echo "data/" >> .gitignore     # 원본 데이터는 올리지 않는다
''', "분석 폴더를 저장소로 만들고 원본 데이터는 .gitignore로 빼요. 데이터 대신 '어디서 받았는지(또는 kdata.py 시드)'를 README에 적어요.", "bash"),
    S('''
git add sql/monthly_spend.sql README.md
git commit -m "월별 이용액 쿼리: 취소된 승인 제외 조건 추가"
''', "커밋 메시지에는 '무엇을 왜' 바꿨는지 써요. 나중에 '지난달 숫자가 왜 달라졌지?'에 이 기록이 답해요.", "bash"),
    S('''
git log --oneline -- sql/monthly_spend.sql
''', "파일 하나의 변경 이력만 볼 수 있어요. 보고서에 쓴 숫자가 어느 버전 쿼리로 나왔는지 추적할 때 써요.", "bash"),
]}

NEW["q1-select"] = {"lang": "sql", "note": "", "steps": [
    S('''
SELECT txn_id, card_id, amount, approved_at
FROM txns
WHERE txn_type = '승인';
''', "필요한 열만 고르고(SELECT *은 피해요), 승인 거래만 남겨요.", "sql",
      alt=("python", '''
cols = ["txn_id", "card_id", "amount", "approved_at"]
approved = txns.loc[txns["txn_type"] == "승인", cols]
''')),
    S('''
SELECT txn_id, card_id, amount, approved_at
FROM txns
WHERE txn_type = '승인'
  AND approved_at >= '2025-01-01'
  AND approved_at <  '2025-02-01'
ORDER BY approved_at
LIMIT 20;
''', "날짜 범위는 '이상 ~ 미만'으로 써요. BETWEEN '2025-01-01' AND '2025-01-31'은 1월 31일 0시 이후 거래를 빠뜨려요.", "sql",
      alt=("python", '''
approved = txns.loc[txns["txn_type"] == "승인", ["txn_id", "card_id", "amount", "approved_at"]]
ts = approved["approved_at"]
result = (approved[(ts >= "2025-01-01") & (ts < "2025-02-01")]
          .sort_values("approved_at")
          .head(20))
''')),
]}

NEW["q1-agg"] = {"lang": "sql", "note": "", "steps": [
    S('''
SELECT txn_type,
       COUNT(*)               AS n_rows,
       COUNT(DISTINCT txn_id) AS n_txns,
       SUM(amount)            AS amount
FROM txns
GROUP BY txn_type
ORDER BY n_txns DESC;
''', "유형별로 묶어 건수와 금액을 세요. 이 테이블은 거래당 1행이라 두 건수가 같아야 해요. 다르면 grain을 다시 확인해요. 취소 금액은 음수라 합치면 순이용액이 돼요.", "sql",
      alt=("python", '''
result = (txns.groupby("txn_type")
           .agg(n_rows=("txn_id", "size"), n_txns=("txn_id", "nunique"), amount=("amount", "sum"))
           .sort_values("n_txns", ascending=False)
           .reset_index())
''')),
    S('''
SELECT merchant_id, COUNT(*) AS n_txns, AVG(amount) AS avg_amount
FROM txns
WHERE txn_type = '승인' AND amount > 0   -- 행을 먼저 거른다 (WHERE)
GROUP BY merchant_id
HAVING COUNT(*) >= 30                    -- 집계 결과를 거른다 (HAVING)
ORDER BY n_txns DESC;
''', "WHERE는 묶기 전의 행을, HAVING은 묶은 뒤의 결과를 걸러요. '승인이 30건 이상인 가맹점'은 집계 후 조건이라 HAVING이에요.", "sql",
      alt=("python", '''
result = (txns[(txns["txn_type"] == "승인") & (txns["amount"] > 0)]        # 행을 먼저 거른다 (WHERE)
           .groupby("merchant_id")
           .agg(n_txns=("amount", "size"), avg_amount=("amount", "mean"))
           .query("n_txns >= 30")                                         # 집계 결과를 거른다 (HAVING)
           .sort_values("n_txns", ascending=False)
           .reset_index())
''')),
]}

NEW["q1-join"] = {"lang": "sql", "note": "", "steps": [
    S('''
-- 잘못된 예: 승인 금액을 청구 회차 수만큼 중복 합산
SELECT SUM(t.amount) AS spend
FROM txns t
JOIN billing b ON b.txn_id = t.txn_id;
''', "승인은 거래 단위, 청구는 거래의 회차 단위예요. 12개월 할부 거래는 승인 금액이 12번 더해져요. 이용액이 부풀어요.", "sql",
      alt=("python", '''
# 잘못된 예: 승인 금액을 청구 회차 수만큼 중복 합산
j = txns.merge(billing, on="txn_id")
spend = j["amount"].sum()
''')),
    S('''
-- 바른 예: 같은 grain으로 맞춘 뒤 붙인다
WITH bill AS (
  SELECT txn_id, SUM(bill_amount) AS billed, COUNT(*) AS n_bills
  FROM billing GROUP BY txn_id
)
SELECT SUM(t.amount) AS spend, SUM(bill.billed) AS billed, SUM(bill.n_bills) AS bills
FROM txns t JOIN bill USING (txn_id);
''', "청구를 먼저 거래 단위로 집계한 뒤 붙이면 1:1이 돼서 중복이 없어요. JOIN 전후 행 수를 찍어 보는 습관도 같이 들여요.", "sql",
      alt=("python", '''
# 바른 예: 같은 grain으로 맞춘 뒤 붙인다
bill = billing.groupby("txn_id", as_index=False).agg(billed=("bill_amount", "sum"), n_bills=("bill_seq", "size"))
j = txns.merge(bill, on="txn_id", validate="1:1")
spend, billed, bills = j["amount"].sum(), j["billed"].sum(), j["n_bills"].sum()
''')),
]}

NEW["q1-pandas"] = {"lang": "python", "note": "1년차부터 읽기만 하지 말고, 설명을 덮은 뒤 같은 코드를 직접 다시 써 봐요.", "steps": [
    S('''
approved = txns[txns["txn_type"] == "승인"]
''', "SQL의 WHERE예요. 대괄호 안의 조건이 True인 행만 남아요."),
    S('''
monthly = (approved
           .assign(month=approved["approved_at"].dt.to_period("M"))
           .groupby("month")["card_id"].nunique())
''', "assign으로 '월' 열을 만들고, 월별로 묶어 이용한 카드 수를 세요. SQL의 GROUP BY + COUNT(DISTINCT)와 같아요."),
    S('''
df = approved.merge(billing, on="txn_id", how="left", validate="one_to_many")
print(len(approved), len(df))
''', "merge는 JOIN이에요. validate로 관계를 선언하면 예상과 다를 때 오류를 내 줘요. 붙인 뒤 행 수가 늘어난 걸 꼭 확인해요(할부 회차만큼)."),
]}

NEW["q1-quality"] = {"lang": "python", "note": "", "steps": [
    S('''
print(complaints.isna().mean().sort_values(ascending=False).head())
''', "열마다 결측 비율을 봐요. 만족도 결측은 '설문에 답하지 않음', 완료일 결측은 '아직 처리 중'일 수 있어요. 결측의 이유를 먼저 생각해요."),
    S('''
print(complaints.duplicated("complaint_id").sum())
print((txns["amount"] == 0).sum())
print(((complaints.status == "처리완료") & complaints.resolved_at.isna()).sum())
''', "키 중복, 말이 안 되는 값(0원 승인), 상태와 날짜가 모순인 행(처리완료인데 완료일 없음)을 세요. 0이 아니면 원인을 적어 두고 처리 방법을 정해요."),
    S('''
daily = txns.set_index("approved_at").resample("D")["txn_id"].count()
print(daily[daily == 0].index.min(), (daily == 0).sum())
''', "하루 단위로 세서 0건인 날을 찾아요. 수집 누락인지 실제로 거래가 없던 날인지 구분해야 추세를 믿을 수 있어요. K카드는 2025년 9월부터 적재가 끊겨요."),
]}

NEW["q1-center"] = {"lang": "python", "note": "", "steps": [
    S(OK + '''
amt = ok["amount"]
print(amt.mean(), amt.median())
''', "취소되지 않은 승인 한 건의 금액으로 평균과 중앙값을 비교해요. 평균이 중앙값보다 훨씬 크면 오른쪽 꼬리가 긴 분포예요."),
    S('''
top1 = amt.quantile(0.99)
print(amt[amt < top1].mean(), amt[amt >= top1].sum() / amt.sum())
''', "상위 1%를 빼고 평균을 다시 내 봐요. 평균이 크게 변하면 극단값 몇 개가 평균을 끌고 있다는 증거예요. 상위 1%가 이용액에서 차지하는 비중도 같이 봐요."),
]}

NEW["q1-spread"] = {"lang": "python", "note": "", "steps": [
    S(OK + '''
amt = ok["amount"]
q1, q3 = amt.quantile([0.25, 0.75])
print("표준편차", round(amt.std()), "IQR", q3 - q1)
''', "표준편차는 모든 값을 쓰고, IQR은 가운데 50%만 써요. 극단값이 많으면 표준편차가 훨씬 커져요."),
    S('''
done = complaints[(complaints.status == "처리완료") & (complaints.resolved_at >= complaints.received_at)]
days = (done.resolved_at - done.received_at).dt.total_seconds() / 86400
by_type = days.groupby(done.complaint_type).agg(["mean", "std", "count"]).round(1)
print(by_type.sort_values("std", ascending=False))
''', "민원 유형별로 처리일수의 평균과 표준편차를 같이 봐요. 평균이 비슷해도 변동이 큰 유형(부정사용)은 '평균 며칠'이라는 안내가 자주 빗나가요."),
]}

NEW["q1-dist"] = {"lang": "python", "note": "", "steps": [
    S(OK + '''
import numpy as np, matplotlib.pyplot as plt
amt = ok["amount"]
fig, ax = plt.subplots(1, 2, figsize=(10, 3.5))
ax[0].hist(amt, bins=60)
ax[1].hist(np.log10(amt[amt > 0]), bins=60)
ax[0].set_title("승인 금액(원)"); ax[1].set_title("log10(승인 금액)")
''', "원래 척도에서는 막대가 왼쪽에 몰려 보이지 않아요. 로그를 취하면 모양이 드러나요."),
    S('''
groups = ["오프라인", "간편결제", "온라인"]
plt.figure(); plt.boxplot([ok.loc[(ok.channel == g) & (ok.amount > 0), "amount"] for g in groups])
plt.xticks([1, 2, 3], groups); plt.yscale("log")   # 버전에 상관없이 축 이름 붙이기
''', "그룹 비교는 박스플롯이 좋아요. 요약 숫자 하나보다 결제 채널별 분포 전체를 한눈에 비교할 수 있어요."),
]}

NEW["q1-outlier"] = {"lang": "python", "note": "", "steps": [
    S(OK + '''
x = ok.set_index("txn_id")["amount"]
z = (x - x.mean()) / x.std()
print((z.abs() > 3).sum())
''', "Z-score는 평균·표준편차 기준이라, 극단값이 있으면 기준 자체가 커져서 이상치를 덜 잡아요."),
    S('''
q1, q3 = x.quantile([0.25, 0.75]); iqr = q3 - q1
print(((x < q1 - 1.5*iqr) | (x > q3 + 1.5*iqr)).sum())
''', "IQR 규칙은 사분위수 기준이라 극단값에 덜 흔들려요. 오른쪽 꼬리가 긴 카드 금액에서는 정상 거래(할부 가전, 학원비)도 많이 걸려요."),
    S('''
med = x.median(); mad = (x - med).abs().median()
mz = 0.6745 * (x - med) / mad
suspects = x[mz.abs() > 3.5]
print(len(suspects), suspects.sort_values().tail().to_dict())
''', "수정 Z-score는 중앙값과 MAD를 써서 가장 견고해요. 걸린 거래는 지우지 말고 업종·할부 여부를 열어 원인을 확인해요. 이상치 탐지는 '삭제 목록'이 아니라 '확인 목록'이에요."),
]}

NEW["q1-corr"] = {"lang": "python", "note": "", "steps": [
    S('''
d = complaints[complaints.satisfaction.notna() & (complaints.resolved_at >= complaints.received_at)]
d = d.assign(days=(d.resolved_at - d.received_at).dt.total_seconds() / 86400)[["days", "satisfaction"]]
print(len(d), d.corr(method="pearson").iloc[0, 1], d.corr(method="spearman").iloc[0, 1])
''', "피어슨은 직선 관계, 스피어만은 순위 관계를 재요. 둘이 크게 다르면 극단값이나 곡선 관계를 의심해요. 만족도는 설문에 답한 민원만 있어요(응답 편향)."),
    S('''
import matplotlib.pyplot as plt
plt.scatter(d["days"], d["satisfaction"] + np.random.default_rng(0).uniform(-.2, .2, len(d)), s=3, alpha=0.3)
plt.xlabel("처리일수"); plt.ylabel("만족도(1~5, 겹침 방지로 살짝 흩뜨림)")
''', "상관계수를 믿기 전에 산점도를 꼭 그려요. 만족도처럼 값이 5개뿐인 변수는 점이 겹치니 살짝 흩뜨려(jitter) 그려요."),
]}

NEW["q1-cte"] = {"lang": "sql", "note": "", "steps": [
    S('''
WITH bill AS (
  SELECT txn_id, SUM(bill_amount) AS billed
  FROM billing
  GROUP BY txn_id
),
monthly AS (
  SELECT DATE_TRUNC('month', t.approved_at) AS month,
         COUNT(*) AS n_txns, SUM(b.billed) AS billed
  FROM txns t JOIN bill b USING (txn_id)
  WHERE t.txn_type = '승인'
  GROUP BY 1
)
SELECT * FROM monthly ORDER BY month;
''', "CTE는 쿼리에 이름 붙은 중간 단계를 만들어요. 1단계는 거래별 청구 합계, 2단계는 월별 집계예요. 단계마다 따로 SELECT해 보며 검증할 수 있어요.", "sql",
      alt=("python", '''
bill = billing.groupby("txn_id", as_index=False).agg(billed=("bill_amount", "sum"))
d = txns[txns["txn_type"] == "승인"].merge(bill, on="txn_id")
monthly = (d.assign(month=d["approved_at"].dt.to_period("M").dt.to_timestamp())
            .groupby("month").agg(n_txns=("txn_id", "size"), billed=("billed", "sum")))
''')),
    S('''
WITH bill AS (SELECT txn_id, SUM(bill_amount) AS billed FROM billing GROUP BY txn_id),
monthly AS (
  SELECT DATE_TRUNC('month', t.approved_at) AS month, COUNT(*) AS n_txns, SUM(b.billed) AS billed
  FROM txns t JOIN bill b USING (txn_id)
  WHERE t.txn_type = '승인'
  GROUP BY 1
)
SELECT month, n_txns, billed, billed / n_txns AS avg_ticket
FROM monthly
ORDER BY month;
''', "마지막 SELECT는 짧고 읽기 쉬워져요. 건당 금액처럼 비율 지표는 집계가 끝난 뒤에 나눠요.", "sql",
      alt=("python", '''
result = monthly.assign(avg_ticket=monthly["billed"] / monthly["n_txns"]).sort_index().reset_index()
''')),
]}

NEW["q1-bq"] = {"lang": "sql", "note": "", "steps": [
    S('''
-- 실행 전: BigQuery 화면 오른쪽 위의 '처리될 데이터 양'을 먼저 확인
SELECT event_name, COUNT(*) AS n
FROM `kcard-app.analytics_123456789.events_*`
WHERE _TABLE_SUFFIX BETWEEN '20241201' AND '20241207'
GROUP BY event_name
ORDER BY n DESC;
''', "테이블 이름 끝의 *과 _TABLE_SUFFIX로 날짜 샤드 7개만 읽어요. 기간을 좁히면 스캔 비용이 그만큼 줄어요. (kcard-app은 가상 프로젝트라, 실행은 pandas 단계로 따라 해요.)", "sql",
      alt=("python", '''
# events: 날짜별 파일 중 필요한 7일치만 읽어 합친 DataFrame
week = events[(events["event_date"] >= "2024-12-01") & (events["event_date"] <= "2024-12-07")]
result = week.groupby("event_name").size().rename("n").sort_values(ascending=False).reset_index()
''')),
    S('''
-- 필요한 열만: SELECT * 는 모든 열을 스캔해서 비용이 커진다
SELECT user_pseudo_id, event_timestamp
FROM `kcard-app.analytics_123456789.events_20241201`
LIMIT 10;
''', "BigQuery는 열 단위로 저장해서 '고른 열'만큼 과금돼요. LIMIT은 스캔량을 줄이지 않는다는 점도 기억해요.", "sql",
      alt=("python", '''
# 파일에서 필요한 열만 읽기: pandas도 열 단위 파일(Parquet)이면 columns로 고른 만큼만 읽어요
# events = pd.read_parquet("events_20241201.parquet", columns=["user_pseudo_id", "event_timestamp"])
result = events[["user_pseudo_id", "event_timestamp"]].head(10)
''')),
]}

NEW["q1-event"] = {"lang": "sql", "note": "", "steps": [
    S('''
SELECT user_pseudo_id,
       (SELECT value.int_value FROM UNNEST(event_params)
         WHERE key = 'ga_session_id') AS session_id,
       event_name,
       TIMESTAMP_MICROS(event_timestamp) AS ts
FROM `kcard-app.analytics_123456789.events_20241201`
''', "GA4·Firebase 내보내기는 이벤트 속성이 event_params 배열에 들어 있어요. UNNEST로 펼쳐 ga_session_id를 꺼내요. 사용자 + 세션 ID가 세션의 키예요.", "sql",
      alt=("python", '''
def param(params, key, kind="int_value"):                  # UNNEST(event_params) + WHERE key = …
    return next((p["value"][kind] for p in params if p["key"] == key), None)
ev = pd.DataFrame({
    "user_pseudo_id": events["user_pseudo_id"],
    "session_id": events["event_params"].map(lambda ps: param(ps, "ga_session_id")),
    "event_name": events["event_name"],
    "event_timestamp": events["event_timestamp"],
    "ts": pd.to_datetime(events["event_timestamp"], unit="us"),
})
''')),
    S('''
SELECT user_pseudo_id,
       (SELECT value.int_value FROM UNNEST(event_params) WHERE key = 'ga_session_id') AS session_id,
       event_name,
       TIMESTAMP_MICROS(event_timestamp) AS ts
FROM `kcard-app.analytics_123456789.events_20241201`
QUALIFY ROW_NUMBER() OVER (PARTITION BY user_pseudo_id ORDER BY event_timestamp) <= 5;
''', "사용자마다 첫 5개 이벤트만 남겨 흐름을 눈으로 확인해요. QUALIFY는 윈도우 함수 결과로 거르는 BigQuery 문법이에요.", "sql",
      alt=("python", '''
# QUALIFY ROW_NUMBER() … <= 5 → 사용자별로 시각순 정렬 후 앞의 5개
result = ev.sort_values(["user_pseudo_id", "event_timestamp"]).groupby("user_pseudo_id").head(5)
''')),
]}

NEW["q1-bias"] = {"lang": "python", "note": "", "steps": [
    S('''
import numpy as np
rng = np.random.default_rng(0)
skill = rng.normal(0, 1, 5000)
week1 = skill + rng.normal(0, 1, 5000)
week2 = skill + rng.normal(0, 1, 5000)
''', "영업점 5000곳의 '진짜 실력'에 매주 운(잡음)이 더해진 신규 발급 실적을 만들어요. 실력은 두 주 동안 그대로예요."),
    S('''
worst = week1 < np.quantile(week1, 0.1)
print(week1[worst].mean(), week2[worst].mean())
''', "1주차 하위 10% 영업점만 골라 2주차를 보면, 아무 조치를 안 해도 좋아져요. 운이 나빴던 영업점이 평균으로 돌아온 거예요. 이걸 '현장 코칭 효과'로 읽으면 안 돼요."),
]}

NEW["q1-window"] = {"lang": "sql", "note": "", "steps": [
    S('''
SELECT c.person_id, t.txn_id, t.approved_at,
       ROW_NUMBER() OVER (PARTITION BY c.person_id
                          ORDER BY t.approved_at) AS nth_txn
FROM txns t JOIN cards c USING (card_id)
WHERE t.txn_type = '승인';
''', "행을 줄이지 않고 사람별로 몇 번째 결제인지 번호를 붙여요. GROUP BY와 달리 원래 행이 그대로 남아요. 카드가 아니라 사람(person_id)으로 나눈 점을 확인해요.", "sql",
      alt=("python", '''
o = txns[txns["txn_type"] == "승인"].merge(cards[["card_id", "person_id"]], on="card_id")
o = o.sort_values(["person_id", "approved_at"])
o["nth_txn"] = o.groupby("person_id").cumcount() + 1       # 행은 그대로, 번호만 붙임
result = o[["person_id", "txn_id", "approved_at", "nth_txn"]]
''')),
    S('''
WITH monthly AS (
  SELECT DATE_TRUNC('month', approved_at) AS month, SUM(amount) AS net_spend
  FROM txns
  WHERE approved_at < '2025-09-01'          -- 적재가 끊긴 달은 뺀다
  GROUP BY 1
)
SELECT month, net_spend,
       net_spend - LAG(net_spend) OVER (ORDER BY month) AS mom_diff,
       AVG(net_spend) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS ma3
FROM monthly
ORDER BY month;
''', "LAG는 이전 행 값을 가져와 전월 대비 차이를 계산해요. ROWS BETWEEN으로 3개월 이동평균을 만들어요. 취소는 음수 금액이라 그대로 더하면 순이용액이에요.", "sql",
      alt=("python", '''
m = (txns[txns["approved_at"] < "2025-09-01"]
     .groupby(txns["approved_at"].dt.to_period("M"))["amount"].sum().rename("net_spend").to_frame())
m["mom_diff"] = m["net_spend"] - m["net_spend"].shift(1)                 # LAG
m["ma3"] = m["net_spend"].rolling(3, min_periods=1).mean()               # ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
result = m
''')),
]}

NEW["q1-metric"] = {"lang": "python", "note": "", "steps": [
    S(OK + '''
m = (ok.merge(cards[["card_id", "person_id"]], on="card_id")
       .assign(month=lambda d: d["approved_at"].dt.to_period("M"))
       .query("month < '2025-09'")
       .groupby("month")
       .agg(spend=("amount", "sum"), users=("person_id", "nunique"), n=("txn_id", "size")))
''', "이용액 = 이용 고객 수 × 고객당 이용 건수 × 건당 금액으로 쪼개기 위해 세 재료를 월별로 모아요. 고객은 카드가 아니라 사람(person_id)으로 세요."),
    S('''
m["txn_per_user"] = m["n"] / m["users"]
m["ticket"] = m["spend"] / m["n"]
print(m[["spend", "users", "txn_per_user", "ticket"]].pct_change().tail(3).round(3))
''', "각 요소의 전월 대비 변화율을 보면 이용액 변화가 '쓰는 사람이 줄어서'인지 '덜 자주 써서'인지 '건당 적게 써서'인지 보여요. 이게 지표 트리예요."),
]}

NEW["q1-unit"] = {"lang": "python", "note": "", "steps": [
    S('''
spend_year = 4_800_000   # 카드 1장의 연 이용액 (원)
net_rate = 0.008         # 이용액 대비 순수익률 (가맹점 수수료 − 포인트·마케팅 비용)
years = 3.0              # 평균 유지 연수
cac = 100_000            # 카드 1장 발급 비용 (모집 수당 + 발급비)
''', "단위경제 계산의 재료예요. 실제로는 이 값들을 데이터(발급 코호트의 이용액·해지율)에서 계산하고, 가정은 따로 표시해요."),
    S('''
ltv = spend_year * net_rate * years
print(f"LTV {ltv:,.0f}원, LTV/CAC {ltv / cac:.2f}")
''', "카드 한 장이 남기는 이익(LTV)을 발급 비용(CAC)과 비교해요. 비율이 1보다 작으면 카드를 발급할수록 손해예요."),
    S('''
for y in [1.5, 3.0, 4.5]:
    print(y, round(spend_year * net_rate * y / cac, 2))
''', "가장 불확실한 가정(유지 연수)을 바꿔 가며 결과가 얼마나 흔들리는지 봐요. 결론이 뒤집히는 범위를 보고서에 적어요. 휴면 카드가 많으면 유지 연수보다 '실제로 쓰는 기간'이 짧다는 점도 함께 봐요."),
]}

NEW["q1-funnel"] = {"lang": "sql", "note": "", "steps": [
    S('''
WITH ev AS (
  SELECT user_pseudo_id, event_name
  FROM `kcard-app.analytics_123456789.events_*`
  WHERE _TABLE_SUFFIX BETWEEN '20241201' AND '20241231'
    AND event_name IN ('card_detail_view', 'apply_start', 'identity_verify', 'apply_submit')
)
SELECT * FROM ev;
''', "퍼널 단계(카드 상세 조회 → 신청 시작 → 본인 인증 → 신청 완료)에 해당하는 이벤트만 한 달치 골라요.", "sql",
      alt=("python", '''
steps = ["card_detail_view", "apply_start", "identity_verify", "apply_submit"]
ev = events.loc[(events["event_date"] >= "2024-12-01") & (events["event_date"] <= "2024-12-31")
                & events["event_name"].isin(steps), ["user_pseudo_id", "event_name"]]
''')),
    S('''
WITH ev AS (
  SELECT user_pseudo_id, event_name
  FROM `kcard-app.analytics_123456789.events_*`
  WHERE _TABLE_SUFFIX BETWEEN '20241201' AND '20241231'
)
SELECT COUNT(DISTINCT IF(event_name = 'card_detail_view', user_pseudo_id, NULL)) AS s1_detail,
       COUNT(DISTINCT IF(event_name = 'apply_start', user_pseudo_id, NULL))      AS s2_start,
       COUNT(DISTINCT IF(event_name = 'identity_verify', user_pseudo_id, NULL))  AS s3_verify,
       COUNT(DISTINCT IF(event_name = 'apply_submit', user_pseudo_id, NULL))     AS s4_submit
FROM ev;
''', "단계별로 '그 이벤트를 한 사용자 수'를 세요. 단, 이건 순서를 따지지 않은 단순 퍼널이에요. 엄격한 퍼널은 사용자별로 단계 시각을 비교해요.", "sql",
      alt=("python", '''
users_per_step = ev.groupby("event_name")["user_pseudo_id"].nunique().reindex(steps, fill_value=0)
print(users_per_step)   # 순서를 따지지 않은 단순 퍼널
''')),
]}

NEW["q1-cohort"] = {"lang": "python", "note": "", "steps": [
    S(OK + '''
new = cards[cards["issue_date"] >= "2023-09-01"].assign(cohort=lambda d: d["issue_date"].dt.to_period("M"))
d = ok.merge(new[["card_id", "cohort"]], on="card_id")
d["month"] = d["approved_at"].dt.to_period("M")
d["age"] = (d["month"] - d["cohort"]).apply(lambda x: x.n)
print((d["age"] < 0).sum(), "건은 발급 월보다 앞선 결제")   # 품질 문제: 따로 보고하고 뺀다
d = d[d["age"] >= 0]
''', "기간 안에 새로 발급된 카드마다 발급 월(코호트)을 붙이고, 각 결제가 발급 후 몇 개월째인지(age) 계산해요. age가 음수인 결제(발급 전에 결제됨)는 있을 수 없는 값이라 건수를 보고하고 빼요. K카드에서는 2024년 11월 세일 주간 적재분에 몰려 있어요."),
    S('''
size = new.groupby("cohort")["card_id"].nunique()
active = d.pivot_table(index="cohort", columns="age", values="card_id", aggfunc="nunique")
retention = active.div(size, axis=0)
print(retention.iloc[:6, :6].round(3))
''', "코호트 × 경과 개월 표를 만들고 발급 카드 수로 나누면 이용 유지율 표가 돼요. 분모가 '첫 달에 쓴 카드'가 아니라 '발급한 카드 전체'라 휴면 카드까지 반영돼요. 분모를 무엇으로 했는지 표 제목에 적어요."),
]}

# ─────────────── 실습 과제(review·sqlreview·gate·crit·dash)는 q1_tasks.py에서
from q1_tasks import TASKS  # noqa: E402
NEW.update(TASKS)

if __name__ == "__main__":
    json.dump({"NEW": NEW, "LOAD": LOAD, "EV0": EV0}, open(os.path.join(HERE, "q1_new.json"), "w"), ensure_ascii=False, indent=0)
    print(len(NEW), "entries")
