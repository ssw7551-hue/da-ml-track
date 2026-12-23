import pandas as pd, numpy as np, warnings
import statsmodels.formula.api as smf, statsmodels.api as sm
from kdata import make_kcard, make_guarantee
warnings.simplefilter("ignore")
T = make_kcard(seed=2026); q, cards, customers = T["complaints"], T["cards"], T["customers"]
cs = (q[(q.status == "처리완료") & q.satisfaction.notna()].drop_duplicates("complaint_id")
      .merge(cards[["card_id", "person_id", "product", "issue_channel"]], on="card_id")
      .merge(customers[["person_id", "age_band", "sido"]], on="person_id"))
cs["days"] = (cs.resolved_at - cs.received_at).dt.total_seconds() / 86400
cs = cs[cs.days >= 0].copy()
cs["late"] = ((cs.resolved_at - cs.due_at).dt.total_seconds() / 86400).clip(lower=0)
cs["fraud"] = (cs.complaint_type == "부정사용").astype(int)
print(len(cs), cs.complaint_type.value_counts().to_dict(), cs['product'].value_counts().to_dict(), cs.issue_channel.value_counts().to_dict(), cs.age_band.unique())
print(cs[['days','late','satisfaction']].describe().round(2))
m = smf.ols("satisfaction ~ late + fraud + C(product) + C(issue_channel)", cs).fit(); print(m.summary().tables[1], m.rsquared)
print(cs[['days','late']].corr())
m2=smf.ols("satisfaction ~ late*fraud", cs).fit(); print(m2.params, m2.pvalues['late:fraud'])
for f in ("satisfaction ~ late", "satisfaction ~ late + I(late**2)"): print(f, smf.ols(f,cs).fit().aic)
full=smf.ols("satisfaction ~ late + fraud + C(sido)",cs).fit(); sm_=smf.ols("satisfaction ~ late + fraud",cs).fit(); print(full.compare_f_test(sm_))
from statsmodels.stats.diagnostic import het_breuschpagan; print(het_breuschpagan(m.resid,m.model.exog)[1], m.resid.skew())
cook=sm_.get_influence().cooks_distance[0]; print((cook>4/len(cs)).sum(), sm_.params['late'], smf.ols("satisfaction ~ late + fraud",cs[cook<=4/len(cs)]).fit().params['late'], cs.late.max())
