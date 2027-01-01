"""v118 학습 확인: 답을 쓰고 풀이를 열고, 내가 채점하고, 읽은 글을 문제로 복습한다.
v113_papers.py 다음에 실행한다. site/index.html만 고치고 book/*.json은 건드리지 않는다."""
import os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = f"{R}/site/index.html"
s = open(P, encoding="utf-8").read()
def sub(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
def cut(a, b, new):
    """a부터 b 앞까지를 new로 바꾼다."""
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); i = s.index(a); j = s.index(b, i + len(a)); s = s[:i] + new + s[j:]

# ── 저장 칸: res = 문제마다 1(맞음)·0(틀림), guess = 세 문제 중 몇 개 맞힐지 예상 ──
sub("ct: { ...(s.book.ct || {}) }, how: s.book.how !== false }", "ct: { ...(s.book.ct || {}) }, how: s.book.how !== false, res: JSON.parse(JSON.stringify(s.book.res || {})), guess: { ...(s.book.guess || {}) } }")
sub("book: { read: {}, notes: {}, ex: {}, last: null, easy: true, mustOnly: false }, proj: {}", "book: { read: {}, notes: {}, ex: {}, last: null, easy: true, mustOnly: false, res: {}, guess: {} }, proj: {}")
sub("      : { read: {}, notes: {}, ex: {}, last: null, easy: true, mustOnly: false },", "      : b.book,")

# ── 날짜: 24시간 뒤가 아니라 그날 0시부터 나온다 ──
sub("function setStatus(id, s) {", "const dayAfter = n => { const d = new Date(); d.setHours(0, 0, 0, 0); d.setDate(d.getDate() + n); return +d; };\nconst dayText = t => { const d = new Date(t); return `${d.getMonth() + 1}월 ${d.getDate()}일`; };\nfunction setStatus(id, s) {")
sub("state.reviews[id] = { step: 0, due: Date.now() + DAY };\n  if (s !== 2) delete state.reviews[id];", "state.reviews[id] = { step: 0, due: dayAfter(1) };\n  if (s === 0 || (s === 1 && !state.book.read[id])) delete state.reviews[id];")

