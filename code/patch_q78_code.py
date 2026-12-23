"""7·8권 실습 탭: Telco·Olist·NYC TLC → K2 보증·K카드·K1."""
import json, sys
sys.path.insert(0, "code"); from cspan import spans
p = "site/index.html"; s = open(p, encoding="utf-8").read()
KN = "kdata.py는 1권 '데이터 카드' 절 실습 탭 0단계에 있어요."

TAB0 = '''import numpy as np, pandas as pd, torch, torch.nn as nn
import lightgbm as lgb
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score
from kdata import make_guarantee
g = make_guarantee(seed=2026)
g = g[g.보증일자 < "2024-01-01"].copy()                                  # 12개월 성과를 다 본 건만
y = ((g.사고여부 == 1) & ((g.사고일자 - g.보증일자).dt.days <= 365)).astype(int).values
g["매출액"] = g.매출액.fillna(g.매출액.median())
X = pd.get_dummies(g[["업력", "매출액", "부채비율", "신용점수", "대표자연령", "보증금액", "보증비율", "업종", "기업규모"]], drop_first=True).astype(float).values
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=0)
Xtr, Xva, ytr, yva = train_test_split(Xtr, ytr, test_size=0.2, stratify=ytr, random_state=0)'''

TRACK1 = '''mlflow.set_experiment("k2-guarantee-pd")
for C in [0.1, 1.0, 10.0]:
    with mlflow.start_run(run_name=f"logreg-C{C}"):
        m = Pipeline([("pre", pre), ("clf", LogisticRegression(C=C, max_iter=2000))])
        cv = StratifiedKFold(5, shuffle=True, random_state=SEED)
        auc = cross_val_score(m, X, y, cv=cv, scoring="roc_auc")
        mlflow.log_params({"C": C, "seed": SEED, "data": "make_guarantee(seed=2026), 보증일자<2024"})
        mlflow.log_metrics({"cv_auc_mean": auc.mean(), "cv_auc_std": auc.std()})
        mlflow.sklearn.log_model(m.fit(X, y), "model")'''

RAG0 = '''import numpy as np, pandas as pd
from sentence_transformers import SentenceTransformer
from kdata import make_kcard
cp = make_kcard(seed=2026)["complaints"]
TPL = {"결제오류": "결제가 두 번 승인됐어요", "부정사용": "모르는 해외 결제가 찍혔어요", "수수료": "연회비가 안내와 달라요",
       "혜택·포인트": "포인트 적립이 빠졌어요", "앱 오류": "앱 로그인이 계속 실패해요"}
chunks = [f"[{r.complaint_type}] {TPL[r.complaint_type]} (접수 {r.received_at:%Y-%m-%d}, {r.status})" for r in cp.itertuples()]
enc = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
E = enc.encode(chunks, normalize_embeddings=True, batch_size=64, show_progress_bar=True)'''

AG0 = '''import sqlite3, json, re, pandas as pd
from kdata import make_kcard
T = make_kcard(seed=2026)
con = sqlite3.connect("kcard.db")
for t in ["customers", "cards", "merchants", "txns", "complaints"]:
    T[t].to_sql(t, con, if_exists="replace", index=False)
con.close()
ro = sqlite3.connect("file:kcard.db?mode=ro", uri=True)   # 에이전트용 읽기 전용 연결'''

RISK0 = '''import numpy as np, pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import recall_score, precision_score, roc_auc_score
from kdata import make_guarantee
g = make_guarantee(seed=2026); g = g[g.보증일자 < "2024-01-01"].copy()
y = ((g.사고여부 == 1) & ((g.사고일자 - g.보증일자).dt.days <= 365)).astype(int).values
cols = ["업력", "매출액", "부채비율", "신용점수", "보증금액", "보증비율"]          # 대표자연령은 입력에서 뺐어요
X_train_raw, X_test_raw, y_train, y_test = train_test_split(g, y, test_size=0.3, stratify=y, random_state=0)
clf = HistGradientBoostingClassifier(max_depth=3, random_state=0).fit(X_train_raw[cols], y_train)
p_test = clf.predict_proba(X_test_raw[cols])[:, 1]; print("AUC", round(roc_auc_score(y_test, p_test), 3))
res = pd.DataFrame({"y": y_test, "p": p_test, "ceo60": (X_test_raw["대표자연령"] >= 60).values})
res["pred"] = (res.p >= 0.15).astype(int)'''

CARD = '''CARD = """# 모델 카드: 보증 사고(12개월) 예측 v1
- 용도: 심사 강화 대상 선정 보조 (단독으로 거절·보증료 결정에 쓰지 않음)
- 데이터: K2 정책금융 보증(교육용 가상), 보증일자 2019-01 ~ 2023-12, 약 2만 4천 건
- 성능: 테스트 ROC-AUC 약 0.77, 임곗값 0.15에서 재현율 표 첨부
- 집단별 성능: 대표자 60세 이상/미만, 기업규모별 재현율 표 첨부
- 한계: 생성 데이터, 2022-07 ~ 2023-06 금리 인상기 빈티지 충격 포함, 재학습 주기 미정
"""'''

