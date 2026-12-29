"""'논문 읽기' 파트를 만든다. v99_exam.py 다음, 맨 마지막에 돌린다.
1) text/papers/NN-*.md 의 코드를 실제로 돌려 결과를 본문에 끼우고 site/papers/papers.json 을 쓴다
2) text/papers/links.md 의 짧은 요약을 교재 절의 '심화 보기' 맨 끝에 붙인다(다른 글은 건드리지 않는다)
3) site/index.html 에 '논문 읽기' 메뉴와 화면을 더한다"""
import glob, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = "import sys,io,json,contextlib as c\nG={'__name__':'__main__'};O=[]\nfor b in json.load(sys.stdin):\n    f=io.StringIO()\n    with c.redirect_stdout(f): exec(compile(b,'<본문>','exec'),G)\n    O.append(f.getvalue().rstrip())\nprint(json.dumps(O))"
KEYS = ["cite", "easy", "terms", "body", "related", "ct", "say"]
def build(f):
    t = open(f, encoding="utf-8").read(); m = re.match(r"# (p-\w+) \| (.+?) \| (.+)\n", t); assert m, f
    P = {k: v.strip() for k, v in re.findall(r"^@@(\w+)\n(.*?)(?=^@@\w+$|\Z)", t[m.end():], re.S | re.M)}; assert list(P) == KEYS, (f, list(P))
    code = re.findall(r"```python\n(.*?)```", P["body"], re.S); assert code and sum(c.strip().count("\n") + 1 for c in code) <= 40, (f, "코드 40줄")
    r = subprocess.run([sys.executable, "-c", RUN], input=json.dumps(code), capture_output=True, text=True, timeout=120, env={**os.environ, "PYTHONHASHSEED": "0"}); assert r.returncode == 0, (f, r.stderr[-900:])
    out = iter(json.loads(r.stdout)); body = re.sub(r"```python\n.*?```", lambda x: x[0] + f"\n```output\n{next(out)}\n```", P["body"], flags=re.S)
    for i in re.findall(r"\]\((papers/img/[\w-]+\.png)\)", body): assert os.path.exists(f"{R}/site/{i}"), (f, i)
    title, who, status, *links = P["cite"].split("\n"); links = [x.split(" = ") for x in links]; assert all(u.startswith("https://") for _, u in links), f
    ct = []
    for x in re.split(r"(?m)^(?=[^\n|`]+ \| \d+$)", P["ct"]):
        if x.strip(): h, x = x.split("\n", 1); n, mi = h.split(" | "); q, a = x.split("\n---\n"); ct.append(dict(t=n, lang="Python", min=int(mi), q=q.strip(), a=a.strip()))
    say = P["say"].split("\n"); assert len(ct) == 1 and len(say) == 3 and body.count("<mark>") == 1, f
    main = re.sub(r"^### 더 깊이.*?(?=^### (?!더 깊이)|\Z)", "", body, flags=re.S | re.M); n = len(re.sub(r"```.*?```|!\[.*?\]\(.*?\)|\s", "", main, flags=re.S))
    return dict(id=m[1], t=m[2], g=m[3], min=round(1 + n / 250 + sum(c.count("\n") for c in code) / 10), paper=title, who=who, status=status, links=links, easy=P["easy"], terms=[x.split(" = ", 1) for x in P["terms"].split("\n")], body=body, typ="t" * len(code), related=P["related"].split(" | "), ct=ct, say=say)