# ── 내 답 저장(메모처럼 글마다 문서 하나), 채점, 문제 카드 ──
sub("function flushAllNotes() { Object.keys(noteDirty).forEach(noteFlush); }", "function flushAllNotes() { Object.keys(noteDirty).forEach(noteFlush); Object.keys(ansDirty).forEach(ansFlush); }")
sub("/* ───────── 교재 메모 ───────── */", r'''/* ───────── 내 답과 채점 ───────── */
const ANS = {}, ansDirty = {}, ansTimer = {}, ansLoaded = {};
const ansRef = cid => cloud.db.doc(`data/users/${cloud.uid}/ans-${cid}`);
function normAns(v) {
  const a = {};
  if (v && v.a && typeof v.a === "object") for (const k of Object.keys(v.a)) if (typeof v.a[k] === "string" && v.a[k]) a[k] = v.a[k].slice(0, 1500);
  return { a, updated: v && Number(v.updated) > 0 ? Number(v.updated) : 0 };
}
function ansGet(cid) {
  if (!ANS[cid]) { let v = null; try { v = JSON.parse(lsGet("da-ans-" + cid)); } catch {} ANS[cid] = normAns(v); }
  return ANS[cid];
}
function ansSet(cid, k, text) {
  const n = ansGet(cid); if (text) n.a[k] = text; else delete n.a[k];
  n.updated = Date.now(); ansDirty[cid] = true;
  lsSet("da-ans-" + cid, JSON.stringify(n));   // 입력할 때마다 이 브라우저에는 바로 남긴다
  clearTimeout(ansTimer[cid]); ansTimer[cid] = setTimeout(() => ansFlush(cid), 800);
}
function ansFlush(cid) {
  clearTimeout(ansTimer[cid]); delete ansTimer[cid];
  if (!ansDirty[cid] || !cloud.ready) return;
  if (ansLoaded[cid] !== "ok") { ansLoadCloud(cid); return; }   // 계정에 있던 답과 합친 뒤에 저장한다
  delete ansDirty[cid];
  ansRef(cid).set(JSON.parse(JSON.stringify(ansGet(cid)))).catch(() => { ansDirty[cid] = true; });
}
async function ansLoadCloud(cid) {
  if (!cloud.ready || ansLoaded[cid]) return;
  ansLoaded[cid] = "loading";
  try {
    const sn = await ansRef(cid).get(), far = sn.exists ? normAns(JSON.parse(JSON.stringify(sn.data()))) : normAns(null), n = ansGet(cid);
    const a = far.updated > n.updated ? { ...n.a, ...far.a } : { ...far.a, ...n.a };   // 문제마다 합치고, 겹치면 나중에 쓴 답
    ansLoaded[cid] = "ok";
    if (JSON.stringify(a) !== JSON.stringify(n.a)) {
      n.a = a; n.updated = Math.max(far.updated, n.updated); lsSet("da-ans-" + cid, JSON.stringify(n));
      document.querySelectorAll(".ex-ta").forEach(t => { if (t.reload && t.dataset.cid === cid) t.reload(); });
    }
    if (Object.keys(a).some(k => a[k] !== far.a[k])) ansDirty[cid] = true; else delete ansDirty[cid];
    ansFlush(cid);
  } catch { delete ansLoaded[cid]; }
}
const resOf = id => state.book.res[id] || {};
function setRes(id, k, v) {
  (state.book.res[id] || (state.book.res[id] = {}))[k] = v;
  const done = new Set(state.book.ex[id] || []); done.add(k); state.book.ex[id] = [...done].sort((a, b) => a - b);
  save(); settle(id);
}
// 완료 = 다 읽었어요 + 앞의 세 문제
const firstDone = id => [0, 1, 2].every(k => k in resOf(id));
function settle(id) { if (state.book.read[id] && statusOf(id) !== 2 && firstDone(id)) setStatus(id, 2); }
function readMark(id, on) {
  bookMark(id, on);
  if (on) {
    if (statusOf(id) === 0) setStatus(id, 1);
    if (!state.reviews[id]) { state.reviews[id] = { step: 0, due: dayAfter(1) }; save(); }
    settle(id);
  } else if (statusOf(id) !== 2 && state.reviews[id] && !state.reviews[id].step) { delete state.reviews[id]; save(); }
}
const ASK_HINT = { "코드": "기억나는 만큼 코드를 써 봐요", "계산": "식과 답을 한 줄로 써 봐요", "비평": "어디가 문제인지 한 줄로 써 봐요", "시나리오": "목표 → 가설 → 데이터 → 분석 → 제안 → 위험 순서로 써 봐요" };
// 문제 카드. o = { id, k, no, e, get, set, mark, grade(ok), review }. 한 줄 쓰거나 '모르겠어요'를 눌러야 풀이가 열린다
function askCard(o) {
  const code = o.e.kind === "코드", big = o.e.kind === "시나리오", mark = h("span", { class: "ex-mark" });
  const ta = h("textarea", { class: "memo-ta ex-ta" + (code ? " code" : ""), rows: big ? 5 : code ? 4 : 2, maxlength: big ? 4000 : 1500, placeholder: ASK_HINT[o.e.kind] || "내 말로 한 줄 써 봐요", "aria-label": `${o.no} 내 답`, "data-cid": o.id,
    spellcheck: code ? "false" : null, autocapitalize: code ? "off" : null, oninput: () => { o.set(ta.value); paint(); } });
  const open = h("button", { class: "btn", type: "button", "aria-expanded": "false", onclick: () => flip(ans.hidden) }, "풀이 보기");
  const skip = h("button", { class: "btn quiet", type: "button", onclick: () => { gave = true; if (!o.review) { o.grade(false); } flip(true); paint(); } }, "모르겠어요");
  const hint = h("span", { class: "muted small ex-hint" }, "한 줄 쓰면 풀이가 열려요");
  const yes = h("button", { class: "btn", type: "button", onclick: () => { o.grade(true); paint(); } }, "맞았어요"), no = h("button", { class: "btn", type: "button", onclick: () => { o.grade(false); paint(); } }, "틀렸어요");
  const ask = h("span", { class: "ex-q" }, "풀이와 견줘 보니 어땠어요?"), sorry = h("span", { class: "ex-q" }, "몰라도 괜찮아요. 풀이를 읽어 두면 복습할 때 다시 나와요."), next = h("button", { class: "btn primary", type: "button", onclick: () => o.grade(false) }, "읽었어요, 내일 다시 볼게요");
  const ans = h("div", { class: "ans", hidden: true }, h("span", { class: "eyebrow" }, "풀이"), richMd(o.e.a), h("div", { class: "row ex-grade" }, ask, sorry, yes, no, next));
  const card = h("div", { class: "ex" }, h("div", { class: "ex-head" }, h("b", null, o.no), o.e.kind ? h("span", { class: "pill" }, o.e.kind) : null, mark), richMd(o.e.q), ta, h("div", { class: "row" }, open, skip, hint), ans);
  let gave = false;
  function flip(on) { ans.hidden = !on; open.textContent = on ? "풀이 접기" : "풀이 보기"; open.setAttribute("aria-expanded", String(on)); if (on) { mathQueue.push(ans); typesetMath(); } }
  function paint() {
    const v = o.mark(), has = !!ta.value.trim(), can = has || gave;
    if (!can && !ans.hidden) flip(false);
    open.disabled = !can; skip.hidden = can; hint.hidden = can;
    ask.hidden = yes.hidden = no.hidden = gave && !has; sorry.hidden = !(gave && !has); next.hidden = !(gave && !has && o.review);
    if (!o.review) { yes.setAttribute("aria-pressed", String(v === 1)); no.setAttribute("aria-pressed", String(v === 0)); }
    mark.textContent = o.review ? "" : v === 1 ? "✓ 맞았어요" : v === 0 ? "✕ 틀렸어요" : v === "old" ? "✓ 전에 풀었어요" : "";
    card.classList.toggle("done", !o.review && (v === 1 || v === "old"));
  }
  ta.reload = () => { if (document.activeElement !== ta) { ta.value = o.get(); paint(); } };
  ta.value = o.get(); paint();
  return card;
}
// 교재의 연습 문제: 예상 고르기 → 세 문제 → 예상과 실제 견주기
function exBlock(c, B, footPaint) {
  const id = c.id, old = new Set(state.book.ex[id] || []), cnt = h("small");
  const box = h("div", { class: "guess" }), out = h("p", { class: "guess-out", role: "status", hidden: true });
  const nums = [0, 1, 2, 3].map(n => h("button", { class: "btn", type: "button", onclick: () => { state.book.guess[id] = n; save(); paint(); } }, `${n}개`));
  if (!firstDone(id) || id in state.book.guess) box.append(h("b", null, "앞의 세 문제 중 몇 개 맞힐까요?"), h("p", { class: "muted small" }, "풀기 전에 골라 두면 다 푼 뒤에 실제와 견줘 봐요. 안 고르고 풀어도 괜찮아요."), h("div", { class: "row", role: "group", "aria-label": "예상 개수" }, ...nums));
  function paint() {
    const r = resOf(id), g = state.book.guess[id], n = [0, 1, 2].filter(k => r[k] === 1).length, started = [0, 1, 2].some(k => k in r);
    nums.forEach((b, i) => { b.setAttribute("aria-pressed", String(g === i)); b.disabled = started; });
    const t = (state.book.ex[id] || []).length; cnt.textContent = t ? `${t}개 풀었어요` : "";
    out.hidden = !firstDone(id);
    if (!out.hidden) out.replaceChildren(h("b", null, g === undefined ? `세 문제 중 ${n}개 맞았어요` : `예상 ${g}개, 실제 ${n}개`),
      h("span", null, g === undefined ? (n === 3 ? "잘 알고 있어요. 복습에서는 다른 문제가 나와요." : "틀린 문제는 복습에서 먼저 나와요.")
        : g > n ? "안다고 느낀 것보다 덜 기억났어요. 틀린 곳의 본문을 다시 보고, 복습에서 한 번 더 풀어 봐요." : g < n ? "생각보다 잘 알고 있어요." : n === 3 ? "내 실력을 정확히 봤어요. 복습에서는 다른 문제가 나와요." : "내 실력을 정확히 봤어요. 틀린 문제는 복습에서 먼저 나와요."));
    footPaint();
  }
  const cards = B.exercises.map((e, k) => {
    const sc = e.kind === "시나리오", key = id + "#" + k;
    return askCard({ id, k, e, no: `${secNo(c)}-${k + 1}`, get: () => sc ? (state.book.myans || {})[key] || "" : ansGet(id).a[k] || "",
      set: v => { if (sc) { (state.book.myans = state.book.myans || {})[key] = v; save(); } else ansSet(id, k, v); },
      mark: () => k in resOf(id) ? resOf(id)[k] : old.has(k) ? "old" : undefined, grade: ok => { setRes(id, k, ok ? 1 : 0); paint(); } });
  });
  const rest = [...old].some(k => k > 2) ? [] : cards.slice(3);
  const more = rest.length ? h("button", { class: "btn exmore", type: "button", onclick: () => { more.replaceWith(...rest); rest.forEach(x => mathQueue.push(x)); typesetMath(); rest[0].querySelector("textarea").focus({ preventScroll: true }); } }, `문제 ${rest.length}개 더 풀기`) : null;
  paint(); ansLoadCloud(id);
  return h("section", { class: "bsec exs", "data-sec": "연습 문제" }, h("h2", null, "연습 문제", cnt), box.firstChild ? box : null, ...cards.slice(0, 3), out, ...(rest.length ? [] : cards.slice(3)), more);
}
/* ───────── 교재 메모 ───────── */''')

