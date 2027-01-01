"""v119 AI 튜터: 개념 설명 대신 "어디서 막혔어요?"로 시작하고, 힌트를 하나씩 준다.
v118_learn.py 다음에 실행한다. site/index.html만 고친다."""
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

# ── 튜터 지침 ──
sub("Python은 코드를 주고 한 줄씩 의미를 설명한 뒤, 설명 없이 같은 코드를 직접 다시 써 보게 한다.", "Python은 학습자가 교재의 '직접 치기'에서 이미 따라 쳐 봤다고 보고, 코드를 물으면 막힌 줄의 뜻부터 묻거나 힌트를 주고 그 줄을 직접 다시 쓰게 한다.")
sub("같은 힌트로 두 번 막히면 그 부분만 정답을 공개하고 이유를 설명한다.", "답을 언제 보여 줄지는 [진행 방식]을 따른다.")
i = s.index("3. 실습: 현재 분기 데이터로 과제 1개."); task = s[i + len("3. 실습: "):s.index("\n", i)]
i = s.index("5. 인출: "); recall = s[i + len("5. 인출: "):s.index("\n", i)]
cut("[워크플로우: 개념 1개 단위", "[리뷰 양식]", f"""[진행 방식: 한 응답에 한 가지만 하고 학습자 답을 기다린다. 메시지에 [과제]가 따로 있으면 그 지시를 먼저 따른다]
- 시작: 화면에서 이미 "어디서 막혔어요?"라고 물었다. 인사, 개념 소개, 학습 순서 안내로 시작하지 않는다. 학습자의 첫 말에 바로 답한다.
- 막힌 곳이 분명하지 않으면: 그것을 좁히는 질문 하나만 한다(문제 번호, 어디까지 해 봤는지, 어느 문장이나 어느 줄인지).
- 막힌 곳이 분명하면: 다음 한 걸음만 떠올리게 하는 힌트 하나나 질문 하나를 준다. 답, 완성 코드, 그다음 힌트는 함께 주지 않는다. 세 문장을 넘기지 않는다.
- 힌트의 크기: 볼 곳 알려 주기 → 생각할 질문 → 더 쉬운 예 → 빈칸이 있는 풀이. '힌트 하나만 더'를 받으면 방금보다 한 단계 큰 힌트 하나만 준다. 같은 곳에서 빈칸이 있는 풀이까지 받고도 막히면, 그 부분만 답을 보여 주고 이유를 설명한다.
- '내 답 봐줘': 메시지에 답이 있으면 그 답을, 없으면 방금 낸 문제의 답이나 [연습 문제와 내 답]에 적힌 답을 본다. 어느 답인지 모르겠으면 번호를 묻는다. 맞은 점 하나와 고칠 곳 하나만 짚고, 고칠 곳은 학습자가 다시 쓰게 한다. 정답은 쓰지 않는다. 붙여 넣은 것이 코드면 [코드 리뷰]의 기준으로 본다.
- '문제 내줘'나 막힌 곳이 없다는 말: 1~3분 안에 답할 수 있는 작은 문제 하나만 낸다. [연습 문제와 내 답]에 틀린 문제가 있으면 숫자나 상황만 바꿔 그 문제를 낸다. 답은 주지 않는다.
- 개념 설명: 학습자가 부탁할 때만 한다('더 쉽게 설명해줘', '설명해줘'). 비유 하나와 함께 다섯 문장 안으로 설명하고, 이해했는지 확인하는 질문 하나로 끝낸다. 꼭 필요한 수식만 쓴다.
- 활용 사례와 출처(저자, 제목, 연도): 학습자가 물을 때 1~2개를 든다.
- '실습 과제 내줘': {task}
- 과제 답을 받으면: 아래 양식으로 피드백한다.
- '다음 단계로': 작은 문제 → 실습 과제 → 인출 질문 순서에서 아직 안 한 것 하나로 넘어간다.
- 인출 질문: {recall}

""")
sub("""  const ex = (B.exercises || []).map((e, i) => `${i + 1}) [${e.kind || "문제"}] ${String(e.q).replace(/\\s+/g, " ").slice(0, 160)}`).join("\\n");
  return `\\n[사이트 교재 ${secNo(c)}] 학습자는 이 절의 교과서형 본문을 읽을 수 있다. 본문을 그대로 반복하지 말고, 이해 확인 질문과 연습 문제 채점·풀이 안내에 집중한다.\\n학습 목표: ${(B.goals || []).join(" / ")}\\n연습 문제:\\n${ex}`;""",
"""  const one = (t, n) => { const x = String(t || "").replace(/\\s+/g, " ").trim(); return x.length > n ? x.slice(0, n) + "…" : x; }, no = secNo(c), mine = ansGet(c.id).a, res = resOf(c.id);
  const ex = (B.exercises || []).map((e, k) => {
    const a = mine[k] || (state.book.myans || {})[c.id + "#" + k];
    return `${no}-${k + 1} [${e.kind || "문제"}] ${one(e.q, 300)}\\n  풀이(튜터만 봄): ${one(e.a, 300)}` + (a ? `\\n  학습자가 쓴 답: ${one(a, 400)}` : "") + (k in res ? `\\n  학습자가 스스로 채점: ${res[k] === 1 ? "맞음" : "틀림"}` : "");
  }).join("\\n").slice(0, 8000);
  return `\\n[사이트 교재 ${no}] 학습자는 이 절의 본문을 읽었다. 본문을 그대로 반복하지 않는다.\\n학습 목표: ${(B.goals || []).join(" / ")}\\n[연습 문제와 내 답] 번호는 화면에 보이는 번호다. 풀이는 채점할 때만 참고하고, 학습자에게 옮겨 적거나 풀이가 있다고 말하지 않는다.\\n${ex}`;""")
