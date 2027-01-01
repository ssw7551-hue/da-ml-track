"""v121 긴 글 나누기 1단계: 10분이 넘는 필수 글 31개를 '개념' 편과 '직접 해 보기' 편으로 나눈다.
v120_xlearn.py 다음에 실행한다. 본문·코드·문제는 book/*.json에 한 덩어리로 두고, 화면이 소제목 자리에서만 잘라 보여 준다.
답·채점·예상·복습·튜터 대화는 주제(원래 id)에 그대로 저장하고, 읽음과 메모만 편마다 따로 둔다.
book/*.json은 나누면서 가리키는 곳이 어긋난 말('앞 절', '맨 위 그림')만 고친다."""
import os, re, json
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = f"{R}/site/index.html"
s = open(P, encoding="utf-8").read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)

# ── 나누는 기준 ──
STAGE, HEAD = 1, "### 데이터 분석에서는 이렇게 써요"
# 주제: 2편을 소개하는 한 줄
G = {
 "q1-kdata": "공공데이터포털, 한국은행, 네이버에서 진짜 데이터를 받는 방법과 쓰기 전에 확인할 것을 정리했어요.",
 "q1-agg": "시도별로 이용 건수, 건단가, 민원 만족도를 한 표에 담아요. 사람이 적은 시도는 걸러요.",
 "q1-center": "\"고객은 한 번에 보통 얼마 쓰나요?\"에 숫자로 답하고, 업종별 요약표 읽는 순서를 익혀요.",
 "q1-dist": "결제 금액에 로그를 씌워 보고, 평균만 봐서는 안 보이던 모양을 찾아요.",
 "q1-outlier": "이상하게 큰 결제 후보를 뽑아 보고, 규칙마다 다른 이상치 목록을 견줘요.",
 "q1-corr": "민원 처리가 늦으면 만족도가 낮은지 확인하고, 상관표 한 장을 제대로 읽어요.",
 "q1-window": "이용액이 전월보다 절반 넘게 줄어든 고객을 찾아요. LAG로는 안 보이는 고객도 챙겨요.",
 "q1-funnel": "기기별 전환율에 95% 구간을 붙이고, 앱과 웹 중 어디를 먼저 고칠지 정해요.",
 "q1-cohort": "크기가 다른 묶음을 공평하게 평균 내고, 코호트 표에 숨은 이상한 신호 세 가지를 찾아요.",
 "q1-simpson": "간편결제 고객이 정말 더 쓰는지 업종으로 나눠 보고, 좋아 보이는 새 화면의 속사정을 찾아요.",
 "q2-ci": "처리기한을 넘긴 민원 비율을 구간으로 답하고, 두 그룹 차이의 구간을 읽어요.",
 "q2-ttest": "결제 화면을 바꾼 실험에서 지출이 늘었는지 보고, 결과에 담긴 숫자를 하나씩 읽어요.",
 "q2-ab": "결제 화면을 바꾼 실험을 분석하고, 결과표를 위에서부터 읽으며 출시할지 정해요.",
 "q3-linreg": "처리가 하루 늦어지면 만족도가 얼마나 떨어지는지 재고, 숫자가 가득한 요약표를 읽어요.",
 "q3-diag": "만족도 회귀를 진단해 보고, 잔차 그림 네 장으로 괜찮은 모양과 위험한 모양을 가려요.",
 "q3-collinear": "닮은 두 변수를 함께 넣으면 무슨 일이 생기는지 보고, 계수표에서 알아보는 법을 익혀요.",
 "q3-logit": "보증 사고 위험을 오즈비로 읽고, 계수가 갑자기 커졌을 때 무엇을 볼지 배워요.",
 "q3-classeval": "위험한 순서로 몇 %만 본다면 사고를 얼마나 잡을지 재고, 혼동행렬을 읽어요.",
 "q3-leak": "일부러 답을 흘려 넣어 보고, 점수가 너무 좋을 때 범인을 찾는 순서를 익혀요.",
 "q3-tree": "보증 사고를 가르는 규칙을 나무로 뽑고, '고객 번호'가 중요하다고 나오는 함정을 봐요.",
 "q3-explain": "보증 사고 모형이 무엇에 기대는지 보고, 한 고객의 점수가 왜 높은지 설명해요.",
 "q4-did": "지역화폐 할인에 숨겨 둔 효과를 찾아보고, 새 상담 창구의 효과를 그림으로 읽어요.",
 "q3-ts": "다음 4주의 승인 건수를 맞혀 보고, 세 번 시험 본 성적표를 읽어요.",
 "q4-cluster": "카드 고객을 몇 묶음으로 나눌지 정하고, 묶음마다 이름을 붙여 설명해요.",
 "q4-score": "WoE를 점수로 바꿔 점수표를 만들고, 보증 사고를 잘 가르는 변수를 줄 세워요.",
 "q4-discrim": "보증 기업의 위험 점수를 만들어 KS와 Gini를 구하고, KS 표와 등급표를 읽어요.",
 "q4-scoremon": "보증 기업의 신용점수 분포가 달라졌는지 보고, 점수표를 다시 맞출지 정해요.",
 "q6-boost": "보증 사고를 맞히면서 나무 수는 검증 자료가 정하게 하고, 학습 기록을 읽어요.",
 "q6-tune": "설정을 무작위로 찾아보고, 1위 설정이 정말 더 나은지 따로 잰 점수로 확인해요.",
 "q6-choose": "조건을 하나씩만 바꾼 자료 7개에서 모형 5개를 겨루게 하고, 자료를 더 모을지 모형을 바꿀지 봐요.",
 "q7-mlp": "은닉층이 2개인 신경망으로 보증 사고를 맞히고, 학습 기록의 세 가지 모양을 가려요.",
}
AT = {"q1-kdata": ["### 진짜 데이터로는 어떻게 바꾸나요?"], "q4-score": ["### 이제 점수로 바꿔요"], "q6-choose": ["### 3단계:", "### 6단계:"]}
FOLD = {"q6-choose": ["### 5단계:", "### 5-2단계:"]}                       # 심화 보기로 옮기는 소제목
EX = {"q1-simpson": [[3], None], "q7-mlp": [[2], None], "q6-choose": [[3], [0], [1, 2, 5, 4]]}   # 편마다 푸는 문제. 나머지는 1편에 첫 문제
PRE = {"q1-window": [[0]], "q1-cohort": [[0], [1]], "q4-score": [[0], [1], [2], [3]], "q6-choose": [[0, "\nKINDS = "]]}   # 준비 코드: 앞 편 파이썬 코드의 순서(어디까지)
CT1 = ["q1-agg", "q1-funnel"]                                        # 코딩테스트 SQL에 1편의 표가 필요한 글
NAMES = {"q1-kdata": ["교재 데이터", "진짜 데이터"], "q6-choose": ["후보 고르기", "겨루게 하기", "직접 해 보기"]}
TAIL = {"q1-kdata": ["진짜 데이터로 바꾸기"], "q6-choose": ["같은 조건에서 겨루기", "직접 해 보기"]}
G3 = {"q6-choose": "점수가 비슷할 때 설명할 수 있는 쪽을 고르고, 보증 사고 예측에 지도를 써 봐요."}

