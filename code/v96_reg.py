"""회귀 그림과 설명(text/reg.md)을 교재에 끼운다. v94_book.py 다음에 돌린다: python3 code/v94_book.py && python3 code/v96_reg.py
'@@ 절 | 소제목'이면 그 소제목 글의 끝에, '@@ 절 | 심화'면 마지막 '더 깊이' 뒤에 넣는다. 원래 글은 한 글자도 바꾸지 않는다."""
import json, os, re, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D, ENC, used = {}, {}, set()
P = lambda q: os.path.join(ROOT, f"site/book/q{q}.json")
for q in (1, 2, 3):
    raw = open(P(q), encoding="utf-8").read(); D[q] = json.loads(raw)
    f = next(f for f in (lambda d: json.dumps(d, ensure_ascii=False), lambda d: json.dumps(d, ensure_ascii=False, separators=(",", ":")), lambda d: json.dumps(d, ensure_ascii=False, indent=1)) if f(D[q]) == raw.rstrip("\n")); ENC[q] = (f, raw.endswith("\n"))
for head, text in re.findall(r"^@@ ([^\n]+)\n(.*?)(?=^@@ |\Z)", open(os.path.join(ROOT, "text/reg.md"), encoding="utf-8").read(), re.S | re.M):
    sec, where = [x.strip() for x in head.split("|", 1)]; s = D[int(sec[1])][sec]; text = text.strip()
    if text in s["body"]: raise SystemExit(f"{sec}: 이미 들어 있어요. v94_book.py를 먼저 돌려 주세요")
    B = re.split(r"(?m)^(?=### )", s["body"]); ix = [i for i, b in enumerate(B) if b.startswith("### 더 깊이" if where == "심화" else "### " + where)]
    if where == "심화" and not ix: ix = [next(i for i, b in enumerate(B) if b.startswith("### 데이터 분석에서는")) - 1]
    assert ix and (where == "심화" or len(ix) == 1), (sec, where, len(ix)); i = ix[-1]; end = "" if i == len(B) - 1 and not B[i].endswith("\n") else "\n\n"
    B[i] = B[i].rstrip("\n") + "\n\n" + text + end; s["body"] = "".join(B); used |= set(re.findall(r"book/img/([\w-]+)\.png", text))
FIGS = set(re.findall(r'@reg\("([\w-]+)"\)', open(os.path.join(ROOT, "kdata/figs_reg.py"), encoding="utf-8").read()))
allb = " ".join(open(f, encoding="utf-8").read() for f in glob.glob(P("*"))); left = [f for f in FIGS - used if f"book/img/{f}.png" not in allb]
assert not left, ("안 쓰인 그림", left); assert all(os.path.exists(os.path.join(ROOT, f"site/book/img/{f}.png")) for f in used)
for q in D: f, nl = ENC[q]; open(P(q), "w", encoding="utf-8").write(f(D[q]) + ("\n" if nl else ""))
print("그림", len(used), "장을 넣었어요. 그림 함수", len(FIGS))
