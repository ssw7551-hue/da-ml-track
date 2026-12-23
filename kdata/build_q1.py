import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import build
BOOK = os.environ.get("BOOK", "q1"); W = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "work", BOOK)
os.chdir(os.path.join(W))
ids = sys.argv[1:]
for cid in ids:
    body = open(f"{cid}.md", encoding="utf-8").read()
    built, outs = build(body, cid)
    open(f"{cid}.built.md", "w", encoding="utf-8").write(built)
    open(f"{cid}.out", "w", encoding="utf-8").write("\n=====\n".join(outs))
    print(cid, "ok", len(outs))
