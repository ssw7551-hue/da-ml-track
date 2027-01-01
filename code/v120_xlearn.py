"""v120 필기 대비: 짧은 문제는 답을 쓰고 풀이 열기·예상과 실제, 서술형은 내 답을 쓴 뒤 모범 답안, 필기 글도 복습에.
v119_tutor.py 다음에 실행한다. site/index.html만 고치고 exam/*.json은 읽기만 한다. 필기 기록은 state.exam에만 둔다."""
import os, json
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = f"{R}/site/index.html"
s = open(P, encoding="utf-8").read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)

# ── 필기 글 이름표(홈과 복습에서 글을 다 불러오기 전에도 제목이 보이게) ──
T = [[x["id"], x["t"], x["g"], x["min"], f, i + 1] for f in ("algo", "cs", "stat") for i, x in enumerate(json.load(open(f"{R}/site/exam/{f}.json", encoding="utf-8"))["secs"])]
assert len({t[0] for t in T}) == 43 and all(len(x["quiz"]) == 3 for f in ("algo", "cs", "stat") for x in json.load(open(f"{R}/site/exam/{f}.json", encoding="utf-8"))["secs"])
sub("const INTERVALS = [1, 3, 7, 21, 60];", "const INTERVALS = [1, 3, 7, 21, 60];\n// 필기 글 이름표: [id, 제목, 한 줄, 분, 과목, 절]\nconst X_SECS = " + json.dumps(T, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c") + ".map(([id, title, gist, min, sub, no]) => ({ id, title, gist, min, sub, no, x: true }));\nconst XBY = Object.fromEntries(X_SECS.map(x => [x.id, x]));")

# ── 저장 칸: 필기에도 res(채점)·guess(예상)·rev(복습) ──
sub("exam: { read: {}, ex: {}, ans: {}, rub: {}, last: null }", "exam: { read: {}, ex: {}, ans: {}, rub: {}, last: null, res: {}, guess: {}, rev: {} }")
sub('rub: JSON.parse(JSON.stringify(e.rub || {})), last: typeof e.last === "string" ? e.last : null }))', 'rub: JSON.parse(JSON.stringify(e.rub || {})), last: typeof e.last === "string" ? e.last : null, res: JSON.parse(JSON.stringify(e.res || {})), guess: { ...(e.guess || {}) }, rev: JSON.parse(JSON.stringify(e.rev || {})) }))')

# ── 교재와 필기가 같이 쓰는 채점·복습 ──
sub("function dueReviews() { const now = Date.now(); return Object.entries(state.reviews).filter(([id, r]) => BY_ID[id] && !r.mastered && r.due <= now).map(([id, r]) => ({ c: BY_ID[id], r })); }",
    """// 기록은 교재(state.book·state.reviews)와 필기(state.exam)에 따로 두고, 복습할 때만 함께 본다
const shelf = id => XBY[id] ? state.exam : state.book, revs = id => XBY[id] ? state.exam.rev : state.reviews;
const allRevs = () => [...Object.entries(state.reviews).filter(([id]) => BY_ID[id]), ...Object.entries(state.exam.rev).filter(([id]) => XBY[id])].map(([id, r]) => ({ c: BY_ID[id] || XBY[id], r }));
function dueReviews() { const now = Date.now(); return allRevs().filter(({ r }) => !r.mastered && r.due <= now).sort((a, b) => a.r.due - b.r.due); }""")
sub("const resOf = id => state.book.res[id] || {};", "const resOf = id => shelf(id).res[id] || {};")
sub("""  (state.book.res[id] || (state.book.res[id] = {}))[k] = v;
  const done = new Set(state.book.ex[id] || []); done.add(k); state.book.ex[id] = [...done].sort((a, b) => a - b);""", """  const B = shelf(id); (B.res[id] || (B.res[id] = {}))[k] = v;
  const done = new Set(B.ex[id] || []); done.add(k); B.ex[id] = [...done].sort((a, b) => a - b);""")
sub("function settle(id) { if (state.book.read[id]", "const doneOf = id => XBY[id] ? !!state.exam.read[id] && firstDone(id) : statusOf(id) === 2;\nfunction settle(id) { if (!XBY[id] && state.book.read[id]")
sub("function readMark(id, on) {\n", """function readMark(id, on) {
  if (XBY[id]) {
    const E = state.exam, r = E.rev[id];
    if (on) { E.read[id] = todayStr(); if (!r) E.rev[id] = { step: 0, due: dayAfter(1) }; }
    else { delete E.read[id]; if (r && !r.step && !firstDone(id)) delete E.rev[id]; }
    save(); return;
  }
""")
sub("const ASK_HINT = {", """// '다 읽었어요' 아래 안내
function readNote(id) {
  const r = revs(id)[id], done = doneOf(id);
  return !shelf(id).read[id] ? "누르면 내일부터 복습에 나와요. 문제는 건너뛰어도 괜찮아요."
    : (done ? "완료했어요. " : "") + (!r ? "" : r.mastered ? "장기 기억으로 넘어갔어요." : r.due <= Date.now() ? "오늘 복습할 글이에요." : `다음 복습은 ${dayText(r.due)}이에요.`) + (done ? "" : ` ${XBY[id] ? "" : "앞의 "}세 문제를 풀면 '완료'로 바뀌어요.`);
}
const ASK_HINT = {""")
i = s.index("  const footPaint = () => { const r = state.reviews[c.id];"); j = s.index("  // 본문\n  const head = h(", i)
s = s[:i] + "  const footPaint = () => { footNote.textContent = readNote(c.id); };\n" + s[j:]

# 문제 묶음: 교재의 연습 문제와 필기의 짧은 문제가 같은 카드를 쓴다
sub("function exBlock(c, B, footPaint) {\n  const id = c.id, old = new Set(state.book.ex[id] || []), cnt", "function exBlock(c, B, footPaint) {\n  const id = c.id, S = shelf(id), name = c.x ? \"짧은 문제\" : \"연습 문제\", old = new Set(S.ex[id] || []), cnt")
sub("onclick: () => { state.book.guess[id] = n; save(); paint(); } }", "onclick: () => { S.guess[id] = n; save(); paint(); } }")
sub('if (!firstDone(id) || id in state.book.guess) box.append(h("b", null, "앞의 세 문제 중 몇 개 맞힐까요?")', 'if (!firstDone(id) || id in S.guess) box.append(h("b", null, `${B.exercises.length > 3 ? "앞의 " : ""}세 문제 중 몇 개 맞힐까요?`)')
sub("const r = resOf(id), g = state.book.guess[id], n =", "const r = resOf(id), g = S.guess[id], n =")
sub('const t = (state.book.ex[id] || []).length; cnt.textContent', 'const t = (S.ex[id] || []).length; cnt.textContent')
sub("return askCard({ id, k, e, no: `${secNo(c)}-${k + 1}`, get:", "return askCard({ id, k, e, no: c.x ? `문제 ${k + 1}` : `${secNo(c)}-${k + 1}`, get:")
sub('return h("section", { class: "bsec exs", "data-sec": "연습 문제" }, h("h2", null, "연습 문제", cnt),', 'return h("section", { class: "bsec exs", "data-sec": name }, h("h2", null, name, cnt),')
assert s.count("다른 문제가 나와요.") == 2; s = s.replace("복습에서는 다른 문제가 나와요.", "${more_}").replace('"잘 알고 있어요. ${more_}"', '"잘 알고 있어요. " + other').replace('"내 실력을 정확히 봤어요. ${more_}"', '"내 실력을 정확히 봤어요. " + other'); assert "${more_}" not in s
sub("  const nums = [0, 1, 2, 3].map(n => h(\"button\"", "  const other = B.exercises.length > 3 ? \"복습에서는 다른 문제가 나와요.\" : \"복습에서 한 번 더 풀어 봐요.\";\n  const nums = [0, 1, 2, 3].map(n => h(\"button\"")

# ── 복습 화면 ──
sub("  const r = state.reviews[cid]; if (!r) return;", "  const r = revs(cid)[cid]; if (!r) return;")
sub("old = state.book.ex[id] || [], r = state.reviews[id] || {};", "old = shelf(id).ex[id] || [], r = revs(id)[id] || {};")
sub("""  const B = BOOK[c.id], qz = quizzes[c.id];
  if (!B && !bookLoad[c.q]) loadBook(c.q);
  if (!B && bookLoad[c.q] === "loading")""", """  if (c.x && !examLoad) loadExam();
  const X = c.x && EXAM && EXAM.find(s => s.id === c.id), B = c.x ? X && { exercises: X.quiz } : BOOK[c.id], qz = quizzes[c.id];
  if (!c.x && !B && !bookLoad[c.q]) loadBook(c.q);
  if (!B && (c.x ? examLoad : bookLoad[c.q]) === "loading")""")
sub("state.reviews[c.id].due = dayAfter(1); revPick = null;", "revs(c.id)[c.id].due = dayAfter(1); revPick = null;")
sub("k in R || (state.book.ex[c.id] || []).includes(k) ?", "k in R || (shelf(c.id).ex[c.id] || []).includes(k) ?")
sub("review: true, no: `${secNo(c)}-${k + 1}`", "review: true, no: c.x ? `문제 ${k + 1}` : `${secNo(c)}-${k + 1}`")
sub('return h("section", { class: "card rev" }, h("h2", null, c.title), ...main,\n    h("details", null, h("summary", null, "막히면 뜻만 보기"), h("p", { class: "small fg2", style: "margin-top:8px" }, c.gist), h("p", { class: "small muted" }, c.use)),',
    'return h("section", { class: "card rev" }, h("h2", null, c.x ? h("span", { class: "pill" }, "필기") : null, c.title), ...main,\n    h("details", null, h("summary", null, "막히면 뜻만 보기"), h("p", { class: "small fg2", style: "margin-top:8px" }, c.x ? lineMd(X ? X.easy : c.gist) : c.gist), c.x ? null : h("p", { class: "small muted" }, c.use)),')
sub('onclick: () => openBook(c.id) }, "본문 보기"), later,\n      sampleState === "ready" && !(qz', 'onclick: () => c.x ? openExam(c.id) : openBook(c.id) }, "본문 보기"), later,\n      !c.x && sampleState === "ready" && !(qz')
sub("  const upcoming = Object.entries(state.reviews).filter(([id, r]) => BY_ID[id] && !r.mastered && r.due > Date.now()).sort((a, b) => a[1].due - b[1].due);\n  const mastered = Object.entries(state.reviews).filter(([id, r]) => BY_ID[id] && r.mastered).length;\n  const miss = BOOK_SECS.filter(c => state.book.read[c.id] && !state.reviews[c.id]);",
    "  const all = allRevs(), upcoming = all.filter(({ r }) => !r.mastered && r.due > Date.now()).sort((a, b) => a.r.due - b.r.due), mastered = all.filter(({ r }) => r.mastered).length;\n  const miss = [...BOOK_SECS, ...X_SECS].filter(c => shelf(c.id).read[c.id] && !revs(c.id)[c.id]), nameOf = c => (c.x ? \"필기 · \" : \"\") + c.title;")
sub("\"교재에서 '다 읽었어요'를 누르면 다음 날부터 그 글의 문제가 나와요.\"", "\"교재나 필기 글에서 '다 읽었어요'를 누르면 다음 날부터 그 글의 문제가 나와요.\"")
sub('h("b", null, BY_ID[revLog[0].id].title)', 'h("b", null, nameOf(BY_ID[revLog[0].id] || XBY[revLog[0].id]))')
sub("revPick = c.id; render(); window.scrollTo(0, 0); } }, c.title)", "revPick = c.id; render(); window.scrollTo(0, 0); } }, nameOf(c))")
sub("miss.forEach((c, i) => { state.reviews[c.id] = {", "miss.forEach((c, i) => { revs(c.id)[c.id] = {")
sub('...upcoming.slice(0, 12).map(([id, r]) => h("li", null, `${BY_ID[id].title} · `,', '...upcoming.slice(0, 12).map(({ c, r }) => h("li", null, `${nameOf(c)} · `,')
sub('h("button", { class: "hitem", onclick: on }, h("b", null, c.title), h("span", null, c.gist), h("small", null, `${volOf(c) + 1}권 · ${MINS[c.id] || 10}분`));', 'h("button", { class: "hitem", onclick: on }, h("b", null, c.title), h("span", null, c.x ? lineMd(c.gist) : c.gist), h("small", null, c.x ? "필기 · 문제 하나" : `${volOf(c) + 1}권 · ${MINS[c.id] || 10}분`));')

# ── 필기 글 화면 ──
sub('  if (current === "exam") render();\n}\nconst openExam', '  if (current === "exam" || current === "review") render();\n}\nconst openExam')
i = s.index("  const quiz = x.quiz.map((e, k) => {\n"); j = s.index("  const write = x.write.map((e, k) => {", i)
s = s[:i] + """  const note = h("p", { class: "muted small read-note", role: "status" }), notePaint = () => { note.textContent = readNote(x.id); };
""" + s[j:]
sub('"aria-label": `서술형 ${k + 1} 내 답안`, oninput: ev => { E.ans[key] = ev.target.value; save(); } });', '"aria-label": `서술형 ${k + 1} 내 답안`, oninput: ev => { E.ans[key] = ev.target.value; save(); gate(); } });')
sub('''    paint();
    return h("div", { class: "ex" }, h("div", { class: "ex-head" }, h("b", null, `서술형 ${k + 1}`)), richMd(e.q), ta,
      h("div", { class: "row" }, h("button", { class: "btn quiet", type: "button", onclick: ev => show(ans, ev.currentTarget, "모범 답안과 채점 기준 보기", "모범 답안 접기") }, "모범 답안과 채점 기준 보기")), ans);''',
'''    // 내 답을 쓰거나 '모르겠어요'를 눌러야 모범 답안이 열린다. 전에 채점해 둔 답은 바로 열 수 있다
    let gave = !!(E.rub[key] || []).length;
    const turn = () => { show(ans, open, "모범 답안과 채점 기준 보기", "모범 답안 접기"); open.setAttribute("aria-expanded", String(!ans.hidden)); };
    const open = h("button", { class: "btn", type: "button", "aria-expanded": "false", onclick: turn }, "모범 답안과 채점 기준 보기");
    const skip = h("button", { class: "btn quiet", type: "button", onclick: () => { gave = true; gate(); turn(); } }, "모르겠어요"), hint = h("span", { class: "muted small ex-hint" }, "내 답을 쓰면 모범 답안이 열려요");
    const gate = () => { const can = gave || !!ta.value.trim(); if (!can && !ans.hidden) turn(); open.disabled = !can; skip.hidden = hint.hidden = can; };
    paint(); gate();
    return h("div", { class: "ex" }, h("div", { class: "ex-head" }, h("b", null, `서술형 ${k + 1}`)), richMd(e.q), ta,
      h("div", { class: "row" }, open, skip, hint), ans);''')
sub('h("section", { class: "bsec exs", "data-sec": "짧은 문제" }, h("h2", null, "짧은 문제"), ...quiz),', 'exBlock(XBY[x.id], { exercises: x.quiz }, notePaint),')
sub('onclick: () => { if (read) delete E.read[x.id]; else E.read[x.id] = todayStr(); save(); const y = window.scrollY; render(); window.scrollTo(0, y); } }, read ? "읽음 취소" : "다 읽었어요 ✓")),', 'onclick: () => { readMark(x.id, !read); const y = window.scrollY; render(); window.scrollTo(0, y); } }, read ? "읽음 취소" : "다 읽었어요 ✓"), note),')
sub('`${examSubject().t} · ${i + 1}절 · ${x.min}분`, read ? " · 읽음 ✓" : "")', '`${examSubject().t} · ${i + 1}절 · ${x.min}분`, read ? (doneOf(x.id) ? " · 완료 ✓" : " · 읽음 ✓") : "")')
sub('${E.read[s.id] ? " · 읽음 ✓" : ""}`));', '${E.read[s.id] ? (doneOf(s.id) ? " · 완료 ✓" : " · 읽음 ✓") : ""}`));')
sub(".rev > h2 { font-size: 1.4rem; margin: 0; }", ".rev > h2 { font-size: 1.4rem; margin: 0; }\n.rev > h2 .pill { margin-right: 10px; vertical-align: 4px; letter-spacing: 0; }\n.rev > h2, .rev .ex .md, .rev .ex .md p { word-break: keep-all; }")
open(P, "w", encoding="utf-8").write(s); print("v120", len(s.encode()))
