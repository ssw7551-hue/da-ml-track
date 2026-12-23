"""v85 화면: 이럴 때 써요·쉽게 말하면·코드 따라가기·분석법 모음집. v84(git 1ca231d)의 index.html에서 시작해 site/index.html을 만든다."""
import os, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = subprocess.check_output(["git", "show", "1ca231d:site/index.html"], cwd=R).decode()
def sub(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)

# ── 모양 ──
sub('.chap .md > * + * { margin-top: 0.9em; }\n', '''.chap .md > * + * { margin-top: 1.05em; }
.chap .md li + li { margin-top: 0.35em; }
.chap .md > .codewrap + .cwalk, .chap .md > .ctabs + .cwalk, .chap .md > .csolo + .cwalk, .chap .md > pre + .cwalk { margin-top: 10px; }
''')
sub('font-weight: 800; margin-top: 1.7em; padding-bottom: 6px; border-bottom: 1px solid var(--line); }', 'font-weight: 800; margin-top: 2.3em; padding-bottom: 6px; border-bottom: 1px solid var(--line); }')
sub('.bsec h2 {', '''.chap .md > h3:first-child { margin-top: 0; }
.intro { display: grid; gap: 14px; }
.intro section { border: 1px solid var(--line); border-radius: var(--r-md); padding: 16px 18px; background: var(--surface); }
.intro .easybox { background: var(--surface-2); }
.intro h2 { font-size: 1rem; font-weight: 800; margin-bottom: 8px; color: var(--accent); }
.intro ul { margin: 0; padding-left: 1.15em; line-height: 1.75; }
.intro li + li { margin-top: 4px; }
.intro p { line-height: 1.85; }
.cwalk { border: 1px solid var(--line); border-left: 3px solid var(--accent); border-radius: var(--r-md); padding: 10px 16px; background: var(--surface); }
.cwalk > summary { cursor: pointer; font-weight: 800; font-size: 0.9rem; min-height: 26px; }
.cwalk ol { list-style: none; margin: 8px 0 4px; padding: 0; display: grid; gap: 9px; counter-reset: cw; }
.cwalk ol > li { counter-increment: cw; display: block; position: relative; padding-left: 32px; margin: 0; line-height: 1.7; font-size: 0.95rem; }
.cwalk ol > li::before { content: counter(cw); position: absolute; left: 0; top: 3px; width: 21px; height: 21px; border-radius: 50%; background: var(--accent-soft); color: var(--accent); font: 700 0.74rem/21px var(--font-mono); text-align: center; }
.cwalk code { overflow-wrap: anywhere; }
.cgloss { margin-top: 8px; border-top: 1px dashed var(--line); padding-top: 8px; }
.cgloss > summary { cursor: pointer; font-size: 0.82rem; color: var(--muted); min-height: 24px; }
.cgloss dl { margin: 6px 0 2px; display: grid; grid-template-columns: max-content minmax(0, 1fr); gap: 5px 14px; font-size: 0.86rem; line-height: 1.6; }
.cgloss dt { font-family: var(--font-mono); font-size: 0.8rem; color: var(--accent); overflow-wrap: anywhere; }
.cgloss dd { margin: 0; color: var(--fg-2); }
@media (max-width: 560px) { .cgloss dl { grid-template-columns: minmax(0, 1fr); gap: 1px; } .cgloss dd { margin-bottom: 7px; } .cwalk { padding: 10px 13px; } .chap .md { line-height: 1.8; } }
.m-search { width: 100%; padding: 12px 14px; border: 1px solid var(--line-strong); border-radius: var(--r-md); font: inherit; background: var(--surface); color: inherit; }
.m-jump { display: flex; flex-wrap: wrap; gap: 8px; }
.m-group { display: grid; gap: 10px; scroll-margin-top: 80px; }
.m-group > h2 { font-size: 1.2rem; font-weight: 800; }
.m-group[hidden], .mcard[hidden] { display: none; }
.mcard { border: 1px solid var(--line); border-radius: var(--r-md); background: var(--surface); min-width: 0; scroll-margin-top: 80px; }
.mcard > summary { cursor: pointer; padding: 14px 18px; display: grid; gap: 3px; list-style: none; position: relative; padding-right: 44px; }
.mcard > summary::-webkit-details-marker { display: none; }
.mcard > summary::after { content: "+"; position: absolute; right: 18px; top: 12px; font-size: 1.3rem; color: var(--muted); }
.mcard[open] > summary::after { content: "−"; }
.mcard > summary b { font-size: 1.05rem; }
.mcard > summary span { color: var(--fg-2); font-weight: 400; font-size: 0.92rem; line-height: 1.6; }
.m-body { padding: 4px 18px 20px; display: grid; gap: 24px; min-width: 0; max-width: 82ch; }
.m-body > section { min-width: 0; }
.m-body h3 { font-size: 1.05rem; font-weight: 800; padding-bottom: 6px; border-bottom: 1px solid var(--line); margin-bottom: 10px; }
.m-body h3 i { font-style: normal; font-family: var(--font-mono); color: var(--accent); margin-right: 8px; }
.m-body h4 { font-size: 0.92rem; font-weight: 800; margin: 14px 0 4px; }
.m-body p, .m-body li { line-height: 1.8; }
.m-body ul { margin: 0; padding-left: 1.15em; }
.m-body .md > * + * { margin-top: 0.9em; }
.m-body .md img { max-width: 100%; }
.m-body .md mjx-container[display="true"] { overflow-x: auto; overflow-y: hidden; max-width: 100%; }
.m-body .md mjx-container:not([display="true"]) { display: inline-block; max-width: 100%; overflow-x: auto; overflow-y: hidden; vertical-align: middle; }
.m-body .md pre { background: #fbf9f9; border: 1px solid var(--line); font-size: 0.82rem; line-height: 1.6; overflow-x: auto; }
.m-body .md pre.outblock { background: #f4f0f1; border-style: dashed; position: relative; padding-top: 28px; }
.m-body .md pre.outblock::before { content: "실행 결과"; position: absolute; top: 7px; left: 14px; font-family: var(--font-body); font-size: 0.68rem; letter-spacing: 0.12em; font-weight: 700; color: var(--muted); }
.m-say { background: var(--accent-soft); border-radius: var(--r-md); padding: 12px 16px; line-height: 1.8; }
.bsec h2 {''')