# ── 가리키는 곳이 어긋난 말만 고친다: (글, 칸, 지금 글, 고친 글) ──
WORDS = [
 ("q2-sampling", "practice", "부트스트랩(다음 절)으로", "부트스트랩(뒤에서 배워요)으로"),
 ("q3-diag", "body", "앞 절에서 만든 만족도 회귀를", "'선형회귀와 계수 해석' 글에서 만든 만족도 회귀를"),
 ("q3-diag", "body", "민원 자료를 앞 절과 똑같이", "민원 자료를 '선형회귀와 계수 해석' 글과 똑같이"),
 ("q4-score", "body", "2024년 대출은 다음 절에서 시험할 때", "2024년 대출은 '판별력 지표' 글에서 시험할 때"),
 ("q4-vintage", "body", "앞 절과 같은 가상 대출", "앞 절들과 같은 가상 대출"),
 ("q4-scoremon", "body", "앞 절과 같은 가상 대출", "'신용평가 스코어카드' 글과 같은 가상 대출"),
 ("q6-aidata", "body", "(다음 절의 실데이터 케이스)", "('실데이터 케이스' 글)"),
 ("q6-choose", "body", "[실험] 다음 절 실데이터 케이스", "[실험] '실데이터 케이스' 글"),
 ("q6-choose", "body", "맨 위 그림을 만든 실험이에요", "1편 맨 위 그림을 만든 실험이에요"),
 ("q6-choose", "body", "— 특징을 잘 만든 부스팅이 0.885로", "— 심화 보기의 5단계를 보면 특징을 잘 만든 부스팅이 0.885로"),
 ("q3-tree", "body", "맨 위 그림을 만든 코드예요", "1편 맨 위 그림을 만든 코드예요"),
 ("q4-cluster", "body", "맨 위 그림이 이 결과예요", "1편 맨 위 그림이 이 결과예요"),
 ("q4-score", "body", "맨 위 그림이 이 결과예요", "1편 맨 위 그림이 이 결과예요"),
 ("q6-boost", "body", "맨 위 그림의 기록이에요", "1편 맨 위 그림의 기록이에요"),
 ("q2-ab", 1, "위 `assign` 함수로", "1편의 `assign` 함수로"),
 ("q4-discrim", 6, "이 절의 개발 기간 등급표에서", "1편의 개발 기간 등급표에서"),
]
BOOKS = {q: json.load(open(f"{R}/site/book/q{q}.json", encoding="utf-8")) for q in range(1, 9)}
ALL = {k: v for b in BOOKS.values() for k, v in b.items()}
for k, f, a, b in WORDS:
    box, key = (ALL[k]["exercises"][f], "q") if isinstance(f, int) else (ALL[k], f)
    if b in box[key]: continue                                       # 이미 고친 파일에 다시 돌려도 같다
    assert box[key].count(a) == 1, (k, a, box[key].count(a)); box[key] = box[key].replace(a, b)

