"""text/exam/mock.md 읽기. 회마다 단답 6개(@@ 글id)와 서술형 1개(@@w 글id)"""
import os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read():
    out = []
    for m in re.split(r"^# (?=m-)", open(f"{R}/text/exam/mock.md", encoding="utf-8").read(), flags=re.M)[1:]:
        head, rest = m.split("\n", 1); mid, sub, no = [x.strip() for x in head.split("|")]; quiz, write = [], []
        for w, sec, q, a in re.findall(r"^@@(w?) ([a-z]-\w+)\nQ: (.*?)\nA: (.*?)(?=^@@|\Z)", rest, re.S | re.M):
            a, *c = re.split(r"\n^C: ", a.strip(), flags=re.M); (write if w else quiz).append(dict(s=sec, q=q.strip(), a=a.strip(), **({"c": [x.strip() for x in c]} if w else {})))
        assert len(quiz) == 6 and len(write) == 1 and len(write[0]["c"]) == 4, (mid, len(quiz), len(write)); out.append(dict(id=mid, sub=sub, no=int(no), quiz=quiz, write=write[0]))
    return out
