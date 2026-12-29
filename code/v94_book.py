"""교재 글을 쉬운 말로 바꾼다. text/easy/<절>.md 의 {{code N}}·{{math N}}·{{table N}} 자리에 v92(41441f8) 원본 조각을 그대로 끼운다.
빠지거나 두 번 쓰인 조각, 원본에 없던 숫자가 있으면 멈춘다. 사용: python3 code/v94_book.py (여러 번 돌려도 같다)"""
import collections, glob, json, os, re, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BASE = "41441f8"
PART = {"code": r"^```.*?^```", "math": r"\$\$.*?\$\$", "table": r"^\|.*(?:\n\|.*)+"}
NEW_NUM = {"q1-center": {"2.9": "20만 원 넘는 승인 비율(figs_v94.center)", "20": "그림 축 20만 원", "2": "거리 2배", "4": "벌 4배", "150": "100×1.5", "75": "100×0.75", "100": "예시 시작값", "10000": "코드의 10_000"}}
SWAP = [  # 그림을 다시 그려서 바뀐 말
    ("# 그림 만들기(교재 그림과 같은 코드)", "# 같은 내용을 간단히 그리는 코드(교재 그림은 모양만 더 다듬었어요)", {"q1-kcard-monthly.png", "q1-dist-1.png"}),
    ("평균(점선 4.6일)", "평균(빨간 선 4.6일)", {"q1-dist"})]
nums = lambda t: set(re.sub(r"(?<=\d),(?=\d{3})", "", x) for x in re.findall(r"\d[\d,]*(?:\.\d+)?", re.sub(r"book/img/\S+|\{\{.*?\}\}", "", t)) for x in [x.rstrip(",")])
def split(body):
    P = {"code": re.findall(PART["code"], body, re.S | re.M)}; rest = re.sub(PART["code"], "", body, flags=re.S | re.M)
    P["math"] = re.findall(PART["math"], rest, re.S); P["table"] = re.findall(PART["table"], rest, re.M); return P
def build(sec, old, src):
    top, *more = re.split(r"^=== (\w+)\n", src, flags=re.M); P = split(old["body"]); used = collections.Counter(re.findall(r"\{\{(\w+) (\d+)\}\}", top))
    want = {(k, str(i)) for k, v in P.items() for i in range(len(v))}
    assert set(used) == want and max(used.values()) == 1, (sec, want ^ set(used))
    new = dict(old); body = re.sub(r"\{\{(\w+) (\d+)\}\}", lambda m: P[m[1]][int(m[2])], top).strip() + "\n"
    new["body"] = body if old["body"].endswith("\n") else body.rstrip("\n")
    for k, v in zip(more[::2], more[1::2]): new[k] = [x[2:] for x in v.strip().splitlines()] if k == "goals" else v.strip()
    allold = json.dumps([old[k] for k in ("body", "practice", "pitfalls", "goals", "easy")], ensure_ascii=False)
    extra = nums(top + "".join(more[1::2])) - nums(allold) - set(NEW_NUM.get(sec, {})); assert not extra, (sec, "원본에 없는 숫자", extra)
    lost = nums(re.sub(PART["code"], "", old["body"], flags=re.S | re.M)) - nums(new["body"]); print(sec, "빠진 숫자", lost or "없음")
    assert split(new["body"]) == P; return new
for q in range(1, 9):
    p = f"site/book/q{q}.json"; raw = subprocess.check_output(["git", "show", f"{BASE}:{p}"], cwd=ROOT).decode(); D = json.loads(raw)
    enc = next(f for f in (lambda d: json.dumps(d, ensure_ascii=False), lambda d: json.dumps(d, ensure_ascii=False, separators=(",", ":")), lambda d: json.dumps(d, ensure_ascii=False, indent=1)) if f(D) == raw.rstrip("\n"))
    for a, b, where in SWAP:
        for sec, v in D.items():
            if any(w == sec for w in where): v["body"] = v["body"].replace(a, b)
            for w in where:
                if w.endswith(".png"): v["body"] = v["body"].replace(f"```python fig {w}\n{a}", f"```python fig {w}\n{b}")
    for f in sorted(glob.glob(os.path.join(ROOT, f"text/easy/q{q}-*.md"))):
        sec = os.path.basename(f)[:-3]; D[sec] = build(sec, D[sec], open(f, encoding="utf-8").read())
    out = enc(D) + ("\n" if raw.endswith("\n") else "")
    open(os.path.join(ROOT, p), "w", encoding="utf-8").write(out)
