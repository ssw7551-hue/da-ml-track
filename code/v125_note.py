"""v125: 과목별 한 장 노트 10장과 권마다 실력 확인 3문제. v124_coach.py 다음에 실행한다.
노트는 text/exam/note.md → site/exam/note.json, 실력 확인은 text/level.md → site/index.html."""
import json, os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = f"{R}/site/index.html"; s = open(P, encoding="utf-8").read()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
read = lambda f: re.sub(r"\r", "", open(f"{R}/text/{f}", encoding="utf-8").read())

# ── 노트 ──
XID = {x["id"] for f in ("algo", "cs", "stat") for x in json.load(open(f"{R}/site/exam/{f}.json", encoding="utf-8"))["secs"]}
NOTE, used = [], set()
for part in re.split(r"^# ", read("exam/note.md"), flags=re.M)[1:]:
    head, rest = part.split("\n", 1); nid, sub_, t = head.split(" | "); line, *secs = re.split(r"^## ", rest, flags=re.M)
    S = {x.split("\n", 1)[0].strip(): x.split("\n", 1)[1].strip() for x in secs}; tab = next(k for k in S if k.startswith("표: ")); rows = lambda k, n: [x.split(" | ", n) for x in S[k].split("\n")]
    core = [{"t": a, "ids": b.split(), "d": c} for a, b, c in rows("핵심", 2)]; mix, ask = rows("헷갈려요", 1), rows("질문", 1)
    assert set(S) - {"외우기"} == {"핵심", tab, "예시", "헷갈려요", "질문"} and len(core) == 5 and 3 <= len(mix) <= 4 and len(ask) == 3 and all(len(x) == 2 for x in mix + ask), nid
    ids = {i for c in core for i in c["ids"]}; assert ids <= XID and not ids & used, ids & used; used |= ids
    NOTE.append({"id": nid, "sub": sub_, "t": t, "line": line.strip(), "core": core, "tab": [tab[3:], S[tab]], "ex": S["예시"], "mix": mix, "mem": S.get("외우기", ""), "ask": ask})