# ── 교재 화면 ──
cut("    const exCards = () => B.exercises.map((e, k) => {", "    body = [\n      studyHow(B),", "")
sub("parts = splitDeep(typedMd(B.body, B.typ, B.pre), c.id), exDone = new Set(state.book.ex[c.id] || []);", "parts = splitDeep(typedMd(B.body, B.typ, B.pre), c.id);")
sub("B.exercises && B.exercises.length ? exSection() : null,", "B.exercises && B.exercises.length ? exBlock(c, B, footPaint) : null,")
sub("  // 본문\n  const head = h(\"div\", { class: \"chap-head\" },", r'''  const footNote = h("p", { class: "muted small read-note", role: "status" });
  const footPaint = () => { const r = state.reviews[c.id];
    footNote.textContent = !state.book.read[c.id] ? "누르면 내일부터 복습에 나와요. 문제는 건너뛰어도 괜찮아요."
      : (statusOf(c.id) === 2 ? "완료했어요. " : "") + (!r ? "" : r.mastered ? "장기 기억으로 넘어갔어요." : r.due <= Date.now() ? "오늘 복습할 글이에요." : `다음 복습은 ${dayText(r.due)}이에요.`) + (statusOf(c.id) === 2 ? "" : " 앞의 세 문제를 풀면 '완료'로 바뀌어요."); };
  // 본문
  const head = h("div", { class: "chap-head" },''')
