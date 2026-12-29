"""교재의 SQL·Python 짝이 같은 답을 내는지 눈으로 비교할 표를 뽑는다: python3 code/check_code_pairs.py [절 정규식]
SQL은 BigQuery 문법이라 sqlglot으로 DuckDB 문법으로 바꿔 실행한다. 필요: pip install sqlglot duckdb"""
import contextlib, io, json, os, re, sys, warnings
from concurrent.futures import ProcessPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f"{ROOT}/kdata")
import build; build.IMG_DIR = os.path.join(os.environ.get("TMPDIR", "/tmp"), "pairs_img"); os.makedirs(build.IMG_DIR, exist_ok=True)
NEW = re.findall(r"^@@ (\S+) \| body \|", open(f"{ROOT}/text/code/sql.md", encoding="utf-8").read(), re.M)
EXTRA = {"q3-feature": lambda n: dict(tx=n["pd"].DataFrame({"cust": "a", "seq": range(1, 6), "amt": [10, 20, 30, 40, 50]})),
         "q4-attr": lambda n: dict(touch=n["pd"].DataFrame([(i, j, c) for i, p in enumerate(n["paths"]) for j, c in enumerate(p)], columns=["path_id", "step", "ch"]))}
def run_sql(q, ns):
    import duckdb, pandas as pd, sqlglot
    con = duckdb.connect(); con.execute("SET TimeZone='UTC'")
    for k, v in ns.items():
        if isinstance(v, pd.DataFrame) and k.isidentifier():
            v = v.copy(); v.columns = [str(c) for c in v.columns]
            for c in v.columns:
                if isinstance(v[c].dtype, (pd.PeriodDtype, pd.CategoricalDtype, pd.IntervalDtype)): v[c] = v[c].astype(str)
            con.register(k, v)
    out = []
    for st in sqlglot.transpile(q, read="bigquery", write="duckdb"):
        if re.sub(r"/\*.*?\*/|--[^\n]*", "", st, flags=re.S).strip(): out.append(con.sql(st).df())
    return out
def one(a):
    import pandas as pd; warnings.filterwarnings("ignore"); sec, body = a; ns, out = {}, []; build._prelude(ns); os.makedirs(f"{build.IMG_DIR}/{sec}", exist_ok=True); os.chdir(f"{build.IMG_DIR}/{sec}")
    last = ""
    for m in re.finditer(r"^```([^\n]*)\n(.*?)^```", body, re.S | re.M):
        info = m[1].split()
        if info[:1] == ["python"] and "skip" not in info:
            b = io.StringIO()
            try:
                with contextlib.redirect_stdout(b), contextlib.redirect_stderr(io.StringIO()): exec(m[2], ns)
            except Exception as e: b.write(f"!! {e!r}")
            last = b.getvalue()
        elif info[:2] == ["sql", "alt"]:
            if not {"customers", "txns"} <= set(ns):
                from kdata import make_kcard
                for k, v in make_kcard(seed=2026).items(): ns.setdefault(k, v)
            if sec in EXTRA: ns.update(EXTRA[sec](ns))
            pd.set_option("display.width", 200); pd.set_option("display.max_columns", 30); out.append(f"── {sec} | 파이썬\n{last.rstrip()}")
            try: out += ["   SQL\n" + d.to_string(max_rows=16) for d in run_sql(m[2], ns)]
            except Exception as e: out.append(f"   SQL 오류 {str(e)[:600]}")
    return "\n".join(out)
if __name__ == "__main__":
    J = []
    for q in range(1, 9):
        for k, s in json.load(open(f"{ROOT}/site/book/q{q}.json", encoding="utf-8")).items():
            if k in NEW and (len(sys.argv) < 2 or re.search(sys.argv[1], k)): J.append((k, s["body"]))
    with ProcessPoolExecutor(os.cpu_count()) as p:
        for t in p.map(one, J): print(t)