def cut(k):
    """본문을 편마다 나눈다. 화면의 partBody와 같은 규칙"""
    at, out, deep, i = AT.get(k, [HEAD]), [""], "", 0
    for p in re.split(r"(?m)^(?=### )", ALL[k]["body"]):
        if p.startswith("### 더 깊이"): deep += p; continue
        f = [x for x in FOLD.get(k, []) if p.startswith(x)]
        if f: deep += "### 더 깊이: " + p[4:]; continue
        if i < len(at) and p.startswith(at[i]): i += 1; out.append("")
        out[-1] += p
    assert i == len(at), (k, i); return out, deep
def mins(body, extra):
    bl = re.findall(r"(?ms)^```([^\n]*)\n(.*?)^```", body); code = sum(len(c) for l, c in bl if l != "walk"); walk = sum(len(c) for l, c in bl if l == "walk")
    return (len(re.sub(r"(?ms)^```.*?^```", "", body) + extra) + walk) / 500 + code / 1500
TITLES = {a: t for a, t in re.findall(r'\["(q\d-[a-z0-9]+)",\s*"q\d",\s*\d+,\s*"[a-z]+",\s*"((?:[^"\\]|\\.)*)"', s)}
SPLIT, M = {}, json.loads(re.search(r"const MINS = (\{.*?\});\n", s).group(1))
for k, g in G.items():
    v, (parts, deep), n = ALL[k], cut(k), len(ALL[k]["exercises"])
    ex = EX.get(k, [[0], None]); ex = [e if e is not None else [i for i in range(n) if i not in sum([x for x in ex if x], [])] for e in ex]
    assert sorted(sum(ex, [])) == list(range(n)) and len(ex) == len(parts) and len(ex[-1]) >= 3, k
    for j, b in enumerate(parts):
        t = mins(b, ((v.get("easy") or "") + "".join(v.get("use") or []) if j == 0 else "") + ((v.get("practice") or "") + (v.get("pitfalls") or "") if j == len(parts) - 1 else ""))
        M[k if j == 0 else f"{k}-{j + 1}"] = max(3, round(t)); assert t < 10.5, (k, j, t)
    base = TITLES[k].split(":")[0] if ":" in TITLES[k] else TITLES[k]
    o = {"v": STAGE, "ex": ex, "t": [f"{base}: {x}" for x in TAIL.get(k, ["직접 해 보기"])], "g": [g] + ([G3[k]] if k in G3 else [])}
    for key, d in (("at", AT), ("fold", FOLD), ("pre", PRE), ("names", NAMES)):
        if k in d: o[key] = d[k]
    if k in CT1: o["ct1"] = 1
    SPLIT[k] = o
assert len(SPLIT) == 31 and max(M[k] for k in SPLIT) <= 10
for q, b in BOOKS.items():
    f = f"{R}/site/book/q{q}.json"; old = open(f, encoding="utf-8").read(); new = json.dumps(b, ensure_ascii=False)
    if new != old: open(f, "w", encoding="utf-8").write(new)