sub('read ? " · 읽음 ✓" : ""),\n    h("h1", null, c.title)', 'read ? (statusOf(c.id) === 2 ? " · 완료 ✓" : " · 읽음 ✓") : ""),\n    h("h1", null, c.title)')
sub('onclick: () => { bookMark(c.id, !read); if (!read && statusOf(c.id) === 0) setStatus(c.id, 1); const y = window.scrollY; render(); window.scrollTo(0, y); } }, read ? "읽음 취소" : "다 읽었어요 ✓")) : null,', 'onclick: () => { readMark(c.id, !read); const y = window.scrollY; render(); window.scrollTo(0, y); } }, read ? "읽음 취소" : "다 읽었어요 ✓"), footNote) : null,')
sub('  const art = h("article", { class: "chap" }, ...body.filter(Boolean), foot);', '  footPaint();\n  const art = h("article", { class: "chap" }, ...body.filter(Boolean), foot);')
sub('"연습 문제를 푼 다음, 코딩테스트 문제는 시간을 재고 풀어요. 풀이는 내 답을 쓴 뒤에 열어요." : "연습 문제를 풀어요. 풀이는 내 답을 쓴 뒤에 열어요."', '"몇 개 맞힐지 먼저 고르고 풀어요. 내 답을 한 줄 쓰면 풀이가 열려요. 코딩테스트 문제는 시간을 재고 풀어요." : "몇 개 맞힐지 먼저 고르고 풀어요. 내 답을 한 줄 쓰면 풀이가 열려요."')