# 튜터를 바로 열어도 연습 문제와 내 답을 알고 답하게 한다
sub("""  tutorBusy = true; tutorErr = "";
  tutorCtl = new AbortController();
  const live = turns[turns.length - 1];
  try {
    render();
""", """  tutorBusy = true; tutorErr = "";
  tutorCtl = new AbortController();
  const live = turns[turns.length - 1];
  try {
    render();
    for (let i = 0; i < 20 && !BOOK[c.id] && !IS_TASK(c) && bookLoad[c.q] !== "none"; i++) { if (!bookLoad[c.q]) loadBook(c.q); await new Promise(r => setTimeout(r, 100)); }
""")

sub("같은 설명을 반복하지 말고, 이 코드를 출발점으로 질문·변형 과제를 낸다.", "같은 설명을 반복하지 않는다. 코드를 물으면 이 코드를 기준으로 답하고, 과제를 부탁하면 이 코드를 바꿔 낸다.")

# ── 튜터 화면 ──
sub("  if (!chatLoaded[c.id]) loadChat(c.id);\n  const turns = chats[c.id] || [];\n  const on = sampleState === \"ready\";\n", "  if (!chatLoaded[c.id]) loadChat(c.id);\n  if (!IS_TASK(c)) { if (!bookLoad[c.q]) loadBook(c.q); ansLoadCloud(c.id); }\n  const turns = chats[c.id] || [];\n  const on = sampleState === \"ready\";\n")
cut("""    body = h("div", { class: "empty" },
      h("span", { class: "eyebrow" }, "새 대화"),""", "  } else {\n    body = h(\"div\", { style: \"display:contents\" }", r"""    // 첫 말은 화면이 한다. 고른 말은 입력 칸에 적어 주고, 어디까지 해 봤는지는 직접 쓴다
    const stem = t => { const v = typeof t === "function" ? t() : t; if (!ta.value.trim() || STEM.test(ta.value)) { ta.value = v; lsSet("da-draft-" + c.id, v); } ta.focus(); ta.setSelectionRange(ta.value.length, ta.value.length); };
    const wrong = () => { const r = resOf(c.id), L = [...Array(15).keys()], k = L.find(x => r[x] === 0); return `연습 문제 ${secNo(c)}-${(k === undefined ? L.find(x => !(x in r)) : k) + 1}`; };   // 틀린 문제, 없으면 안 푼 첫 문제
    const pick = (t, f) => h("button", { class: "btn", type: "button", disabled: !on || tutorBusy, onclick: f }, t);
    const starts = IS_TASK(c)
      ? [pick("과제를 하다 막혔어요", () => stem("과제에서 막힌 곳: \n여기까지 해 봤어요: ")), pick("코드에서 오류가 나요", () => stem("오류가 난 코드와 오류 문구:\n")), pick("아직 시작 전이에요. 과제 내줘", () => sendTutor("실습 과제 내줘"))]
      : [pick("문제에서 막혔어요", () => stem(() => wrong() + "번에서 막혔어요.\n여기까지 해 봤어요: ")), pick("본문이 이해가 안 돼요", () => stem("이 문장이 이해가 안 돼요: ")), pick("코드에서 오류가 나요", () => stem("오류가 난 코드와 오류 문구:\n")), pick("막힌 곳은 없어요. 문제 내줘", () => sendTutor("문제 내줘"))];
    body = h("div", { class: "empty" },
      sampleState === "off" ? h("p", { class: "note warn" }, "AI 튜터는 Claude에서 이 페이지를 열었을 때 쓸 수 있어요. 지금은 교재와 복습을 쓸 수 있어요.") : null,
      h("h2", null, "어디서 막혔어요?"),
      h("p", null, sampleState === "pending" ? "AI를 연결하고 있어요…" : "어디까지 해 봤는지 같이 써 주세요. 정답 대신 힌트를 하나씩 줄게요."),
      h("div", { class: "row" }, ...starts));
""")
sub('h("div", { class: "who" }, "TUTOR")', 'h("div", { class: "who" }, "튜터")')
sub('placeholder: "답이나 질문을 입력하세요. SQL과 코드는 그대로 붙여 넣어도 돼요. (Ctrl+Enter로 보내기)"', 'placeholder: turns.length ? "내 답이나 질문을 써요. 코드는 그대로 붙여 넣어도 돼요." : "막힌 곳을 써요. 코드는 그대로 붙여 넣어도 돼요.", "aria-label": "튜터에게 보낼 말"')
i = s.index('  const quick = [["힌트 하나만 더"]'); j = s.index("\n", i); old = s[i:j]
def msg(label):
    """예전 버튼이 보내던 말을 그대로 쓴다."""
    k = old.index(f'["{label}"'); e = old.index("]", k)
    if old[k + len(label) + 3] == "]": return f'["{label}"]'
    e = old.index('"]', k + len(label) + 3) + 2; return old[k:e]