# ── 나눈 글의 이름표 ──
sub("const BY_ID = Object.fromEntries(CONCEPTS.map(c => [c.id, c]));", """const BY_ID = Object.fromEntries(CONCEPTS.map(c => [c.id, c]));
// 긴 글은 두세 편으로 나눠 읽는다. 주제(원래 id)가 1편이고, 2편부터는 '주제-2'처럼 따로 둔다.
// v 나눈 차례, ex 편마다 푸는 문제, t·g 2편부터의 제목과 한 줄, at 편이 시작하는 소제목, fold 심화로 옮긴 소제목, pre 준비 코드, names 편 이름
const SPLIT_V = """ + str(STAGE) + ", SPLIT = " + json.dumps(SPLIT, ensure_ascii=False, separators=(",", ":")) + """;
const PARTS = {};
for (const [id, s] of Object.entries(SPLIT)) PARTS[id] = s.ex.map((_, k) => k ? (BY_ID[`${id}-${k + 1}`] = { ...BY_ID[id], id: `${id}-${k + 1}`, of: id, part: k + 1, title: s.t[k - 1], gist: s.g[k - 1] }) : BY_ID[id]);
const topicOf = id => (BY_ID[id] && BY_ID[id].of) || id;                    // 편 → 주제
const partIds = id => (PARTS[topicOf(id)] || [{ id }]).map(p => p.id);      // 주제 → 편들
// 예전에 읽은 글은 나뉜 편도 모두 읽은 것으로 옮긴다. 차례마다 한 번만
function splitRead(read) {
  const was = +read["~split"] || 0;
  if (was < SPLIT_V) for (const [id, s] of Object.entries(SPLIT)) if (s.v > was && read[id]) for (const p of partIds(id)) read[p] = read[p] || read[id];
  read["~split"] = Math.max(was, SPLIT_V); return read;
}
// 본문을 편마다 나눈다. 글자는 그대로 두고 소제목 자리에서만 자르고, 심화는 마지막 편에 모은다
function partBody(id, body) {
  const s = SPLIT[id], at = s.at || ["### 데이터 분석에서는 이렇게 써요"], out = [""]; let deep = "", i = 0;
  for (const p of body.split(/^(?=### )/m)) {
    if (p.startsWith("### 더 깊이")) { deep += p; continue; }
    if ((s.fold || []).some(f => p.startsWith(f))) { deep += "### 더 깊이: " + p.slice(4); continue; }
    if (i < at.length && p.startsWith(at[i])) { i++; out.push(""); }
    out[out.length - 1] += p;
  }
  out[out.length - 1] += deep; return out;
}""")
sub("const isMust = c => MUST.has(c.id);", "const isMust = c => MUST.has(c.of || c.id);")
sub("const BOOK_SECS = CONCEPTS.filter(c => !IS_TASK(c));", "const BOOK_SECS = CONCEPTS.filter(c => !IS_TASK(c)).flatMap(c => PARTS[c.id] || [c]);")
s = re.sub(r"const MINS = \{.*?\};\n", lambda m: "const MINS = " + json.dumps(M, separators=(",", ":")) + ";\n", s, count=1)

