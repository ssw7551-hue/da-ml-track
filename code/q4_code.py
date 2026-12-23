"""4권 실습 탭 코드: TLC·Online Retail·Olist·Bike·Kaggle 신용 → K1 카드소비 집계, K카드, K2 보증."""
KD = "# kdata.py는 1권 '데이터 카드' 절 실습 탭 0단계에 있어요"
KC = '''import pandas as pd, numpy as np
from kdata import make_kcard                          ''' + KD + '''
T = make_kcard(seed=2026)                             # K카드: 고객·카드·가맹점·거래·청구·민원 (교육용 가상)
tx, cards = T["txns"], T["cards"]
ok = tx[(tx.txn_type == "승인") & ~tx.txn_id.isin(tx.orig_txn_id) & (tx.approved_at < "2025-08-31")]   # 취소 안 된 승인, 적재 중단 전
ok = ok.merge(cards[["card_id", "person_id"]], on="card_id")'''
G12 = '''import numpy as np, pandas as pd
from kdata import make_guarantee                      ''' + KD + '''
g = make_guarantee(seed=2026)                         # K2 정책금융 보증 (교육용 가상)
g = g[g.보증일자 < "2024-01-01"].copy()                # 보증 후 12개월을 다 지켜본 건만
g["bad"] = ((g.사고여부 == 1) & ((g.사고일자 - g.보증일자).dt.days <= 365)).astype(int)   # 12개월 안 사고 = 나쁨'''

