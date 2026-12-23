import sys, io, contextlib, matplotlib; matplotlib.use("Agg")
sys.path.insert(0, "../code"); from q4_code2 import NEW
for k, (note, steps) in NEW.items():
    ns = {}
    for n, (code, ex) in enumerate(steps):
        if "pyspark" in code: print(f"-- {k}[{n}] skip(pyspark)"); continue
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf): exec(code, ns)
            print(f"== {k}[{n}] OK\n", buf.getvalue().strip()[-1500:])
        except Exception as e:
            print(f"!! {k}[{n}] {type(e).__name__}: {e}")