# ── 코드 따라가기 ──
sub('function codeWalk(c) {', '''// 코드·굵게만 쓰는 한 줄 글
function lineMd(t) {
  const el = h("span");
  String(t).split(/(`[^`]+`|\\*\\*[^*]+\\*\\*)/).forEach(p => el.append(/^`.+`$/.test(p) ? h("code", null, p.slice(1, -1)) : /^\\*\\*.+\\*\\*$/.test(p) ? h("strong", null, p.slice(2, -2)) : p));
  return el;
}
// ```walk 블록: 한 줄이 한 단계, '?? 이름 = 뜻 ;; …' 줄은 처음 나온 함수 풀이
function walkBlock(text) {
  const lines = text.split("\\n").filter(x => x.trim()), g = lines.filter(x => x.startsWith("?? ")), steps = lines.filter(x => !x.startsWith("?? "));
  const terms = g.flatMap(x => x.slice(3).split(" ;; ")).map(x => { const k = x.indexOf(" = "); return [x.slice(0, k), x.slice(k + 3)]; });
  return h("details", { class: "cwalk", open: true }, h("summary", null, "코드 따라가기"),
    h("ol", null, ...steps.map(x => h("li", null, lineMd(x)))),
    terms.length ? h("details", { class: "cgloss" }, h("summary", null, `이 코드에 나온 함수·문법 ${terms.length}개`), h("dl", null, ...terms.flatMap(([a, b]) => [h("dt", null, a), h("dd", null, b)]))) : null);
}
function codeWalk(c) {''')
sub('''      tabs.push(soloBlock({ lang: l, code: strip(c), why })); return `\\n\\n@@T${tabs.length - 1}@@\\n\\n`; });
  if (!window.marked''', '''      tabs.push(soloBlock({ lang: l, code: strip(c), why })); return `\\n\\n@@T${tabs.length - 1}@@\\n\\n`; })
    .replace(/```walk\\n((?:(?!```)[\\s\\S])*)```/g, (_, c) => { tabs.push(walkBlock(strip(c))); return `\\n\\n@@T${tabs.length - 1}@@\\n\\n`; });
  if (!window.marked''')
