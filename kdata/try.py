import sys, build
cid = sys.argv[1]; q = cid.split("-")[0]
p = f"work/{q}/{cid}.md"
body, outs = build.build(open(p).read(), cid)
open(p.replace(".md", ".built.md"), "w").write(body)
for i, o in enumerate(outs): print(f"--- out {i}\n{o}")
