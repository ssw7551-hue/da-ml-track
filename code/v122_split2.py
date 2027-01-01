"""v122 긴 글 나누기 2단계: 10분이 넘는 선택 글 32개도 '개념' 편과 '직접 해 보기' 편으로 나눈다.
v121_split.py 다음에 실행한다. 나누는 방법·기록 저장 방식은 1단계와 같고, 여기서는 나눌 글을 더하고(SPLIT, MINS),
나누면서 가리키는 곳이 어긋난 말만 book/*.json에서 고친다. 준비 코드를 가운데 편에도 둘 수 있게 preAt을 더했다."""
import os, re, json
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = f"{R}/site/index.html"
s = open(P, encoding="utf-8").read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)

STAGE, HEAD = 2, "### 데이터 분석에서는 이렇게 써요"
# 주제: 2편부터의 한 줄 소개
G = {
 "q1-bigdata": "K카드 거래를 월별로 나눠 저장해 필요한 달만 읽고, 빠른 집계가 얼마나 틀리는지 숫자로 읽어요.",
 "q3-poisson": "업종별 보증 사고 건수를 보증 건수까지 넣어 비교하고, 구간이 너무 좁게 나오는 함정을 봐요.",
 "q3-influence": "아주 늦게 처리된 민원 몇 건이 만족도 회귀를 흔드는지 보고, 영향점 표를 읽어요.",
 "q4-psm": "할부로 결제한 거래가 정말 더 큰지 비슷한 거래끼리 비교하고, 균형표부터 읽어요.",
 "q4-uplift": "캐시백 쿠폰을 누구에게 줄지 골라 보고, 쿠폰 때문에 바뀐 만큼만 세는 표를 읽어요.",
 "q3-surv": "카드를 받고 첫 결제까지 걸리는 시간을 채널별로 보고, 생존 곡선 요약표를 읽어요.",
 "q4-pfpolicy": "현실처럼 흔들리는 데이터에서 같은 효과를 다시 재 보고, 제안 문장과 README까지 마무리해요.",
 "q4-vintage": "보증을 시작한 분기마다 사고가 얼마나 쌓이는지 같은 나이로 견주고, 전이 행렬을 읽어요.",
 "q4-arima": "주간 승인 건수로 4주 뒤를 예측해 보고, 단위근 검정과 ARIMA 요약표를 읽어요.",
 "q4-panel": "민원이 늦으면 만족도가 낮은지 시도마다 다른 성향을 빼고 확인하고, 패널 요약표를 읽어요.",
 "q4-realloan": "배운 순서를 보증 사고에 그대로 써 보고, 통제 변수에 따라 바뀌는 계수를 읽어요.",
 "q4-realmacro": "아무 관계 없는 두 계열이 닮아 보이는 함정을 만들어 보고, 무너진 예측을 읽어요.",
 "q4-realpanel": "정책을 쓴 시도가 4곳뿐일 때 표준오차가 얼마나 달라지는지 보고, 작은 패널의 함정을 읽어요.",
 "q4-readcap": "숫자를 코드에서 문장으로 바로 채워 넣고, 세 시나리오에 숨은 함정을 맞춰 봐요.",
 "q4-ifrs9": "가상 대출 장부로 등급별 예상 손실을 계산하고, 경기가 나빠지면 얼마나 더 쌓아야 하는지 읽어요.",
 "q4-supervise": "연체는 그대로인데 연체율이 움직이는 이유를 확인하고, 다섯 지표를 차례로 읽어요.",
 "q6-pca": "카드 고객의 특성 11개를 몇 개 축으로 줄일 수 있는지 보고, 축에 이름을 붙여요.",
 "q6-calib": "모형이 낸 사고 확률을 그대로 믿어도 되는지 확인하고, 어긋난 확률을 고쳐요.",
 "q6-recsys": "고객이 다음에 처음 쓸 업종을 추천해 보고, 인기순보다 정말 나은지 표로 확인해요.",
 "q6-aidata": "일부러 심은 함정이 잘 작동하는지 보고, 명세 양식으로 연습 데이터를 한 바퀴 만들어요.",
 "q6-choosecase": "같은 순서로 보증 사고 모형을 겨루게 하고, 실데이터 결과로 최종 선택까지 읽어요.",
 "q7-micro": "손으로 구한 기울기가 PyTorch와 같은지 보증 사고 모형으로 확인해요.",
 "q7-optim": "같은 신경망을 세 가지 방법으로 학습시켜 속도를 견주고, 손실표를 읽어요.",
 "q7-reg": "사고가 드문 보증 데이터에서 과적합을 막아 보고, 규제 비교표를 읽어요.",
 "q7-cnn": "승인 건수 28일 조각으로 다음 주 급증을 맞혀 보고, 혼동행렬에서 약한 곳을 찾아요.",
 "q7-tsdl": "승인 건수를 예측 구간과 함께 내고, 구간이 약속한 만큼 실제값을 담는지 확인해요.",
 "q7-finxai": ["금리의 변화량을 예측해 기준선과 겨루고, LSTM 안쪽의 신호를 꺼내 설명해요.", "카드 승인 건수에서 가장 강한 기준선을 찾고, 논문의 주장을 우리 결과로 다시 확인해요."],
 "q8-mixed": "시도마다 다른 기본 만족도를 인정하고 처리 지연의 효과를 재고, 요약표를 읽어요.",
 "q8-bayes": "거래가 적은 가맹점의 취소율을 평균 쪽으로 당겨 순위를 안정시키고, 수렴 진단을 읽어요.",
 "q8-monitor": "배포한 보증 사고 모형의 입력과 성능이 달라졌는지 보고, 주간 리포트를 읽어요.",
 "q8-agent": "단계가 길수록 왜 자주 실패하는지 계산하고, 평가와 안전장치까지 챙겨요.",
 "q8-risk": "같은 기준이 연령대마다 다르게 작동하는지 보고, 집단별 성능표를 읽어요.",
}
AT = {"q4-pfpolicy": ["### 현실에 더 가까운 데이터에서는"], "q6-aidata": ["### 5단계:"], "q7-finxai": ["### 3단계:", HEAD], "q8-agent": ["### 단계가 길수록"]}
EX = {"q7-finxai": [[2], [1], [0, 3, 4, 5]], "q8-agent": [[2], [0, 1, 3]]}      # 편마다 푸는 문제. 나머지는 1편에 첫 문제
# 준비 코드: 앞 편 파이썬 코드의 순서(어디까지). preAt은 준비 코드를 두는 편(없으면 마지막 편)
PRE = {"q4-pfpolicy": [[0, "\nfit = smf.ols("]], "q6-aidata": [[2, "\nprint(df.shape)"], [3, "\nm = smf.logit("]], "q7-finxai": [[0, "\nfrom statsmodels.tsa.stattools"], [1, "\nidx = np.arange("]]}
PREAT = {"q7-finxai": 2}
REAL, BASE = ["실데이터 분석", "직접 해 보기"], {                                # 2편 제목 앞부분(없으면 ':' 앞까지)
 "q4-realloan": "주택담보대출 승인과 공정성", "q4-realmacro": "미국 금리와 인플레이션", "q4-realpanel": "기업 투자 패널", "q6-choosecase": "대출 승인 모형 고르기",
 "q4-pfpolicy": "공공 정책 효과", "q4-ifrs9": "IFRS 9 기대신용손실", "q6-calib": "확률 보정", "q7-finxai": "금융 시계열 딥러닝", "q8-bayes": "베이지안 계층 모형", "q7-cnn": "합성곱 신경망"}