sub('''    body = [
      B.goals && B.goals.length ?''', '''    body = [
      B.use || B.easy ? h("div", { class: "intro" },
        B.use ? h("section", null, h("h2", null, "이럴 때 써요"), h("ul", null, ...B.use.map(x => h("li", null, lineMd(x))))) : null,
        B.easy ? h("section", { class: "easybox" }, h("h2", null, "쉽게 말하면"), h("p", null, lineMd(B.easy))) : null) : null,
      B.goals && B.goals.length ?''')
sub('''      B.practice ? h("section", { class: "bsec" }, h("h2", null, "실무에서는"), richMd(B.practice)) : null,''', '''      B.methods && B.methods.length ? h("section", { class: "bsec" }, h("h2", null, "분석법 모음집에서 한 번에 보기"),
        h("div", { class: "row" }, ...B.methods.map(([id, name]) => h("button", { class: "btn", type: "button", onclick: () => openMethod(id) }, name + " →")))) : null,
      B.practice ? h("section", { class: "bsec" }, h("h2", null, "실무에서는"), richMd(B.practice)) : null,''')
sub('개념마다 정의 → 직관 → 수식 유도 → 코드 확인 순서로 쓴 본문과 연습 문제예요. 목차를 따라 한 권씩 읽고, 막히는 곳은 튜터에게 물어보세요.', '언제 쓰는지 → 쉬운 설명 → 개념 → 코드와 코드 따라가기 순서로 읽어요. 목차를 따라 한 권씩 읽고, 막히는 곳은 튜터에게 물어보세요.')

