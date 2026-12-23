"""q1 실습 탭 새 항목을 실제로 실행해 검증하고, 과제 문장의 숫자 자리표시를 채워 q1_new.json을 만든다."""
import os, sys, io, json, contextlib, tempfile, traceback
import numpy as np, pandas as pd, duckdb
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.family"] = "NanumGothic"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "kdata"))
os.environ["PSEUDO_SALT"] = "practice-only-salt"
import q1_new
from q1_tasks import REF

NEW, LOAD, EV0 = q1_new.NEW, q1_new.LOAD, q1_new.EV0
BQ = {"q1-bq", "q1-event", "q1-funnel"}
APP = {"q1-bq", "q1-event", "q1-funnel"}
TASK = {"q1-review", "q1-sqlreview", "q1-gate", "q1-crit1", "q1-crit2", "q1-dash", "q1-privacy", "q1-kdata", "q1-olist"}
FILL = {}


def run_py(code, ns, cid, label):
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(code, f"<{cid} {label}>", "exec"), ns)
    except Exception:
        raise RuntimeError(f"[{cid} {label}] 실패\n{code}\n{traceback.format_exc()}")
    plt.close("all")
    return buf.getvalue()


def run_sql(code, ns, cid, label):
    con = ns.get("con")
    if not isinstance(con, duckdb.DuckDBPyConnection):
        con = duckdb.connect()
        for k, v in list(ns.items()):
            if isinstance(v, pd.DataFrame) and not k.startswith("_"):
                con.register(k, v)
    try:
        return str(con.sql(code.strip().rstrip(";")).df().head(8))
    except Exception:
        raise RuntimeError(f"[{cid} {label}] SQL 실패\n{code}\n{traceback.format_exc()}")


def run_entry(cid, e, pre=(), extra=""):
    ns = {"__name__": "__practice__"}
    log = []
    for p in pre:
        log.append(run_py(p["code"], ns, cid, "pre"))
    for i, st in enumerate(e["steps"]):
        lang = st.get("lang") or e["lang"]
        if lang == "python":
            log.append(run_py(st["code"], ns, cid, f"step{i}"))
        elif lang == "sql" and cid not in BQ:
            log.append(run_sql(st["code"], ns, cid, f"step{i}"))
        if st.get("alt", {}).get("lang") == "python":
            log.append(run_py(st["alt"]["code"], ns, cid, f"step{i} alt"))
        if extra and i == len(e["steps"]) - 1:
            pass
    return ns, log


def h(ns, v, d):
    return ns["_h"](v, d)


os.chdir(tempfile.mkdtemp())
results = {}
for cid, e in NEW.items():
    if cid in ("q1-gate", "q1-dash", "q1-review", "q1-sqlreview", "q1-crit1", "q1-crit2"):
        continue
    pre = [EV0] if cid in APP else ([] if cid in ("q1-kdata", "q1-olist", "q1-bias", "q1-unit", "q1-git") else [LOAD])
    if e["lang"] == "bash":
        results[cid] = "bash(실행 안 함)"; continue
    ns, log = run_entry(cid, e, pre)
    results[cid] = "\n".join(x for x in log if x)[-700:]

# ── review: 버그 셀 실행 → 고친 답 → check() 0
e = NEW["q1-review"]; ns = {"__name__": "__practice__"}
for i in range(4):
    run_py(e["steps"][i]["code"], ns, "q1-review", f"step{i}")
fix = '''
b = billing.groupby("txn_id", as_index=False).bill_amount.sum()
ok_ = txns[txns.status == "승인"]
rev_by_txn = ok_.merge(b, on="txn_id", validate="1:1")
monthly_fixed = rev_by_txn.groupby(rev_by_txn.approved_at.dt.to_period("M")).bill_amount.sum()
aug_txns = int(((txns.approved_at >= "2025-08-01") & (txns.approved_at < "2025-09-01")).sum())
_bad = txns.merge(billing, on="txn_id").merge(points, on="txn_id")
_bad = _bad[_bad.status == "승인"]
_bad8 = _bad[_bad.approved_at.dt.month == 8].bill_amount.sum()
_good8 = monthly_fixed[pd.Period("2025-08")]
_m = len(txns.merge(billing, on="txn_id").merge(points, on="txn_id"))
'''
run_py(fix, ns, "q1-review", "fix")
out = run_py(e["steps"][4]["code"], ns, "q1-review", "check")
assert "남은 버그 0" in out, out
FILL.update(rv_n=f"{len(ns['txns']):,}", rv_m=f"{ns['_m']:,}", rv_bad=f"{ns['_bad8']:,.0f}", rv_good=f"{ns['_good8']:,.0f}",
            rv_x=f"{ns['_bad8'] / ns['_good8']:.1f}")
