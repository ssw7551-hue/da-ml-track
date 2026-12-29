"""코딩테스트 문제 채점: SQL 풀이와 파이썬 풀이의 결과가 같은지, 파이썬 함수가 문제의 예시와 맞는지 본다. SQL은 바꾸지 않고 DuckDB로 돌린다."""
import ast, contextlib, io, json, numbers, re, sys
sys.path.insert(0, __file__.rsplit("/", 1)[0]); import duckdb, v105_type as v
NS = v.load(); con = duckdb.connect(); bad = 0
for k in ("customers", "cards", "merchants", "txns", "billing", "complaints", "events", "guarantee"): con.register(k, NS[k])
PAPERS = [(x["id"], x) for x in json.load(open(f"{v.ROOT}/site/papers/papers.json", encoding="utf-8"))["list"]]      # 논문 읽기의 문제도 같이 본다
for sec, s in [x for q in v.BOOKS for x in json.load(open(f"{v.ROOT}/site/book/q{q}.json", encoding="utf-8")).items()] + PAPERS:
    for x in s.get("ct", []):
        ns = dict(NS); py = re.search(r"```python(?: alt)?\n(.*?)```", x["a"], re.S)[1]
        with contextlib.redirect_stdout(io.StringIO()): exec(py, ns)
        if x["lang"] == "SQL":
            d = con.sql(re.search(r"```sql\n(.*?)```", x["a"], re.S)[1]).df(); r = ns["result"]
            norm = lambda t: [[round(float(c), 6) if isinstance(c, numbers.Number) else str(c)[:19].replace(" 00:00:00", "") for c in row] for row in t.itertuples(index=False)]
            ok = norm(d) == norm(r) and list(d.columns) == list(r.columns); print("OK " if ok else "BAD", sec, x["t"], len(d), "행"); bad += not ok
            if not ok: print(d, r, sep="\n")
        else:
            ex = re.search(r"```python\n(.*?)```", x["q"], re.S)[1].split("\n"); n = 0
            for i, l in enumerate(ex):
                if re.match(r"\w+\(", l):
                    call, _, want = l.partition("#"); want = want.strip() or ex[i + 1].lstrip("# "); want = re.split(r"\s{2,}\(", want)[0]
                    got = eval(call, ns); ok = got == ast.literal_eval(want); n += 1; bad += not ok; ok or print("BAD", sec, call, got, want)
                elif l.strip() and not l.startswith("#"): exec(l, ns)
            print("OK " if n else "BAD", sec, x["t"], n, "개 예시"); bad += not n
print("틀린 문제", bad); sys.exit(bool(bad))
