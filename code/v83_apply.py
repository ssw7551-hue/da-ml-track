"""v83 적용: v82 원본(v83/base)에서 site/ 로. 저장소 루트에서 실행. 여러 번 돌려도 결과가 같다."""
import json, os, shutil, sys
sys.path[:0] = ["code", "kdata"]
from build import build
import v83_pf as V, numcheck
B = "v83/base"
if not os.path.exists(B):
    os.makedirs(B + "/book")
    for f in ["index.html", "book/q1.json", "book/q4.json"]: shutil.copy("site/" + f, f"{B}/{f}")
load = lambda f: json.load(open(f"{B}/book/{f}", encoding="utf-8"))
def one(s, a, b):
    assert s.count(a) == 1, (s.count(a), a[:70]); return s.replace(a, b)
def dump(d, f): json.dump(d, open(f"site/book/{f}", "w", encoding="utf-8"), ensure_ascii=False)
# 1권: 첫 포폴
q1 = load("q1.json"); body, outs = build(V.FIRST.lstrip("\n"), "q1-pffirst"); print("\n--\n".join(outs))
q1["q1-pffirst"] = {**V.FIRST_META, "body": body}; dump(q1, "q1.json")
shutil.copy("out/book/img/q1-pffirst-1.png", "site/book/img/q1-pffirst-1.png")
print("numcheck q1-pffirst", numcheck.check(body))
# 4권: 현실적인 데이터
q4 = load("q4.json"); c = q4["q4-pfpolicy"]; src = one(c["body"], "### 3. 해결안", V.NOISY + "### 3. 해결안")
c["body"], outs = build(src, "q4-pfpolicy"); print("\n--\n".join(outs)); print("numcheck q4-pfpolicy", numcheck.check(c["body"]))
c["practice"] = one(c["practice"], "공공기관 DA 면접에서 가장 많이 받는 질문이 '그래서 무엇을 하자는 건가요?'예요.", "면접에서 '그래서 무엇을 하자는 건가요?'라고 물으면 바로 답할 수 있어야 해요.")
c["pitfalls"] += "- 처치 지역이 몇 곳뿐인데 군집 표준오차만 믿는 것\n- 구간이 0을 포함한 결과를 '효과 없음'이라고 쓰는 것\n"
c["exercises"].append(V.NOISY_EX); c["min"] = 38; dump(q4, "q4.json")
# index.html
s = open(f"{B}/index.html", encoding="utf-8").read()
i = s.index("실습은 커머스·마케팅 데이터("); j = s.index("더 넓힐 수 있어요.", i) + len("더 넓힐 수 있어요.")
s = s[:i] + "실습은 한국 금융·공공 데이터의 형식을 본뜬 교육용 가상 데이터(카드 소비·카드사 DB·정책금융 보증·거시 지표)가 중심이에요. 포트폴리오는 실제 공개 데이터로 만들어요. 1권을 끝내면 한 장 보고서로 시작해서, 4권 포폴 트랙과 캡스톤으로 키워 가요." + s[j:]
s = one(s, "면접과 실무 검토에서 가장 많이 받는 질문이 '왜 그 모델을 썼나요?'예요.", "면접이나 실무 검토에서 '왜 그 모델을 썼나요?'라고 물으면 답할 수 있어야 해요.")
s = one(s, "const IS_TASK = c =>", "RAW.push(" + json.dumps(V.RAW, ensure_ascii=False) + ");\nconst IS_TASK = c =>")
s = one(s, 'const MUST = new Set(["', 'const MUST = new Set(["q1-pffirst", "')
s = one(s, 'const ST_FIXED = Object.assign({}, ', 'const ST_FIXED = Object.assign({ "q1-pffirst": 5 }, ')
# 휴대폰: 제목 줄이기, 학습 목표 접기
s = one(s, 'B.goals && B.goals.length ? h("div", { class: "goals" }, h("span", { class: "eyebrow" }, "학습 목표"), h("ul", null, ...B.goals.map(g => h("li", null, g)))) : null,',
 'B.goals && B.goals.length ? (wide ? h("div", { class: "goals" }, h("span", { class: "eyebrow" }, "학습 목표"), h("ul", null, ...B.goals.map(g => h("li", null, g))))\n        : h("details", { class: "goals" }, h("summary", null, `학습 목표 ${B.goals.length}개`), h("ul", null, ...B.goals.map(g => h("li", null, g))))) : null,')
a = 'h("div", { class: "page-head" }, h("span", { class: "eyebrow" }, "TEXTBOOK"), h("h1", null, "교재로 차근차근 읽기"),'
i = s.index(a); assert s.count(a) == 1; k = s.index('      h("div", { class: "row" }, h("button", { id: "noteCount"', i)
intro = s[i + len(a):k].strip(); assert intro.startswith('h("p"') and intro.endswith(",")
s = s[:i] + 'h("div", { class: "page-head" }, ...(wide || showNotes ? [h("span", { class: "eyebrow" }, "TEXTBOOK"), h("h1", null, "교재로 차근차근 읽기"),\n      ' + intro.rstrip(",") + '] : []),\n' + s[k:]
css = '''@media (max-width: 900px) {
  details.goals { padding: 10px 14px; }
  details.goals > summary { cursor: pointer; font-weight: 700; font-size: 0.9rem; min-height: 24px; }
  details.memo:not([open]) { display: block; padding: 8px 14px; }
}
'''
a = "@media (prefers-reduced-motion: reduce) { * { transition: none !important; } }"
s = one(s, a, css + a)
open("site/index.html", "w", encoding="utf-8").write(s); print("index ok")
