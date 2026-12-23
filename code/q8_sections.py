"""8권 '데이터 분석에서는 이렇게 써요' 절: DA마켓 저점 리뷰 → K2 보증 사고(12개월), 주문·판매자 → K카드 승인·가맹점·민원."""
import json, os
PD = 'warnings.simplefilter("ignore"); pd.set_option("display.unicode.east_asian_width", True); pd.set_option("display.width", 110)'
G0 = '''import pandas as pd, numpy as np, warnings
import statsmodels.formula.api as smf
from kdata import make_guarantee
''' + PD + '''
g = make_guarantee(seed=2026).dropna(subset=["매출액"])
df = g[g.보증일자 < "2024-01-01"].copy()                                  # 보증 후 12개월을 다 지켜본 건만
df["bad"] = ((df.사고여부 == 1) & ((df.사고일자 - df.보증일자).dt.days <= 365)).astype(int)   # 목표: 12개월 안 사고
df["log_sales"] = np.log(df.매출액); df["log_debt"] = np.log(df.부채비율.clip(lower=1)); df["neg"] = (df.부채비율 < 0).astype(int)
df["score"] = df.신용점수 / 100; df["age"] = df.업력; df["ceo"] = df.대표자연령; df["ratio"] = df.보증비율'''
HM = G0 + '''
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
FEATS = ["score", "log_debt", "neg", "age", "log_sales", "ceo", "ratio"]
tr, te = train_test_split(df, test_size=0.3, stratify=df.bad, random_state=0)
model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(tr[FEATS], tr.bad)'''
HK = '''import pandas as pd, numpy as np, warnings
import statsmodels.formula.api as smf
from kdata import make_kcard
''' + PD + '''
T = make_kcard(seed=2026); tx, cards, cust, cp = T["txns"], T["cards"], T["customers"], T["complaints"]
canc = tx.txn_id.isin(tx.orig_txn_id)
ap = tx[(tx.txn_type == "승인") & (tx.approved_at < "2025-08-31")].assign(canc=canc.astype(int))   # 승인 건(취소 여부 표시), 적재 중단 전'''


def sec(intro, code, read="{READ}"):
    return f"\n### 데이터 분석에서는 이렇게 써요\n{intro}\n```python\n{code}\n```\n```output\n<<OUT>>\n```\n\n**읽기**: {read}\n"