NAMES = {**{k: REAL for k in ("q4-realloan", "q4-realmacro", "q4-realpanel", "q6-choosecase")}, "q4-pfpolicy": ["문제와 입증", "확인하고 제안하기"],
 "q4-readcap": ["시나리오 3개", "직접 해 보기"], "q6-aidata": ["명세와 검증", "함정 확인하기"], "q7-micro": ["엔진 만들기", "보증 데이터에 써 보기"],
 "q7-finxai": ["금리 데이터와 기준선", "변화량과 내부 신호", "직접 해 보기"], "q8-agent": ["도구 쓰는 에이전트", "신뢰도와 안전"]}
TAIL = {"q4-pfpolicy": ["확인하고 제안하기"], "q6-aidata": ["함정 확인하기"], "q7-micro": ["보증 데이터에 써 보기"], "q7-finxai": ["변화량과 내부 신호", "직접 해 보기"], "q8-agent": ["신뢰도와 안전"]}

# ── 가리키는 곳이 어긋난 말만 고친다: (글, 칸, 지금 글, 고친 글). 칸이 숫자면 그 번호 문제, (번호, "a")면 풀이 ──
WORDS = [
 ("q4-supervise", "body", "IFRS 9 ECL(앞 절)", "IFRS 9 ECL('IFRS 9 기대신용손실' 글)"),
 ("q7-micro", "body", "같은 일을 해요(다음 절).", "같은 일을 해요('PyTorch 텐서와 autograd' 글)."),
 ("q8-agent", "body", "앞 절의 LLM 분류 파이프라인은", "'LLM 활용 기초' 글의 LLM 분류 파이프라인은"),
 ("q8-agent", "body", "채점은 앞 절의 방법(", "채점은 'LLM 시스템 평가' 글의 방법("),
 ("q8-mixed", "body", "다음 절 베이지안 부분 풀링의", "'베이지안 계층 모형' 글에 나오는 부분 풀링의"),
 ("q8-agent", "body", "위의 오류 반환이 그 예예요", "1편의 오류 반환이 그 예예요"),
 ("q4-pfpolicy", "body", "위 결과는 지나치게 깨끗해요", "1편의 결과는 지나치게 깨끗해요"),
 ("q4-readcap", "body", "각 시나리오의 '함정'이 무엇인지", "1편 시나리오마다 '함정'이 무엇인지"),
 ("q7-micro", "body", "(본문 `Value`의 `data`)", "(1편 `Value`의 `data`)"),
 ("q7-cnn", "body", "본문 CNN을 세면", "1편의 CNN을 세면"),
 ("q8-mixed", "body", "본문 시뮬레이션의 구조(", "1편 시뮬레이션의 구조("),
 ("q8-bayes", "body", "본문 시뮬레이션 구조를", "1편의 시뮬레이션 구조를"),
 ("q8-risk", "body", "본문의 '동시에 다 만족할 수 없다'를", "1편의 '동시에 다 만족할 수 없다'를"),
 ("q7-mlp", "body", "본문 2층 신경망의", "1편 2층 신경망의"),
 ("q6-choosecase", "practice", "검증 부서는 특히 3단계(", "검증 부서는 특히 1편의 3단계("),
 ("q7-micro", 1, "를 위 엔진으로 계산하면", "를 1편의 엔진으로 계산하면"),
 ("q7-micro", 2, "`Value`에 뺄셈", "1편의 `Value`에 뺄셈"),
 ("q7-micro", 5, "본문 `Value`에", "1편의 `Value`에"),
 ("q7-micro", (5, "a"), "본문 `Value`에도", "1편의 `Value`에도"),
 ("q7-cnn", 5, "본문 CNN의", "1편 CNN의"),
 ("q8-mixed", (4, "a"), "(본문 시뮬레이션에서는 거짓 양성이 58%)", "(심화 보기의 시뮬레이션에서는 거짓 양성이 58%)"),
 ("q8-mixed", 5, "본문 시뮬레이션에서", "1편 시뮬레이션에서"),
 ("q8-mixed", (5, "a"), "# 본문 예제가 쓴", "# 1편 예제가 쓴"),
 ("q6-aidata", 1, "4단계에서 ", "1편의 4단계에서 "),
 ("q6-aidata", 3, "4단계 회수 검증을", "1편의 4단계 회수 검증을"),
 ("q6-choosecase", 1, "3단계에서 ", "1편의 3단계에서 "),
 ("q6-choosecase", 2, "5단계에서 ", "1편의 5단계에서 "),
 ("q6-choosecase", 4, "1단계 출력으로", "1편의 1단계 출력으로"),
 ("q6-choosecase", 5, "2단계 A 표로", "1편의 2단계 A 표로"),
 ("q7-finxai", 5, "3단계의 LSTM과", "2편 3단계의 LSTM과"),
 ("q7-finxai", (5, "a"), "# 3단계 반복문 안", "# 2편 3단계 반복문 안"),
 ("q4-readcap", 1, "시나리오 2의 출력으로", "1편 시나리오 2의 출력으로"),
 ("q4-readcap", 2, "시나리오 3의", "1편 시나리오 3의"),
 ("q4-readcap", 5, "시나리오 1에서", "1편 시나리오 1에서"),
 ("q4-ifrs9", 1, "이 절의 구조로", "1편의 계산 구조로"),
 ("q4-ifrs9", 4, "loans에서", "1편의 loans에서"),
 ("q4-supervise", 4, "book에서", "1편의 book에서"),
 ("q4-vintage", 2, "loans에 실행 월", "1편의 loans에 실행 월"),
 ("q4-arima", 2, "rate 시계열로", "1편의 rate 시계열로"),
 ("q4-panel", 2, "df(지역, 연도 인덱스)로", "1편의 df(지역, 연도 인덱스)로"),
 ("q4-realloan", 2, "(ctrl의 오른쪽 변수들)", "(1편 ctrl의 오른쪽 변수들)"),
 ("q4-realmacro", 2, "y.tbilrate를", "1편의 y.tbilrate를"),
 ("q4-realpanel", 2, "그룬펠드 자료에서", "1편의 그룬펠드 자료에서"),
 # 1단계에서 나눈 글에 남아 있던 같은 종류의 말
 ("q4-discrim", 2, "ks_table 결과 t로", "1편의 ks_table 결과 t로"),
 ("q6-choose", 1, "4단계 학습 곡선에서", "2편의 4단계 학습 곡선에서"),
 ("q6-choose", 2, "말을 3단계 결과로", "말을 2편의 3단계 결과로"),
 ("q6-choose", 5, "3단계 res 표에서", "2편의 3단계 res 표에서"),
 ("q6-choose", 4, "5단계에서 ", "심화 보기의 5단계에서 "),
]
BOOKS = {q: json.load(open(f"{R}/site/book/q{q}.json", encoding="utf-8")) for q in range(1, 9)}
ALL = {k: v for b in BOOKS.values() for k, v in b.items()}
for k, f, a, b in WORDS:
    box, key = (ALL[k], f) if isinstance(f, str) else (ALL[k]["exercises"][f], "q") if isinstance(f, int) else (ALL[k]["exercises"][f[0]], f[1])
    if b in box[key]: continue                                       # 이미 고친 파일에 다시 돌려도 같다
    assert box[key].count(a) == 1, (k, f, a, box[key].count(a)); box[key] = box[key].replace(a, b)

