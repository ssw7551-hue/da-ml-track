import pandas as pd, numpy as np
from scipy import stats
from kdata import make_kcard
T = make_kcard(seed=2026); txns, cards, customers, merchants, complaints = (T[k] for k in ("txns","cards","customers","merchants","complaints"))
ok = txns[(txns.txn_type == "승인") & ~txns.txn_id.isin(txns.orig_txn_id)]
d = ok[(ok.approved_at >= "2025-05-01") & (ok.approved_at < "2025-08-01")]
daily = d.groupby(d.approved_at.dt.date).size()
print("prob", len(daily), daily.mean(), daily.var(), daily.var()/daily.mean())
x = ok.amount.values; print("amt", x.mean(), np.median(x), stats.skew(x))
q = complaints[complaints.status=="처리완료"]
q = q.assign(late=(q.resolved_at > q.due_at), days=(q.resolved_at-q.received_at).dt.total_seconds()/86400)
m7 = q[(q.received_at>="2025-07-01")&(q.received_at<"2025-08-01")]; print("late7", m7.late.mean(), len(m7))
cq = complaints.merge(cards[["card_id","person_id"]],on="card_id").merge(customers[["person_id","sido"]],on="person_id")
cq = cq[cq.status=="처리완료"].assign(days=lambda d:(d.resolved_at-d.received_at).dt.total_seconds()/86400)
far = cq.sido.isin(["강원","제주","전남","경북"]); print("far", cq.days[far].mean(), cq.days[~far].mean(), far.sum())
print(pd.crosstab(txns.channel, txns.txn_type))
s = cq.dropna(subset=["satisfaction"]); print("sat by sido", s.groupby("sido").satisfaction.agg(["mean","size"]))
print("cp per day 2025", complaints[complaints.received_at>="2025-01-01"].groupby(complaints.received_at.dt.date).size().mean(), q.late.mean())