S = {}
S["q8-track"] = sec("보증 사고 모형의 실험 기록(데이터 지문·파라미터·점수)을 매 실행마다 남기고, 같은 설정이면 같은 결과가 나오는지 확인해요(MLflow 대신 최소 구현).",
HM + '''
import hashlib, json
def run(C, seed):
    tr_, te_ = train_test_split(df, test_size=0.3, stratify=df.bad, random_state=seed)
    m = make_pipeline(StandardScaler(), LogisticRegression(C=C, max_iter=1000)).fit(tr_[FEATS], tr_.bad)
    return {"data": hashlib.sha256(pd.util.hash_pandas_object(df[FEATS + ["bad"]], index=False).values.tobytes()).hexdigest()[:10],
            "params": {"C": C, "seed": seed}, "auc": round(roc_auc_score(te_.bad, m.predict_proba(te_[FEATS])[:, 1]), 4)}
log = [run(1.0, 0), run(1.0, 0), run(0.01, 0), run(1.0, 1)]
for r in log: print(json.dumps(r, ensure_ascii=False))''')
S["q8-bigml"] = sec("'데이터 옆에서 학습'을 흉내 내요. 보증 원장에서 피처·목표 만들기는 DuckDB SQL에서 끝내고, 작은 결과 표만 파이썬으로 가져와 모형을 학습해요.",
G0 + '''
import duckdb
from sklearn.linear_model import LogisticRegression
q = """SELECT ln(GREATEST(부채비율, 1)) AS log_debt, 신용점수 / 100.0 AS score,
          COUNT(*) OVER (PARTITION BY 업종) AS ind_n,
          (사고여부 = 1 AND date_diff('day', 보증일자, 사고일자) <= 365)::INT AS bad
       FROM g WHERE 보증일자 < DATE '2024-01-01'"""
t = duckdb.sql(q).df()
m = LogisticRegression().fit(t[["log_debt", "score"]], t.bad)
print(f"SQL에서 만든 표 {t.shape} (원본 보증 {len(g):,}행) | 사고율 {t.bad.mean():.3f} | 로그 부채비율 계수 {m.coef_[0][0]:.3f}, 신용점수(백 점) 계수 {m.coef_[0][1]:.3f}")''')
S["q8-mixed"] = sec("민원 만족도(1~5)는 고객이 사는 시도마다 기본 수준이 다를 수 있어요. 시도 무작위 절편 모형으로, 지역 차이를 빼고 처리 지연(기한 초과 일수)의 효과를 추정해요.",
HK + '''
d = cp[cp.satisfaction.notna() & cp.resolved_at.notna()].merge(cards[["card_id", "person_id"]], on="card_id").merge(cust[["person_id", "sido"]], on="person_id")
d["late"] = ((d.resolved_at - d.due_at).dt.total_seconds() / 86400).clip(lower=0)
ols = smf.ols("satisfaction ~ late", d).fit(); mm = smf.mixedlm("satisfaction ~ late", d, groups=d.sido).fit()
print(f"시도 {d.sido.nunique()}곳, 응답 {len(d):,}건 | OLS 지연 계수 {ols.params['late']:.4f} (SE {ols.bse['late']:.4f}) | 혼합모형 {mm.params['late']:.4f} (SE {mm.bse['late']:.4f}) | 시도 분산 {mm.cov_re.iloc[0, 0]:.4f}")''')
S["q8-bayes"] = sec("승인 건수가 적은 가맹점의 취소율은 들쭉날쭉해요. 전체 평균 쪽으로 당기는 수축(경험적 베이즈)으로 '취소가 많은 가맹점' 순위를 안정시켜요.",
HK + '''
gm = ap.groupby("merchant_id").canc.agg(["mean", "size"]); mu, s2 = ap.canc.mean(), ap.canc.var()
tau2 = max(gm["mean"].var() - (s2 / gm["size"]).mean(), 1e-6); gm["shrunk"] = (gm["size"] / s2 * gm["mean"] + mu / tau2) / (gm["size"] / s2 + 1 / tau2)
raw_top = gm.sort_values("mean", ascending=False).head(5); sh_top = gm.sort_values("shrunk", ascending=False).head(5)
print(f"전체 취소율 {mu:.4f} | 원 취소율 상위 5곳 평균 승인 수 {raw_top['size'].mean():.1f}(취소율 평균 {raw_top['mean'].mean():.3f}) | 수축 상위 5곳 평균 승인 수 {sh_top['size'].mean():.1f} | τ² {tau2:.6f}")''')
S["q8-dml"] = sec("가상 실험 없이 관측 데이터에서 '보증비율 100%(전액 보증)'가 12개월 사고에 주는 효과를 Double ML로 추정해요(교란: 신용점수·부채비율·업력·매출).",
G0 + '''
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import KFold
Wc = df[["score", "log_debt", "age", "log_sales"]].values; Tt = (df.ratio == 100).astype(float).values; Y = df.bad.values.astype(float)
rt, ry = np.zeros(len(Y)), np.zeros(len(Y))
for a, b in KFold(5, shuffle=True, random_state=0).split(Wc):                 # 교차 적합
    rt[b] = Tt[b] - HistGradientBoostingRegressor(random_state=0).fit(Wc[a], Tt[a]).predict(Wc[b])
    ry[b] = Y[b] - HistGradientBoostingRegressor(random_state=0).fit(Wc[a], Y[a]).predict(Wc[b])
theta = (rt @ ry) / (rt @ rt); se = np.sqrt(np.mean((ry - theta * rt) ** 2 * rt ** 2)) / np.mean(rt ** 2) / np.sqrt(len(Y))
print(f"전액 보증 비율 {Tt.mean():.3f} | 단순 차이 {Y[Tt == 1].mean() - Y[Tt == 0].mean():+.4f} | DML 효과 {theta:+.4f} (SE {se:.4f})")''')
S["q8-serve"] = sec("보증 사고 위험 모형을 API로 감싸요. 입력 검증(pydantic)이 잘못된 신청 정보를 어떻게 막는지 테스트 클라이언트로 확인해요.",
HM + '''
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field
class Application(BaseModel):
    score: float = Field(ge=3.5, le=10); log_debt: float = Field(ge=0, le=10); neg: int = Field(ge=0, le=1); age: float = Field(ge=0, le=80)
    log_sales: float; ceo: int = Field(ge=18, le=90); ratio: int = Field(ge=50, le=100)
app = FastAPI()
@app.post("/score")
def score(a: Application): p = float(model.predict_proba(pd.DataFrame([a.model_dump()])[FEATS])[0, 1]); return {"pd_12m": round(p, 4), "model": "logit-v1"}
cl = TestClient(app); ok = te[FEATS].iloc[0].to_dict(); ok["neg"], ok["ceo"], ok["ratio"] = int(ok["neg"]), int(ok["ceo"]), int(ok["ratio"])
print(cl.post("/score", json=ok).json()); print(cl.post("/score", json={**ok, "age": -2}).status_code, "← 음수 업력은 422로 거절")''')
S["q8-monitor"] = sec("2019~2021년 보증으로 학습해 배포한 사고 모형의 입력(로그 부채비율)이 2022~2023년에 어떻게 바뀌었는지 PSI로 보고, 성능(AUC)도 반기별로 감시해요.",
G0 + '''
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
FEATS = ["score", "log_debt", "neg", "age", "log_sales", "ceo", "ratio"]
d = df.assign(yr=df.보증일자.dt.year)
model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(d[d.yr <= 2021][FEATS], d[d.yr <= 2021].bad)
d["p"] = model.predict_proba(d[FEATS])[:, 1]
a, b = d.log_debt[d.yr <= 2021], d.log_debt[d.yr >= 2022]
edges = np.quantile(a, np.linspace(0, 1, 11)); edges[0], edges[-1] = -np.inf, np.inf
pa, pb = np.histogram(a, edges)[0] / len(a), np.histogram(b, edges)[0] / len(b)
print(f"로그 부채비율 PSI {np.sum((pb - pa) * np.log(pb / pa)):.4f}")
h = d.groupby(d.보증일자.dt.to_period("Q").astype(str).str[:4] + np.where(d.보증일자.dt.month <= 6, "H1", "H2"))
print({k: (round(roc_auc_score(x.bad, x.p), 3), round(float(x.bad.mean()), 3)) for k, x in h if k >= "2021"}, "(반기: AUC, 사고율)")''')
S["q8-pipeline"] = sec("추출 → 검증 관문 → 학습 → 평가 관문을 함수로 잇고, 관문이 실패하면 멈추게 해요. 같은 입력으로 두 번 돌려 멱등성도 확인해요.",
G0 + '''
def extract(): return df[["score", "log_debt", "bad"]].copy()
def gate_data(t): assert t.isna().sum().sum() == 0 and t.bad.between(0, 1).all(), "데이터 관문 실패"; return t
def train(t):
    from sklearn.linear_model import LogisticRegression; return LogisticRegression().fit(t[["score", "log_debt"]], t.bad)
def gate_eval(m, t, floor=0.7):
    from sklearn.metrics import roc_auc_score; auc = roc_auc_score(t.bad, m.predict_proba(t[["score", "log_debt"]])[:, 1]); assert auc >= floor, f"성능 관문 실패 {auc:.3f}"; return round(auc, 4)
runs = [gate_eval(train(gate_data(extract())), extract()) for _ in range(2)]
print("실행 2회 AUC:", runs, "| 같은가:", runs[0] == runs[1])
try: gate_eval(train(gate_data(extract())), extract(), floor=0.9)
except AssertionError as e: print("멈춤:", e)''')
S["q8-llm"] = sec("LLM 응답을 파이프라인에 넣을 땐 구조화 출력(JSON)을 스키마로 검증해요. 카드 민원 분류를 맡긴 가상의 LLM 응답 4개로 통과·실패를 확인해요.",
'''import json
from pydantic import BaseModel, ValidationError
from typing import Literal
class ComplaintLabel(BaseModel):
    topic: Literal["지연", "결제", "수수료", "기타"]; sentiment: int; evidence: str
fake_llm = ['{"topic": "지연", "sentiment": -1, "evidence": "환불 처리가 너무 늦어요"}', '{"topic": "앱오류", "sentiment": -1, "evidence": "로그인 안 됨"}',
            '주제는 지연이고 부정이에요', '{"topic": "수수료", "sentiment": -1, "evidence": "연회비가 비싸요"}']
ok = 0
for raw in fake_llm:
    try: ComplaintLabel(**json.loads(raw)); ok += 1; print("통과:", raw[:40])
    except (json.JSONDecodeError, ValidationError) as e: print("거절:", raw[:40], "→", type(e).__name__)
print(f"통과율 {ok}/{len(fake_llm)} → 거절된 건은 재요청하거나 사람 검토로")''')
S["q8-rag"] = sec("RAG의 검색 단계를 먼저 평가해요. 카드사 고객센터 FAQ 8개(교육용 가상)를 TF-IDF로 검색해, 질문 16개에 대해 정답 문서가 상위 k개 안에 드는지(recall@k) 재요.",
'''import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
faq = ["결제 취소는 승인 후 영업일 기준 3~5일 안에 반영돼요", "해외 결제 수수료는 이용 금액의 1%예요", "카드 분실 신고는 앱과 콜센터에서 24시간 돼요", "연회비는 카드 발급 월에 청구돼요",
       "할부는 2개월부터 최대 12개월까지 돼요", "포인트는 결제 화면에서 바로 써요", "부정 사용이 의심되면 이의 신청서를 접수해요", "카드 해지는 앱 설정 메뉴에서 해요"]
qs = [("취소하면 언제 돌려받아요", 0), ("해외에서 쓰면 수수료", 1), ("카드 잃어버렸어요", 2), ("연회비 언제 나가요", 3), ("할부 몇 개월", 4), ("포인트 어디서 써요", 5), ("모르는 결제가 찍혔어요", 6), ("카드 없애고 싶어요", 7),
      ("결제 취소 반영", 0), ("해외 결제 수수료", 1), ("분실 신고", 2), ("연회비 청구", 3), ("최대 할부", 4), ("포인트 사용", 5), ("부정 사용 이의 신청", 6), ("카드 해지 방법", 7)]
V = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 3)).fit(faq + [q for q, _ in qs]); F = V.transform(faq)
rank = [np.argsort(-(V.transform([q]) @ F.T).toarray()[0]).tolist().index(a) for q, a in qs]
print({f"recall@{k}": round(float(np.mean(np.array(rank) < k)), 3) for k in (1, 2, 3)}, "| 못 찾은 질문:", [qs[i][0] for i, r in enumerate(rank) if r >= 2])''')
S["q8-agent"] = sec("도구 세 개(승인 건수 조회·취소율 조회·답 작성)를 가진 간단한 에이전트 루프를 규칙 기반 '두뇌'로 돌려, K카드 데이터에서 도구 호출 기록과 권한을 확인해요.",
'''import pandas as pd
from kdata import make_kcard
tx = make_kcard(seed=2026)["txns"]; ap = tx[tx.txn_type == "승인"].assign(canc=tx.txn_id.isin(tx.orig_txn_id))
month = lambda m: ap[ap.approved_at.dt.to_period("M") == m]
TOOLS = {"count_approvals": lambda m: int(len(month(m))), "cancel_rate": lambda m: round(float(month(m).canc.mean()), 4)}
def brain(question, memory):                                           # LLM 자리: 다음 행동을 고름
    if "count" not in memory: return ("count_approvals", "2025-07")
    if "cancel" not in memory: return ("cancel_rate", "2025-07")
    return ("answer", f"7월 승인 {memory['count']:,}건, 취소율 {memory['cancel']:.1%}")
memory, trace = {}, []
for step in range(5):
    act, arg = brain("7월 현황", memory); trace.append(act)
    if act == "answer": print("답:", arg); break
    assert act in TOOLS, "허용되지 않은 도구"; memory["count" if act == "count_approvals" else "cancel"] = TOOLS[act](arg)
print("호출 기록:", trace)''')
S["q8-risk"] = sec("보증 사고 위험 모형을 대표자 연령(60세 이상/미만)별로 나눠, 같은 임계값에서 심사 강화 대상 비율과 놓치는 비율(재현율)이 다른지 공정성 지표로 봐요.",
HM + '''
p = model.predict_proba(te[FEATS])[:, 1]; th = np.quantile(p, 0.9); t = te.assign(p=p, flag=p >= th)
g2 = t.groupby(np.where(t.ceo >= 60, "60세 이상", "60세 미만")).apply(lambda x: pd.Series({"n": len(x), "사고율": x.bad.mean(), "강화 비율": x.flag.mean(), "재현율": x.flag[x.bad == 1].mean(), "AUC": roc_auc_score(x.bad, x.p)}))
print(g2.round(3))''')
S["q8-interview"] = sec("면접 단골 문제 \"월별 신규 카드 이용 고객 수와 그중 다음 달에도 쓴 비율\"을 SQL(DuckDB)로 풀고 pandas로 검산해요.",
HK + '''
import duckdb
oc = ap.merge(cards[["card_id", "person_id"]], on="card_id")
sql = duckdb.sql("""
WITH f AS (SELECT person_id AS cid, DATE_TRUNC('month', MIN(approved_at)) AS m0 FROM oc GROUP BY 1),
n AS (SELECT DISTINCT f.cid, f.m0 FROM f JOIN oc ON oc.person_id = f.cid AND DATE_TRUNC('month', oc.approved_at) = f.m0 + INTERVAL 1 MONTH)
SELECT f.m0, COUNT(*) AS new_customers, ROUND(COUNT(n.cid) / COUNT(*), 4) AS next_month_rate FROM f LEFT JOIN n USING (cid, m0)
WHERE f.m0 BETWEEN '2024-01-01' AND '2024-04-01' GROUP BY 1 ORDER BY 1""").df()
first = oc.groupby("person_id").approved_at.min().dt.to_period("M")
months = oc.assign(m=oc.approved_at.dt.to_period("M")).groupby("person_id").m.agg(set)
chk = pd.Series({m: np.mean([(m + 1) in months[c] for c in first[first == m].index]) for m in pd.period_range("2024-01", "2024-04", freq="M")}).round(4)
print(sql.to_string(index=False)); print("pandas 검산 일치:", np.allclose(sql.next_month_rate.values, chk.values))''')

R_ = os.path.join(os.path.dirname(__file__), "q8_read.json")
if os.path.exists(R_):
    for k, v in json.load(open(R_, encoding="utf-8")).items(): S[k] = S[k].replace("{READ}", v)