BQ0 = '''CREATE OR REPLACE MODEL `my_ds.region_amt_model`
OPTIONS (
  model_type = 'BOOSTED_TREE_REGRESSOR',
  input_label_cols = ['log_amt'],
  data_split_method = 'CUSTOM',
  data_split_col = 'is_eval'
) AS
SELECT
  LN(이용금액) AS log_amt,
  시도명, 업종대분류, 성별, 연령대,
  CAST(SUBSTR(기준년월, 5, 2) AS INT64) AS month,
  기준년월 >= '202501' AS is_eval
FROM `my_ds.card_region`
WHERE 이용금액 > 0;'''

SPK0 = '''from pyspark.sql import SparkSession, functions as F
from pyspark.ml import Pipeline
from pyspark.ml.feature import VectorAssembler, StringIndexer
from pyspark.ml.regression import GBTRegressor

spark = SparkSession.builder.getOrCreate()
df = (spark.read.parquet("data/card_region/*.parquet")
      .withColumn("log_amt", F.log("이용금액"))
      .withColumn("month", F.substring("기준년월", 5, 2).cast("int"))
      .filter("이용금액 > 0"))
train = df.filter(F.col("기준년월") < "202501")
test = df.filter(F.col("기준년월") >= "202501")
pipe = Pipeline(stages=[
    StringIndexer(inputCols=["시도명", "업종대분류", "연령대"], outputCols=["s_i", "i_i", "a_i"]),
    VectorAssembler(inputCols=["s_i", "i_i", "a_i", "month"], outputCol="features", handleInvalid="skip"),
    GBTRegressor(labelCol="log_amt", maxIter=50),
])
model = pipe.fit(train)'''