# ── 분석법 모음집 ──
sub('  { id: "book", label: "교재" },\n', '  { id: "book", label: "교재" },\n  { id: "methods", label: "분석법 모음집" },\n')
sub('book: viewBook, concept', 'book: viewBook, methods: viewMethods, concept')
sub('const ICONS = {\n', 'const ICONS = {\n  methods: "M4 5h7v6H4z M13 5h7v6h-7z M4 13h7v6H4z M13 16h7 M16.500 13v6",\n')
sub('function viewModels() {', '''/* ───────── 분석법 모음집 ───────── */
// 자료는 book/methods.json 에 있고 메뉴를 처음 열 때만 읽는다
let METHODS = null, methodsLoad = "", methodOpen = null, methodFind = "";
async function loadMethods() {
  if (methodsLoad) return;
  methodsLoad = "loading";
  try { const r = await fetch("book/methods.json", { cache: "no-cache" }); if (!r.ok) throw new Error(String(r.status)); METHODS = await r.json(); methodsLoad = "ok"; }
  catch { methodsLoad = "none"; }
  if (current === "methods") render();
}
function openMethod(id) { methodOpen = id; methodFind = ""; go("methods"); }
function methodBody(m) {
  const list = a => h("ul", null, ...a.map(x => h("li", null, lineMd(x))));
  const step = (n, t, ...k) => h("section", null, h("h3", null, h("i", null, n), t), ...k.filter(Boolean));
  const near = (m.like || []).map(id => METHODS.items.find(x => x.id === id)).filter(Boolean);
  return h("div", { class: "m-body" },
    step("1", "분석법", h("h4", null, "이럴 때 써요"), list(m.when), h("h4", null, "필요한 데이터"), h("p", null, lineMd(m.need)), h("h4", null, "쓰면 안 되는 때"), list(m.avoid)),
    step("2", "개념", h("h4", null, "쉽게 말하면"), h("p", null, lineMd(m.easy)), m.math ? h("h4", null, "핵심 식") : null, m.math ? richMd(m.math) : null, h("h4", null, "맞아야 하는 조건"), list(m.assume)),
    step("3", "코드", h("p", { class: "muted small" }, "그대로 붙여 넣으면 혼자 돌아가는 코드예요. 숫자는 연습용으로 만든 교육용 가상 데이터예요."), richMd(m.code), h("h4", null, "결과 읽는 법"), richMd(m.read), h("h4", null, "보고서에는 이렇게"), h("p", { class: "m-say" }, lineMd(m.say))),
    h("section", null, h("h4", null, "교재에서 자세히"), h("div", { class: "row" }, ...m.secs.filter(id => BY_ID[id]).map(id => h("button", { class: "btn", type: "button", onclick: () => openBook(id) }, `${secNo(BY_ID[id])} ${BY_ID[id].title} →`))),
      near.length ? h("h4", null, "비슷한 분석법") : null, near.length ? h("div", { class: "row" }, ...near.map(x => h("button", { class: "btn quiet", type: "button", onclick: () => openMethod(x.id) }, x.name))) : null));
}
function viewMethods() {
  if (!methodsLoad) loadMethods();
  const head = h("div", { class: "page-head" }, h("span", { class: "eyebrow" }, "METHODS"), h("h1", null, "무엇을 알고 싶어요?"),
    h("p", null, "알고 싶은 것에서 시작해 분석법 → 개념 → 코드 순서로 봐요. 조건을 골라 추천받고 싶으면 모형 선택 가이드를 써요."),
    h("div", { class: "row" }, h("button", { class: "btn quiet", type: "button", onclick: () => go("models") }, "모형 선택 가이드 ↗")));
  if (!METHODS) return [head, h("p", { class: "muted" }, methodsLoad === "none" ? "모음집을 불러오지 못했어요. 새로고침해 주세요." : "모음집을 불러오는 중이에요…")];
  const none = h("p", { class: "muted", hidden: true }, "찾는 분석법이 없어요. 다른 말로 찾아보세요. 예: 비교, 예측, 연체");
  const cards = [], groups = METHODS.groups.map(g => {
    const mine = METHODS.items.filter(m => m.g === g.id).map(m => {
      const card = h("details", { class: "mcard", id: "m-" + m.id }, h("summary", null, h("b", null, m.name), h("span", null, m.one)));
      const fill = () => { if (card.open && card.children.length === 1) { card.append(methodBody(m)); setTimeout(() => typesetMath(), 0); } };
      card.addEventListener("toggle", fill);
      if (methodOpen === m.id) { card.open = true; fill(); }
      cards.push([card, [m.name, m.one, m.key || "", g.name, ...m.when].join(" ").toLowerCase()]);
      return card;
    });
    return h("section", { class: "m-group", id: "mg-" + g.id }, h("h2", null, g.name), h("p", { class: "muted small" }, g.desc), ...mine);
  });
  const find = h("input", { class: "m-search", type: "search", placeholder: "분석법이나 상황으로 찾기 (예: 두 지점 비교, 연체, 이탈)", "aria-label": "분석법 찾기" });
  const apply = () => {
    const ws = methodFind.toLowerCase().split(/\\s+/).filter(Boolean); let n = 0;
    cards.forEach(([el, t]) => { el.hidden = !ws.every(w => t.includes(w)); if (!el.hidden) n++; });
    groups.forEach(g => { g.hidden = ![...g.querySelectorAll(".mcard")].some(x => !x.hidden); });
    none.hidden = n > 0;
  };
  find.value = methodFind; find.addEventListener("input", () => { methodFind = find.value; apply(); }); apply();
  if (methodOpen) { const id = methodOpen; methodOpen = null; setTimeout(() => { const el = document.getElementById("m-" + id); if (el) el.scrollIntoView({ block: "start" }); }, 60); }
  return [head, find,
    h("div", { class: "m-jump" }, ...METHODS.groups.map(g => h("button", { class: "btn quiet", type: "button", onclick: () => { methodFind = find.value = ""; apply(); document.getElementById("mg-" + g.id).scrollIntoView({ block: "start" }); } }, g.name))),
    none, ...groups];
}
function viewModels() {''')
sub('''정답표가 아니라 '모형 선택 보고서'의 뼈대로 쓰세요.")),''', '''정답표가 아니라 '모형 선택 보고서'의 뼈대로 쓰세요."),
      h("div", { class: "row" }, h("button", { class: "btn quiet", type: "button", onclick: () => go("methods") }, "방법마다 개념과 코드 보기: 분석법 모음집 ↗"))),''')
open(os.path.join(R, "site/index.html"), "w", encoding="utf-8").write(s)
print("index.html", len(s))
