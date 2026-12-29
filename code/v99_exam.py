"""'필기 대비' 파트를 만든다. 교재(site/book)는 건드리지 않는다.
순서: v94_book.py → v96_reg.py → v93_ui.py → v99_exam.py
1) text/exam/{algo,cs,stat}/*.md 의 코드를 절마다 실제로 돌려 결과를 본문에 끼우고 site/exam/{algo,cs,stat}.json 을 쓴다(통계 절은 numpy·scipy 가 있는 파이썬으로 돌린다)
   파이썬은 늘 실행하고, SQL·자바·C 는 ```sql run 처럼 run 을 붙인 것만 실행한다(SQL 은 SQLite, 한 절이 한 데이터베이스)
2) site/index.html 에 '필기 대비' 메뉴와 화면을 더한다"""
import glob, json, os, re, subprocess, sys, tempfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = "import sys,io,json,contextlib as c\nG={'__name__':'__main__'};O=[]\nfor b in json.load(sys.stdin):\n    f=io.StringIO()\n    with c.redirect_stdout(f): exec(compile(b,'<본문>','exec'),G)\n    O.append(f.getvalue().rstrip())\nprint(json.dumps(O))"
def sql_run(blocks):
    import sqlite3
    db = sqlite3.connect(":memory:", isolation_level=None); db.execute("PRAGMA foreign_keys=ON"); outs = []
    for b in blocks:
        o = []
        for q in [x.strip() for x in b.split(";") if x.strip()]:
            try: cur = db.execute(q)
            except sqlite3.IntegrityError as e: o.append(f"오류: {e}"); continue
            if cur.description: o.append("\n".join(" | ".join(str(v) for v in r) for r in [[d[0] for d in cur.description], *cur.fetchall()]))
            elif q.startswith(("DELETE", "UPDATE")): o.append(f"{q.split()[0]}: {cur.rowcount}줄")
        outs.append("\n\n".join(o))
    return outs
def native(lang, code):
    env = {k: v for k, v in os.environ.items() if k not in ("JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS")}
    with tempfile.TemporaryDirectory() as d:
        n = "Main.java" if lang == "java" else "a.c"; open(f"{d}/{n}", "w", encoding="utf-8").write(code)
        subprocess.run(["javac", "-encoding", "UTF-8", "-d", d, f"{d}/{n}"] if lang == "java" else ["gcc", "-Wall", "-Werror", "-o", f"{d}/a", f"{d}/a.c"], check=True, env=env)
        return subprocess.run(["java", "-Dstdout.encoding=UTF-8", "-Dfile.encoding=UTF-8", "-cp", d, "Main"] if lang == "java" else [f"{d}/a"], check=True, capture_output=True, env=env).stdout.decode().rstrip()
def run_others(body, f):
    rows = iter(sql_run(re.findall(r"```sql run\n(.*?)```", body, re.S)))
    def fill(m): o = next(rows) if m[1] == "sql" else native(m[1], m[2]); assert o, (f, "결과가 없는 코드", m[2][:60]); return f"```{m[1]}\n{m[2]}```\n```output\n{o}\n```"
    return re.sub(r"```(sql|java|c) run\n(.*?)```", fill, body, flags=re.S)