# ── 기록 ──
sub("book: { read: {}, notes: {}", 'book: { read: { "~split": SPLIT_V }, notes: {}')
sub("? { read: { ...(s.book.read || {}) },", "? { read: splitRead({ ...(s.book.read || {}) }),")
sub("if (s === 0 || (s === 1 && !state.book.read[id])) delete state.reviews[id];", "if (s === 0 || (s === 1 && !anyRead(id))) delete state.reviews[id];")
sub("""// 완료 = 다 읽었어요 + 앞의 세 문제
const firstDone = id => [0, 1, 2].every(k => k in resOf(id));""", """// 편과 문제: exIdx 이 글에서 푸는 문제, exNo 화면에 보이는 번호, exPart 그 문제가 있는 글
const exAll = (id, n) => SPLIT[id] ? SPLIT[id].ex.flat() : [...Array(n).keys()];
const exIdx = (c, n) => !c.x && SPLIT[c.of || c.id] ? SPLIT[c.of || c.id].ex[(c.part || 1) - 1] : [...Array(n).keys()];
const exPart = (id, k) => SPLIT[id] ? PARTS[id][SPLIT[id].ex.findIndex(e => e.includes(k))] : BY_ID[id];
const exNo = (id, k) => { const c = exPart(id, k); return `${secNo(c)}-${exIdx(c, k + 1).indexOf(k) + 1}`; };
const anyRead = id => partIds(id).some(p => shelf(id).read[p]), allRead = id => partIds(id).every(p => shelf(id).read[p]);
// 완료 = 모든 편을 다 읽었어요 + (마지막 편의) 앞의 세 문제
const first3 = id => SPLIT[id] ? SPLIT[id].ex[SPLIT[id].ex.length - 1].slice(0, 3) : [0, 1, 2];
const firstDone = id => first3(id).every(k => k in resOf(id));""")
sub("if (!XBY[id] && state.book.read[id] && statusOf(id) !== 2 && firstDone(id)) setStatus(id, 2);", "if (!XBY[id] && allRead(id) && statusOf(id) !== 2 && firstDone(id)) setStatus(id, 2);")
sub("""  bookMark(id, on);
  if (on) {
    if (statusOf(id) === 0) setStatus(id, 1);
    if (!state.reviews[id]) { state.reviews[id] = { step: 0, due: dayAfter(1) }; save(); }
    settle(id);
  } else if (statusOf(id) !== 2 && state.reviews[id] && !state.reviews[id].step) { delete state.reviews[id]; save(); }""", """  bookMark(id, on);
  const t = topicOf(id);   // 읽음은 편마다, 진도와 복습은 주제마다
  if (on) {
    if (statusOf(t) === 0) setStatus(t, 1);
    if (!state.reviews[t]) { state.reviews[t] = { step: 0, due: dayAfter(1) }; save(); }
    settle(t);
  } else if (!anyRead(t) && statusOf(t) !== 2 && state.reviews[t] && !state.reviews[t].step) { delete state.reviews[t]; save(); }""")
sub("""  const r = revs(id)[id], done = doneOf(id);
  return !shelf(id).read[id] ? "누르면 내일부터 복습에 나와요. 문제는 건너뛰어도 괜찮아요.\"""", """  const t = topicOf(id), P = partIds(id), r = revs(t)[t], done = doneOf(t), left = P.map((p, k) => shelf(t).read[p] ? "" : `${k + 1}편`).filter(Boolean);
  const todo = P.length < 2 ? ` ${XBY[id] ? "" : "앞의 "}세 문제를 풀면 '완료'로 바뀌어요.`
    : `${left.length ? ` ${left.join(", ")}도 읽고` : ""} ${id === P[P.length - 1] || left.includes(P.length + "편") ? "앞의" : P.length + "편의 앞"} 세 문제를 풀면 '완료'로 바뀌어요.`;
  return !shelf(t).read[id] ? (r ? "누르면 이 글의 문제도 복습에 나와요. 문제는 건너뛰어도 괜찮아요." : "누르면 내일부터 복습에 나와요. 문제는 건너뛰어도 괜찮아요.")""")
sub("""(done ? "" : ` ${XBY[id] ? "" : "앞의 "}세 문제를 풀면 '완료'로 바뀌어요.`);""", """(done ? "" : todo);""")

# ── 문제 상자: 이 글에서 푸는 문제만 보인다 ──
sub("const id = c.id, S = shelf(id), name = c.x ?", "const id = c.x ? c.id : topicOf(c.id), idx = exIdx(c, B.exercises.length), F = first3(id), one = idx.length < 3, S = shelf(id), name = c.x ?")
sub('const other = B.exercises.length > 3 ? "복습에서는', 'const other = idx.length > 3 ? "복습에서는')
sub('if (!firstDone(id) || id in S.guess) box.append(h("b", null, `${B.exercises.length > 3 ? "앞의 " : ""}세 문제', 'if (!one && (!firstDone(id) || id in S.guess)) box.append(h("b", null, `${idx.length > 3 ? "앞의 " : ""}세 문제')
sub("n = [0, 1, 2].filter(k => r[k] === 1).length, started = [0, 1, 2].some(k => k in r);", "n = F.filter(k => r[k] === 1).length, started = F.some(k => k in r);")
sub('const t = (S.ex[id] || []).length; cnt.textContent = t ? `${t}개 풀었어요` : "";\n    out.hidden = !firstDone(id);', 'const t = (S.ex[id] || []).filter(k => idx.includes(k)).length; cnt.textContent = one ? (t ? "풀었어요" : "한 문제만 풀고 가요") : t ? `${t}개 풀었어요` : "";\n    out.hidden = one || !firstDone(id);')
sub("""  const cards = B.exercises.map((e, k) => {
    const sc = e.kind""", """  const cards = idx.map(k => {
    const e = B.exercises[k], sc = e.kind""")
