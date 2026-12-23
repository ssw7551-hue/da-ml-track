import pandas as pd, numpy as np, warnings
import statsmodels.formula.api as smf, statsmodels.api as sm
from kdata import make_guarantee
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score, average_precision_score
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.tree import DecisionTreeClassifier, export_text
warnings.simplefilter("ignore")
g = make_guarantee(seed=2026)
g = g[g.보증일자 < "2024-01-01"].copy()
g["log_debt"] = np.log(g.부채비율.clip(lower=1)); g["neg"] = (g.부채비율 < 0).astype(int)
g["sales_na"] = g.매출액.isna().astype(int); g["log_sales"] = np.log(g.매출액).fillna(np.log(g.매출액).median())
g["hike"] = g.보증일자.between("2022-07-01", "2023-06-30").astype(int)
g["y"] = g.사고여부
print(len(g), g.y.mean().round(4), g.neg.mean(), g.sales_na.mean())
FEATS = ["신용점수", "log_debt", "neg", "업력", "log_sales", "sales_na", "대표자연령", "보증비율", "hike"]
X, y = g[FEATS], g.y
cv = StratifiedKFold(5, shuffle=True, random_state=0)
lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
a = cross_val_score(lr, X, y, cv=cv, scoring="roc_auc"); b = cross_val_score(HistGradientBoostingClassifier(max_depth=3, random_state=0), X, y, cv=cv, scoring="roc_auc")
print("lr", a.mean().round(3), a.std().round(3), "hgb", b.mean().round(3), (b-a).round(3))
Xd = pd.get_dummies(g[FEATS+["업종","기업규모"]], columns=["업종","기업규모"], drop_first=True, dtype=float)
a2 = cross_val_score(lr, Xd, y, cv=cv, scoring="roc_auc"); b2=cross_val_score(HistGradientBoostingClassifier(max_depth=3, random_state=0), Xd, y, cv=cv, scoring="roc_auc"); print("with ind", a2.mean().round(3), b2.mean().round(3))
pass
mi = smf.logit("y ~ log_debt * hike + I(신용점수 / 100)", g).fit(disp=0); print(np.exp(mi.params).round(3), mi.pvalues.round(3).to_dict())
for f in ("y ~ 업력", "y ~ 업력 + I(업력**2)", "y ~ C(pd.cut(업력, [0, 2, 10, 30, 50]))"): mm=smf.logit(f,g).fit(disp=0); print(f, round(mm.aic,1), round(mm.bic,1))
Xtr, Xte, ytr, yte = train_test_split(Xd, y, test_size=0.3, stratify=y, random_state=0)
for d in (1, 3, 6, 12, None):
    t = DecisionTreeClassifier(max_depth=d, min_samples_leaf=5, random_state=0).fit(Xtr, ytr)
    print(d, round(roc_auc_score(ytr, t.predict_proba(Xtr)[:, 1]),3), round(roc_auc_score(yte, t.predict_proba(Xte)[:, 1]),3))
t = DecisionTreeClassifier(max_depth=2, min_samples_leaf=200, random_state=0).fit(X, y); print(export_text(t, feature_names=FEATS, show_weights=True))
for w in (None,"balanced"):
    p = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, class_weight=w)).fit(Xtr, ytr).predict_proba(Xte)[:, 1]; print(w, round(roc_auc_score(yte,p),3), p.mean().round(3), (p>.5).mean().round(3), round(average_precision_score(yte,p),3))
# time split
tr = g.보증일자 < "2022-01-01"; te = ~tr
p = lr.fit(Xd[tr], y[tr]).predict_proba(Xd[te])[:,1]; print("time split", round(roc_auc_score(y[te],p),3), p.mean().round(3), y[te].mean().round(3))
# right censor
g2=make_guarantee(seed=2026); print(g2.groupby(g2.보증일자.dt.to_period('Q')).사고여부.mean().round(3).tail(8).to_dict())