# ── 복습 화면: 그 글의 문제를 하나씩 ──
sub('  if (current === "book") render();\n}\nconst BOOK_SECS', '  if (current === "book" || current === "review") render();\n}\nconst BOOK_SECS')
cut("function grade(cid, ok) {", "/* ───────── 학습 기록 ───────── */", r'''const revDraft = {}, revLog = [];
let revPick = null;
function grade(cid, ok, k) {
  const r = state.reviews[cid]; if (!r) return;
  if (ok) { r.step += 1; if (r.step >= INTERVALS.length) r.mastered = true; else r.due = dayAfter(INTERVALS[r.step]); }
  else { r.step = 0; r.due = dayAfter(1); }
  if (k !== undefined) r.k = k;
  revLog.unshift({ id: cid, t: `${ok ? "맞았어요" : "틀렸어요"}. ${r.mastered ? "장기 기억으로 넘어갔어요" : `${dayText(r.due)}에 다시 나와요`}` });
  delete quizzes[cid]; revPick = null; save(); render(); window.scrollTo(0, 0);
}
// 틀린 문제 → 안 푼 문제 → 푼 문제를 돌아가며
function pickEx(id, n) {
  const R = resOf(id), L = [...Array(n).keys()], old = state.book.ex[id] || [], r = state.reviews[id] || {};
  const wrong = L.find(k => R[k] === 0), fresh = L.find(k => !(k in R) && !old.includes(k));
  return wrong !== undefined ? wrong : fresh !== undefined ? fresh : ((Number.isInteger(r.k) ? r.k : -1) + 1) % n;
}
function revCard(c) {
  const B = BOOK[c.id], qz = quizzes[c.id];
  if (!B && !bookLoad[c.q]) loadBook(c.q);
  if (!B && bookLoad[c.q] === "loading") return h("section", { class: "card" }, h("h2", null, c.title), h("p", { class: "muted" }, "문제를 불러오는 중이에요…"));
  const later = h("button", { class: "btn quiet", type: "button", onclick: () => { state.reviews[c.id].due = dayAfter(1); revPick = null; save(); render(); window.scrollTo(0, 0); } }, "내일 할래요");
  let main;
  if (B && B.exercises && B.exercises.length) {
    const k = pickEx(c.id, B.exercises.length), e = B.exercises[k], key = c.id + "#" + k, R = resOf(c.id);
    main = [h("p", { class: "muted small" }, R[k] === 0 ? "지난번에 틀린 문제예요" : k in R || (state.book.ex[c.id] || []).includes(k) ? "전에 푼 문제예요. 기억만으로 다시 풀어 봐요" : "아직 안 푼 문제예요"),
      askCard({ id: c.id, k, e, review: true, no: `${secNo(c)}-${k + 1}`, get: () => revDraft[key] || "", set: v => { revDraft[key] = v; }, mark: () => undefined,
        grade: ok => { const v = revDraft[key]; if (v && e.kind !== "시나리오") ansSet(c.id, k, v); else if (v) (state.book.myans = state.book.myans || {})[key] = v; delete revDraft[key]; setRes(c.id, k, ok ? 1 : 0); grade(c.id, ok, k); } })];
    ansLoadCloud(c.id);
  } else main = [h("p", null, "이 개념의 뜻과 어디에 쓰는지를 스스로 말해 본 뒤 아래에서 확인해요."),
    h("div", { class: "row" }, h("button", { class: "btn", type: "button", onclick: () => grade(c.id, true) }, "기억났어요"), h("button", { class: "btn", type: "button", onclick: () => grade(c.id, false) }, "헷갈려요"))];
  return h("section", { class: "card rev" }, h("h2", null, c.title), ...main,
    h("details", null, h("summary", null, "막히면 뜻만 보기"), h("p", { class: "small fg2", style: "margin-top:8px" }, c.gist), h("p", { class: "small muted" }, c.use)),
    qz && qz.items ? h("div", { class: "stack" }, ...qz.items.map((it, i) => h("div", { class: "stack", style: "gap:4px;border-top:1px dashed var(--line);padding-top:10px" }, h("p", null, h("b", null, `AI 문제 ${i + 1}. `), String(it.q)), h("details", null, h("summary", null, "모범답안 보기"), h("p", { class: "small fg2", style: "margin-top:6px" }, String(it.a || "")))))) : null,
    qz && qz.busy ? h("p", { class: "muted small" }, "문제를 만드는 중이에요…") : null,
    qz && qz.err ? h("p", { class: "note warn" }, qz.err) : null,
    h("div", { class: "row" }, h("button", { class: "btn quiet", type: "button", onclick: () => openBook(c.id) }, "본문 보기"), later,
      sampleState === "ready" && !(qz && (qz.items || qz.busy)) ? h("button", { class: "btn quiet", type: "button", onclick: () => makeQuiz(c.id) }, "AI 문제 3개 더 받기") : null));
}
function viewReview() {
  const due = dueReviews(), cur = due.find(x => x.c.id === revPick) || due[0], rest = due.filter(x => x !== cur);
  const upcoming = Object.entries(state.reviews).filter(([id, r]) => BY_ID[id] && !r.mastered && r.due > Date.now()).sort((a, b) => a[1].due - b[1].due);
  const mastered = Object.entries(state.reviews).filter(([id, r]) => BY_ID[id] && r.mastered).length;
  const miss = BOOK_SECS.filter(c => state.book.read[c.id] && !state.reviews[c.id]);
  setTimeout(typesetMath, 0);
  return [
    h("div", { class: "page-head" },
      h("h1", null, due.length ? `오늘 복습할 개념 ${due.length}개` : revLog.length ? "오늘 복습을 마쳤어요" : "오늘은 복습할 개념이 없어요"),
      h("p", null, due.length ? "읽은 글의 문제를 하나씩 다시 풀어요. 맞으면 3일, 7일, 21일, 60일 뒤로 멀어지고, 틀리면 내일 다시 나와요." : revLog.length ? "잘했어요. 다음 복습은 아래 날짜에 나와요." : "교재에서 '다 읽었어요'를 누르면 다음 날부터 그 글의 문제가 나와요.")),
    revLog.length ? h("p", { class: "note rev-log", role: "status" }, h("b", null, BY_ID[revLog[0].id].title), ` · ${revLog[0].t}`) : null,
    cur ? revCard(cur.c) : null,
    rest.length ? h("section", { class: "bsec" }, h("h2", null, "이어서 풀 개념"), h("div", { class: "row" }, ...rest.map(({ c }) => h("button", { class: "btn", type: "button", onclick: () => { revPick = c.id; render(); window.scrollTo(0, 0); } }, c.title)))) : null,
    miss.length ? h("section", { class: "card" }, h("h3", null, `읽었지만 복습에 없는 글이 ${miss.length}개 있어요`), h("p", { class: "fg2 small" }, "내일부터 하루에 3개씩 나오게 나눠 넣어요."),
      h("div", null, h("button", { class: "btn", type: "button", onclick: () => { miss.forEach((c, i) => { state.reviews[c.id] = { step: 0, due: dayAfter(1 + Math.floor(i / 3)) }; }); save(); render(); } }, "복습에 넣기"))) : null,
    h("section", { class: "card" },
      h("span", { class: "eyebrow" }, `예정된 복습${mastered ? ` · 장기 기억으로 넘어간 개념 ${mastered}개` : ""}`),
      upcoming.length ? h("ul", { class: "list" }, ...upcoming.slice(0, 12).map(([id, r]) => h("li", null, `${BY_ID[id].title} · `, h("span", { class: "muted" }, dayText(r.due))))) : h("p", { class: "fg2 small" }, "아직 예정된 복습이 없어요.")),
  ];
}

''')
sub('...due.slice(0, 3).map(({ c }) => item(c, () => go("review"))))', '...due.slice(0, 3).map(({ c }) => item(c, () => { revPick = c.id; go("review"); })))')