sub("return askCard({ id, k, e, no: c.x ? `문제 ${k + 1}` : `${secNo(c)}-${k + 1}`, get:", "return askCard({ id, k, e, no: c.x ? `문제 ${k + 1}` : exNo(id, k), get:")
sub("const rest = [...old].some(k => k > 2) ? [] : cards.slice(3);", "const rest = [...old].some(k => idx.indexOf(k) > 2) ? [] : cards.slice(3);")

# ── 튜터: 대화는 주제마다 하나, 번호는 화면과 같게 ──
sub("function openTutor(id) { tutorConcept = id;", "function openTutor(id) { id = topicOf(id); tutorConcept = id;")
sub("  const ex = (B.exercises || []).map((e, k) => {\n    const a = mine[k]", "  const ps = PARTS[c.id], ex = exAll(c.id, (B.exercises || []).length).map(k => {\n    const e = B.exercises[k], a = mine[k]")
sub("return `${no}-${k + 1} [${e.kind || \"문제\"}]", "return `${exNo(c.id, k)} [${e.kind || \"문제\"}]")
sub("학습자는 이 절의 본문을 읽었다. 본문을 그대로 반복하지 않는다.\\n", "${ps ? `이 주제는 글 ${ps.length}편으로 나뉜다: ${ps.map(p => `${secNo(p)} ${p.title}(${state.book.read[p.id] ? \"읽음\" : \"아직 안 읽음\"})`).join(\", \")}.` : \"학습자는 이 절의 본문을 읽었다.\"} 본문을 그대로 반복하지 않는다.\\n")
sub("L = [...Array(15).keys()], k = L.find(x => r[x] === 0); return `연습 문제 ${secNo(c)}-${(k === undefined ? L.find(x => !(x in r)) : k) + 1}`; };", "L = exAll(c.id, BOOK[c.id] && BOOK[c.id].exercises ? BOOK[c.id].exercises.length : 15), k = L.find(x => r[x] === 0), n = k === undefined ? L.find(x => !(x in r)) : k; return `연습 문제 ${exNo(c.id, n === undefined ? L[0] : n)}`; };")
sub('IS_TASK(c) ? null : h("button", { class: "btn", onclick: () => openBook(c.id) }, "교재 읽기"),', 'IS_TASK(c) ? null : h("button", { class: "btn", onclick: () => openBook(partIds(c.id).includes(bookId) ? bookId : c.id) }, "교재 읽기"),')

# ── 복습: 읽은 편의 문제만 나온다 ──
sub("""  const R = resOf(id), L = [...Array(n).keys()], old""", """  const R = resOf(id), L = PARTS[id] && anyRead(id) ? PARTS[id].filter(p => state.book.read[p.id]).flatMap(p => exIdx(p)) : exAll(id, n), old""")
sub("return wrong !== undefined ? wrong : fresh !== undefined ? fresh : ((Number.isInteger(r.k) ? r.k : -1) + 1) % n;", "return wrong !== undefined ? wrong : fresh !== undefined ? fresh : L[(L.indexOf(r.k) + 1) % L.length];")
sub("review: true, no: c.x ? `문제 ${k + 1}` : `${secNo(c)}-${k + 1}`,", "review: true, no: c.x ? `문제 ${k + 1}` : exNo(c.id, k),")
sub('onclick: () => c.x ? openExam(c.id) : openBook(c.id) }, "본문 보기")', 'onclick: () => c.x ? openExam(c.id) : openBook(B && B.exercises ? exPart(c.id, pickEx(c.id, B.exercises.length)).id : c.id) }, "본문 보기")')
sub("[...BOOK_SECS, ...X_SECS].filter(c => shelf(c.id).read[c.id] && !revs(c.id)[c.id])", "[...BOOK_SECS, ...X_SECS].filter(c => !c.of && anyRead(c.id) && !revs(c.id)[c.id])")

# ── 전체 목차와 기록 화면 ──
sub("secs = must.filter(x => !IS_TASK(x));", "secs = BOOK_SECS.filter(x => x.q === qq.id && isMust(x)), flat = l => l.flatMap(x => PARTS[x.id] || [x]);")
sub("...list.map(row)] : []; }),", "...flat(list).map(row)] : []; }),")
sub('open: opt.includes(c) }, h("summary", null, `선택 글 ${opt.length}개`), ...opt.map(row)) : null);', 'open: flat(opt).includes(c) }, h("summary", null, `선택 글 ${flat(opt).length}개`), ...flat(opt).map(row)) : null);')
sub('(bookLoad[x.q] === "ok" && !BOOK[x.id] ? " empty" : "")', '(bookLoad[x.q] === "ok" && !BOOK[topicOf(x.id)] ? " empty" : "")')
sub("`필수 글 60개와 관문 8개,", "`필수 주제 60개와 관문 8개,")