assert used == XID and len(NOTE) == 10, XID - used   # 필기 글은 모두 노트 한 장에 들어간다
json.dump({"list": NOTE}, open(f"{R}/site/exam/note.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

# ── 실력 확인 ──
LEVEL = {}
for part in re.split(r"^# ", read("level.md"), flags=re.M)[1:]:
    q, rest = part.split("\n", 1); LEVEL[q.strip()] = L = []
    for b in re.split(r"(?<=\n)@ (\S+)\n", rest)[:-1:2]: L.append(b)
    ids = re.findall(r"^@ (\S+)$", rest, re.M); assert len(L) == len(ids) == 3, q
    for k, b in enumerate(L):
        o = re.findall(r"^([-+]) (.+)$", b, re.M); a = [x[0] for x in o]; assert len(o) == 4 and a.count("+") == 1, b
        L[k] = {"q": re.split(r"^[-+] ", b, maxsplit=1, flags=re.M)[0].strip(), "o": [x[1] for x in o], "a": a.index("+"), "w": re.search(r"^! (.+)$", b, re.M).group(1), "s": ids[k]}
assert list(LEVEL) == [f"q{i}" for i in range(1, 9)]
js = lambda v: json.dumps(v, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

sub("mustOnly: false, res: {}, guess: {} }", "mustOnly: false, res: {}, guess: {}, lv: {} }")
sub("guess: { ...(s.book.guess || {}) } }\n", "guess: { ...(s.book.guess || {}) }, lv: JSON.parse(JSON.stringify(s.book.lv || {})) }\n")
sub("""      h("div", { class: "fold-b" },
        h("p", { class: "fg2" }, q.intro),""", """      h("div", { class: "fold-b" }, lvBox(q.id),
        h("p", { class: "fg2" }, q.intro),""")
sub("function viewRoadmap() {\n", "// 권마다 3문제를 먼저 풀고 어디부터 읽을지 정한다. 기록은 state.book.lv[권] = 고른 답(모르겠어요는 -1)\nconst LEVEL = " + js(LEVEL) + r""";
const lvPicks = q => (Array.isArray(state.book.lv[q]) ? state.book.lv[q] : []).slice(0, 3);
// 틀린 문제가 있는 부분의 첫 필수 글. 그 글이 문제의 글보다 뒤면 문제의 글부터
function lvStart(id) {
  const c = BY_ID[id], L = BOOK_SECS.filter(x => x.q === c.q && x.month === c.month), m = L.find(isMust) || L[0];
  return L.indexOf(m) <= L.indexOf(c) ? m : c;
}
function lvBox(q) {
  const Q = LEVEL[q], vi = QUARTERS.findIndex(x => x.id === q), box = h("section", { class: "lv", "aria-label": "실력 확인" }); let open = false, show = false;
  // 다음 문제나 결과로 넘어가면 상자가 짧아져 화면이 아래로 밀린다. 맨 위가 가려졌으면 다시 보이게 한다
  const top = () => { const b = box.querySelector("button"); if (b) b.focus({ preventScroll: true }); if (box.getBoundingClientRect().top < 70) box.scrollIntoView({ block: "start" }); };
  const put = (...k) => { box.replaceChildren(...k.filter(Boolean)); setTimeout(typesetMath, 0); }, start = () => { state.book.lv[q] = []; save(); open = true; show = false; paint(); top(); };
  const paint = () => {
    const P = lvPicks(q), k = show ? P.length - 1 : P.length, name = h("h3", null, "실력 확인");
    if (!open && P.length < 3) return put(name, h("p", null, "3문제를 풀면 어디부터 읽을지 알려 줘요."), h("div", { class: "row" }, h("button", { class: "btn", type: "button", onclick: () => { if (P.length) { open = true; paint(); } else start(); } }, P.length ? "이어서 풀기" : "3문제 풀기")));
    if (k < 3) {
      const e = Q[k], pick = show ? P[k] : null, next = show ? h("button", { class: "btn primary", type: "button", onclick: () => { show = false; paint(); top(); } }, k < 2 ? "다음 문제" : "결과 보기") : null;
      const choose = j => { state.book.lv[q] = [...P, j]; save(); show = true; paint(); box.querySelector(".btn.primary").focus({ preventScroll: true }); };
      const opt = (t, j) => h("button", { class: "lv-o" + (show && j === e.a ? " yes" : show && j === pick ? " no" : ""), type: "button", disabled: show, onclick: () => choose(j) }, j < 0 ? t : lineMd(t), show && j === e.a ? h("b", null, "✓ 정답") : show && j === pick ? h("b", null, j < 0 ? "골랐어요" : "✕ 골랐어요") : null);
      return put(name, h("p", { class: "muted" }, `${k + 1}/3`), richMd(e.q), h("div", { class: "lv-os", role: "group", "aria-label": "보기" }, ...e.o.map(opt), opt("모르겠어요", -1)),
        show ? h("div", { class: "lv-w", role: "status" }, h("b", null, pick === e.a ? "맞았어요" : pick < 0 ? "이런 내용이에요" : "아쉬워요"), richMd(e.w)) : null, next ? h("div", { class: "row" }, next) : null);
    }
    const bad = Q.filter((e, i) => P[i] !== e.a), c = bad.length ? lvStart(bad[0].s) : null, no = c && secNo(c).replace(/\.\d+$/, ""), nq = QUARTERS[vi + 1];
    put(name, h("p", { class: "lv-r" }, h("b", null, bad.length ? `3문제 중 ${3 - bad.length}개 맞았어요. ` : "3문제를 모두 맞혔어요. "), !c ? "제목을 훑고 낯선 글만 읽어도 돼요." : /\.1$/.test(no) ? "처음부터 차례로 읽어요." : `앞부분은 제목만 훑고 ${no}부터 읽어요.`),
      h("div", { class: "row" }, c ? h("button", { class: "btn primary", type: "button", onclick: () => openBook(c.id) }, `${secNo(c)} ${c.title.split(":")[0]} 읽기`) : nq ? h("button", { class: "btn primary", type: "button", onclick: () => jumpVol(nq.id) }, `${vi + 2}권도 확인하기`) : null, h("button", { class: "btn quiet", type: "button", onclick: start }, "다시 풀기")),
      bad.length ? h("p", { class: "lv-s" }, "틀린 내용은 여기 있어요: ", ...bad.flatMap((e, i) => [i ? " · " : "", h("button", { class: "link", type: "button", onclick: () => openBook(e.s) }, BY_ID[e.s].title.split(":")[0])])) : null,
      h("p", { class: "muted small" }, "3문제로 다 알 수는 없어요. 읽다가 아는 내용이 나오면 넘어가요."));
  };
  paint(); return box;
}
function viewRoadmap() {
""")

# ── 노트 화면 ──
# 모의고사와 노트에서도 위쪽 경로에 그 과목 이름이 나오게 한다
sub("const s = EXAM && EXAM.find(x => x.id === (examId || state.exam.last)); return", "const s = [...MOCKS, ...(NOTEQ || [])].find(x => x.id === examId) || EXAM && EXAM.find(x => x.id === (examId || state.exam.last)); return")
sub("MOCKQ = ((await mq) || {}).list || null; examLoad = \"ok\"; }", "MOCKQ = ((await mq) || {}).list || null; NOTEQ = ((await nq) || {}).list || null; examLoad = \"ok\"; }")
sub("  try { const mq = fetch(\"exam/mock.json\", { cache: \"no-cache\" }).then(r => r.ok ? r.json() : null).catch(() => null);", "  try { const [mq, nq] = [\"mock\", \"note\"].map(f => fetch(`exam/${f}.json`, { cache: \"no-cache\" }).then(r => r.ok ? r.json() : null).catch(() => null));")
sub("  const mk = MOCKS.find(m => m.id === examId); if (mk) return viewMock(mk);\n", "  const mk = MOCKS.find(m => m.id === examId); if (mk) return viewMock(mk);\n  const nt = (NOTEQ || []).find(x => x.id === examId); if (nt) return viewNote(nt);\n")
sub("""onclick: () => document.getElementById("mocks").scrollIntoView({ block: "start" }) }, "미니 모의고사")) : null),""", """onclick: () => document.getElementById("notes").scrollIntoView({ block: "start" }) }, "한 장 노트"),
        h("button", { class: "btn", type: "button", onclick: () => document.getElementById("mocks").scrollIntoView({ block: "start" }) }, "미니 모의고사")) : null),""")
sub("""    h("section", { class: "hsec", id: "mocks" },""", """    h("section", { class: "hsec", id: "notes" }, h("div", { class: "hsec-h" }, h("h2", null, "한 장 노트"), h("p", null, "한 장에 5분이면 훑어요. 시험 직전에 좋아요")), h("div", { class: "hlist" }, ...(NOTEQ || []).filter(n => n.sub === B.id).map(n => h("button", { class: "hitem", type: "button", onclick: () => openExam(n.id) }, h("b", null, n.t), h("span", null, n.line), h("small", null, noteWeak(n)))))),
    h("section", { class: "hsec", id: "mocks" },""")
sub("function examHome(E) {\n", r"""// 과목별 한 장 노트. 글은 exam/note.json
let NOTEQ = null;
const weakN = id => Object.values(resOf(id)).filter(v => v < 1).length, noteWeak = n => { const k = n.core.flatMap(c => c.ids).reduce((a, id) => a + weakN(id), 0); return k ? `다시 볼 문제 ${k}개` : "5분"; };
function viewNote(n) {
  examSub = n.sub;
  const L = NOTEQ.filter(x => x.sub === n.sub), next = L[L.indexOf(n) + 1], sec = (t, ...k) => h("section", null, h("h2", null, t), ...k), dl = a => h("dl", null, ...a.map(([t, d, ...k]) => h("div", null, h("dt", null, richMd(t)), h("dd", null, richMd(d), ...k))));
  const back = h("button", { class: "btn quiet", type: "button", onclick: () => go("exam") }, "필기 대비 목차");
  setTimeout(typesetMath, 0);
  return [h("div", { class: "mock onep" }, h("div", { class: "chap-head" }, h("p", { class: "meta" }, `한 장 노트 · ${EXAM_SUB.find(b => b.id === n.sub).t}`), h("h1", null, n.t), h("p", { class: "sub" }, n.line)),
    h("article", { class: "chap" },
      sec("꼭 아는 다섯 가지", dl(n.core.map(c => [c.t, c.d, h("p", { class: "onep-l" }, ...c.ids.flatMap((id, i) => [i ? " · " : "", h("button", { class: "link", type: "button", onclick: () => openExam(id) }, XBY[id].title.split(":")[0] + (weakN(id) ? ` (다시 볼 문제 ${weakN(id)}개)` : ""))]))]))),
      sec(n.tab[0], richMd(n.tab[1])), sec("예시 하나", richMd(n.ex)), sec("헷갈리기 쉬워요", dl(n.mix)),
      n.mem ? sec("이렇게 외워요", richMd(n.mem)) : null,
      sec("가리고 답해 봐요", ...n.ask.map(([q, a]) => h("details", { class: "onep-q" }, h("summary", null, richMd(q)), richMd(a)))),
      h("div", { class: "row" }, next ? h("button", { class: "btn", type: "button", onclick: () => openExam(next.id) }, `다음 노트: ${next.t}`) : null, back)))];
}
function examHome(E) {
""")
sub(".ailog { border-block:", """.onep .chap { display: flex; gap: 48px; }
.onep .chap-head { padding-bottom: 36px; }
.onep h2 { font-size: 1.4rem; font-weight: 700; letter-spacing: -0.02em; margin: 0 0 16px; }
.onep dl { margin: 0; display: grid; }
.onep dl > div { display: grid; grid-template-columns: 9em minmax(0, 1fr); gap: 4px 20px; padding: 16px 0; border-top: 1px solid var(--line); }
.onep dl > div:first-child { border-top: 0; padding-top: 0; }
.hsec[id] { scroll-margin-top: 32px; }
.onep dt { font-weight: 700; }
.onep dd { margin: 0; min-width: 0; }
.onep .md { overflow-wrap: anywhere; line-height: 1.7; }
.onep .md table { overflow-wrap: normal; word-break: keep-all; }
.onep-l { margin: 6px 0 0; color: var(--muted); }
.onep-l .link { font-size: 0.95rem; color: var(--muted); text-decoration: underline; text-underline-offset: 4px; min-height: 28px; }
.onep-q { border-top: 1px solid var(--line); }
.onep-q > summary { list-style: none; cursor: pointer; display: grid; grid-template-columns: minmax(0, 1fr) 20px; gap: 16px; padding: 18px 0; font-weight: 700; }
.onep-q > summary::-webkit-details-marker { display: none; }
.onep-q > summary::after { content: "+"; color: var(--muted); font-size: 1.5rem; font-weight: 400; line-height: 1; text-align: right; }
.onep-q[open] > summary::after { content: "−"; }
.onep-q > .md { padding-bottom: 20px; }
.lv { display: grid; gap: 14px; padding: 24px; border: 1px solid var(--line); border-radius: 16px; max-width: 760px; min-width: 0; word-break: keep-all; }
.lv { scroll-margin-top: 84px; }
.lv > * { min-width: 0; margin: 0; }
.fold > summary b { word-break: keep-all; }
.lv h3 { font-size: 1.15rem; font-weight: 700; }
.lv .md { font-size: 1.05rem; line-height: 1.7; }
.lv-os { display: grid; gap: 8px; }
.lv-o { display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 48px; padding: 10px 16px; border: 1px solid var(--line-strong); border-radius: 12px; background: var(--surface); color: var(--fg); font: inherit; text-align: left; cursor: pointer; }
.lv-o:hover:enabled { border-color: var(--accent); }
.lv-o:disabled { cursor: default; color: var(--fg-2); }
.lv-o b { font-size: 0.9rem; white-space: nowrap; }
.lv-o.yes { border-color: var(--accent); color: var(--fg); }
.lv-o.yes b { color: var(--accent); }
.lv-w { display: grid; gap: 4px; }
.lv-r { font-size: 1.1rem; line-height: 1.6; }
.lv-s .link { font-size: 1rem; color: var(--accent); text-decoration: underline; text-underline-offset: 4px; min-height: 32px; }
.ailog { border-block:""")
sub("@media (max-width: 600px) { .ex-grade {", "@media (max-width: 600px) { .onep dl > div { grid-template-columns: minmax(0, 1fr); } .lv { padding: 20px 16px; } .ex-grade {")
open(P, "w", encoding="utf-8").write(s); print("v125 노트", len(NOTE), "장 | 실력 확인", sum(map(len, LEVEL.values())), "문제 | index.html", len(s.encode()), "| note.json", os.path.getsize(f"{R}/site/exam/note.json"))