bug = run_py(e["steps"][4]["code"].replace("check()\n", "") + "\nfor k in ('rev_by_txn','monthly_fixed','aug_txns'): globals().pop(k, None)\ncheck()", ns, "q1-review", "check-bug")
assert "남은 버그 3" in bug, bug
results["q1-review"] = out

# ── sqlreview
e = NEW["q1-sqlreview"]; ns = {"__name__": "__practice__"}
run_py(e["steps"][0]["code"], ns, "q1-sqlreview", "data")
for i in range(1, 5):
    run_sql(e["steps"][i]["code"], ns, "q1-sqlreview", f"step{i}")
FIXQ = '''
FIX = {"A": """WITH b AS (SELECT txn_id, SUM(amount) amt FROM billing GROUP BY 1)
SELECT date_trunc('month', t.approved_at) AS month, SUM(b.amt) AS spend FROM txns t JOIN b USING (txn_id) WHERE t.status = '승인' GROUP BY 1 ORDER BY 1""",
 "B": "SELECT COUNT(*) FROM txns WHERE approved_at >= '2025-08-01' AND approved_at < '2025-09-01'",
 "C": "SELECT COUNT(*) FROM people c WHERE NOT EXISTS (SELECT 1 FROM optout o WHERE o.person_id = c.person_id)",
 "D": "SELECT c.sido, COUNT(t.txn_id) FROM people c LEFT JOIN txns t ON t.person_id = c.person_id AND t.status = '승인' GROUP BY c.sido ORDER BY c.sido"}
'''
code = e["steps"][5]["code"].replace('FIX = {"A": """ """, "B": """ """, "C": """ """, "D": """ """}', FIXQ)
out = run_py(code, ns, "q1-sqlreview", "check")
assert "남은 버그 0" in out, out
bug = run_py(e["steps"][5]["code"].replace('""" """', '"""SELECT 1"""'), ns, "q1-sqlreview", "check-bug")
FILL["sq_c"] = f"{int(ns['con'].sql(FIXQ.split(chr(34)*3)[0] and 'SELECT COUNT(*) FROM people c WHERE NOT EXISTS (SELECT 1 FROM optout o WHERE o.person_id = c.person_id)').fetchall()[0][0]):,}"
results["q1-sqlreview"] = out

# ── gate: 정답 해시 계산 + 보고서 숫자
data, ref = REF["q1-gate"]
ns = {"__name__": "__practice__"}
run_py(data, ns, "q1-gate", "data"); run_py(ref, ns, "q1-gate", "ref")
from q1_tasks import GRADER
run_py(GRADER, ns, "q1-gate", "grader")
D = {"a1": 2, "a2": 4, "a3": 2, "a4": 2}
FILL["gate_H"] = json.dumps({k: h(ns, ns[k], D[k]) for k in D})
code = NEW["q1-gate"]["steps"][5]["code"].replace("{gate_H}", FILL["gate_H"])
out = run_py(code, ns, "q1-gate", "grade")
assert "맞힌 문제 4 / 4" in out, out
g = ns["con"].sql("""WITH b AS (SELECT txn_id, SUM(amount) amt FROM billing GROUP BY 1)
SELECT month(approved_at) m, p.sido, b.amt FROM txns t JOIN b USING (txn_id) JOIN people p USING (person_id)
WHERE status = '승인' AND month(approved_at) IN (7, 8)""").df()
n7, n8 = (g.m == 7).sum(), (g.m == 8).sum(); s7, s8 = g[g.m == 7].amt.sum(), g[g.m == 8].amt.sum()
t7, t8 = s7 / n7, s8 / n8
q7, q8 = g[g.m == 7].amt.quantile([.25, .5, .75]).values, g[g.m == 8].amt.quantile([.25, .5, .75]).values
qch = (1 - q8 / q7) * 100
bys = g.groupby(["sido", "m"]).amt.agg(["size", "sum", "mean"]).unstack()
drop = (bys["sum"][8] - bys["sum"][7]).sort_values()
down = int((bys["mean"][8] < bys["mean"][7]).sum())
s1, s2 = drop.index[0], drop.index[1]
e1, e2 = ns["a4"]
f = lambda x: f"{x:,.0f}"
sg = lambda x: ("+" if x >= 0 else "−") + f"{abs(x):,.0f}"
FILL.update(g_s1=s1, g_s2=s2, g_s1n7=int(bys["size"][7][s1]), g_s1n8=int(bys["size"][8][s1]),
            g_s7=f(s7), g_s8=f(s8), g_n7=f"{n7}", g_n8=f"{n8}", g_t7=f(t7), g_t8=f(t8),
            g_dp=f"{(1 - s8 / s7) * 100:.1f}", g_tp=f"{(1 - t8 / t7) * 100:.0f}", g_np=f"{(n8 / n7 - 1) * 100:.0f}",
            g_e1=sg(e1), g_e2=sg(e2), g_ds=sg(s8 - s7), g_qlo=f"{qch.min():.0f}", g_qhi=f"{qch.max():.0f}",
            g_down=str(down), g_smin=str(int(bys["size"].values.min())), g_smax=str(int(bys["size"].values.max())))
