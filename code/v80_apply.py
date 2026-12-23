"""v80 적용: q4 새 절 8개 삽입 + 포폴 체크 박스 + q6 케이스 박스 + index.html(RAW·MUST·시나리오 내 답 칸·튜터)."""
import json, subprocess, sys, os
sys.path.insert(0, "code"); import v80_api, v80_pf
BOX = """
### 포폴 체크
이 절을 포트폴리오로 옮길 때 네 줄로 점검해요.
1. **가설 먼저**: 데이터를 열기 전에 가설과 판단 기준(얼마면 '효과 있음'인지)을 날짜와 함께 적었나요?
2. **사업 지표 → 실행 제안**: 결론이 주지표의 변화로 끝나지 않고 '언제·누구에게·무엇부터'의 제안으로 이어지나요?
3. **재현성**: 수집 일시·요청 조건·원본 공개 가능 여부를 README에 적었고, 인증키는 코드·저장소에서 뺐나요?
4. **전처리 공개**: 뺀 행·바꾼 값·결합 규칙과 그 전후 행 수를 표로 남겼나요?

<small>포트폴리오 방향 원칙은 데땃쥐(@daily.gg.zip)의 「포트폴리오 데이터 총정리.zip」을 요약·재구성했어요.</small>
"""
BOX = BOX.replace("<small>", "").replace("</small>", "")
NEW = ["q4-apiportal", "q4-apikosis", "q4-apidatalab", "q4-apisteam", "q4-pfpolicy", "q4-pfinterest", "q4-pfpipe", "q4-scenario"]
chain = []; prev = "q4-pubdata"
for c in NEW: chain.append(f"{c}:{prev}"); prev = c
print(subprocess.run([sys.executable, "code/assemble.py", "q4", *chain], capture_output=True, text=True).stdout[-300:])
BOXED4 = ["q4-pubdata", "q4-realloan", "q4-realmacro", "q4-realpanel", "q4-apiportal", "q4-apikosis", "q4-apidatalab", "q4-apisteam", "q4-pfpolicy", "q4-pfinterest", "q4-pfpipe"]
q4 = json.load(open("site/book/q4.json", encoding="utf-8"))
for c in BOXED4:
    if "### 포폴 체크" not in q4[c]["body"]: q4[c]["body"] = q4[c]["body"].rstrip("\n") + "\n" + BOX
json.dump(q4, open("site/book/q4.json", "w", encoding="utf-8"), ensure_ascii=False)
q6 = json.load(open("site/book/q6.json", encoding="utf-8"))
for c in ["q6-choosecase"]:
    if "### 포폴 체크" not in q6[c]["body"]: q6[c]["body"] = q6[c]["body"].rstrip("\n") + "\n" + BOX
json.dump(q6, open("site/book/q6.json", "w", encoding="utf-8"), ensure_ascii=False)
print("q4", len(q4), list(q4).index("q4-scenario"))
# ── index.html
p = "site/index.html"; s = open(p, encoding="utf-8").read()
RAW = v80_api.RAW + v80_pf.RAW
if '"q4-apiportal", "q4"' not in s:
    anchor = 'RAW.push(...[["q4-tsfm"'
    assert s.count(anchor) == 1
    s = s.replace(anchor, "RAW.push(...%s);\n%s" % (json.dumps(RAW, ensure_ascii=False), anchor))
    a = 'const MUST = new Set(["q1-frame", '
    assert s.count(a) == 1
    s = s.replace(a, 'const MUST = new Set(["q4-apiportal", "q4-apidatalab", "q4-pfpolicy", "q4-scenario", "q1-frame", ')
# 시나리오 문항: 내 답 칸 (이 기기에만 저장)
old = '''            richMd(e.q),
            h("div", { class: "row" },
              h("button", { class: "btn quiet", type: "button", onclick: ev => { ans.hidden = !ans.hidden;'''
new = '''            richMd(e.q),
            e.kind === "시나리오" ? (() => { const key = c.id + "#" + k; const ta = h("textarea", { class: "memo-ta", rows: 5, maxlength: 4000, placeholder: "내 답: 목표 → 가설 → 데이터 → 분석 → 제안 → 위험 순서로 먼저 써 보고, 그다음 풀이를 펼쳐요. (이 기기에만 저장돼요)", "aria-label": "내 답", oninput: ev => { state.book.myans = state.book.myans || {}; state.book.myans[key] = ev.target.value; save(); } }); ta.value = (state.book.myans || {})[key] || ""; return ta; })() : null,
            h("div", { class: "row" },
              h("button", { class: "btn quiet", type: "button", onclick: ev => { ans.hidden = !ans.hidden;'''
if 'e.kind === "시나리오"' not in s:
    assert s.count(old) == 1, s.count(old); s = s.replace(old, new)
t_old = "- Q5: NumPy로 만든 합성 데이터"
t_new = "- Q4 추가: K4 데이터랩 흉내(datalab_search: 요청마다 최댓값 100, 묶음 5개, 기준 키워드 환산), K5 Steam 수집 로그(make_steam_log: 429·500 실패, 수집기 중단 구간), K3 거시(ECOS 형식, 기준금리만 실제 경로 근사). API 수집 4절·포폴 트랙 3절·시나리오 면접 12문항의 실제 호출 코드는 문서 기준(실행 검증 못 함)이라 사용 전 공식 문서 확인을 안내\n- Q5: NumPy로 만든 합성 데이터"
if "- Q4 추가: K4" not in s:
    assert s.count(t_old) == 1; s = s.replace(t_old, t_new)
open(p, "w", encoding="utf-8").write(s); print("index ok")