def cut(k):
    """본문을 편마다 나눈다. 화면의 partBody와 같은 규칙"""
    at, out, i = AT.get(k, [HEAD]), [""], 0
    for p in re.split(r"(?m)^(?=### )", ALL[k]["body"]):
        if p.startswith("### 더 깊이"): continue
        if i < len(at) and p.startswith(at[i]): i += 1; out.append("")
        out[-1] += p
    assert i == len(at), (k, i); return out
def mins(body, extra):
    bl = re.findall(r"(?ms)^```([^\n]*)\n(.*?)^```", body); code = sum(len(c) for l, c in bl if l != "walk"); walk = sum(len(c) for l, c in bl if l == "walk")
    return (len(re.sub(r"(?ms)^```.*?^```", "", body) + extra) + walk) / 500 + code / 1500
TITLES = {a: t for a, t in re.findall(r'\["(q\d-[a-z0-9]+)",\s*"q\d",\s*\d+,\s*"[a-z]+",\s*"((?:[^"\\]|\\.)*)"', s)}
SPLIT, M = json.loads(re.search(r"SPLIT = (\{.*?\});\n", s).group(1)), json.loads(re.search(r"const MINS = (\{.*?\});\n", s).group(1))
assert len(SPLIT) == 31 and not set(SPLIT) & set(G)
for k, g in G.items():
    v, parts, n = ALL[k], cut(k), len(ALL[k]["exercises"]); ex = EX.get(k, [[0], list(range(1, n))]); g = g if isinstance(g, list) else [g]
    assert M[k] > 10 and sorted(sum(ex, [])) == list(range(n)) and len(ex) == len(parts) == len(g) + 1 and len(ex[-1]) >= 3, k
    for j, b in enumerate(parts):
        t = mins(b, ((v.get("easy") or "") + "".join(v.get("use") or []) if j == 0 else "") + ((v.get("practice") or "") + (v.get("pitfalls") or "") if j == len(parts) - 1 else ""))
        M[k if j == 0 else f"{k}-{j + 1}"] = max(3, round(t)); assert t < 10.5, (k, j, t)
    base = BASE.get(k) or TITLES[k].split(":")[0]
    o = {"v": STAGE, "ex": ex, "t": [f"{base}: {x}" for x in TAIL.get(k, ["직접 해 보기"])], "g": g}
    for key, d in (("at", AT), ("pre", PRE), ("preAt", PREAT), ("names", NAMES)):
        if k in d: o[key] = d[k]
    SPLIT[k] = o
