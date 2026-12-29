"""'필기 대비' 파트를 만든다. 교재(site/book)는 건드리지 않는다.
순서: v94_book.py → v96_reg.py → v93_ui.py → v99_exam.py
1) text/exam/algo/*.md 의 파이썬 코드를 절마다 새 프로세스에서 실제로 돌려 결과를 본문에 끼우고 site/exam/algo.json 을 쓴다
2) site/index.html 에 '필기 대비' 메뉴와 화면을 더한다"""
import glob, json, os, re, subprocess, sys, tempfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = "import sys,io,json,contextlib as c\nG={'__name__':'__main__'};O=[]\nfor b in json.load(sys.stdin):\n    f=io.StringIO()\n    with c.redirect_stdout(f): exec(compile(b,'<본문>','exec'),G)\n    O.append(f.getvalue().rstrip())\nprint(json.dumps(O))"
def build(f):
    t = open(f, encoding="utf-8").read(); m = re.match(r"# (x-\w+) \| (.+?) \| (.+)\n", t); assert m, f
    part = dict(re.findall(r"^@@(\w+)\n(.*?)(?=^@@\w+$|\Z)", t[m.end():], re.S | re.M)); assert list(part) == ["use", "easy", "body", "miss", "quiz", "write"], (f, list(part))
    body = part["body"].strip(); code = re.findall(r"```python\n(.*?)```", body, re.S); r = subprocess.run([sys.executable, "-c", RUN], input=json.dumps(code), capture_output=True, text=True, timeout=120, env={**os.environ, "PYTHONHASHSEED": "0"}); assert r.returncode == 0, (f, r.stderr[-900:]); out = iter(json.loads(r.stdout))
    def fill(m): o = next(out); assert o, (f, "결과가 없는 코드"); return m[0] + f"\n```output\n{o}\n```"
    body = re.sub(r"```python\n.*?```", fill, body, flags=re.S)
    for w in re.findall(r"```walk\n(.*?)```", body, re.S):
        for g in [x for l in w.split("\n") if l.startswith("?? ") for x in l[3:].split(" ;; ")]: assert " = " in g, (f, g)
    imgs = re.findall(r"\]\((exam/img/[\w-]+\.png)\)", body); assert imgs and all(os.path.exists(f"{R}/site/{i}") for i in imgs), (f, imgs)
    for c in re.findall(r"```c\n(.*?)```", body, re.S):          # 읽기용 C 코드도 컴파일해서 정렬이 되는지 본다
        with tempfile.TemporaryDirectory() as d:
            open(d + "/a.c", "w").write("#include <stdio.h>\n" + c + "int main(){int a[]={5,2,9,1,7,3,3};quick(a,0,6);for(int i=0;i<7;i++)printf(\"%d \",a[i]);}")
            subprocess.run(["gcc", "-Wall", "-Werror", "-o", d + "/a", d + "/a.c"], check=True); assert subprocess.run([d + "/a"], capture_output=True, text=True).stdout.split() == list("1233579")
    qa = lambda s: [dict(q=q.strip(), a=a.strip()) for q, a in re.findall(r"^Q: (.*?)\nA: (.*?)(?=^Q: |\Z)", s, re.S | re.M)]
    wr = []
    for x in qa(part["write"]): a, *c = re.split(r"\n?^C: ", x["a"], flags=re.M); wr.append(dict(q=x["q"], a=a.strip(), c=[k.strip() for k in c])); assert len(c) >= 2, (f, x["q"])
    assert len(qa(part["quiz"])) == 3 and len(wr) in (2, 3), f
    main = body.split("### 더 깊이")[0]; n = len(re.sub(r"```.*?```|\s", "", main, flags=re.S)); lines = sum(c.count("\n") for c in re.findall(r"```(?:python|c)\n(.*?)```", main, re.S))
    mins = round(1 + n / 250 + lines / 10)          # 본문 읽기 + 코드 한 줄에 6초
    return dict(id=m[1], t=m[2], g=m[3], min=mins, use=re.findall(r"^- (.+)", part["use"], re.M), easy=part["easy"].strip(), body=body, miss=part["miss"].strip(), quiz=qa(part["quiz"]), write=wr)