# ── 글 화면 ──
sub("function studyHow(B) {\n  const typ = B.typ || \"\", steps = [[\"먼저 읽어요\", \"무엇을 배우는지 보고 본문을 끝까지 읽어요. '심화 보기'는 건너뛰어도 괜찮아요.\"]];",
    "function studyHow(B, typ, part, last) {\n  const steps = [[\"먼저 읽어요\", (part > 1 ? `${part - 1}편에서 배운 걸 떠올리면서` : \"무엇을 배우는지 보고\") + \" 본문을 끝까지 읽어요.\" + (last ? \" '심화 보기'는 건너뛰어도 괜찮아요.\" : \"\")]];")
sub("""  steps.push(["문제를 풀어요", B.ct ?""", """  steps.push(["문제를 풀어요", !last ? "끝에 문제가 하나 있어요. 내 답을 한 줄 쓰면 풀이가 열려요." : B.ct ?""")
sub('[" SQL은 이 글의 표를 불러온 다음 ",', '[` SQL은 ${SP.pre ? "맨 위 \'준비 코드\'로" : SP.ct1 ? "1편의 첫 코드로" : "이 글의"} 표를 불러온 다음 `,')
sub("function ctSection(c, list) {\n  const done", "function ctSection(c, list) {\n  const SP = SPLIT[c.id] || {}, done")
sub("""// 코딩테스트 연습: 문제와 맞는 결과만 보이고 풀이는 접어 둔다
function studyHow""", """// 나눈 글의 위쪽: 이 주제의 다른 편으로 바로 간다
function partNav(c) {
  const P = PARTS[topicOf(c.id)]; if (!P) return null;
  const names = SPLIT[P[0].id].names || ["개념", "직접 해 보기"];
  return h("nav", { class: "pnav", "aria-label": "이 주제의 글" }, ...P.map((p, k) => h("button", { type: "button", "aria-current": p === c ? "page" : null, onclick: () => { if (p !== c) openBook(p.id); } },
    h("small", null, `${k + 1}편 · ${MINS[p.id]}분${state.book.read[p.id] ? " · 읽음 ✓" : ""}`), h("b", null, names[k]))));
}
// 앞 편에서 만든 표와 함수가 필요한 글은 그 코드를 그대로 접어 둔다
function prepFold(id, B) {
  const py = [...B.body.matchAll(/^```python([^\\n]*)\\n([\\s\\S]*?)^```/gm)].filter(m => !/ (fig|skip)/.test(m[1])).map(m => m[2].trimEnd());
  const text = SPLIT[id].pre.map(([k, to]) => to ? py[k].split(to)[0].trimEnd() : py[k]).join("\\n\\n");
  typOf = new Map([[text, "c"]]); let code; try { code = codeBlock(text, "python"); } finally { typOf = null; }
  return h("details", { class: "fold prep" }, h("summary", null, h("b", null, "준비 코드"), h("small"), h("span", null, `${PARTS[id].length - 1}편에서 만든 표와 함수예요. 새 코랩에서 열었다면 이 코드를 먼저 실행해요`)), h("div", { class: "fold-b" }, code));
}
function studyHow""")
sub("function ctSection(c, list) {", "// 코딩테스트 연습: 문제와 맞는 결과만 보이고 풀이는 접어 둔다\nfunction ctSection(c, list) {")
sub("function typedMd(body, typ, pre) { typOf = typ ? typMap(body, typ, pre) : null;", "function typedMd(body, typ, pre, full) { typOf = typ ? typMap(full || body, typ, pre) : null;")
sub("  const B = BOOK[c.id], read = !!state.book.read[c.id];\n", "  const T = BY_ID[topicOf(c.id)], SP = SPLIT[T.id], part = c.part || 1, last = !SP || part === SP.ex.length;   // T는 주제, c는 지금 읽는 편\n  const B = BOOK[T.id], read = !!state.book.read[c.id];\n")
sub('read ? (statusOf(c.id) === 2 ? " · 완료 ✓" : " · 읽음 ✓") : ""),\n    h("h1", null, c.title), h("p", { class: "sub" }, c.gist));', 'read ? (statusOf(T.id) === 2 && allRead(T.id) ? " · 완료 ✓" : " · 읽음 ✓") : ""),\n    h("h1", null, c.title), h("p", { class: "sub" }, c.gist), partNav(c));')
sub("    const parts = splitDeep(typedMd(B.body, B.typ, B.pre), c.id);\n    body = [\n      studyHow(B),\n      B.use || B.easy ?", """    const text = SP ? partBody(T.id, B.body)[part - 1] : B.body, parts = splitDeep(typedMd(text, B.typ, B.pre, B.body), c.id);
    const typ = !B.typ ? "" : !SP ? B.typ : [...text.matchAll(/^```(\\S*)[^\\n]*\\n([\\s\\S]*?)^```/gm)].map(m => preTyp(B).get(m[2].replace(/\\n$/, "")) || "").join("");
    body = [
      studyHow(B, typ, part, last),
      part === 1 && (B.use || B.easy) ?""")