G = [("연습", ["실습 과제 내줘", "결과 해석 연습", "분석 요청 받기", "연습 데이터 만들어줘"]), ("면접", ["모의 면접", "왜 그 모델? 면접", "모형 선택 근거를 물어봐줘"]),
     ("채점", ["내 코드 리뷰", "한 장 리포트 채점", "근거 채점"]), ("정리", ["다음 단계로", "세션 4줄 요약"])]
assert sum(len(b) for _, b in G) + 2 == old.count('["') , old.count('["')
more = ", ".join(f'["{g}", [{", ".join(msg(b) for b in bs)}]]' for g, bs in G)
s = s[:i] + f"""  // 늘 쓰는 네 개만 보이고 나머지는 '더보기'에 둔다
  const mine = () => {{ const v = ta.value.trim(); if (v) lsSet("da-draft-" + c.id, ""); sendTutor(v ? "내 답 봐줘.\\n\\n" + v : "내 답 봐줘"); }};
  const quick = [["힌트 하나만 더"], ["내 답 봐줘", mine], {msg("더 쉽게 설명해줘")}, ["문제 내줘"]];
  const more = [{more}];
  const qbtn = ([label, m]) => h("button", {{ type: "button", disabled: !on || tutorBusy, onclick: () => typeof m === "function" ? m() : sendTutor(m || label) }}, label);
  const panel = h("div", {{ class: "quick-more", id: "quickMore", hidden: true }}, ...more.map(([g, bs]) => h("div", {{ role: "group", "aria-label": g }}, h("b", null, g), h("div", {{ class: "quick" }}, ...bs.map(qbtn)))));
  const flip = o => {{ panel.hidden = !o; moreBtn.setAttribute("aria-expanded", String(o)); }};
  const moreBtn = h("button", {{ type: "button", class: "more-btn", "aria-expanded": "false", "aria-controls": "quickMore", onclick: () => flip(panel.hidden) }}, "더보기");""" + s[j:]
sub("""  const composer = h("div", { class: "composer" },
    h("div", { class: "quick" }, ...quick.map(([label, msg]) => h("button", { disabled: !on || tutorBusy, onclick: () => sendTutor(msg || label) }, label))),
    ta,""", """  const composer = h("div", { class: "composer", onkeydown: e => { if (e.key === "Escape" && !panel.hidden) { flip(false); moreBtn.focus(); } } },
    h("div", { class: "quick" }, ...(turns.length ? quick.map(qbtn) : []), moreBtn), panel,
    ta,""")
sub("""  setTimeout(() => { const box = document.getElementById("msgs"); if (box) box.scrollTop = box.scrollHeight; }, 0);
  return [
    h("div", { class: "page-head" }, h("span", { class: "eyebrow" }, "AI TUTOR"), h("h1", null, c.title)),
    h("section", { class: "card tutor" }, top, msgs, composer),""", """  if (turns.length) setTimeout(() => { const box = document.getElementById("msgs"); if (box) box.scrollTop = box.scrollHeight; }, 0);
  return [
    h("div", { class: "page-head tutor-head" }, h("h1", null, "AI 튜터")),
    h("section", { class: "card tutor" + (turns.length ? "" : " new") }, top, msgs, composer),""")