secs = [build(f) for f in sorted(glob.glob(f"{R}/text/exam/algo/*.md"))]
os.makedirs(f"{R}/site/exam", exist_ok=True); json.dump({"secs": secs}, open(f"{R}/site/exam/algo.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("site/exam/algo.json", len(secs), "절", [(s["id"], s["min"]) for s in secs])

s = open(f"{R}/site/index.html", encoding="utf-8").read(); assert "viewExam" not in s, "v93_ui.py를 먼저 돌려 주세요"
def sub(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
sub('mustOnly: false }, proj: {} });', 'mustOnly: false }, proj: {}, exam: { read: {}, ex: {}, ans: {}, rub: {}, last: null } });')
sub("    proj: s.proj && typeof", '''    exam: (e => ({ read: { ...(e.read || {}) }, ex: JSON.parse(JSON.stringify(e.ex || {})), ans: { ...(e.ans || {}) }, rub: JSON.parse(JSON.stringify(e.rub || {})), last: typeof e.last === "string" ? e.last : null }))(s.exam && typeof s.exam === "object" ? s.exam : {}),
    proj: s.proj && typeof''')
sub('  { id: "lab", label: "개념 실험실" },\n', '  { id: "exam", label: "필기 대비" },\n  { id: "lab", label: "개념 실험실" },\n')
sub('const MAIN_TABS = ["book", "projects", "methods", "review"];', 'const MAIN_TABS = ["book", "projects", "methods", "review", "exam"];')
sub('  if (id !== "book") showNotes = false;', '  if (id !== "book") showNotes = false;\n  if (id === "exam") examId = opts.sec || null;')
sub("methods: viewMethods, concept", "methods: viewMethods, exam: viewExam, concept")
sub('  } else if (current === "project" && PROJ_BY_ID[projectId])', '  } else if (current === "exam" && examId) parts.push(h("button", { onclick: () => go("exam") }, "← 필기 대비 · 알고리즘과 자료구조"));\n  else if (current === "project" && PROJ_BY_ID[projectId])')
sub('    t.label, t.id === "review" && due', '    t.id === "exam" ? ["필기", h("i", { class: "nx" }, " 대비")] : t.label, t.id === "review" && due')
sub("/* ───────── 분석법 모음집 ───────── */", r'''/* ───────── 필기 대비 ───────── */
// 교재와 섞이지 않는 별도 파트: 본문은 exam/algo.json, 진도와 답안은 state.exam 에만 둔다
let EXAM = null, examLoad = "", examId = null;
async function loadExam() {
  if (examLoad) return;
  examLoad = "loading";
  try { const r = await fetch("exam/algo.json", { cache: "no-cache" }); if (!r.ok) throw new Error(String(r.status)); EXAM = (await r.json()).secs; examLoad = "ok"; }
  catch { examLoad = "none"; }
  if (current === "exam") render();
}
const openExam = id => go("exam", { sec: id });
const EXAM_NEXT = [["전산 필기", "네트워크, 데이터베이스, 보안, 소프트웨어 공학, 운영체제, 프로그래밍 언어, 컴퓨터 구조"], ["통계 필기", "추정과 검정 이론, 회귀 이론, 실험계획, 표본조사, 시계열, 베이즈"]];
// 한국은행 채용 누리집에 공개된 컴퓨터공학 문항을 직접 세었다. 문항은 옮기지 않고 주제와 연도만 적는다
const EXAM_SEEN = [["최소 신장 트리", "2021, 2024, 2026", "x-mst"], ["최단 경로(다익스트라)", "2022, 2026", "x-short"], ["그래프 탐색", "2023", "x-graph"], ["동적 계획법", "2024", "x-dp"], ["해시", "2025", "x-hash"], ["정렬", "2026", "x-sort"], ["재귀 코드 쓰기", "2019", "x-recur"]];
function viewExam() {
  if (!examLoad) loadExam();
  const E = state.exam, x = EXAM && EXAM.find(s => s.id === examId);
  if (!EXAM) return [h("div", { class: "page-head" }, h("h1", null, "필기 대비")), h("p", { class: "muted" }, examLoad === "none" ? "글을 불러오지 못했어요. 새로고침해 주세요." : "글을 불러오는 중이에요…")];
  if (!x) return examHome(E);
  if (E.last !== x.id) { E.last = x.id; save(); }
  const i = EXAM.indexOf(x), next = EXAM[i + 1], prev = EXAM[i - 1], read = !!E.read[x.id], parts = splitDeep(richMd(x.body), x.id);
  const show = (box, btn, a, b) => { box.hidden = !box.hidden; btn.textContent = box.hidden ? a : b; if (!box.hidden) { mathQueue.push(box); typesetMath(); } };
  const flip = (key, bag, k, on) => { const v = new Set(bag[key] || []); if (on) v.add(k); else v.delete(k); bag[key] = [...v].sort((a, b) => a - b); save(); };
  const quiz = x.quiz.map((e, k) => {
    const ans = h("div", { class: "ans", hidden: true }, h("span", { class: "eyebrow" }, "풀이"), richMd(e.a)), on = (E.ex[x.id] || []).includes(k);
    const card = h("div", { class: "ex" + (on ? " done" : "") }, h("div", { class: "ex-head" }, h("b", null, `문제 ${k + 1}`)), richMd(e.q),
      h("div", { class: "row" }, h("button", { class: "btn quiet", type: "button", onclick: ev => show(ans, ev.currentTarget, "풀이 보기", "풀이 접기") }, "풀이 보기"),
        h("label", { class: "toggle" }, h("input", { type: "checkbox", checked: on, onchange: ev => { flip(x.id, E.ex, k, ev.target.checked); card.classList.toggle("done", ev.target.checked); } }), "풀었어요")), ans);
    return card;
  });
  const write = x.write.map((e, k) => {
    const key = x.id + "#" + k, ta = h("textarea", { class: "memo-ta", rows: 6, maxlength: 3000, placeholder: "시험지에 쓰듯이 문장으로 적어 봐요. 쓰는 대로 저장돼요.", "aria-label": `서술형 ${k + 1} 내 답안`, oninput: ev => { E.ans[key] = ev.target.value; save(); } });
    ta.value = E.ans[key] || "";
    const score = h("p", { class: "x-score", role: "status" }), paint = () => { const n = (E.rub[key] || []).length; score.textContent = n === e.c.length ? `기준 ${n}개를 모두 담았어요` : `기준 ${e.c.length}개 중 ${n}개를 담았어요`; };
    const ans = h("div", { class: "ans", hidden: true }, h("span", { class: "eyebrow" }, "모범 답안"), richMd(e.a), h("span", { class: "eyebrow" }, "내 답안에 있는 것만 표시해요"),
      ...e.c.map((c, j) => h("label", { class: "toggle x-rub" }, h("input", { type: "checkbox", checked: (E.rub[key] || []).includes(j), onchange: ev => { flip(key, E.rub, j, ev.target.checked); paint(); } }), h("span", null, c))), score);
    paint();
    return h("div", { class: "ex" }, h("div", { class: "ex-head" }, h("b", null, `서술형 ${k + 1}`)), richMd(e.q), ta,
      h("div", { class: "row" }, h("button", { class: "btn quiet", type: "button", onclick: ev => show(ans, ev.currentTarget, "모범 답안과 채점 기준 보기", "모범 답안 접기") }, "모범 답안과 채점 기준 보기")), ans);
  });
  const art = h("article", { class: "chap" },
    h("div", { class: "intro" }, h("section", null, h("h2", null, "이럴 때 써요"), h("ul", null, ...x.use.map(u => h("li", null, lineMd(u))))), h("section", { class: "easybox" }, h("h2", null, "쉽게 말하면"), h("p", null, lineMd(x.easy)))),
    parts.main,
    h("section", { class: "bsec", "data-sec": "흔한 실수" }, h("h2", null, "흔한 실수"), richMd(x.miss)),
    h("section", { class: "bsec exs", "data-sec": "짧은 문제" }, h("h2", null, "짧은 문제"), ...quiz),
    h("section", { class: "bsec exs", "data-sec": "서술형 연습" }, h("h2", null, "서술형 연습"), h("p", { class: "muted x-lead" }, "먼저 직접 써 보고, 모범 답안과 견줘 봐요."), ...write),
    parts.nd ? h("details", { class: "fold deepbox", "data-sec": "심화 보기", ontoggle: ev => { if (ev.currentTarget.open) { mathQueue.push(parts.deep); typesetMath(); } } }, h("summary", null, h("b", null, "심화 보기"), h("small"), h("span", null, `더 깊이 ${parts.nd}개. 처음엔 건너뛰어도 괜찮아요`)), h("div", { class: "fold-b" }, parts.deep)) : null,
    h("div", { class: "stack", style: "gap:24px" },
      h("div", null, h("button", { class: read ? "btn" : "btn primary", type: "button", onclick: () => { if (read) delete E.read[x.id]; else E.read[x.id] = todayStr(); save(); const y = window.scrollY; render(); window.scrollTo(0, y); } }, read ? "읽음 취소" : "다 읽었어요 ✓")),
      next ? h("button", { class: "next", type: "button", onclick: () => openExam(next.id) }, h("small", null, `다음 글 · ${i + 2}절 · ${next.min}분`), h("b", null, next.t), h("span", null, next.g)) : null,
      h("div", { class: "book-nav" }, prev ? h("button", { class: "btn quiet", type: "button", onclick: () => openExam(prev.id) }, `← 이전 글: ${prev.t}`) : h("span"))));
  const heads = [...art.querySelectorAll(":scope > .md > h3"), ...art.querySelectorAll(":scope > [data-sec]")];
  const rail = h("div", { class: "rail" },
    h("details", { class: "local", open: window.innerWidth > 900 }, h("summary", null, "이 글의 목차"), ...heads.map(el => { const b = h("button", { type: "button", onclick: () => el.scrollIntoView({ block: "start" }) }, el.dataset.sec || el.textContent); b._el = el; return b; })),
    h("div", { class: "tools" }, h("button", { class: "btn quiet", type: "button", onclick: () => go("exam") }, "필기 대비 목차")));
  setTimeout(() => { typesetMath(); spy(); }, 0);
  return [h("div", { class: "book" }, h("div", { class: "chap-head" }, h("p", { class: "meta" }, `필기 대비 · ${i + 1}절 · ${x.min}분`, read ? " · 읽음 ✓" : ""), h("h1", null, x.t), h("p", { class: "sub" }, lineMd(x.g))), rail, art)];
}
function examHome(E) {
  const n = EXAM.filter(s => E.read[s.id]).length, last = EXAM.find(s => s.id === E.last && !E.read[s.id]), cur = last || EXAM.find(s => !E.read[s.id]);
  setTimeout(() => typesetMath(), 0);
  return [h("div", { class: "page-head" }, h("h1", null, "필기 대비"), h("p", null, "금융 공기업 필기시험의 전공 과목을 따로 모았어요. 읽고, 풀고, 서술형 답안까지 써 봐요."),
      cur ? h("div", { class: "row" }, h("button", { class: "btn primary", type: "button", onclick: () => openExam(cur.id) }, `${E.last ? "이어서" : "처음부터"} 읽기: ${cur.t.split(":")[0]}`)) : null),
    h("section", { class: "hsec" }, h("div", { class: "hsec-h" }, h("h2", null, "알고리즘과 자료구조"), h("p", null, n ? `${EXAM.length}개 중 ${n}개 읽었어요` : `글 ${EXAM.length}개, 순서대로 읽으면 돼요`)),
      h("div", { class: "hlist" }, ...EXAM.map((s, i) => h("button", { class: "hitem", type: "button", onclick: () => openExam(s.id) }, h("b", null, s.t), h("span", null, lineMd(s.g)), h("small", null, `${i + 1}절 · ${s.min}분${E.read[s.id] ? " · 읽음 ✓" : ""}`))))),
    h("section", { class: "hsec" }, h("div", { class: "hsec-h" }, h("h2", null, "기출에 나온 주제"), h("p", null, "한국은행 컴퓨터공학 필기, 2019~2026년도 공개 문항 기준이에요")),
      h("div", { class: "x-soon x-seen" }, ...EXAM_SEEN.map(([a, b, id]) => h("div", null, h("button", { class: "link", type: "button", onclick: () => openExam(id) }, a), h("span", null, b))),
        h("p", { class: "muted small" }, "공개된 문항은 실제 시험의 일부예요. 2020년도는 올라와 있지 않아요. 이 사이트의 문제는 모두 새로 만들었어요. ", h("a", { href: "https://apply.bok.or.kr/board/recruitLibraryList.do", target: "_blank", rel: "noopener noreferrer" }, "원래 문항 보러 가기 ↗")))),
    h("section", { class: "hsec" }, h("div", { class: "hsec-h" }, h("h2", null, "준비 중이에요"), h("p", null, "다음에 이어서 만들 과목이에요")), h("div", { class: "x-soon" }, ...EXAM_NEXT.map(([a, b]) => h("div", null, h("b", null, a), h("span", null, b)))))];
}
/* ───────── 분석법 모음집 ───────── */''')
sub(".optsec { margin-top: 8px; }", """.x-rub { align-items: flex-start; font-size: 0.97rem; line-height: 1.55; padding: 4px 0; min-height: 32px; }
.x-rub input { margin-top: 4px; flex: none; }
.x-score { font-weight: 700; color: var(--accent); }
.nav-item .nx { font-style: normal; white-space: pre; }
@media (max-width: 900px) { .nav-group > .nav-item .nx { display: none; } }
.x-lead { margin-bottom: 14px; }
.x-soon { display: grid; }
.x-soon div { display: grid; gap: 4px; padding: 18px 0; border-top: 1px solid var(--line); }
.x-soon div:first-child { border-top: 0; padding-top: 4px; }
.x-seen div { display: flex; justify-content: space-between; align-items: center; gap: 16px; padding: 10px 0; }
.x-seen .link { min-height: 32px; font-size: 1.05rem; text-align: left; }
.x-seen p { padding-top: 14px; }
.x-soon b { font-size: 1.13rem; }
.x-soon span { color: var(--muted); word-break: keep-all; }
.optsec { margin-top: 8px; }""")
open(f"{R}/site/index.html", "w", encoding="utf-8").write(s); print("site/index.html", len(s.encode()))
