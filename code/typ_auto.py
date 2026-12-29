"""3~8권 코드의 '직접 치기'와 준비 줄을 정하는 규칙(v105_type.py가 쓴다).
준비 줄 = 불러오기·설정, 가상 데이터를 만드는 줄, 같은 권의 여러 절에 똑같이 나오는 앞부분.
복사 = 준비 줄을 뺀 핵심이 너무 길거나, 안에서 난수를 다시 뽑는 모의실험이거나, 핵심이 없는 코드."""
import ast, re
GEN = re.compile(r"\b(r|rng|g)\.(normal|random|uniform|integers|poisson|lognormal|gamma|beta|choice|exponential|binomial|zipf|negative_binomial|permutation|standard_t|geometric)\(|default_rng|make_(?!pipeline)\w+\(|train_test_split|load_digits|manual_seed|torch\.randn?\(|set_num_threads|simplefilter|set_option|filterwarnings|set_printoptions|w\.data\(|datasets\.")
MAXCORE = 14
def core_lines(ls): return [l for l in ls if l.strip() and not l.strip().startswith(("#", "--", "import ", "from "))]
def prep_py(code):                                                    # 앞에서부터 이어지는 준비 줄 수
    try: body = ast.parse(code).body
    except SyntaxError: return 0
    last = 0
    for x in body:
        src = ast.get_source_segment(code, x) or ""
        if isinstance(x, (ast.Import, ast.ImportFrom)): last = x.end_lineno; continue
        if isinstance(x, (ast.For, ast.While, ast.FunctionDef, ast.ClassDef, ast.With)) or "print(" in src: break
        if GEN.search(src) and not (" for _ in range(" in src): last = x.end_lineno
    ls = code.split("\n")
    return last if core_lines(ls[:last]) else 0
def simulates(code):                                                  # 반복 안에서 난수를 다시 뽑거나 모형을 여러 번 학습하는가
    try: t = ast.parse(code)
    except SyntaxError: return True
    for x in ast.walk(t):
        if isinstance(x, (ast.For, ast.ListComp, ast.GeneratorExp)):
            src = ast.get_source_segment(code, x) or ""
            if re.search(r"\b(r|rng)\.\w+\(|default_rng|make_classification", src): return True
    return bool(re.search(r"def (make_|gen\b|data\b)", code))
def common_prefix(codes):                                             # 다른 절에 같은 앞부분이 3줄 넘게 있으면 그 줄 수
    L = [c.split("\n") for c in codes]; out = []
    for i, a in enumerate(L):
        best = 0
        for j, b in enumerate(L):
            if i != j:
                n = 0
                while n < min(len(a), len(b)) and a[n] == b[n]: n += 1
                best = max(best, n)
        out.append(best if len(core_lines(a[:best])) >= 3 else 0)
    return out
COPY = {"q3-imbal": [0], "q4-spark": [0], "q4-dbt": [0, 10], "q4-ltv": [1], "q4-apiportal": "all", "q4-apikosis": "all", "q4-apidatalab": "all", "q4-apisteam": "all", "q4-pfpolicy": "all",
        "q4-pfinterest": "all", "q4-pfpipe": "all", "q6-aidata": [0, 1], "q6-choose": "all", "q7-transfer": [0, 2], "q7-finxai": "all", "q7-ssl": "all", "q7-lora": "all",
        "q8-track": [1], "q8-bigml": [0], "q8-docker": [1], "q8-serve": [1, 2]}           # API·따로 설치할 것이 필요하거나 앞 코드 없이 못 도는 것
def classify(blocks):                                                 # [(절, 언어, 옵션, 코드)] → [(t|c|-, 준비 줄 수)]
    pre = common_prefix([b[3] if b[1] == "python" else str(i) for i, b in enumerate(blocks)]); out = []
    seen = {}
    for (sec, lang, opt, code), cp in zip(blocks, pre):
        ls = code.split("\n"); k = seen[sec] = seen.get(sec, -1) + 1; c = COPY.get(sec, [])
        if (c == "all" or k in c) and lang in ("python", "sql", "bash"): out.append(("c", 0)); continue
        if lang not in ("python", "sql", "bash"): out.append(("-", 0)); continue
        if "fig" in opt.split() or "skip" in opt.split(): out.append(("c", 0)); continue
        if lang != "python": out.append(("t" if len(core_lines(ls)) <= 16 else "c", 0)); continue
        p = max(cp, prep_py(code))
        while p and p < len(ls) and ls[p][:1].isspace(): p += 1
        n = len(core_lines(ls[p:]))
        try: ast.parse("\n".join(ls[:p]))
        except SyntaxError: p = prep_py(code); n = len(core_lines(ls[p:]))
        shown = all(l.lstrip().startswith("print(") for l in core_lines(ls[p:]))      # 준비 뒤에 출력만 남으면 칠 것이 없다
        out.append(("c", 0) if n > MAXCORE or n == 0 or (p >= 8 and shown) or "def make_loans" in code or simulates("\n".join(ls[p:]) if p else code) else ("t", p if core_lines(ls[:p]) else 0))
    return out
