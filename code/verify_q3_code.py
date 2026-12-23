import json, sys, io, contextlib, traceback, matplotlib; matplotlib.use("Agg")
s = open("../site/index.html", encoding="utf-8").read()
def get(k):
    i = s.find(f'"{k}": {{"lang"'); j = s.index("{", i); d = 0
    for x in range(j, len(s)):
        if s[x] == "{": d += 1
        elif s[x] == "}":
            d -= 1
            if d == 0: return json.loads(s[j:x + 1])
seqs = [["q3-linreg", "q3-diag", "q3-interact", "q3-collinear", "q3-poisson", "q3-aic", "q3-regul", "q3-ts"],
        ["q3-logit", "q3-classeval", "q3-cv", "q3-modelcmp", "q3-leak", "q3-tree", "q3-mlflow", "q3-feature", "q3-imbal", "q3-explain", "q3-surv"],
        ["q3-anom"]]
for seq in seqs:
    ns = {}
    for k in seq:
        for n, st in enumerate(get(k)["steps"]):
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf): exec(st["code"], ns)
                out = buf.getvalue().strip()
                print(f"== {k}[{n}] OK", out[-700:])
            except Exception as e:
                print(f"!! {k}[{n}] {type(e).__name__}: {e}")
