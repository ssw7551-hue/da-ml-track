"""v85~v92 내용 대조: 코드·출력·수식·연습·목표가 v84와 같은지, 넣은 글이 빠짐없는지 센다. 사용: python3 code/v85_check.py 1 2 …"""
import json, os, re, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = 0
for q in sys.argv[1:]:
    a = json.loads(subprocess.check_output(["git", "show", f"1ca231d:site/book/q{q}.json"], cwd=R)); b = json.load(open(f"{R}/site/book/q{q}.json", encoding="utf-8"))
    assert list(a) == list(b); long = nw = 0
    for k in a:
        x, y = a[k], b[k]
        for f in x:
            if f in ("body", "practice"): continue
            assert x[f] == y[f], (k, f)
        assert 2 <= len(y["use"]) <= 3 and 60 <= len(y["easy"]) <= 330, (k, len(y["use"]), len(y["easy"]))
        nb = re.sub(r"\n```walk\n.*?\n```", "", y["body"], flags=re.S); nb = re.sub(r"\n*> \*\*말로 하면\*\*[^\n]*", "", nb)
        sq = lambda t: re.sub(r"\s+", "", re.sub(r"\n(- |>\n> )(?=[①-⑨] )", "\n", t))
        if sq(x["body"]) != sq(nb): bad += 1; print("글 달라짐", k)
        for pat in (r"```(?!walk)\w+[^\n]*\n.*?```", r"\$\$.+?\$\$"):
            if re.findall(pat, x["body"], re.S) != re.findall(pat, nb, re.S): bad += 1; print("코드·수식 달라짐", k)
        if sq(x["practice"]) != sq(y["practice"]): bad += 1; print("실무 달라짐", k)
        nw += y["body"].count("```walk\n")
        t = re.sub(r"```.*?```", "\n\n", y["body"], flags=re.S)
        for p in re.split(r"\n\s*\n|\n>\n|\n(?=\s*[-#$|>]|\d+\. )|\$\$.+?\$\$", t, flags=re.S):
            if len(p.strip()) > 300 and not p.strip().startswith("|"): long += 1; print("긴 문단", k, len(p), p.strip()[:40])
    print(f"{q}권 절 {len(b)} 코드 따라가기 {nw} 긴 문단 {long} 말로 하면 {sum(v['body'].count('> **말로 하면**') for v in b.values())}")
print("문제", bad); sys.exit(bool(bad))