def build(f):
    t = open(f, encoding="utf-8").read(); m = re.match(r"# ([a-z]-\w+) \| (.+?) \| (.+)\n", t); assert m, f
    part = dict(re.findall(r"^@@(\w+)\n(.*?)(?=^@@\w+$|\Z)", t[m.end():], re.S | re.M)); assert list(part) == ["use", "easy", "terms", "body", "miss", "quiz", "write"], (f, list(part))
    body = part["body"].strip(); code = re.findall(r"```python\n(.*?)```", body, re.S); r = subprocess.run([sys.executable, "-c", RUN], input=json.dumps(code), capture_output=True, text=True, timeout=120, env={**os.environ, "PYTHONHASHSEED": "0"}); assert r.returncode == 0, (f, r.stderr[-900:]); out = iter(json.loads(r.stdout))
    def fill(m): o = next(out); assert o, (f, "결과가 없는 코드"); return m[0] + f"\n```output\n{o}\n```"
    body = re.sub(r"```python\n.*?```", fill, body, flags=re.S)
    for w in re.findall(r"```walk\n(.*?)```", body, re.S):
        for g in [x for l in w.split("\n") if l.startswith("?? ") for x in l[3:].split(" ;; ")]: assert " = " in g, (f, g)
    imgs = re.findall(r"\]\((exam/img/[\w-]+\.png)\)", body); assert imgs and all(os.path.exists(f"{R}/site/{i}") for i in imgs), (f, imgs)
    for c in [] if "/cs/" in f else re.findall(r"```c\n(.*?)```", body, re.S):          # 읽기용 C 코드도 컴파일해서 정렬이 되는지 본다
        with tempfile.TemporaryDirectory() as d:
            open(d + "/a.c", "w").write("#include <stdio.h>\n" + c + "int main(){int a[]={5,2,9,1,7,3,3};quick(a,0,6);for(int i=0;i<7;i++)printf(\"%d \",a[i]);}")
            subprocess.run(["gcc", "-Wall", "-Werror", "-o", d + "/a", d + "/a.c"], check=True); assert subprocess.run([d + "/a"], capture_output=True, text=True).stdout.split() == list("1233579")
    body = run_others(body, f)
    qa = lambda s: [dict(q=q.strip(), a=a.strip()) for q, a in re.findall(r"^Q: (.*?)\nA: (.*?)(?=^Q: |\Z)", s, re.S | re.M)]
    wr = []
    for x in qa(part["write"]): a, *c = re.split(r"\n?^C: ", x["a"], flags=re.M); wr.append(dict(q=x["q"], a=a.strip(), c=[k.strip() for k in c])); assert len(c) >= 2, (f, x["q"])
    assert len(qa(part["quiz"])) == 3 and len(wr) in (2, 3), f
    main = re.sub(r"^### 더 깊이.*?(?=^### (?!더 깊이)|\Z)", "", body, flags=re.S | re.M); terms = [l.split(" = ", 1) for l in part["terms"].strip().split("\n")]; assert 3 <= len(terms) <= 4 and all(len(x) == 2 for x in terms), f; n = len(re.sub(r"```.*?```|\s", "", main, flags=re.S)); lines = sum(c.count("\n") for c in re.findall(r"```(?:python|c|sql|java)\n(.*?)```", main, re.S))
    mins = round(1 + n / 250 + lines / 10)          # 본문 읽기 + 코드 한 줄에 6초
    return dict(id=m[1], t=m[2], g=m[3], min=mins, use=re.findall(r"^- (.+)", part["use"], re.M), easy=part["easy"].strip(), terms=terms, body=body, miss=part["miss"].strip(), quiz=qa(part["quiz"]), write=wr)