# ── 모양 ──
sub(".exmore { margin-top: 14px; }", """.exmore { margin-top: 14px; }
.memo-ta.ex-ta { min-height: 0; height: auto; background: var(--surface); field-sizing: content; }
.memo-ta.ex-ta[rows="2"] { min-height: 4.6em; }
.memo-ta.ex-ta[rows="4"] { min-height: 7.8em; }
.memo-ta.ex-ta[rows="5"] { min-height: 9.4em; }
.memo-ta.ex-ta.code { font-family: var(--font-mono); font-size: 0.88rem; }
.ex-mark { margin-left: auto; font-size: 0.86rem; font-weight: 700; color: var(--fg-2); }
.ex-q { flex-basis: 100%; font-weight: 700; word-break: keep-all; }
.ex-grade { margin-top: 14px; padding-top: 14px; border-top: 1px solid var(--line); }
.ex-hint { word-break: keep-all; }
.ex .row [hidden], .ex [hidden] { display: none; }
.ex .btn[aria-pressed="true"], .guess .btn[aria-pressed="true"] { background: var(--accent); border-color: var(--accent); color: var(--accent-fg); opacity: 1; }
.guess { background: var(--accent-soft); border-radius: var(--r-md); padding: 18px 20px; margin-bottom: 14px; display: grid; gap: 6px; }
.guess p { margin: 0 0 6px; word-break: keep-all; }
.guess-out { background: var(--surface-2); border-radius: var(--r-md); padding: 16px 20px; margin: 14px 0 0; display: grid; gap: 4px; word-break: keep-all; }
.guess-out[hidden] { display: none; }
.guess-out b { font-size: 1.15rem; }
.guess-out + .ex { margin-top: 14px; }
.read-note { margin: 10px 0 0; word-break: keep-all; }
.rev > h2 { font-size: 1.4rem; margin: 0; }
.rev .ex { border: 0; padding: 0; }
.rev-log { word-break: keep-all; }""")
open(P, "w", encoding="utf-8").write(s); print("v118", len(s.encode()))
