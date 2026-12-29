"""교재 코드에 SQL·Python 짝을 채우고 느린 코드를 고친다. v96_reg.py 다음에 돌린다: python3 code/v103_code.py
text/code/fix.md = 고칠 코드(옛 글 → 새 글), sql.md = 파이썬 옆에 놓을 SQL, py.md = SQL 옆에 놓을 파이썬.
@@ 절 | 자리(body, exN, 'body*'는 여러 곳) | 그 코드 블록 안에만 있는 글. 자리를 못 찾거나 두 곳이면 멈춘다."""
import glob, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D, ENC = {}, {}
P = lambda q: os.path.join(ROOT, f"site/book/q{q}.json"); T = lambda n: open(os.path.join(ROOT, "text/code", n), encoding="utf-8").read()
for q in range(1, 9):
    raw = open(P(q), encoding="utf-8").read(); D[q] = json.loads(raw)
    ENC[q] = (next(f for f in (lambda d: json.dumps(d, ensure_ascii=False), lambda d: json.dumps(d, ensure_ascii=False, separators=(",", ":")), lambda d: json.dumps(d, ensure_ascii=False, indent=1)) if f(d := D[q]) == raw.rstrip("\n")), raw.endswith("\n"))
SEC = {k: v for d in D.values() for k, v in d.items()}
FENCE = re.compile(r"^```(\w+)([^\n]*)\n(.*?)^```[ \t]*$", re.S | re.M)
SKIP = {"q1-bq", "q4-dbt", "q8-bigml"}                              # 파일이나 표가 없어 여기서 실행할 수 없는 코드
def get(sec, w): return SEC[sec]["body"] if w.startswith("body") else SEC[sec]["exercises"][int(w[2:]) - 1]["a"]
def put(sec, w, t):
    if w.startswith("body"): SEC[sec]["body"] = t
    else: SEC[sec]["exercises"][int(w[2:]) - 1]["a"] = t
def used(t, key): return re.sub(r"[(.\s]+$", "", key.strip()).lstrip(".") in t
n_fix = 0
for sec, w, why, old, new in re.findall(r"^@@ (\S+) \| (\S+) \| ([^\n]*)\n<<<\n(.*?)\n===\n(.*?)\n>>>$", T("fix.md"), re.S | re.M):
    t = get(sec, w); c = t.count(old); assert c == 1 or (w == "body*" and c > 1), (sec, w, why, c, old[:60]); put(sec, w, t.replace(old, new)); n_fix += 1
    t = get(sec, w)
    if new not in t: continue
    # 바뀐 코드에서 사라진 함수의 풀이를 지운다(예: lambda)
    i = t.index(new); a = t.find("```walk\n", i); b = t.find("```python", i)
    if "```" in old or a < 0 or 0 <= b < a: continue
    e = t.index("```", a + 8); st = t.rfind("```python", 0, i); code, wk = t[st:a], t[a:e]
    m = re.search(r"^\?\? (.*)$", wk, re.M)
    if m:
        L = m[1].split(" ;; "); keep = [x for x in L if used(code, x.split(" = ")[0]) or not used(old, x.split(" = ")[0])]
        if keep != L: put(sec, w, t[:a] + (wk.replace(m[0], "?? " + " ;; ".join(keep)) if keep else wk.replace(m[0] + "\n", "")) + t[e:])
n_smf = 0
for s in SEC.values():                                               # 쓰지 않는 statsmodels 불러오기(약 1초)를 뺀다
    b = s.get("body", ""); line = "import statsmodels.formula.api as smf\n"
    if line in b and "smf." not in b.replace("```walk", ""): n_smf += b.count(line); s["body"] = b.replace(line, "")
def pair(name, lang):
    n = 0
    for head, text in re.findall(r"^@@ ([^\n]+)\n(.*?)(?=^@@ |\Z)", T(name), re.S | re.M):
        sec, w, key = [x.strip() for x in head.split("|", 2)]; t = get(sec, w); H = [m for m in FENCE.finditer(t) if key in m[3] and m[1] != "walk" and m[1] != "output"]
        assert len(H) == 1, (sec, w, key, len(H)); m = H[0]; assert m[1] != lang, (sec, w)
        info = "" if m[2].strip().startswith("solo") else m[2]; assert not info.strip() or info.strip() == "skip", (sec, info)
        assert not re.match(r"\s*```\w+ alt", t[m.end():]), (sec, w, "이미 짝이 있어요")
        extra = " skip" if lang == "python" and sec in SKIP else ""
        put(sec, w, t[:m.start()] + f"```{m[1]}{info}\n{m[3]}```\n```{lang} alt{extra}\n{text.strip()}\n```" + t[m.end():]); n += 1
    return n
a, b = pair("sql.md", "sql"), pair("py.md", "python")
s = SEC["q1-model"]; m = re.search(r"(g\.valid_to;[^\n]*\n```\n)(```walk\n.*?^```\n)```python skip\n(.*?^```\n)", s["body"], re.S | re.M)   # 떨어져 있던 짝을 붙인다
s["body"] = s["body"][:m.start()] + m[1] + "```python alt skip\n" + m[3] + m[2] + s["body"][m.end():]
left = []
for k, s in SEC.items():
    for w, t in [("body", s.get("body", ""))] + [(f"ex{i + 1}", e.get("a", "")) for i, e in enumerate(s.get("exercises") or [])]:
        M = list(FENCE.finditer(t))
        for i, m in enumerate(M):
            if m[1] == "sql" and "alt" not in m[2] and not (i + 1 < len(M) and M[i + 1][1] == "python" and "alt" in M[i + 1][2]): left.append((k, w, m[3][:50]))
assert not left, ("파이썬 짝이 없는 SQL", left)
for q in D: f, nl = ENC[q]; open(P(q), "w", encoding="utf-8").write(f(D[q]) + ("\n" if nl else ""))
print(f"고친 코드 {n_fix}곳 | 안 쓰는 불러오기 {n_smf}줄 뺌 | SQL 짝 {a}개, 파이썬 짝 {b}개 추가 | 짝 없는 SQL {len(left)}개")