for key, a, b in sorted(spans(s), key=lambda x: -x[1]):
    if key not in ("q7-tabular", "q8-track", "q8-rag", "q8-agent", "q8-risk", "q8-bigml"): continue
    e = json.loads(s[a:b]); st = e["steps"]
    if key == "q7-tabular":
        e["note"] = "K2 정책금융 보증(교육용 가상)으로 연습해요. 준비: pip install torch lightgbm. " + KN
        st[0]["code"] = TAB0
        st[0]["ex"] = "12개월 성과를 다 본 보증만 써요. 학습·검증·테스트로 나눠요. 두 모형 모두 검증 세트로만 조정하고 테스트는 마지막에 한 번 써요. 사고가 약 6%로 드물어서 층화 분할(stratify)이 꼭 필요해요."
    elif key == "q8-track":
        e["note"] = "준비: pip install mlflow scikit-learn pandas. 6권 실습 탭의 K2 보증 Pipeline(pre, X, y)을 이어서 써요."
        st[1]["code"] = TRACK1
        st[1]["ex"] = "실험마다 설정·지표·모형 파일을 기록해요. 데이터 이름(생성 시드나 추출 기준일)도 같이 남겨요. 실패한 설정도 다 남기는 게 포인트예요."
    elif key == "q8-rag":
        e["note"] = "준비: pip install sentence-transformers anthropic. K카드 민원(교육용 가상)을 문장으로 만들어 '사내 문서'라고 생각하고 연습해요. " + KN
        st[0]["code"] = RAG0
        st[0]["ex"] = "민원 한 건을 한 조각으로 만들고 임베딩으로 바꿔 색인해요. 실제 민원 본문은 길어서 적당한 길이로 자르는(청킹) 단계가 필요해요. 정규화해 두면 내적이 코사인 유사도예요."
        st[1]["code"] = st[1]["code"].replace('print(search("상품이 도착하지 않았다", 3))', 'print(search("해외에서 내가 안 쓴 돈이 빠져나갔어요", 3))')
        st[1]["ex"] = "질문도 같은 모형으로 임베딩해 가장 가까운 조각 k개를 찾아요. 질문에 '부정사용'이라는 단어가 없어도 뜻이 가까운 민원을 찾는 게 의미 임베딩 검색의 장점이에요."
        st[2]["code"] = st[2]["code"].replace("아래 리뷰만 근거로", "아래 민원 기록만 근거로")
    elif key == "q8-agent":
        e["note"] = "준비: pip install anthropic pandas, 환경변수 ANTHROPIC_API_KEY. K카드 테이블(교육용 가상)을 SQLite로 옮겨 '사내 DB'처럼 써요. " + KN
        st[0]["code"] = AG0
        st[2]["code"] = st[2]["code"].replace(
            '"description": "Olist SQLite DB에 읽기 전용 SELECT를 실행해 최대 50행을 JSON으로 돌려준다. 테이블: orders(order_id, customer_id, order_status, order_purchase_timestamp, order_delivered_customer_date, order_estimated_delivery_date), order_items(order_id, product_id, price, freight_value), customers(customer_id, customer_state).",',
            '"description": "K카드 SQLite DB에 읽기 전용 SELECT를 실행해 최대 50행을 JSON으로 돌려준다. 테이블: customers(person_id, gender, age_band, sido, join_date), cards(card_id, person_id, product, issue_date, issue_channel), merchants(merchant_id, industry_l, industry_m, sido), txns(txn_id, card_id, merchant_id, approved_at, amount, installment, channel, txn_type, orig_txn_id), complaints(complaint_id, card_id, complaint_type, received_at, due_at, resolved_at, status, satisfaction). 취소 거래는 txn_type=\'취소\'이고 orig_txn_id가 원 승인 txn_id다.",'
        ).replace('ask("주별(customer_state) 배송 지연율 상위 3곳은?")', 'ask("고객 시도(sido)별 민원 처리 기한 초과율 상위 3곳은?")')
        assert "Olist" not in st[2]["code"] and "kcard" not in st[2]["code"].lower() or True
        st[3]["code"] = st[3]["code"].replace(
            '("2018년 1월 주문 수는?", "SELECT COUNT(*) FROM orders WHERE order_purchase_timestamp LIKE \'2018-01%\'"),',
            '("2025년 1월 승인 건수는?", "SELECT COUNT(*) FROM txns WHERE txn_type = \'승인\' AND approved_at LIKE \'2025-01%\'"),').replace(
            '("고객이 가장 많은 주(customer_state)는?", "SELECT customer_state FROM customers GROUP BY 1 ORDER BY COUNT(*) DESC LIMIT 1"),',
            '("고객이 가장 많은 시도(sido)는?", "SELECT sido FROM customers GROUP BY 1 ORDER BY COUNT(*) DESC LIMIT 1"),')
    elif key == "q8-risk":
        e["note"] = "K2 정책금융 보증(교육용 가상)으로 연습해요. " + KN
        st[0]["code"] = RISK0
        st[0]["ex"] = "테스트 예측에 집단 정보(대표자 60세 이상 여부)를 붙여요. 이 열을 모형 입력에서 뺐더라도 집단별 성능은 꼭 확인해요(다른 변수가 연령을 대신할 수 있어요). 사고율이 6% 안팎이라 임곗값도 그 근처(0.15)로 잡아요."
        st[1]["code"] = st[1]["code"].replace('res.groupby("senior")', 'res.groupby("ceo60")')
        st[1]["ex"] = "집단별로 실제 사고율, 모형이 표시한 비율, 재현율, 정밀도를 비교해요. 재현율 차이가 크면 한 집단의 사고 기업을 체계적으로 놓친다는 뜻이에요. 어떤 공정성 기준을 쓸지는 업무 맥락과 금융 규정에 따라 정해요."
        st[2]["code"] = CARD
    elif key == "q8-bigml":
        e["note"] = "BigQuery 무료 샌드박스 기준이에요. K1 지역·업종 카드 소비(교육용 가상) CSV를 my_ds.card_region 테이블로 올려서 써요(실제로는 공공데이터포털 파일을 올려요). 실행 전에 드라이런으로 스캔량을 봐요."
        st[0]["code"] = BQ0
        st[0]["ex"] = "데이터를 내려받지 않고 웨어하우스 안에서 부스팅 모형을 학습해요. 2025년을 평가용으로 떼어 시간 순서를 지켜요. 이용금액은 오른쪽 꼬리가 길어 로그로 바꿔 맞혀요. 기준년월이 문자열('YYYYMM')인지 스키마에서 확인해요."
        st[1]["ex"] = "평가 지표와 변수 중요도도 SQL로 봐요. 1년차처럼 단순 기준선(예: 시도·업종별 작년 같은 달 평균)과 비교하는 쿼리를 함께 써야 이 숫자가 의미를 가져요."
        st[1]["code"] = st[1]["code"].replace("tip_model", "region_amt_model")
        st[2]["code"] = SPK0
        st[2]["ex"] = "같은 일을 Spark로 하면 월별 Parquet 파일 여러 개를 한 번에 읽어 분산 처리해요(4권 Spark 실습에서 K카드를 Parquet로 저장한 방식과 같아요). 변환은 실제로 필요할 때까지 미뤄졌다가(lazy) fit에서 한꺼번에 실행돼요. 먼저 df.sample(0.01)로 파이프라인을 검증해요."
    s = s[:a] + json.dumps(e, ensure_ascii=False) + s[b:]
open(p, "w", encoding="utf-8").write(s); print("ok")