assert abs(e1 + e2 - (s8 - s7)) < 1
results["q1-gate"] = out + json.dumps({k: v for k, v in FILL.items() if k.startswith("g_")}, ensure_ascii=False) + f" qch={qch}"

# ── dash
data, ref = REF["q1-dash"]
ns = {"__name__": "__practice__"}
run_py(data, ns, "q1-dash", "data"); run_py(ref, ns, "q1-dash", "ref"); run_py(GRADER, ns, "q1-dash", "grader")
D = {"a1": 0, "a2": 0, "a3": 4, "a4": 0}
FILL["dash_H"] = json.dumps({k: h(ns, ns[k], D[k]) for k in D}, ensure_ascii=False)
out = run_py(NEW["q1-dash"]["steps"][3]["code"].replace("{dash_H}", FILL["dash_H"]), ns, "q1-dash", "grade")
assert "맞힌 문제 4 / 4" in out, out
results["q1-dash"] = out + str((ns["a1"], ns["a2"], ns["a3"], ns["a4"]))

# ── crit1, crit2: 데이터는 그대로라 기존 해시로 통과해야 함
ns = {"__name__": "__practice__"}; e = NEW["q1-crit1"]
run_py(e["steps"][0]["code"], ns, "q1-crit1", "data")
run_py('''
med = txns.groupby("month").amount.median(); a1 = (med[7], med[8])
a8 = txns[txns.month == 8].amount.sort_values()
a2 = a8.iloc[:-3].mean(); a3 = a8.iloc[-3:].sum() / a8.sum()
''', ns, "q1-crit1", "ref")
out = run_py(e["steps"][3]["code"], ns, "q1-crit1", "grade"); assert "3 / 3" in out, out
results["q1-crit1"] = out
ns = {"__name__": "__practice__"}; e = NEW["q1-crit2"]
run_py(e["steps"][0]["code"], ns, "q1-crit2", "data")
run_py('''
j = con.sql("SELECT COUNT(*), SUM(b.amount) FROM txns t JOIN points p ON p.txn_id = t.txn_id JOIN billing b ON b.txn_id = t.txn_id").fetchall()[0]
a1 = (len(billing), j[0]); a2 = billing.amount.sum(); a3 = j[1] / a2
''', ns, "q1-crit2", "ref")
out = run_py(e["steps"][3]["code"], ns, "q1-crit2", "grade"); assert "3 / 3" in out, out
results["q1-crit2"] = out + f" report={ns['j'][1]:,.0f}"

# ── 자리표시 채우기
def fill(s):
    for k, v in FILL.items():
        s = s.replace("{" + k + "}", str(v))
    return s
for cid in ("q1-review", "q1-sqlreview", "q1-gate", "q1-dash"):
    for st in NEW[cid]["steps"]:
        st["code"] = fill(st["code"]); st["ex"] = fill(st["ex"])
import re
left = [(cid, m) for cid, e in NEW.items() for st in e["steps"] for m in re.findall(r"\{(?:rv|sq|g|gate|dash)_\w+\}", st["code"])]
assert not left, left
json.dump({"NEW": NEW, "LOAD": LOAD, "EV0": EV0}, open(os.path.join(HERE, "q1_new.json"), "w"), ensure_ascii=False, indent=1)
for k, v in results.items():
    print("=====", k); print(v[-600:])
print(json.dumps(FILL, ensure_ascii=False))