with ThreadPoolExecutor(3) as ex: L = list(ex.map(build, sorted(glob.glob(f"{R}/text/papers/[0-9]*.md"))))
json.dump({"list": L}, open(f"{R}/site/papers/papers.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); print("site/papers/papers.json", [(x["id"], x["min"]) for x in L])

# 교재 '심화 보기' 끝에 요약 붙이기
IDS = {x["id"]: x for x in L}; links = re.findall(r"^@@ (\S+) \| (\S+) \| ([^\n]+)\n(.*?)(?=^@@ |\Z)", open(f"{R}/text/papers/links.md", encoding="utf-8").read(), re.S | re.M)
assert {(s, p) for s, p, *_ in links} == {(s, x["id"]) for x in L for s in x["related"]}
for q in range(1, 9):
    path = f"{R}/site/book/q{q}.json"; raw = open(path, encoding="utf-8").read(); B = json.loads(raw); hit = [x for x in links if x[0] in B]
    if not hit: continue
    enc = next(f for f in (lambda d: json.dumps(d, ensure_ascii=False), lambda d: json.dumps(d, ensure_ascii=False, separators=(",", ":")), lambda d: json.dumps(d, ensure_ascii=False, indent=1)) if f(B) == raw.rstrip("\n"))
    for sec, pid, title, text in hit:
        v = B[sec]; assert "papers" not in v, "v94_book.py부터 다시 돌려 주세요"; assert 100 < len(text) < 330, (sec, len(text))
        v["body"] = v["body"].rstrip("\n") + f"\n\n### 더 깊이: 논문으로 보기 · {title}\n{text.strip()}\n"; v["papers"] = [[pid, IDS[pid]["t"]]]
    open(path, "w", encoding="utf-8").write(enc(B) + ("\n" if raw.endswith("\n") else "")); print(f"q{q}", [x[0] for x in hit])

s = open(f"{R}/site/index.html", encoding="utf-8").read(); assert "viewExam" in s and "viewPapers" not in s, "v99_exam.py를 먼저 돌려 주세요"
def sub(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
sub("rub: {}, last: null } });", "rub: {}, last: null }, papers: { read: {}, last: null } });")
sub("    proj: s.proj && typeof", '''    papers: (p => ({ read: { ...(p.read || {}) }, last: typeof p.last === "string" ? p.last : null }))(s.papers && typeof s.papers === "object" ? s.papers : {}),
    proj: s.proj && typeof''')
sub('  { id: "lab", label: "개념 실험실" },\n', '  { id: "papers", label: "논문 읽기" },\n  { id: "lab", label: "개념 실험실" },\n')
sub('  if (id === "exam") examId = opts.sec || null;', '  if (id === "exam") examId = opts.sec || null;\n  if (id === "papers") paperId = opts.sec || null;')
sub("exam: viewExam, concept", "exam: viewExam, papers: viewPapers, concept")
sub('  else if (current === "project" && PROJ_BY_ID[projectId])', '  else if (current === "papers" && paperId) parts.push(h("button", { onclick: () => go("papers") }, "← 논문 읽기"));\n  else if (current === "project" && PROJ_BY_ID[projectId])')
sub('h("div", { class: "fold-b" }, parts.deep.firstChild ? parts.deep : null, h("div", { class: "md" }, h("h3", null, "참고 자료"),', 'h("div", { class: "fold-b" }, parts.deep.firstChild ? parts.deep : null, B.papers ? h("div", { class: "row p-go" }, ...B.papers.map(([id, t]) => h("button", { class: "btn", type: "button", onclick: () => openPaper(id) }, `논문 글 읽기: ${t} →`))) : null, h("div", { class: "md" }, h("h3", null, "참고 자료"),')
sub('      fold("로드맵 보는 법",', '      fold("논문 읽기", "교재를 읽고 더 깊이 가고 싶을 때", h("p", { class: "fg2" }, "교재에서 배운 개념이 최신 연구에서 어떻게 쓰이는지 봐요. 결과만 외우지 않고, 어디까지 믿을 수 있는지 따지고 짧은 코드로 직접 확인해요."), h("div", { class: "row" }, h("button", { class: "btn", type: "button", onclick: () => go("papers") }, "논문 읽기 열기 →"))),\n      fold("로드맵 보는 법",')
sub("/* ───────── 분석법 모음집 ───────── */", r'''/* ───────── 논문 읽기 ───────── */
// 본문은 papers/papers.json, 읽음 기록은 state.papers. 코딩테스트 기록은 교재와 같은 자리(state.book.ct)에 논문 글 id로 둔다
let PAPERS = null, papersLoad = "", paperId = null;
async function loadPapers() {
  if (papersLoad) return;
  papersLoad = "loading";
  try { const r = await fetch("papers/papers.json", { cache: "no-cache" }); if (!r.ok) throw new Error(String(r.status)); PAPERS = (await r.json()).list; papersLoad = "ok"; }
  catch { papersLoad = "none"; }
  if (current === "papers") render();
}
const openPaper = id => go("papers", { sec: id });
function viewPapers() {
  if (!papersLoad) loadPapers();
  const S = state.papers, intro = h("div", { class: "page-head" }, h("h1", null, "논문 읽기"), h("p", null, "교재에서 배운 개념이 연구에서 어떻게 쓰이는지 봐요. 읽고, 의심하고, 짧은 코드로 직접 확인해요."));
  if (!PAPERS) return [intro, h("p", { class: "muted" }, papersLoad === "none" ? "글을 불러오지 못했어요. 새로고침해 주세요." : "글을 불러오는 중이에요…")];
  const x = PAPERS.find(p => p.id === paperId);
  if (!x) return [intro,
    h("section", { class: "hsec" }, h("div", { class: "hsec-h" }, h("h2", null, `글 ${PAPERS.length}편`), h("p", null, "교재를 한 번 읽은 다음에 보면 좋아요")), h("div", { class: "hlist p-list" }, ...PAPERS.map((p, i) => h("button", { class: "hitem", type: "button", onclick: () => openPaper(p.id) }, h("b", null, p.t), h("span", null, p.g), h("small", null, `${i + 1}편 · ${p.min}분 · ${p.who.split(" · ").pop()}${S.read[p.id] ? " · 읽음 ✓" : ""}`))))),
    h("section", { class: "hsec" }, h("div", { class: "hsec-h" }, h("h2", null, "논문은 이렇게 읽어요")), h("div", null, h("ol", { class: "p-how" },
      ...[["결론을 한 줄로 말해 봐요", "무엇을 물었고 무엇을 알아냈는지부터 잡아요."], ["어디까지 믿을지 따져요", "시험한 기간, 대상, 비교 상대를 봐요. 저자가 밝힌 한계도 꼭 읽어요."], ["핵심만 직접 돌려 봐요", "40줄이 안 되는 코드로 같은 일이 생기는지 확인해요."]].map(([t, d]) => h("li", null, h("b", null, t), h("span", null, d)))),
      h("p", { class: "muted small" }, "논문을 옮기지 않고 우리말로 풀어 쓴 글이에요. 그림과 코드는 새로 만들었어요. 인용할 때는 꼭 원문을 확인해요.")))];
  if (S.last !== x.id) { S.last = x.id; save(); }
  const i = PAPERS.indexOf(x), next = PAPERS[i + 1], prev = PAPERS[i - 1], read = !!S.read[x.id], parts = splitDeep(typedMd(x.body, x.typ), x.id);
  const art = h("article", { class: "chap x-chap" },
    h("section", { class: "p-cite" }, h("p", null, h("b", { lang: "en" }, x.paper)), h("p", { class: "muted" }, `${x.who}. ${x.status}.`), h("div", { class: "row" }, ...x.links.map(([t, u]) => h("a", { href: u, target: "_blank", rel: "noopener noreferrer" }, t + " ↗")))),
    h("div", { class: "intro" }, h("section", { class: "easybox" }, h("h2", null, "쉽게 말하면"), h("p", null, lineMd(x.easy)))),
    h("section", { class: "x-terms" }, h("h2", null, "처음 보는 말"), h("dl", null, ...x.terms.map(([a, b]) => h("div", null, h("dt", null, a), h("dd", null, b))))),
    parts.main,
    ctSection(x, x.ct),
    h("section", { class: "bsec", "data-sec": "면접에서는 이렇게 말해요" }, h("h2", null, "면접에서는 이렇게 말해요"), h("p", { class: "muted x-lead" }, "외우지 말고 뼈대만 가져가요. 직접 돌려 본 숫자를 넣으면 더 좋아요."), h("ol", { class: "p-say" }, ...x.say.map(t => h("li", null, t)))),
    parts.nd ? h("details", { class: "fold deepbox", "data-sec": "심화 보기", ontoggle: ev => { if (ev.currentTarget.open) { mathQueue.push(parts.deep); typesetMath(); } } }, h("summary", null, h("b", null, "심화 보기"), h("small"), h("span", null, `더 깊이 ${parts.nd}개. 처음엔 건너뛰어도 괜찮아요`)), h("div", { class: "fold-b" }, parts.deep)) : null,
    h("section", { class: "bsec", "data-sec": "함께 읽으면 좋은 교재 글" }, h("h2", null, "함께 읽으면 좋은 교재 글"), h("div", { class: "row" }, ...x.related.map(id => h("button", { class: "btn", type: "button", onclick: () => openBook(id) }, BY_ID[id].title + " →")))),
    h("div", { class: "stack", style: "gap:24px" },
      h("div", null, h("button", { class: read ? "btn" : "btn primary", type: "button", onclick: () => { if (read) delete S.read[x.id]; else S.read[x.id] = todayStr(); save(); const y = window.scrollY; render(); window.scrollTo(0, y); } }, read ? "읽음 취소" : "다 읽었어요 ✓")),
      next ? h("button", { class: "next p-next", type: "button", onclick: () => openPaper(next.id) }, h("small", null, `다음 글 · ${i + 2}편 · ${next.min}분`), h("b", null, next.t), h("span", null, next.g)) : null,
      h("div", { class: "book-nav" }, prev ? h("button", { class: "btn quiet", type: "button", onclick: () => openPaper(prev.id) }, `← 이전 글: ${prev.t}`) : h("span"))));
  const heads = [...art.querySelectorAll(":scope > .md > h3"), ...art.querySelectorAll(":scope > [data-sec]")];
  const rail = h("div", { class: "rail" },
    h("details", { class: "local", open: window.innerWidth > 900 }, h("summary", null, "이 글의 목차"), ...heads.map(el => { const b = h("button", { type: "button", onclick: () => el.scrollIntoView({ block: "start" }) }, el.dataset.sec || el.textContent); b._el = el; return b; })),
    h("div", { class: "tools" }, h("button", { class: "btn quiet", type: "button", onclick: () => go("papers") }, "논문 읽기 목록")));
  setTimeout(() => { typesetMath(); spy(); }, 0);
  return [h("div", { class: "book" }, h("div", { class: "chap-head" }, h("p", { class: "meta" }, `논문 읽기 · ${i + 1}편 · ${x.min}분`, read ? " · 읽음 ✓" : ""), h("h1", null, x.t), h("p", { class: "sub" }, x.g)), rail, art)];
}
/* ───────── 분석법 모음집 ───────── */''')
sub(".optsec { margin-top: 8px; }", """.p-cite { border-bottom: 1px solid var(--line); padding: 0 0 20px; margin-bottom: 26px; }
.p-cite p { margin: 0 0 4px; word-break: keep-all; }
.p-next b { word-break: keep-all; }
.p-cite .row { gap: 18px; margin-top: 8px; }
.p-how, .p-say { margin: 0; padding-left: 1.4em; display: grid; gap: 12px; }
.p-how li, .p-say li { word-break: keep-all; }
.p-say li { line-height: 1.7; }
.p-how span { display: block; color: var(--muted); }
.p-how + p { margin-top: 18px; }
.p-list b { word-break: keep-all; }
.p-go { margin: 4px 0 26px; }
.p-go .btn { white-space: normal; text-align: left; }
.optsec { margin-top: 8px; }""")
open(f"{R}/site/index.html", "w", encoding="utf-8").write(s); print("site/index.html", len(s.encode()))