sub("function typedMd(body, typ, pre, full)", "const preTyp = B => B._typ || (B._typ = typMap(B.body, B.typ, B.pre));\nfunction typedMd(body, typ, pre, full)")
sub("B.goals && B.goals.length ? h(\"details\", { class: \"goals\" }", "part === 1 && B.goals && B.goals.length ? h(\"details\", { class: \"goals\" }")
sub("      parts.main,\n      B.methods && B.methods.length ?", "      SP && SP.pre && last ? prepFold(T.id, B) : null,\n      parts.main,\n      last && B.methods && B.methods.length ?")
sub('      B.practice ? h("section"', '      last && B.practice ? h("section"')
sub('      B.pitfalls ? h("section"', '      last && B.pitfalls ? h("section"')
sub("      B.ct ? ctSection(c, B.ct) : null,\n      h(\"details\", { class: \"fold deepbox\"", "      last && B.ct ? ctSection(T, B.ct) : null,\n      last ? h(\"details\", { class: \"fold deepbox\"")
sub('h("a", { href: m.url, target: "_blank", rel: "noopener noreferrer" }, m.label + " ↗") : m.label)))))),\n    ];', 'h("a", { href: m.url, target: "_blank", rel: "noopener noreferrer" }, m.label + " ↗") : m.label)))))) : null,\n    ];')
sub('h("div", { class: "row" }, h("button", { class: "btn quiet", onclick: () => openConcept(c.id) }, "개념 카드"),', 'h("div", { class: "row" }, h("button", { class: "btn quiet", onclick: () => openConcept(T.id) }, "개념 카드"),')
sub('onclick: () => openTutor(c.id) }, "튜터에게 묻기")));', 'onclick: () => openTutor(T.id) }, "튜터에게 묻기")));')

# ── 모양 ──
sub(".how { background: var(--accent-soft);", """.pnav { display: grid; grid-auto-flow: column; grid-auto-columns: minmax(0, 1fr); gap: 8px; margin-top: 22px; }
.pnav button { display: grid; gap: 2px; justify-items: start; min-height: 60px; padding: 10px 16px; border: 1px solid var(--line); border-radius: 14px; background: none; color: var(--fg); text-align: left; cursor: pointer; word-break: keep-all; }
.pnav button:hover { border-color: var(--accent); }
.pnav small { color: var(--muted); font-size: 0.88rem; }
.pnav b { font-size: 1.05rem; font-weight: 700; letter-spacing: -0.01em; }
.pnav [aria-current] { border-color: var(--accent); background: var(--accent-soft); cursor: default; }
.pnav [aria-current] b { color: var(--accent); }
.prep { border-bottom: 1px solid var(--line); margin-bottom: 36px; }
@media (max-width: 640px) { .pnav { gap: 6px; } .pnav button { padding: 10px 12px; } .pnav b { font-size: 0.98rem; } .pnav small { font-size: 0.82rem; } }
.how { background: var(--accent-soft);""")
open(P, "w", encoding="utf-8").write(s)
print("나눈 주제", len(SPLIT), "| 필수 글", 60 - 31 + sum(len(x["ex"]) for x in SPLIT.values()), "| 전체 글", 177 - 31 + sum(len(x["ex"]) for x in SPLIT.values()), "| 가장 긴 편", max(M[i] for k in SPLIT for i in [k] + [f"{k}-{j}" for j in range(2, len(SPLIT[k]["ex"]) + 1)]), "분")