assert len(SPLIT) == 63 and max(M.values()) <= 10, [k for k in M if M[k] > 10]
for q, b in BOOKS.items():
    f = f"{R}/site/book/q{q}.json"; old = open(f, encoding="utf-8").read(); new = json.dumps(b, ensure_ascii=False)
    if new != old: open(f, "w", encoding="utf-8").write(new)

dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
s, n = re.subn(r"const SPLIT_V = 1, SPLIT = \{.*?\};\n", lambda m: f"const SPLIT_V = {STAGE}, SPLIT = {dump(SPLIT)};\n", s); assert n == 1
s, n = re.subn(r"const MINS = \{.*?\};\n", lambda m: f"const MINS = {dump(M)};\n", s); assert n == 1
sub("pre 준비 코드, names 편 이름", "pre 준비 코드, preAt 준비 코드를 두는 편(없으면 마지막), names 편 이름")
# ── 준비 코드를 가운데 편에도 둔다 ──
sub("SP && SP.pre && last ? prepFold(T.id, B) : null,", "SP && SP.pre && part === (SP.preAt || SP.ex.length) ? prepFold(T.id, B) : null,")
sub("`${PARTS[id].length - 1}편에서 만든 표와 함수예요.", "`${(SPLIT[id].preAt || PARTS[id].length) - 1}편에서 만든 표와 함수예요.")
sub('${SP.pre ? "맨 위 \'준비 코드\'로"', '${SP.pre && !SP.preAt ? "맨 위 \'준비 코드\'로"')
# ── 선택 글도 1편 다음은 2편이다 (필수만 따라가던 '다음 글'·'이전 글'·홈의 이어서 읽기) ──
sub("prev = BOOK_SECS.slice(0, i).filter(isMust).pop(), next = BOOK_SECS.slice(i + 1).find(isMust);", "sib = PARTS[T.id] || [], prev = sib[part - 2] || BOOK_SECS.slice(0, i).filter(isMust).pop(), next = sib[part] || BOOK_SECS.slice(i + 1).find(isMust);")
sub("  return from >= 0 && !state.book.read[last.id] ? [last, ...later] : later;\n", """  const now = from < 0 ? null : !state.book.read[last.id] ? last : (PARTS[topicOf(last.id)] || []).find(p => (p.part || 1) > (last.part || 1) && !state.book.read[p.id]);   // 읽던 글의 남은 편
  return now ? [now, ...later.filter(c => c !== now)] : later;
""")
sub(".pnav button { display: grid; gap: 2px;", ".pnav button { display: grid; align-content: start; gap: 2px;")   # 편 이름이 두 줄이어도 옆 단추와 높이가 맞게
open(P, "w", encoding="utf-8").write(s)
L = lambda k: [k] + [f"{k}-{j}" for j in range(2, len(SPLIT[k]["ex"]) + 1)]
print("나눈 주제", len(SPLIT), "| 전체 글", 177 - 63 + sum(len(L(k)) for k in SPLIT), "| 가장 긴 편", max(M[i] for k in SPLIT for i in L(k)), "분 | 10분 넘는 글", sum(v > 10 for v in M.values()))