NEW = {}
NEW["q4-did"] = ("K1 카드소비 집계(공공데이터포털 지역·업종별 카드 이용 집계 형식의 교육용 가상 데이터)를 써요. 2023년 7월부터 강원·전북·전남·경북 음식·유통 업종에 '지역화폐 할인 확대'가 있었다고 가정한 가상 정책이에요(실제 정책 아님).", [
 ('''import pandas as pd, numpy as np
import statsmodels.formula.api as smf
from kdata import make_card_region                    ''' + KD + '''
R = make_card_region(seed=2026)
R = R[(R.기준년월 >= "202201") & (R.기준년월 <= "202412")].assign(tind=lambda d: d.업종대분류.isin(["음식", "유통"]).astype(int))
x = R.groupby(["시도명", "tind", "기준년월"], as_index=False).이용금액.sum().rename(columns={"시도명": "sido", "이용금액": "amt"})
x["treated"] = x.sido.isin(["강원", "전북", "전남", "경북"]).astype(int)
x["post"] = (x.기준년월 >= "202307").astype(int)
print(x.groupby(["treated", "post"]).amt.sum().unstack().round(-6))''',
  "필요한 단위(시도 × 정책 업종 여부 × 월)로 먼저 모아요. 처리군은 정책 시행 4개 도, 사후는 2023년 7월부터예요. 집계 표로 네 칸(처리·대조 × 전·후)을 먼저 눈으로 봐요."),
 ('''w = x[x.tind == 1]
m = smf.ols("np.log(amt) ~ treated * post + C(sido) + C(기준년월)", w).fit(cov_type="cluster", cov_kwds={"groups": w.sido})
print(m.params["treated:post"].round(4), m.conf_int().loc["treated:post"].round(4).tolist())''',
  "정책 업종만으로 지역끼리 이중차분을 해요. 시도·월 고정효과를 넣고, 같은 시도의 월별 값끼리 오차가 묶여 있으니 시도 단위 군집 표준오차를 써요. 심어 둔 효과는 +6%인데 이 추정값은 그보다 작을 거예요. 이유는 다음 단계에서 찾아요."),
 ('''pre = w[w.post == 0].assign(t=lambda d: pd.PeriodIndex(d.기준년월, freq="M").astype(int))
print(pre.groupby("sido").apply(lambda d: np.polyfit(d.t, np.log(d.amt), 1)[0] * 12).sort_values().round(3))
m3 = smf.ols("np.log(amt) ~ treated:tind:post + C(sido):C(tind) + C(sido):C(기준년월) + C(tind):C(기준년월)", x).fit(cov_type="cluster", cov_kwds={"groups": x.sido})
print(m3.params["treated:tind:post"].round(4), m3.conf_int().loc["treated:tind:post"].round(4).tolist())''',
  "사전 기간의 시도별 추세가 서로 다르면(평행추세 위반) 지역 DiD가 흔들려요. 같은 시도 안의 비정책 업종을 또 하나의 대조군으로 쓰는 삼중차분은 시도마다 다른 추세를 지워 줘요. 이번엔 심어 둔 +6%(로그 약 0.058)에 가까워져야 해요. 진짜 데이터로 바꾸려면 공공데이터포털의 지역·업종별 카드 이용 집계를 같은 열 이름으로 맞춰 넣어요(1권 데이터 카드)."),
])
NEW["q4-rfm"] = ("K카드 거래(교육용 가상)로 고객별 RFM을 만들어요. 기준일은 적재 중단 전날인 2025-08-31이에요.", [
 (KC + '''
print(len(ok), ok.person_id.nunique(), ok.approved_at.min().date(), ok.approved_at.max().date())''',
  "취소된 승인과 적재가 멈춘 뒤의 거래를 빼고 '실제로 쓴 거래'만 남겨요. 카드가 아니라 사람(person_id) 단위로 묶을 수 있게 카드 표를 붙여요."),
 ('''snap = pd.Timestamp("2025-08-31")
rfm = ok.groupby("person_id").agg(R=("approved_at", lambda d: (snap - d.max()).days),
                                  F=("txn_id", "size"), M=("amount", "sum"))
for col, asc in [("R", False), ("F", True), ("M", True)]:
    rfm[col + "s"] = pd.qcut(rfm[col].rank(method="first", ascending=asc), 5, labels=[1, 2, 3, 4, 5]).astype(int)
print(rfm.describe().round(0))''',
  "최근성(R)은 작을수록 좋으니 순서를 뒤집어 점수를 매겨요. 각 축을 5분위 점수로 만들어요. F에 같은 값이 많으면 qcut이 실패하니 rank로 순서를 먼저 매겨요."),
 ('''rfm["seg"] = np.select([(rfm.Rs >= 4) & (rfm.Fs >= 4), (rfm.Rs <= 2) & (rfm.Fs >= 4), rfm.Rs <= 2],
                       ["핵심 고객", "이탈 위험 단골", "휴면"], "일반")
print(rfm.groupby("seg").agg(n=("M", "size"), amount=("M", "sum")))''',
  "점수 조합으로 세그먼트를 정하고, 세그먼트별 고객 수와 이용금액을 봐요. '이탈 위험 단골'(예전엔 자주 썼는데 최근엔 안 쓰는 고객)이 바로 CRM 액션 대상이에요. 생성 데이터라 비율 자체를 실제 카드 시장 숫자로 읽지는 않아요."),
])
NEW["q4-text"] = ("K카드 민원에는 본문이 없어서, 민원 유형별로 가상 메모를 붙여 연습해요. 진짜 상담 메모는 개인정보가 섞여 있어 사내에서만, 가명처리 뒤에 다뤄요(1권 개인정보 절).", [
 ('''import pandas as pd, numpy as np
from sklearn.linear_model import LogisticRegression
from kdata import make_kcard                          ''' + KD + '''
q = make_kcard(seed=2026)["complaints"].dropna(subset=["satisfaction"]).drop_duplicates("complaint_id")
r = np.random.default_rng(3)
good = ["바로 처리됐어요", "안내 친절해요", "포인트 바로 들어왔어요", "앱에서 쉽게 됐어요", "설명 잘 들었어요"]
bad = ["처리 너무 늦어요", "상담 연결 안 돼요", "결제 두 번 됐어요", "답변 다시 없어요", "환불 아직 안 됐어요"]
q["neg"] = (q.satisfaction <= 2).astype(int)
q["memo"] = [" ".join(r.choice(bad if (n and r.random() < 0.8) or (not n and r.random() < 0.15) else good, 2)) for n in q.neg]
print(q.neg.mean().round(3)); print(q[["complaint_type", "satisfaction", "memo"]].head())''',
  "만족도 1~2점을 불만족(neg=1)으로 라벨링해요. 메모는 불만족이면 불만 문장이 나올 확률이 높게, 아니면 낮게 섞어 만들어요. 진짜 메모처럼 라벨과 글이 100% 맞지 않게 일부러 잡음을 넣었어요."),
 ('''from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import cross_val_score
pipe = make_pipeline(TfidfVectorizer(min_df=5, ngram_range=(1, 2), token_pattern=r"\\S+"),
                     LogisticRegression(max_iter=2000))
print(cross_val_score(pipe, q.memo, q.neg, cv=5, scoring="roc_auc").mean().round(3))''',
  "TF-IDF는 단어(와 두 단어 묶음)를 '이 문서에서 얼마나 특별한가'로 숫자화해요. 한국어는 띄어쓰기 단위로 자르면 조사가 붙은 채 남으니, 실제 메모에서는 형태소 분석기나 글자 n-그램을 함께 비교해요."),
 ('''pipe.fit(q.memo, q.neg)
vocab = pipe[0].get_feature_names_out(); coef = pipe[-1].coef_[0]
print("불만족 쪽:", list(vocab[np.argsort(coef)[-8:]])); print("만족 쪽:", list(vocab[np.argsort(coef)[:8]]))''',
  "불만족 쪽 계수가 큰 단어를 보면 '너무 늦어요'(처리 지연), '안 돼요'(연결 불가) 같은 주제가 보여요. 숫자가 아니라 단어로 결과를 설명할 수 있어요. 생성 문장이라 결과가 깔끔하게 나오는 거예요. 실제 메모는 훨씬 지저분해요."),
])
NEW["q4-spark"] = ("준비: pip install pyspark pyarrow (로컬 모드로 연습). K카드 거래를 parquet로 저장해 Spark로 읽어요.", [
 (KC.replace("ok = ok.merge", "ok = ok.merge") + '''
ok.merge(T["merchants"], on="merchant_id").to_parquet("data/kcard_txns.parquet", index=False)''',
  "pandas로 만든 표를 parquet 파일로 저장해요. 실제로는 이 자리에 사내 데이터 레이크의 거래 테이블이 있어요. 연습용이라 행 수가 적어서 Spark가 오히려 느려요. 사용법을 익히는 게 목적이에요."),
 ('''from pyspark.sql import SparkSession, functions as F
spark = SparkSession.builder.master("local[*]").appName("kcard").getOrCreate()
t = spark.read.parquet("data/kcard_txns.parquet")''',
  "여기까지는 실제 계산이 일어나지 않아요(지연 실행). Spark는 계획만 세워 둬요."),
 ('''out = (t.filter(F.col("amount") > 0)
        .groupBy("sido", "industry_l")
        .agg(F.count("*").alias("n"), F.avg("amount").alias("avg_amt"))
        .orderBy(F.desc("n")))
out.explain()
out.show(10)''',
  "groupBy는 같은 키를 한 곳에 모으는 셔플을 일으켜요. explain()으로 실행 계획에 Exchange(셔플)가 어디 생기는지 보고, show()를 부를 때 비로소 계산이 시작돼요."),
])
EDIT = [
 ("q4-dbt", "-- models/staging/stg_orders.sql\nselect\n    order_id,\n    customer_id,\n    order_status,\n    cast(order_purchase_timestamp as timestamp) as purchased_at\nfrom {{ source('olist', 'orders') }}\nwhere order_status != 'unavailable'",
  "-- models/staging/stg_complaints.sql\nselect\n    complaint_id,\n    card_id,\n    complaint_type,\n    status,\n    cast(received_at as timestamp) as received_at,\n    cast(resolved_at as timestamp) as resolved_at\nfrom {{ source('kcard', 'complaints') }}\nwhere card_id is not null"),
 ("q4-dbt", "  - name: stg_orders\n    columns:\n      - name: order_id\n        tests: [unique, not_null]\n      - name: order_status\n        tests:\n          - accepted_values:\n              values: ['delivered', 'shipped', 'canceled', 'invoiced', 'processing', 'created', 'approved']",
  "  - name: stg_complaints\n    columns:\n      - name: complaint_id\n        tests: [unique, not_null]\n      - name: status\n        tests:\n          - accepted_values:\n              values: ['처리완료', '처리중']"),
 ("q4-dbt", "1년차 '데이터 품질 점검'을 코드로 고정하는 거예요.", "1년차 '데이터 품질 점검'을 코드로 고정하는 거예요. K카드 민원 원천에는 complaint_id 중복 30건이 심어져 있어서(1권 데이터 카드) unique 테스트가 실패해요. 그게 정상이에요. 실패를 보고 staging에서 중복 처리 규칙을 정해요."),
]
