import json, sys
sys.path.insert(0, "code"); from cspan import spans
p = "site/index.html"; s = open(p, encoding="utf-8").read()
for key, a, b in sorted(spans(s), key=lambda x: -x[1]):
    if key != "q6-sklearn": continue
    e = json.loads(s[a:b])
    e["note"] = "K2 정책금융 보증(교육용 가상)으로 연습해요. kdata.py는 1권 '데이터 카드' 절 실습 탭 0단계에 있어요."
    e["steps"][0]["code"] = '''import numpy as np, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from kdata import make_guarantee
g = make_guarantee(seed=2026)
g = g[g.보증일자 < "2024-01-01"].copy()                       # 12개월 성과를 다 본 건만
y = ((g.사고여부 == 1) & ((g.사고일자 - g.보증일자).dt.days <= 365)).astype(int)
X = g.drop(columns=["보증번호", "보증일자", "사고여부", "사고일자"])   # ID·날짜·정답 열은 빼요
num = ["업력", "매출액", "부채비율", "신용점수", "대표자연령", "보증금액", "보증비율"]
cat = ["업종", "시도", "기업규모"]
print(X[num].isna().sum().to_dict(), y.mean().round(3))'''
    e["steps"][0]["ex"] = "숫자 열과 범주 열을 나눠요. ID 열은 정보가 없고, 날짜와 사고일자는 정답과 겹치니 빼요(사고일자를 남기면 누수). 매출액에 결측이 있어서 다음 단계에서 대체해요."
    e["steps"][1]["code"] = e["steps"][1]["code"]
    e["steps"][2]["code"] = '''from sklearn.model_selection import cross_val_score, StratifiedKFold
cv = StratifiedKFold(5, shuffle=True, random_state=0)
print(cross_val_score(model, X, y, cv=cv, scoring="roc_auc").mean())
model.fit(X, y); print(model.predict_proba(X.head(3))[:, 1].round(3))'''
    s = s[:a] + json.dumps(e, ensure_ascii=False) + s[b:]
open(p, "w", encoding="utf-8").write(s); print("ok")