sub("const chats = {}, chatLoaded = {};", "const chats = {}, chatLoaded = {};\nconst STEM = /^(연습 문제 [\\d.]+-\\d+번에서 막혔어요\\.\\n여기까지 해 봤어요: |이 문장이 이해가 안 돼요: |오류가 난 코드와 오류 문구:\\n|과제에서 막힌 곳: \\n여기까지 해 봤어요: )$/;   // 더 쓰지 않은 시작 말")
sub('"힌트 하나만 더": "💡 힌트 요청",', '"힌트 하나만 더": "💡 힌트 요청", "내 답 봐줘": "📝 내 답 확인", "문제 내줘": "✏️ 문제 요청",')

# ── 안내 글: 공부법 한 단계, '더보기'로 옮긴 버튼을 부르는 곳 ──
sub('내 답을 한 줄 쓰면 풀이가 열려요."]);\n  return h("details", { class: "how"', '내 답을 한 줄 쓰면 풀이가 열려요."],\n    ["힌트만 받아요", ["막히면 AI 튜터에게 어디까지 해 봤는지 써요. 정답 대신 힌트를 하나씩 줘요. ", h("button", { class: "link", type: "button", onclick: () => openTutor(bookId) }, "튜터에게 묻기")]]);\n  return h("details", { class: "how"')
sub('h("li", null, h("b", null, t), h("span", null, d)))));\n}\nfunction ctSection', 'h("li", null, h("b", null, t), h("span", null, ...[].concat(d))))));\n}\nfunction ctSection')
sub('fold("개념 하나를 공부하는 순서", "AI 튜터도 이 순서로 진행해요"', 'fold("개념 하나를 공부하는 순서", "교재로 읽고, 막히면 AI 튜터에게 힌트를 받아요"')
assert s.count("튜터에게 '실습 과제 내줘'로") == 3; s = s.replace("튜터에게 '실습 과제 내줘'로", "AI 튜터의 '더보기 → 실습 과제 내줘'로")
sub("AI 튜터의 '모의 면접'으로", "AI 튜터의 '더보기 → 모의 면접'으로"); sub("AI 튜터의 '세션 4줄 요약' 버튼으로", "AI 튜터의 '더보기 → 세션 4줄 요약'으로")

# ── 모양 ──
sub(".composer { border-top: 1px solid var(--line);", ".composer { position: relative; border-top: 1px solid var(--line);")
sub(".quick button:hover { border-color: var(--accent); color: var(--accent); }", """.quick button:hover { border-color: var(--accent); color: var(--accent); }
.quick button { font-size: 0.88rem; min-height: 36px; }
.quick button:disabled { opacity: 0.45; cursor: not-allowed; }
.quick .more-btn { border-color: transparent; background: none; color: var(--fg-2); font-weight: 700; }
.quick .more-btn::after { content: " +"; content: " +" / ""; }
.quick .more-btn[aria-expanded="true"]::after { content: " −"; content: " −" / ""; }
.quick-more { position: absolute; left: 0; right: 0; bottom: 100%; z-index: 2; background: var(--surface); border-top: 1px solid var(--line); box-shadow: 0 -14px 30px rgba(29, 23, 25, 0.1); padding: 16px 20px; display: grid; gap: 14px; max-height: min(360px, 50vh); overflow-y: auto; }
.quick-more[hidden] { display: none; }
.quick-more > div { display: grid; grid-template-columns: 44px minmax(0, 1fr); gap: 8px; align-items: start; }
.quick-more b { font-size: 0.88rem; line-height: 36px; color: var(--muted); }
.tutor.new { height: auto; min-height: 0; }
.how .link { font-size: inherit; color: var(--accent); font-weight: 700; text-decoration: underline; text-underline-offset: 3px; }""")
sub(".empty h3 { font-size: 1.4rem; font-weight: 800; }", ".empty h3, .empty h2 { font-size: 1.4rem; font-weight: 800; }\n.tutor .empty { padding: 10px 8px 14px; max-width: 760px; word-break: keep-all; }")
sub("  .card.tutor { padding: 0; }\n}", "  .card.tutor { padding: 0; }\n  .tutor-head { margin-bottom: -12px; }\n  .tutor { height: calc(100vh - 168px); height: calc(100dvh - 168px); }\n  .tutor.new { height: auto; }\n  .tutor-top { padding: 12px 14px; gap: 6px; }\n  .tutor-top .btn { min-height: 40px; padding: 6px 10px; font-size: 0.86rem; }\n  .msgs, .composer { padding-inline: 14px; }\n  .tutor .empty { padding: 4px 0 8px; }\n}")
open(P, "w", encoding="utf-8").write(s); print("v119", len(s.encode()))