os.makedirs(f"{R}/site/exam", exist_ok=True); from concurrent.futures import ThreadPoolExecutor
for sub_ in ("algo", "cs", "stat"):
    with ThreadPoolExecutor(6) as ex: secs = list(ex.map(build, sorted(glob.glob(f"{R}/text/exam/{sub_}/*.md"))))
    json.dump({"secs": secs}, open(f"{R}/site/exam/{sub_}.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); print(f"site/exam/{sub_}.json", len(secs), "절", [(s["id"], s["min"]) for s in secs])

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
sub('  } else if (current === "project" && PROJ_BY_ID[projectId])', '  } else if (current === "exam" && examId) parts.push(h("button", { onclick: () => go("exam") }, "← 필기 대비 · " + examSubject().t));\n  else if (current === "project" && PROJ_BY_ID[projectId])')
sub('    t.label, t.id === "review" && due', '    t.id === "exam" ? ["필기", h("i", { class: "nx" }, " 대비")] : t.label, t.id === "review" && due')
sub("/* ───────── 분석법 모음집 ───────── */", r'''/* ───────── 필기 대비 ───────── */
// 교재와 섞이지 않는 별도 파트: 본문은 exam/<과목>.json, 진도와 답안은 state.exam 에만 둔다
let EXAM = null, examLoad = "", examId = null, examSub = null;
const EXAM_SUB = [
  { id: "algo", t: "알고리즘과 자료구조", seen: [["최소 신장 트리", "2021, 2024, 2026", "x-mst"], ["최단 경로(다익스트라)", "2022, 2026", "x-short"], ["그래프 탐색", "2023", "x-graph"], ["동적 계획법", "2024", "x-dp"], ["해시", "2025", "x-hash"], ["정렬", "2026", "x-sort"], ["재귀 코드 쓰기", "2019", "x-recur"]] },
  { id: "cs", t: "전산 필기", group: { n: "네트워크", d: "데이터베이스", s: "보안", e: "소프트웨어 공학", o: "운영체제", p: "프로그래밍 언어", a: "컴퓨터 구조", i: "인공지능" }, seen: [["TCP·UDP, 혼잡 제어, 지연", "2019, 2021, 2023, 2024, 2025", "n-tcp"], ["IP 주소, 라우팅, NAT", "2019, 2021, 2022, 2023, 2026", "n-addr"], ["공격과 방어", "2019, 2021, 2024, 2025, 2026", "s-attack"], ["설계, 테스트, 디자인 패턴", "2021, 2022, 2024, 2025, 2026", "e-design"], ["머신러닝", "2019, 2022, 2023, 2025, 2026", "i-ai"], ["트랜잭션, 회복", "2019, 2021, 2024, 2026", "d-tx"], ["DNS, HTTP, 파일 전송", "2019, 2022, 2023, 2025", "n-dns"], ["자바, C, 파이썬 코드", "2019, 2021, 2025, 2026", "p-lang"], ["계층, ARP, 네트워크 장비", "2024, 2025, 2026", "n-layer"], ["SQL", "2022, 2024, 2026", "d-sql"], ["정규화, 이상 현상", "2019, 2022, 2025", "d-norm"], ["암호, HTTPS", "2019, 2025, 2026", "s-crypto"], ["개발 방법, 임계 경로", "2021, 2023, 2025", "e-dev"], ["교착 상태, 스케줄링", "2023, 2024, 2025", "o-sched"], ["페이지 교체, 메모리", "2022, 2023, 2025", "o-mem"], ["RAID, 캐시, 플래시", "2021, 2024, 2025", "a-arch"]] },
  { id: "stat", t: "통계 필기", exam: "통계학", group: { f: "확률과 분포", g: "추정", h: "검정", r: "회귀", w: "실험계획과 표본조사", t: "시계열", m: "다변량" }, seen: [
    ["AR·MA·ARMA, 자기상관", "2019, 2021, 2022, 2023, 2025", "t-arma"], ["최대우도추정, 적률추정", "2019, 2021, 2022, 2023, 2024, 2025, 2026", "g-mle"], ["회귀 추론, F검정, 가우스-마르코프", "2019, 2021, 2022, 2023, 2024, 2026", "r-ols"], ["분산분석, 실험계획", "2021, 2023, 2024, 2025, 2026", "w-anova"], ["층화·집락추출, 표본 배분", "2019, 2022, 2023, 2024, 2025, 2026", "w-sample"], ["불편·일치, 충분·완비, 피셔 정보", "2019, 2021, 2023, 2024, 2025, 2026", "g-good"], ["최강력검정, 가능도비 검정", "2019, 2022, 2025, 2026", "h-best"], ["오류, 검정력, 신뢰구간, 적합도", "2022, 2023, 2026", "h-test"], ["결합분포, 조건부 기댓값", "2019, 2021, 2024", "f-joint"], ["적률생성함수, 포아송 근사, 변수변환", "2019, 2022, 2024, 2025", "f-dist"], ["중심극한정리, 확률수렴, 델타방법", "2019, 2021, 2024, 2025", "f-limit"], ["순서통계량", "2021, 2022, 2024, 2025", "f-order"], ["공선성, 능형·주성분회귀", "2023, 2025", "r-ridge"], ["단위근, 공적분, GARCH", "2023, 2024, 2025, 2026", "t-unit"], ["베이즈 추정", "2022, 2024", "g-bayes"], ["로지스틱, 뉴턴-랩슨, 부트스트랩", "2022, 2024, 2026", "r-logit"], ["이변량 정규, 주성분분석", "2021, 2022, 2023, 2026", "m-multi"]].sort((a, b) => b[1].split(",").length - a[1].split(",").length) },
];
const examSubject = () => { const s = EXAM && EXAM.find(x => x.id === (examId || state.exam.last)); return EXAM_SUB.find(x => x.id === (!examId && examSub || s && s.sub)) || EXAM_SUB[0]; };
async function loadExam() {
  if (examLoad) return;
  examLoad = "loading";
  try { EXAM = (await Promise.all(EXAM_SUB.map(async b => { const r = await fetch(`exam/${b.id}.json`, { cache: "no-cache" }); if (!r.ok) throw new Error(String(r.status)); return (await r.json()).secs.map((x, i) => ({ ...x, sub: b.id, no: i + 1 })); }))).flat(); examLoad = "ok"; }
  catch { examLoad = "none"; }
  if (current === "exam") render();
}
const openExam = id => go("exam", { sec: id });
// 한국은행 채용 누리집에 공개된 컴퓨터공학·통계학 문항을 직접 세었다. 문항은 옮기지 않고 주제와 연도만 적는다
function viewExam() {
  if (!examLoad) loadExam();
  const E = state.exam, x = EXAM && EXAM.find(s => s.id === examId);
  if (!EXAM) return [h("div", { class: "page-head" }, h("h1", null, "필기 대비")), h("p", { class: "muted" }, examLoad === "none" ? "글을 불러오지 못했어요. 새로고침해 주세요." : "글을 불러오는 중이에요…")];
  if (!x) return examHome(E);
  if (E.last !== x.id) { E.last = x.id; save(); }
  examSub = x.sub;
  const L = EXAM.filter(s => s.sub === x.sub), i = L.indexOf(x), next = L[i + 1], prev = L[i - 1], read = !!E.read[x.id], parts = splitDeep(richMd(x.body), x.id);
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
  const art = h("article", { class: "chap x-chap" },
    h("div", { class: "intro" }, h("section", null, h("h2", null, "이럴 때 써요"), h("ul", null, ...x.use.map(u => h("li", null, lineMd(u))))), h("section", { class: "easybox" }, h("h2", null, "쉽게 말하면"), h("p", null, lineMd(x.easy)))),
    h("section", { class: "x-terms" }, h("h2", null, "처음 보는 말"), h("dl", null, ...x.terms.map(([a, b]) => h("div", null, h("dt", null, a), h("dd", null, b))))),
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
  return [h("div", { class: "book" }, h("div", { class: "chap-head" }, h("p", { class: "meta" }, `${examSubject().t} · ${i + 1}절 · ${x.min}분`, read ? " · 읽음 ✓" : ""), h("h1", null, x.t), h("p", { class: "sub" }, lineMd(x.g))), rail, art)];
}
function examHome(E) {
  const B = examSubject(), L = EXAM.filter(s => s.sub === B.id), cnt = b => EXAM.filter(s => s.sub === b.id && E.read[s.id]).length, n = cnt(B), cur = L.find(s => s.id === E.last && !E.read[s.id]) || L.find(s => !E.read[s.id]);
  const item = s => h("button", { class: "hitem", type: "button", onclick: () => openExam(s.id) }, h("b", null, s.t), h("span", null, lineMd(s.g)), h("small", null, `${s.no}절 · ${s.min}분${E.read[s.id] ? " · 읽음 ✓" : ""}`));
  const groups = B.group ? Object.entries(B.group).map(([k, t]) => [t, L.filter(s => s.id.startsWith(k + "-"))]) : [["", L]];
  setTimeout(() => typesetMath(), 0);
  return [h("div", { class: "page-head" }, h("h1", null, "필기 대비"), h("p", null, "금융 공기업 필기시험의 전공 과목을 따로 모았어요. 읽고, 풀고, 서술형 답안까지 써 봐요."),
      h("div", { class: "seg x-seg", role: "group", "aria-label": "과목 고르기" }, ...EXAM_SUB.map(b => h("button", { type: "button", "aria-pressed": String(b === B), onclick: () => { examSub = b.id; render(); } }, b.t))),
      cur ? h("div", { class: "row" }, h("button", { class: "btn primary", type: "button", onclick: () => openExam(cur.id) }, `${n || L.some(s => s.id === E.last) ? "이어서" : "처음부터"} 읽기: ${cur.t.split(":")[0]}`)) : null),
    h("section", { class: "hsec" }, h("div", { class: "hsec-h" }, h("h2", null, B.t), h("p", null, n ? `${L.length}개 중 ${n}개 읽었어요` : `글 ${L.length}개, 순서대로 읽으면 돼요`)),
      h("div", null, ...groups.flatMap(([t, a]) => [t ? h("h3", { class: "x-group" }, t) : null, h("div", { class: "hlist" }, ...a.map(item))]))),
    h("section", { class: "hsec" }, h("div", { class: "hsec-h" }, h("h2", null, "기출에 나온 주제"), h("p", null, `한국은행 ${B.exam || "컴퓨터공학"} 필기, 2019~2026년도 공개 문항 기준이에요`)),
      h("div", { class: "x-soon x-seen" }, ...B.seen.map(([a, b, id]) => h("div", null, h("button", { class: "link", type: "button", onclick: () => openExam(id) }, a), h("span", null, b))),
        h("p", { class: "muted small" }, "공개된 문항은 실제 시험의 일부예요. 2020년도는 올라와 있지 않아요. 이 사이트의 문제는 모두 새로 만들었어요. ", h("a", { href: "https://apply.bok.or.kr/board/recruitLibraryList.do", target: "_blank", rel: "noopener noreferrer" }, "원래 문항 보러 가기 ↗"))))];
}
/* ───────── 분석법 모음집 ───────── */''')
sub(".optsec { margin-top: 8px; }", """.x-rub { align-items: flex-start; font-size: 0.97rem; line-height: 1.55; padding: 4px 0; min-height: 32px; }
.x-rub input { margin-top: 4px; flex: none; }
.x-score { font-weight: 700; color: var(--accent); }
.nav-item .nx { font-style: normal; white-space: pre; }
@media (max-width: 900px) { .nav-group > .nav-item .nx { display: none; } }
.x-lead { margin-bottom: 14px; }
.x-terms { border-bottom: 1px solid var(--line); padding: 0 0 26px; margin-bottom: 8px; }
.x-terms h2 { font-size: 1.08rem; margin: 0 0 8px; }
.x-terms dl { margin: 0; display: grid; gap: 8px; }
.x-terms dl div { display: grid; grid-template-columns: 9.5em 1fr; gap: 12px; }
.x-terms dt { font-weight: 700; color: var(--accent); word-break: keep-all; }
.x-terms dd { margin: 0; word-break: keep-all; }
@media (max-width: 600px) { .x-terms dl div { grid-template-columns: 1fr; gap: 0; } }
.x-seg { margin: 18px 0 4px; width: fit-content; max-width: 100%; }
.x-chap td:first-child, .x-chap th { word-break: keep-all; overflow-wrap: normal; }
.x-seg button { min-height: 44px; font-size: 0.97rem; }
.x-group { font-size: 1rem; color: var(--accent); margin: 34px 0 2px; }
.x-group:first-child { margin-top: 6px; }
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
