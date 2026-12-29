"""코드마다 '직접 치기(t)'·'복사(c)'를 정하고 코딩테스트형 문제를 넣는다. v103_code.py 다음, v93_ui.py 앞에 돌린다.
typ = 본문의 코드 블록(walk·output 제외)을 순서대로 적은 글자열. ct = text/ct/q<권>.md의 문제. SQL 문제의 결과 표는 kdata로 직접 구해 넣는다."""
import contextlib, io, json, os, re, sys
from typ_auto import classify
BOOKS = range(1, 9)                                                    # 1·2권은 COPY·PRE로, 3권부터는 typ_auto.py의 규칙으로 정한다
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FENCE = re.compile(r"^```(\S*)([^\n]*)\n(.*?)^```", re.S | re.M)
# 복사해도 되는 코드의 순번. 그림(fig)·실행할 수 없는 코드(skip)는 저절로 '복사'가 된다
COPY = {"q1-kdata": "all", "q1-bigdata": "all", "q1-olist": [0], "q1-model": [0, 7, 8], "q1-git": [4, 5], "q1-select": [0], "q1-agg": [0, 9], "q1-join": [0], "q1-pandas": [0],
        "q1-quality": [0, 6], "q1-cte": [0, 3], "q1-center": [1, 2, 6], "q1-spread": [3, 4, 5], "q1-dist": [0, 2, 4], "q1-outlier": [3, 4], "q1-corr": [1, 4, 6, 7], "q1-bq": [0, 5, 6],
        "q1-privacy": [0, 4], "q1-event": [0], "q1-window": [0], "q1-bias": [0, 2, 3, 4, 5], "q1-metric": [3], "q1-unit": [2, 3, 4], "q1-funnel": [0, 6, 8, 9], "q1-cohort": [0, 4, 5],
        "q1-simpson": [2, 3, 4],
        "q2-prob": [3, 5], "q2-sampling": [2, 4], "q2-ci": [4, 5], "q2-bootstrap": [2, 3, 4], "q2-test": [3, 5], "q2-ttest": [3, 4, 5], "q2-chisq": [4, 5], "q2-nonpar": [2, 3, 4], "q2-power": [4],
        "q2-multi": [4], "q2-ab": [3, 4, 5], "q2-srm": [2], "q2-cuped": [1], "q2-bayes": [2, 3], "q2-ratio": [1, 2, 5], "q2-seq": [2, 3, 4, 5], "q2-sqldrill": [0]}
# '가리고 써 보기'에 미리 적어 줄 줄 수: 가상 데이터를 만들거나 표를 정리하는 앞부분. 없으면 화면이 불러오기·예시 표만 골라 준다
PRE = {"q2-sampling": {0: 4, 1: 7}, "q2-bootstrap": {0: 3, 5: 7, 6: 4}, "q2-ttest": {2: 5}, "q2-nonpar": {5: 3, 7: 4}, "q2-power": {1: 8}, "q2-multi": {1: 11}, "q2-ab": {1: 9}, "q2-cuped": {0: 4, 3: 5},
       "q2-bayes": {4: 9}, "q2-ratio": {0: 7, 3: 4}, "q2-seq": {0: 3}}
PREP = re.compile(r'^(ab\["spend"\] = |cq = cq\[cq\.days >= 0\]|ok = txns\[\(txns\.txn_type == "승인"\) & ~txns\.txn_id\.isin\(txns\.orig_txn_id\)\] )')
HOW = """> **코드는 이렇게 연습해요.** '직접 치기'가 붙은 코드는 보면서 한 번 치고, 결과를 먼저 예상한 다음 실행해요. 그다음 **가리고 써 보기**를 눌러 안 보고 다시 써 봐요. '복사해도 돼요'가 붙은 건 준비나 그림 코드라 그대로 복사해요.

"""
def table(code):                                                      # 파이썬 풀이를 돌려 결과 표를 얻는다
    b = io.StringIO()
    with contextlib.redirect_stdout(b): exec(code, dict(NS))
    return b.getvalue().rstrip()
def load():
    sys.path.insert(0, f"{ROOT}/kdata"); import pandas as pd; from kdata import make_app_events, make_guarantee, make_kcard
    pd.set_option("display.unicode.east_asian_width", True); pd.set_option("display.width", 110); return dict(make_kcard(seed=2026), events=make_app_events(seed=2026), guarantee=make_guarantee(seed=2026), pd=pd)
if __name__ == "__main__":
    NS = load(); n = {"t": 0, "c": 0}; n_ct = 0
    for Q in BOOKS:
        path = f"{ROOT}/site/book/q{Q}.json"; raw = open(path, encoding="utf-8").read(); B = json.loads(raw)
        if Q > 2:
            bl = [(k, m[1], m[2], m[3].rstrip("\n")) for k, v in B.items() for m in FENCE.finditer(v["body"]) if m[1] not in ("walk", "output")]
            for v in B.values(): v["typ"] = ""; v.pop("ct", None); v.pop("pre", None)
            for (k, *_), (t, p) in zip(bl, classify(bl)):
                if p: B[k].setdefault("pre", {})[str(len(B[k]["typ"]))] = p
                B[k]["typ"] += t; n[t] = n.get(t, 0) + 1
        for k, v in B.items() if Q < 3 else ():
            ms = [m for m in FENCE.finditer(v["body"]) if m[1] not in ("walk", "output")]; c = COPY.get(k, []); s = ""; pre = dict(PRE.get(k, {}))
            assert c == "all" or not c or max(c) < len(ms), k
            for i, m in enumerate(ms):
                s += "-" if m[1] not in ("python", "sql", "bash") else "c" if c == "all" or i in c or " fig" in " " + m[2].strip() or "skip" in m[2].split() else "t"
                if Q > 1 and s[-1] == "t" and i not in pre: hit = [j for j, l in enumerate(m[3].split("\n"), 1) if PREP.match(l)]; pre.update({i: hit[-1]} if hit else {})
            assert all(s[i] == "t" for i in pre), (k, pre); v["typ"] = s; v.pop("ct", None)
            if pre: v["pre"] = {str(i): x for i, x in sorted(pre.items())}
            n = {x: n[x] + s.count(x) for x in n}
        if Q == 1: b = B["q1-frame"]["body"]; i = b.index("```sql"); i = b.rindex("\n\n", 0, i) + 2; B["q1-frame"]["body"] = b[:i] + HOW + b[i:]
        for head, text in re.findall(r"^@@ ([^\n]+)\n(.*?)(?=^@@ |\Z)", open(f"{ROOT}/text/ct/q{Q}.md", encoding="utf-8").read(), re.S | re.M):
            sec, title, lang, mins = [x.strip() for x in head.split("|")]; q, a = [x.strip() for x in text.split("\n---\n")]
            if lang == "SQL": q += "\n\n**이 결과가 나오면 맞아요.**\n\n```output\n" + table(re.search(r"```python alt\n(.*?)```", a, re.S)[1]) + "\n```"
            B[sec].setdefault("ct", []).append({"t": title, "lang": lang, "min": int(mins), "q": q, "a": a}); n_ct += 1
        enc = next(f for f in (lambda d: json.dumps(d, ensure_ascii=False), lambda d: json.dumps(d, ensure_ascii=False, separators=(",", ":")), lambda d: json.dumps(d, ensure_ascii=False, indent=1)) if f(json.loads(raw)) == raw.rstrip("\n"))
        open(path, "w", encoding="utf-8").write(enc(B) + ("\n" if raw.endswith("\n") else ""))
    print("직접 치기", n["t"], "| 복사", n["c"], "| 코딩테스트", n_ct, "문제")
