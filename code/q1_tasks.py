"""1권 실습 과제 K카드 버전: privacy, review, sqlreview, gate, crit1, crit2, dash.
숫자가 들어가는 설명 문장은 {name} 자리표시로 두고 q1_verify.py가 실행 결과로 채운다."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))


def S(code, ex, lang="python", note="", alt=None):
    d = {"code": code.strip("\n"), "ex": ex, "lang": lang, "note": note}
    if alt:
        d["alt"] = {"lang": alt[0], "code": alt[1].strip("\n")}
    return d


GRADER = '''
import hashlib, json
import numpy as np, pandas as pd
def _canon(v, d):
    if isinstance(v, pd.DataFrame): v = v.values.tolist()
    elif isinstance(v, (pd.Series, np.ndarray)): v = v.tolist()
    if isinstance(v, (list, tuple)): return [_canon(x, d) for x in v]
    if isinstance(v, (bool, np.bool_)): return str(bool(v))
    if isinstance(v, (int, np.integer)): return str(int(v))
    if isinstance(v, (float, np.floating)):
        s = f"{float(v):.{d}f}"; return "0." + "0" * d if s.lstrip("-").strip("0.") == "" else s
    return str(v).strip().upper()
def _h(v, d): return hashlib.sha256(json.dumps(_canon(v, d), ensure_ascii=False).encode()).hexdigest()[:16]
'''
CHECK = '''
def check():
    G, fails = globals(), 0
    for k in H:
        try: ok = G.get(k) is not None and _h(G[k], D[k]) == H[k]
        except Exception: ok = False
        fails += not ok
        print(("PASS " if ok else "FAIL ") + k + ("" if ok else "  ← " + HINT[k]))
    print(f"맞힌 문제 {len(H) - fails} / {len(H)}"); return fails
check()
'''
COMMENT_FORM = '''비평 코멘트 쓰기 (보고서 작성자에게 보내는 형식)

[결함] 무엇이 틀렸나 (한 줄)
[증거] 다시 계산한 숫자 (보고서 숫자와 나란히)
[영향] 결론이 어떻게 바뀌나
[고쳐 쓴 문장] 보고서에 들어갈 문장
[다음 확인] 더 필요한 데이터나 분석
'''
T = {}

# ───────────────────────────────────────────── 개인정보
T["q1-privacy"] = {"lang": "python", "note": "준비: 솔트(비밀 문자열)는 코드에 직접 쓰지 말고 환경변수 PSEUDO_SALT에 넣어 둬요.", "steps": [
    S('''
import os, hmac, hashlib, pandas as pd
SALT = os.environ["PSEUDO_SALT"].encode()
def pseudo(x) -> str:
    return hmac.new(SALT, str(x).encode(), hashlib.sha256).hexdigest()[:16]
''', "식별자를 비밀키를 쓴 해시(HMAC)로 바꾸는 함수예요. 키 없이 그냥 해시만 하면 고객번호 목록만 있어도 같은 해시를 만들어 원래 번호를 되찾을 수 있어요. 그래서 키는 분석 코드와 따로 보관해요."),
    S('''
df = (cards.merge(customers, on="person_id")
      .assign(person_key=lambda d: d.person_id.map(pseudo),
              join_y=lambda d: d.join_date.dt.year,
              issue_month=lambda d: d.issue_date.dt.to_period("M").astype(str))
      [["card_id", "person_key", "sido", "age_band", "gender", "join_y", "issue_month", "product"]])
''', "분석에 필요한 열만 남겨요(최소 수집). 가입일은 연도로 '덜 자세하게' 바꿔요(일반화). 원래 person_id 열은 아예 빼요."),
    S('''
people = df.drop_duplicates("person_key")
k = people.groupby(["sido", "age_band", "gender", "join_y"]).size()
print((k < 5).sum(), "개 조합이 5명 미만")
people = people.assign(region=people.sido.isin(["서울", "경기", "인천"]).map({True: "수도권", False: "비수도권"}))
k2 = people.groupby(["region", "age_band", "gender", "join_y"]).size()
print((k2 < 5).sum(), "개 조합이 5명 미만 (권역으로 일반화한 뒤)")
''', "이름을 지워도 '시도 + 연령대 + 성별 + 가입 연도' 조합이 희귀하면 특정인을 알아낼 수 있어요(재식별). 조합마다 사람 수를 세서 k명 미만인 칸이 얼마나 되는지 확인하는 게 k-익명성 점검이에요. 시도를 권역으로 묶으면 위험 칸이 줄어요."),
    S('''
os.makedirs("out", exist_ok=True)
report = df.groupby(["sido", "issue_month"])["person_key"].nunique()
report = report.mask(report < 5)            # 5명 미만 칸은 가린다
report.to_csv("out/cardholders_by_sido_month.csv")
''', "밖으로 나가는 표에서는 작은 칸을 가려요(소수 셀 억제). 해시로 바꾼 데이터도 법적으로는 '가명정보'라서 여전히 개인정보예요. 접근 권한과 보관 기간을 정해 두는 것까지가 분석가의 일이에요."),
]}

# ───────────────────────────────────────────── 노트북 리뷰
T["q1-review"] = {"lang": "python", "note": "버그가 3개 숨어 있는 노트북이에요. ① 준비 단계로 연습 데이터를 만들고, ② 각 셀의 출력을 예측한 뒤 실행하고, ③ 버그 위치·증거·수정을 적어 고친 결과를 정해진 변수에 담고, ④ 검증 테스트로 확인해요.", "steps": [
    S('''
import os, numpy as np, pandas as pd
DATA = "practice"
os.makedirs(DATA, exist_ok=True)
r = np.random.default_rng(1)
n = 400
ts = pd.Timestamp("2025-06-01") + pd.to_timedelta(r.integers(0, 122 * 24 * 60, n), unit="min")   # 6월 1일 ~ 9월 30일
txns = pd.DataFrame({"txn_id": [f"t{i:04d}" for i in range(n)],
                     "status": np.where(r.random(n) < 0.92, "승인", "취소"),
                     "approved_at": ts})
txns["settled_at"] = txns.approved_at + pd.to_timedelta(r.integers(1, 4, n), unit="D")       # 매입(정산)일
txns.loc[(txns.status == "승인") & (r.random(n) < 0.04), "settled_at"] = pd.NaT                # 매입일 누락
txns.loc[r.choice(n, 6, replace=False), "approved_at"] = pd.Timestamp("2025-08-31 15:30")      # 8월 31일 오후 결제
billing = txns[["txn_id"]].loc[txns.index.repeat(r.choice([1, 1, 1, 2, 3], n))].reset_index(drop=True)   # 할부 회차
billing["bill_amount"] = r.gamma(2, 40000, len(billing)).round(-1)
points = txns[["txn_id"]].loc[txns.index.repeat(r.choice([1, 1, 2, 2, 3], n))].reset_index(drop=True)    # 혜택 적립 내역
points["point"] = r.gamma(2, 300, len(points)).round()
points["benefit_type"] = np.where(r.random(len(points)) < 0.03, None, "생활할인")
txns.to_csv(f"{DATA}/txns.csv", index=False)
billing.to_csv(f"{DATA}/billing.csv", index=False)
points.to_csv(f"{DATA}/points.csv", index=False)
print(len(txns), len(billing), len(points))
''', "카드 데이터의 특징(거래 하나에 청구 회차·적립 내역 여러 줄, 매입일 누락, 월말 오후 결제)을 일부러 넣은 작은 연습 데이터예요. 이 단계는 버그를 '보이게' 만드는 장치예요.", note="준비: 연습 데이터"),
    S('''
import pandas as pd

txns = pd.read_csv(f"{DATA}/txns.csv", parse_dates=["approved_at", "settled_at"])
billing = pd.read_csv(f"{DATA}/billing.csv")
points = pd.read_csv(f"{DATA}/points.csv")
df = txns.merge(billing, on="txn_id").merge(points, on="txn_id")
print(len(txns), len(df))
''', "두 숫자를 먼저 예측해 보세요. 거래 하나에 청구 행이 여럿이고 적립 행도 여럿이면, 두 번 merge한 뒤 거래 하나는 몇 행이 될까요? 그 상태에서 bill_amount를 더하면 무슨 일이 생길까요?"),
    S('''
df = df.dropna()
monthly = (df[df.status == "승인"]
           .groupby(df.approved_at.dt.to_period("M"))["bill_amount"].sum())
print(monthly.tail(3))
''', "dropna()는 어떤 열이 비어 있는 행을 지울까요? df.isna().sum()을 찍었다고 상상해 보세요. 승인인데 매입일이 비어 있는 거래, 혜택 유형이 일부 빈 거래는 어떻게 될까요?"),
    S('''
aug = df[(df.approved_at >= "2025-08-01") & (df.approved_at <= "2025-08-31")]
print("8월 거래 수", aug.txn_id.nunique())
''', "\"2025-08-31\"은 몇 시 몇 분을 뜻할까요? 8월 31일 오후 3시 결제는 이 필터를 통과할까요? 다음 단계는 채점 기준이에요. 버그 3개와 증거를 먼저 적은 뒤 넘어가세요."),
    S('''
# 고친 결과를 아래 이름으로 만든 뒤 이 셀을 실행해요.
#   rev_by_txn   : 승인 거래 1건당 1행, 'bill_amount' 열(거래의 청구 합계)이 있는 DataFrame
#   monthly_fixed: 승인 월(Period)별 승인 거래의 청구 합계 Series
#   aug_txns     : 2025년 8월(31일 포함) 거래 수(정수)
def check():
    t = pd.read_csv(f"{DATA}/txns.csv", parse_dates=["approved_at"])
    b = pd.read_csv(f"{DATA}/billing.csv").groupby("txn_id").bill_amount.sum()
    d = t[t.status == "승인"].set_index("txn_id")
    truth = b.reindex(d.index).groupby(d.approved_at.dt.to_period("M")).sum()
    aug = ((t.approved_at >= "2025-08-01") & (t.approved_at < "2025-09-01")).sum()
    G, fails = globals(), 0
    def rep(name, ok, hint):
        nonlocal fails
        fails += not ok; print(("PASS " if ok else "FAIL ") + name + ("" if ok else "  ← " + hint))
    if "rev_by_txn" in G:
        x = G["rev_by_txn"]
        rep("1) 행 증식", len(x) == len(d) and abs(x.bill_amount.sum() - b.reindex(d.index).sum()) < 0.01,
            f"거래당 1행이어야 해요(지금 {len(x)}행, 승인 거래 {len(d)}건)")
    else: rep("1) 행 증식", False, "rev_by_txn을 만들어요")
    if "monthly_fixed" in G:
        mf = G["monthly_fixed"]
        ok = mf.reindex(truth.index).fillna(0).round(2).equals(truth.round(2))
        rep("2) 조용한 결측 삭제 + 월 이용액", ok, "매입일이 빈 승인 거래까지 포함한 월 청구 합계와 달라요")
    else: rep("2) 월 이용액", False, "monthly_fixed를 만들어요")
    rep("3) 날짜 끝 경계", G.get("aug_txns") == aug, "8월 31일 오후 결제까지 세었는지 확인해요")
    print("남은 버그", fails)
    return fails
check()
''', "고친 결과를 rev_by_txn, monthly_fixed, aug_txns에 담고 실행해요. 세 항목이 모두 PASS면 통과예요. 버그가 있는 원래 셀의 결과를 그대로 넣으면 FAIL이 나와요.", note="검증 테스트"),
    S('''
채점 기준 (버그 3개, 각 버그마다 위치·증거·수정이 모두 있어야 통과)

1) 행 증식 (셀 1)
   증거: merge 전후 행 수, 거래당 청구 행 수·적립 행 수 분포
   수정: 청구는 txn_id로 먼저 합산한 뒤 결합. 이용액 정의(청구 합계 vs 승인 금액)를 한 줄로 명시

2) 조용한 결측 삭제 (셀 2)
   증거: dropna 전후 승인 거래 수, df.isna().sum()
   수정: dropna(subset=[필요한 열]) 또는 결측 처리 규칙을 적고 삭제 건수를 보고

3) 날짜 끝 경계 (셀 3)
   증거: 8월 31일 거래 수를 따로 셈
   수정: < "2025-09-01" 처럼 다음 날 0시 미만으로 거른다
''', "세 개를 모두 찾았다면, 고친 노트북의 월 이용액이 원래 숫자와 얼마나 다른지 비교해 보세요. 그 차이가 이 리뷰의 가치예요.", "text"),
    S('''
리뷰 코멘트 쓰기 (PR에 남기는 형식)

[심각도] 치명 / 중요 / 사소
[위치] 셀 번호·줄
[근거] 어떤 숫자로 문제를 확인했는지
[수정 제안] 고친 코드 한두 줄
[재발 방지] 앞으로 이 버그를 막을 테스트

예시 (버그 1)
[심각도] 치명 — 보고서의 월 이용액이 실제보다 부풀어요
[위치] 셀 1, txns.merge(billing).merge(points)
[근거] merge 전 거래 {rv_n}행 → merge 후 {rv_m}행(연습 데이터). 8월 이용액이 {rv_bad} → 고친 뒤 {rv_good}로 약 {rv_x}배 부풀어 있었어요. 거래 하나가 청구 행 수 × 적립 행 수만큼 복제돼 bill_amount가 여러 번 더해져요
[수정 제안] billing.groupby("txn_id").bill_amount.sum()으로 거래 단위로 먼저 합친 뒤 txns와 결합
[재발 방지] assert df.txn_id.is_unique (거래 단위 표를 만든 직후)

나머지 두 버그도 같은 형식으로 써 보세요. 심각도는 '결과 숫자가 틀리는가'를 기준으로 정해요.
''', "버그를 찾는 것과 동료가 바로 고칠 수 있게 쓰는 것은 다른 능력이에요. 근거에는 반드시 숫자를, 재발 방지에는 assert나 테스트를 써요.", "text", note="리뷰 코멘트 쓰기"),
]}

# ───────────────────────────────────────────── SQL 리뷰
T["q1-sqlreview"] = {"lang": "python", "note": "버그가 4개 숨어 있는 집계 쿼리예요. 준비 단계에서 연습 데이터베이스(practice.duckdb)를 만들고, 각 쿼리를 DuckDB CLI(duckdb practice.duckdb) 또는 con.sql(\"...\").df()로 실행해 결과를 예측과 비교해요. pip install duckdb pandas", "steps": [
    S('''
import duckdb, numpy as np, pandas as pd
r = np.random.default_rng(11)
n = 300
txns = pd.DataFrame({"txn_id": range(n), "person_id": r.integers(0, 120, n),
                     "status": np.where(r.random(n) < 0.9, "승인", "취소"),
                     "approved_at": pd.Timestamp("2025-07-01") + pd.to_timedelta(r.integers(0, 92 * 24 * 60, n), unit="min")})
txns.loc[r.choice(n, 7, replace=False), "approved_at"] = pd.Timestamp("2025-08-31 14:20")   # 8월 31일 오후
billing = txns[["txn_id"]].loc[txns.index.repeat(r.choice([1, 1, 2, 3], n))].reset_index(drop=True)   # 할부 회차
billing["amount"] = r.gamma(2, 40000, len(billing)).round(-1)
points = txns[["txn_id"]].loc[txns.index.repeat(r.choice([1, 2, 2, 3], n))].reset_index(drop=True)    # 적립 내역
points["benefit_id"] = r.integers(0, 50, len(points))
people = pd.DataFrame({"person_id": range(130), "sido": r.choice(["서울", "부산", "대구", "광주", "제주"], 130)})
people.loc[people.sido == "제주", "person_id"] += 1000        # 제주 고객은 거래가 없음
optout = pd.DataFrame({"person_id": [3, 17, 42, None, 88]})   # 마케팅 수신 거부 목록에 빈 값 1건
con = duckdb.connect("practice.duckdb")
for name in ("txns", "billing", "points", "people", "optout"):
    con.execute(f"CREATE OR REPLACE TABLE {name} AS SELECT * FROM {name}")
print(con.sql("SELECT (SELECT COUNT(*) FROM txns) t, (SELECT COUNT(*) FROM billing) b, (SELECT COUNT(*) FROM points) p").fetchall())
''', "거래 하나에 청구·적립이 여러 줄, 8월 31일 오후 결제, 수신 거부 목록의 빈 값, 거래가 없는 시도를 일부러 넣은 연습 데이터예요.", note="준비: 연습 데이터"),
    S('''
-- A. 월별 이용액 (승인 거래의 청구 합계)
SELECT date_trunc('month', t.approved_at) AS month, SUM(b.amount) AS spend
FROM txns t
JOIN billing b ON b.txn_id = t.txn_id
JOIN points p  ON p.txn_id = t.txn_id
WHERE t.status = '승인'
GROUP BY 1 ORDER BY 1;
''', "실행하기 전에 예측해 보세요. 거래 하나에 청구 2줄, 적립 3줄이면 조인 뒤 몇 줄이 되고, SUM(b.amount)에 그 청구가 몇 번 더해질까요? 조인 전후 COUNT(*)를 직접 세어 봐요.", "sql"),
    S('''
-- B. 2025년 8월 거래 수
SELECT COUNT(*) AS aug_txns
FROM txns
WHERE approved_at BETWEEN '2025-08-01' AND '2025-08-31';
''', "'2025-08-31'은 타임스탬프로 바뀌면 8월 31일 몇 시일까요? 8월 31일 14시 20분 결제는 통과할까요?", "sql"),
    S('''
-- C. 마케팅 수신 거부가 아닌 고객 수
SELECT COUNT(*) AS target_people
FROM people
WHERE person_id NOT IN (SELECT person_id FROM optout);
''', "optout에 NULL이 하나 있으면 person_id NOT IN (3, 17, 42, NULL, 88)은 어떤 값이 될까요? 결과가 0이 나와도 오류는 나지 않아요.", "sql"),
    S('''
-- D. 시도별 승인 거래 수 (거래가 없는 시도도 0으로)
SELECT c.sido, COUNT(*) AS approved_txns
FROM people c
LEFT JOIN txns t ON t.person_id = c.person_id
WHERE t.status = '승인'
GROUP BY c.sido ORDER BY c.sido;
''', "LEFT JOIN 뒤 WHERE t.status = '승인'은 거래가 없는 시도(t.status가 NULL)를 어떻게 할까요? COUNT(*)는 거래가 없는 행을 몇으로 셀까요?", "sql"),
    S('''
# 고친 쿼리를 아래 FIX에 넣고 실행해요. (A ~ D, 끝의 세미콜론은 빼요)
FIX = {"A": """ """, "B": """ """, "C": """ """, "D": """ """}
def check():
    fails = 0
    def rep(name, ok, hint):
        nonlocal fails
        fails += not ok; print(("PASS " if ok else "FAIL ") + name + ("" if ok else "  ← " + hint))
    def q(k):
        try: return con.sql(FIX[k]).df()
        except Exception as e: return None
    t, b, pe, oo = (con.sql(f"SELECT * FROM {x}").df() for x in ("txns", "billing", "people", "optout"))
    d = t[t.status == "승인"].merge(b.groupby("txn_id", as_index=False).amount.sum(), on="txn_id")
    ra = d.groupby(d.approved_at.dt.to_period("M")).amount.sum().round(2).tolist()
    a = q("A"); rep("A) 조인 행 증식", a is not None and a.iloc[:, -1].round(2).tolist() == ra, "청구를 거래 단위로 먼저 합친 뒤 조인해요(적립 조인은 필요 없어요)")
    bb = q("B"); rep("B) 타임스탬프 BETWEEN", bb is not None and int(bb.iloc[0, 0]) == int(((t.approved_at >= "2025-08-01") & (t.approved_at < "2025-09-01")).sum()), "approved_at < '2025-09-01'처럼 다음 날 0시 미만으로")
    c = q("C"); rep("C) NOT IN과 NULL", c is not None and int(c.iloc[0, 0]) == int((~pe.person_id.isin(oo.person_id.dropna())).sum()), "NOT EXISTS를 쓰거나 서브쿼리에서 NULL을 빼요")
    dd = q("D"); ok = dd is not None and len(dd) == pe.sido.nunique() and int(dd.set_index(dd.columns[0]).iloc[:, 0].get("제주", -1)) == 0
    rep("D) LEFT JOIN 뒤 WHERE", ok, "조건을 ON으로 옮기고 COUNT(t.txn_id)로 세요")
    print("남은 버그", fails); return fails
check()
''', "고친 쿼리를 FIX에 넣고 실행해요. 네 항목이 모두 PASS면 통과예요. 버그 쿼리를 그대로 넣으면 FAIL이 나와요.", note="검증 테스트"),
    S('''
채점 기준 (버그 4개, 각 버그마다 위치·증거·수정이 모두 있어야 통과)

A) 1:N 조인 행 증식
   증거: 조인 전 txns 행 수와 조인 후 행 수, 거래당 청구·적립 행 수
   수정: 청구를 txn_id로 먼저 합산(CTE)한 뒤 조인. 이용액에 필요 없는 points 조인은 제거
B) 타임스탬프 BETWEEN
   증거: 8월 31일 거래 수를 따로 셈(approved_at::DATE = '2025-08-31')
   수정: approved_at >= '2025-08-01' AND approved_at < '2025-09-01'
C) NOT IN + NULL
   증거: SELECT COUNT(*) FROM optout WHERE person_id IS NULL → 1
   수정: NOT EXISTS 또는 WHERE person_id IS NOT NULL을 서브쿼리에 추가
D) LEFT JOIN 뒤 WHERE
   증거: 결과에 '제주'가 없음(시도 수 4 대 실제 5)
   수정: 조건을 ON 절로 옮기고 COUNT(t.txn_id)로 셈
''', "네 버그 모두 오류 메시지 없이 '그럴듯한 숫자'를 내요. 그래서 리뷰에서는 결과를 의심하는 습관(행 수 세기, NULL 세기, 경계 값 세기)이 핵심이에요.", "text", note="채점 기준"),
    S('''
리뷰 코멘트 쓰기 (PR에 남기는 형식)

[심각도] 치명 / 중요 / 사소
[위치] 쿼리·줄
[근거] 행 수나 결과 숫자로
[수정 제안] 고친 SQL 한두 줄
[재발 방지] 검증 쿼리 또는 데이터 테스트(dbt test 등)

예시 (버그 C)
[심각도] 치명 — 수신 거부가 아닌 고객 수가 0으로 나와 마케팅 대상 추출이 통째로 비어요
[위치] 쿼리 C, WHERE person_id NOT IN (SELECT person_id FROM optout)
[근거] optout에 person_id가 NULL인 행 1건. NOT IN 목록에 NULL이 있으면 모든 비교가 UNKNOWN이 돼 결과 0건(연습 데이터의 실제 값은 {sq_c}명)
[수정 제안] WHERE NOT EXISTS (SELECT 1 FROM optout o WHERE o.person_id = c.person_id)
[재발 방지] optout.person_id에 not_null 테스트(dbt test) 추가

나머지 세 버그도 같은 형식으로 써 보세요.
''', "SQL 리뷰 코멘트는 '이 데이터에서 실제로 몇 건이 틀어지는가'를 숫자로 보여 줄 때 가장 빨리 받아들여져요.", "text", note="리뷰 코멘트 쓰기"),
]}

# ───────────────────────────────────────────── 관문
GATE_DATA = '''
import duckdb, numpy as np, pandas as pd
r = np.random.default_rng(2101)
C = 900
people = pd.DataFrame({"person_id": range(C), "sido": r.choice(["서울", "경기", "부산", "인천", "대구", "광주"], C, p=[.38, .16, .14, .12, .11, .09])})
rows = []
for c in range(C):
    first = r.integers(0, 8)                                           # 첫 결제 월 (0 = 1월)
    months = sorted({first} | {m for m in range(first + 1, 8) if r.random() < 0.18})
    for m in months:
        rows.append((c, pd.Timestamp(2025, m + 1, 1) + pd.Timedelta(minutes=int(r.integers(0, 28 * 24 * 60)))))
txns = pd.DataFrame(rows, columns=["person_id", "approved_at"]).sample(frac=1, random_state=1).reset_index(drop=True)
txns.insert(0, "txn_id", range(len(txns)))
txns["status"] = np.where(r.random(len(txns)) < 0.93, "승인", r.choice(["취소", "거절"], len(txns)))
k = r.choice([1, 1, 1, 2, 3], len(txns))                               # 청구 행: 할부 회차로 거래당 1~3줄
billing = pd.DataFrame({"txn_id": np.repeat(txns.txn_id.values, k)})
billing["amount"] = (r.gamma(2.2, 38000, len(billing)) * np.where(np.repeat(txns.approved_at.dt.month.values, k) == 8, 0.9, 1.0)).round(-1)
con = duckdb.connect("gate1.duckdb")
for t in ("people", "txns", "billing"):
    con.execute(f"CREATE OR REPLACE TABLE {t} AS SELECT * FROM {t}")
print(con.sql("SELECT (SELECT COUNT(*) FROM txns) t, (SELECT COUNT(*) FROM billing) b, (SELECT COUNT(*) FROM people) p").fetchall())
'''
GATE_REF = '''
a1 = con.sql("""WITH b AS (SELECT txn_id, SUM(amount) amt FROM billing GROUP BY 1)
SELECT strftime(approved_at, '%Y-%m') AS month, SUM(amt) AS spend FROM txns JOIN b USING (txn_id)
WHERE status = '승인' GROUP BY 1 ORDER BY 1""").df()
a2 = con.sql("""WITH ok AS (SELECT person_id, date_trunc('month', approved_at) m FROM txns WHERE status = '승인'),
f AS (SELECT person_id, MIN(m) c FROM ok GROUP BY 1),
nx AS (SELECT DISTINCT f.person_id, f.c FROM f JOIN ok ON ok.person_id = f.person_id AND ok.m = f.c + INTERVAL 1 MONTH)
SELECT strftime(f.c, '%Y-%m') cohort, COUNT(nx.person_id) * 1.0 / COUNT(*) rate
FROM f LEFT JOIN nx USING (person_id) WHERE f.c < DATE '2025-08-01' GROUP BY 1 ORDER BY 1""").df()
a3 = con.sql("""WITH b AS (SELECT txn_id, SUM(amount) amt FROM billing GROUP BY 1)
SELECT p.sido, MEDIAN(b.amt) AS median_amount FROM txns t JOIN b USING (txn_id) JOIN people p USING (person_id)
WHERE t.status = '승인' GROUP BY 1 ORDER BY 2 DESC LIMIT 3""").df()
mm = con.sql("""WITH b AS (SELECT txn_id, SUM(amount) amt FROM billing GROUP BY 1)
SELECT month(approved_at) m, COUNT(*) n, SUM(amt) s FROM txns JOIN b USING (txn_id) WHERE status = '승인' AND month(approved_at) IN (7, 8) GROUP BY 1 ORDER BY 1""").df()
(n7, s7), (n8, s8) = mm[["n", "s"]].values.tolist()
a4 = ((n8 - n7) * s7 / n7, (s8 / n8 - s7 / n7) * n8)
'''
T["q1-gate"] = {"lang": "python", "note": "실력 점검은 AI 없이 90분이에요. 타이머를 켜고 시작해요. 시험 데이터는 준비 단계 코드로 만들어요(pip install duckdb pandas). 답은 문제마다 정해진 변수(a1 ~ a4)에 담아요.", "steps": [
    S(GATE_DATA, "2025년 1~8월 가상 카드사 데이터예요. 거래 하나에 청구 행이 여러 줄일 수 있고(할부), 취소·거절 거래도 섞여 있어요. 표 세 개: people(person_id, sido), txns(txn_id, person_id, approved_at, status), billing(txn_id, amount).", note="준비: 시험 데이터"),
    S('''
-- 문제 1: 월별 이용액
-- 2025년 월별 '승인(status = '승인')' 거래의 청구 금액 합을 구하세요.
-- 결과 열: month('YYYY-MM' 문자열), spend. 월 오름차순.
-- 파이썬에서: a1 = con.sql(""" 여기에 쿼리 """).df()
''', "청구 행이 여러 줄인 거래가 있어요. 어떤 조인이 행을 늘리고 어떤 조인은 괜찮은지 먼저 생각해요. 월 문자열은 strftime(approved_at, '%Y-%m')로 만들 수 있어요.", "sql", note="문제 1 · 20분"),
    S('''
-- 문제 2: 코호트 다음 달 재이용률
-- 고객의 첫 승인 거래 월을 코호트로 정해요. 코호트별로, 바로 다음 달에 승인 거래를 한 번 이상 한 고객의 비율을 구하세요.
-- 1~7월 코호트만(8월은 다음 달이 없음). 결과 열: cohort('YYYY-MM'), rate. 코호트 오름차순.
-- a2 = con.sql(""" ... """).df()
''', "분모는 코호트 고객 수, 분자는 다음 달에 쓴 고객 수예요(거래 수가 아니에요). 첫 결제 월은 '승인' 거래만으로 정해요.", "sql", note="문제 2 · 25분"),
    S('''
-- 문제 3: 시도별 건당 청구액 중앙값 상위 3
-- 승인 거래만, '건당 청구액' = 한 거래의 청구 행 합. 시도별 중앙값이 큰 순서로 3개.
-- 결과 열: sido, median_amount. a3 = con.sql(""" ... """).df()
''', "청구 행 단위가 아니라 거래 단위 금액의 중앙값이에요. 먼저 거래 단위로 합친 뒤 고객의 시도와 붙여요.", "sql", note="문제 3 · 20분"),
    S('''
# 문제 4: 7월 → 8월 이용액 변화 분해 (승인 기준)
#   N = 거래 수, T = 건당 금액 = 이용액 / 거래 수
#   건수 효과     = (N8 - N7) × T7
#   건당 금액 효과 = (T8 - T7) × N8
# a4 = (건수 효과, 건당 금액 효과)   ← 두 값의 합이 이용액 변화와 같아야 해요
''', "분해한 두 값을 더해 실제 이용액 변화와 같은지 스스로 확인해요. 보고서라면 '이용액이 줄어든 건 결제가 줄어서인가, 건당 금액이 줄어서인가'에 답하는 숫자예요.", note="문제 4 · 25분"),
    S(GRADER + '''
H = {gate_H}
D = {"a1": 2, "a2": 4, "a3": 2, "a4": 2}
HINT = {"a1": "청구를 거래 단위로 합친 뒤 붙였나요? 승인만 셌나요?", "a2": "분모가 코호트 '고객 수'인가요? 첫 결제 월을 승인 거래로 정했나요?", "a3": "중앙값을 거래 단위 금액으로 계산했나요? 청구 행 단위가 아닌지 확인해요", "a4": "T7은 7월 이용액/7월 거래 수, 건당 금액 효과에는 N8을 곱해요"}
''' + CHECK, "답을 정해진 변수에 담고 실행해요. 정답은 해시로만 들어 있어서 코드를 봐도 숫자는 알 수 없어요. FAIL이면 힌트 한 줄을 보고 다시 풀어요.", note="자동 채점"),
    S('''
채점 루브릭 (프로젝트 부분 · 5항목 × 1~5점, 평균 3.5 이상 통과, 1점 항목이 있으면 재제출)

1. 질문 정의
   5 결정이 무엇이고 무엇을 재면 답이 되는지 한 문장으로, 범위·기간·대상 명시
   3 질문은 있지만 결정과의 연결이나 범위가 흐림
   1 '데이터를 분석했다'로 시작, 질문 없음
2. 데이터 검증
   5 grain·키 유일성·결측·이상값·조인 전후 행 수를 표로 남기고, 발견한 문제의 처리 근거를 씀
   3 일부만 점검했거나 처리 근거가 없음
   1 점검 기록 없음
3. 방법 타당성
   5 방법을 고른 이유와 가정을 쓰고, 가정을 실제로 점검(그림·검정·대안 비교)
   3 방법은 맞지만 가정 점검이 없음
   1 질문과 맞지 않는 방법, 또는 근거 없는 선택
4. 불확실성과 한계
   5 구간·검정력·민감도 중 하나 이상으로 불확실성을 숫자로 보이고, 결론을 바꿀 수 있는 한계를 씀
   3 한계를 일반론으로만 씀
   1 점추정만, 한계 없음
5. 전달
   5 결론 한 줄 → 근거 숫자 3개 → 한계 → 결정과 다음 행동. 비전문가가 1분 안에 읽음
   3 결론은 있지만 숫자·행동이 흩어져 있음
   1 분석 과정 나열로 끝남

이 관문에서 특히 보는 것: SQL 결과를 행 수·합계로 검증한 기록, 이용액 변화를 '거래 수 × 건당 금액'처럼 쪼개 원인을 좁힌 과정
자기 채점 뒤 '보고서 리뷰' 탭(1페이지 보고서 모드)으로 한 번 더 채점받아요. 두 점수가 1점 넘게 다르면 그 항목을 다시 봐요.
''', "자동 채점은 실력 점검(AI 없이)만 봐요. 프로젝트(AI 허용)는 이 루브릭으로 스스로 채점하고, 근거가 되는 표·그림을 보고서에 붙여요.", "text", note="채점 루브릭"),
    S('''
채점 예시: '시험 데이터의 8월 이용액 감소' 보고서 3편

━━ 보고서 A ━━
"8월 이용액이 떨어졌습니다. 시도별로 보니 부산과 인천이 많이 떨어졌습니다. 마케팅을 강화해 이용액을 회복해야 합니다."
점수: 질문 1 · 검증 1 · 방법 2 · 불확실성 1 · 전달 2 → 평균 1.4 (재제출)
- 질문: 무엇을 정하려는 분석인지 없음. 감소 폭도 없음
- 검증: 이용액 정의·조인 점검 기록 없음
- 방법: 시도별로 쪼갠 건 좋지만, 거래 수와 건당 금액을 나누지 않아 원인을 좁히지 못함
- 불확실성: 부산은 7월 {g_s1n7}건 → 8월 {g_s1n8}건이에요. 건수가 이 정도면 시도별 차이는 잡음일 수 있는데 언급 없음
- 전달: '마케팅 강화'는 근거와 연결되지 않은 권고

━━ 보고서 B ━━
"8월 이용액은 {g_s8}원으로 7월 {g_s7}원보다 {g_dp}% 줄었습니다. 거래 수는 {g_n7}건 → {g_n8}건으로 늘었고, 건당 금액은 {g_t7}원 → {g_t8}원으로 {g_tp}% 줄었습니다.
분해하면 건수 효과 {g_e1}원, 건당 금액 효과 {g_e2}원입니다. 건당 금액 하락이 원인이므로 건당 금액을 올리는 방안이 필요합니다."
점수: 질문 3 · 검증 2 · 방법 4 · 불확실성 2 · 전달 4 → 평균 3.0 (재제출, 통과선 3.5)
- 방법: 분해가 정확하고 합이 이용액 변화와 맞아요(4점)
- 검증: 청구 행을 거래 단위로 합쳤는지, 취소·거절 거래를 뺐는지 쓰지 않음 → 숫자를 믿을 근거가 없음
- 불확실성: 한 달 비교 하나뿐, 건당 금액 하락이 일부 거래 때문인지 전체 이동인지 안 봄
- 질문: '무엇을 정하려는가'가 끝까지 없음 → 권고가 '건당 금액을 올리자'로 모호해짐

━━ 보고서 C ━━
"결론: 8월 이용액 감소(−{g_dp}%)는 결제가 줄어서가 아니라 건당 금액이 {g_tp}% 낮아져서예요. 거래 수는 오히려 {g_np}% 늘었어요.
근거: ① 건수 효과 {g_e1}원, 건당 금액 효과 {g_e2}원(합 = 이용액 변화 {g_ds}원) ② 건당 청구액의 25%·50%·75% 분위수가 모두 {g_qlo}~{g_qhi}% 낮아짐(일부 큰 거래가 빠진 게 아니라 분포 전체가 이동) ③ 6개 시도 중 {g_down}개 시도에서 건당 금액이 낮아짐
검증: 청구 행을 거래 단위로 합친 뒤 조인(조인 전후 거래 수 동일), 승인만, 7·8월 각 거래 수 {g_n7}·{g_n8}건
한계: 한 달 비교라 계절 효과를 못 가름. 시도별 거래가 {g_smin}~{g_smax}건이라 시도별 차이는 잡음일 수 있음
결정과 다음 행동: 8월에 무이자 할부·청구 할인 같은 정책 변경이 있었는지 상품팀에 확인해요. 할인이었다면 결제 증가가 할인 비용을 넘는지 9월 데이터로 계산해 지속 여부를 정해요."
점수: 질문 4 · 검증 5 · 방법 5 · 불확실성 4 · 전달 5 → 평균 4.6 (통과)
- 질문이 '할인 지속 여부'라는 결정으로 이어져요. 처음부터 결정을 적었다면 5점이에요
- 분포 전체의 이동을 확인해 '극단값 때문'이라는 대안 설명을 지웠어요(방법 5)
''', "자기 채점 전에 이 세 편을 먼저 채점해 보고 아래 점수와 비교해요. 차이가 1점 넘는 항목은 루브릭 문장을 다시 읽어요. 점수를 맞추는 게 아니라 '어디서 점수가 갈리는지'를 보는 거예요.", "text", note="채점 예시: 보고서 3편"),
    S('''
제출 체크리스트
[ ] 실력 점검: 자동 채점 4 / 4 (시간 안에 못 풀었으면 걸린 시간을 기록)
[ ] 분석 요청서: 질문·기간·대상·결정
[ ] 데이터 점검표: 표마다 grain, 키 유일성, 결측, 조인 전후 행 수
[ ] 1페이지 보고서: 결론 한 줄, 근거 숫자 3개, 한계, 다음 행동
[ ] 재현 가능한 SQL 파일과 실행 순서(README)
[ ] AI 사용 기록: 어디에 썼고, 그 결과를 무엇으로 검증했는지
''', "체크리스트를 모두 채우고 루브릭 평균 3.5 이상이면 관문 통과예요. '학습 기록'에 점수와 걸린 시간을 남겨요.", "text", note="제출 체크리스트"),
]}

# ───────────────────────────────────────────── 보고서 비평 1 (데이터 그대로, 이름만 카드로)
T["q1-crit1"] = {"lang": "python", "note": "보고서와 원자료(txns)가 있어요. 보고서를 먼저 읽고 결함 후보를 적은 뒤, 원자료로 확인해요. pip install numpy pandas", "steps": [
    S('''
import numpy as np, pandas as pd
r = np.random.default_rng(3101)
t7 = pd.DataFrame({"month": 7, "amount": r.lognormal(10.6, 0.5, 1200).round(-2)})
t8 = pd.DataFrame({"month": 8, "amount": r.lognormal(10.58, 0.5, 1150).round(-2)})
t8.loc[[17, 404, 980], "amount"] = [25_000_000, 18_000_000, 15_000_000]     # 법인카드 대량 결제 3건
txns = pd.concat([t7, t8], ignore_index=True)
print(txns.groupby("month").amount.agg(["size", "mean", "median"]).round(0))
''', "7·8월 승인 거래의 결제 금액(원)이에요. 한 행이 승인 한 건이에요.", note="준비: 원자료"),
    S('''
[8월 건당 결제액 보고] 작성: 영업분석팀

1. 8월 평균 건당 결제액은 95,393원으로, 7월 45,060원보다 111.7% 올랐습니다.
2. 고객이 한 번에 쓰는 금액이 커졌다는 뜻이며, 7월 말 시작한 앱 '맞춤 혜택 추천' 기능의 효과로 판단됩니다.
3. 권고: 맞춤 혜택 추천을 전 카드 상품으로 확대합니다.
''', "먼저 보고서만 읽고 결함 후보를 적어 보세요. 그다음 원자료로 확인해요.", "text", note="비평할 보고서"),
    S('''
# 다시 계산하기
# a1 = (7월 중앙값, 8월 중앙값)
# a2 = 8월에서 금액이 가장 큰 거래 3건을 뺀 평균
# a3 = 8월 이용액에서 그 3건이 차지하는 비율 (0~1)
''', "평균만 보지 말고 분포(히스토그램, 상위 거래)를 먼저 그려 보세요. 대표값이 무엇을 대표하는지 정하는 게 이 과제의 핵심이에요.", note="다시 계산하기"),
    S(GRADER + '''
H = {"a1": "8d2d9784522ec34f", "a2": "cb4d745465471624", "a3": "487230b30bec2492"}
D = {"a1": 0, "a2": 0, "a3": 4}
HINT = {"a1": "groupby('month').amount.median()", "a2": "8월 금액을 정렬해 상위 3건을 빼고 평균", "a3": "상위 3건 합 / 8월 전체 합"}
''' + CHECK, "다시 계산한 숫자를 정해진 변수에 담고 실행해요. 정답은 해시로만 들어 있어요.", note="자동 채점"),
    S('''
채점 기준 (결함마다 증거와 고쳐 쓴 문장이 있어야 통과)

1) 대표값 선택: 극단 거래 3건이 평균을 끌어올림 → 증거: 중앙값은 거의 그대로, 3건이 8월 이용액의 상당 부분
2) 인과 주장: 건당 결제액 변화를 '추천 기능 효과'로 단정 → 비교군·기간 없이 원인 단정 불가
3) 권고의 근거 부족: 확대 결정 전에 실험(A/B)이나 기능 사용자/미사용자 비교 필요
고쳐 쓴 예: "8월 건당 결제액 중앙값은 7월과 비슷했어요. 평균 상승은 법인카드 대량 결제 3건 때문이에요. 추천 기능의 효과는 아직 판단할 수 없어 A/B 테스트를 제안해요."
''', "결함 3개 중 1)은 숫자로, 2)·3)은 논리로 증명해요.", "text", note="채점 기준"),
    S(COMMENT_FORM + '''
예시 (결함 1)
[결함] 평균 건당 결제액이 극단 거래 3건에 끌려 올라감
[증거] 다시 계산한 중앙값(a1)과 3건 제외 평균(a2), 3건의 이용액 비중(a3)을 보고서 숫자와 나란히
[영향] '고객 지출 증가'라는 결론이 성립하지 않음
[고쳐 쓴 문장] "일반 고객의 건당 결제액(중앙값)은 7월과 비슷했어요. 평균 상승은 법인카드 대량 결제 3건 때문이에요."
[다음 확인] 법인카드 결제를 별도 지표로 분리, 추천 기능은 A/B로 검증
''', "비평은 '틀렸다'가 아니라 '이렇게 확인했더니 이 숫자가 나와서 결론이 이렇게 바뀐다'까지 써야 받아들여져요.", "text", note="비평 코멘트 쓰기"),
]}

# ───────────────────────────────────────────── 보고서 비평 2 (데이터 그대로)
T["q1-crit2"] = {"lang": "python", "note": "보고서의 SQL과 원자료 세 표가 있어요. pip install duckdb pandas", "steps": [
    S('''
import duckdb, numpy as np, pandas as pd
r = np.random.default_rng(3102)
n = 600
txns = pd.DataFrame({"txn_id": range(n), "card_id": r.integers(0, 300, n)})
billing = txns[["txn_id"]].loc[txns.index.repeat(r.choice([1, 1, 2, 3], n))].reset_index(drop=True)
billing["amount"] = r.gamma(2, 25000, len(billing)).round(-1)
points = txns[["txn_id"]].loc[txns.index.repeat(r.choice([1, 2, 2, 3, 4], n))].reset_index(drop=True)
points["benefit_id"] = r.integers(0, 80, len(points))
con = duckdb.connect()
for t in ("txns", "billing", "points"): con.register(t, globals()[t])
print(len(txns), len(billing), len(points))
''', "4분기 승인 거래(txns), 청구(billing: 할부 회차로 거래당 1~3줄), 혜택 적립(points: 거래당 1~4줄)이에요.", note="준비: 원자료"),
    S('''
[4분기 카드 이용액 보고] 작성: 마케팅팀

사용한 쿼리:
  SELECT SUM(b.amount) FROM txns t
  JOIN points p  ON p.txn_id = t.txn_id
  JOIN billing b ON b.txn_id = t.txn_id;

1. 4분기 이용액은 131,008,400원으로 3분기(약 56,060,834원)의 두 배를 넘었습니다.
2. 4분기 적립 혜택 캠페인이 크게 성공했습니다. 내년 캠페인 예산을 두 배로 늘릴 것을 제안합니다.
''', "먼저 보고서만 읽고 결함 후보를 적어 보세요. 그다음 원자료로 확인해요.", "text", note="비평할 보고서"),
    S('''
# 다시 계산하기
# a1 = (청구 표 행 수, 보고서 쿼리의 조인 결과 행 수)
# a2 = 올바른 4분기 이용액 (청구 금액 합, 행 증식 없이)
# a3 = 보고서 이용액 / 올바른 이용액
''', "조인 전후 COUNT(*)부터 비교해요. 행 수가 늘었다면 SUM은 반복된 행을 여러 번 더한 거예요.", note="다시 계산하기"),
    S(GRADER + '''
H = {"a1": "4ea766497f7140f7", "a2": "80fcb860a78aaf0e", "a3": "40bca5a6f224bcc5"}
D = {"a1": 0, "a2": 0, "a3": 4}
HINT = {"a1": "len(billing)와 조인 결과 COUNT(*)", "a2": "billing.amount.sum() 또는 청구를 먼저 거래 단위로 합친 뒤 조인", "a3": "보고서 숫자 / 올바른 이용액"}
''' + CHECK, "다시 계산한 숫자를 정해진 변수에 담고 실행해요. 정답은 해시로만 들어 있어요.", note="자동 채점"),
    S('''
채점 기준 (결함마다 증거와 고쳐 쓴 문장이 있어야 통과)

1) 1:N:M 조인 행 증식 → 증거: 조인 전후 행 수(a1), 배율(a3)
2) 비교 기준: 3분기 숫자는 같은 방식으로 계산했는지 불명 → 같은 정의로 다시 비교
3) 결론 비약: 이용액 증가 = 캠페인 성공으로 단정, 예산 두 배 권고
고쳐 쓴 예: "4분기 이용액은 청구 기준으로 다시 계산하면 보고 금액의 약 절반이에요. 3분기와 같은 정의로 비교한 뒤 캠페인 효과를 판단해야 해요."
''', "행 수 하나로 증명할 수 있는 결함이에요. 비평 코멘트에 조인 전후 행 수를 꼭 넣어요.", "text", note="채점 기준"),
    S(COMMENT_FORM + '''
예시 (결함 1)
[결함] 적립·청구 표를 함께 조인해 청구 금액이 적립 행 수만큼 반복 합산됨
[증거] 청구 표 행 수와 조인 결과 행 수(a1), 보고 이용액 / 올바른 이용액(a3)
[영향] '이용액 두 배'와 '예산 두 배' 권고가 근거를 잃음
[고쳐 쓴 문장] "청구 기준 4분기 이용액은 a2원이에요."
[다음 확인] 3분기를 같은 쿼리로 다시 계산, 이용액 정의를 데이터 사전에 고정
''', "비평은 '틀렸다'가 아니라 '이렇게 확인했더니 이 숫자가 나와서 결론이 이렇게 바뀐다'까지 써야 받아들여져요.", "text", note="비평 코멘트 쓰기"),
]}

# ───────────────────────────────────────────── 대시보드
DASH_DATA = '''
import numpy as np, pandas as pd
r = np.random.default_rng(4101)
n = 9000
d = pd.DataFrame({"txn_id": range(n), "person_id": r.integers(0, 9000, n),
                  "date": pd.Timestamp("2025-01-01") + pd.to_timedelta(r.integers(0, 243, n), unit="D"),
                  "industry": r.choice(["교육", "유통", "음식", "여가"], n, p=[.2, .35, .25, .2])})
d["amount"] = (r.lognormal(10.4, 0.6, n) * d.industry.map({"교육": 2.5, "유통": 1.0, "음식": 0.6, "여가": 0.9})).round(-2)
d = d.sort_values("date").reset_index(drop=True)
d["is_repeat"] = d.duplicated("person_id").astype(int)       # 이전에 결제한 적이 있는 고객의 결제
d.to_csv("card_dash.csv", index=False)
print(d.shape, d.date.min().date(), d.date.max().date())
'''
DASH_REF = '''
aug = d[(d.date >= "2025-08-01") & (d.date < "2025-09-01")]
a1 = aug.amount.sum(); a2 = aug.amount.sum() / len(aug); a3 = aug.is_repeat.sum() / len(aug)
a4 = aug.groupby("industry").amount.sum().idxmax()
'''
T["q1-dash"] = {"lang": "python", "note": "데이터를 CSV로 만들어 BI 도구에 올려요. 화면 명세대로 만들고, 숫자 검산으로 대시보드 숫자가 맞는지 확인해요. pip install numpy pandas", "steps": [
    S(DASH_DATA, "2025년 1~8월 승인 거래 9,000건(가상)이에요. 한 행이 승인 한 건이고, is_repeat는 '이전에 결제한 적이 있는 고객의 결제'예요. card_dash.csv를 BI 도구에 올려요.", note="준비: 대시보드 데이터"),
    S('''
화면 명세 (한 페이지)

맨 위: 기간 필터(기본 최근 30일), 업종 필터
1줄: 지표 카드 4개 — 이용액, 거래 수, 건당 금액(이용액 / 거래 수), 재이용 결제 비율(is_repeat 결제 / 전체 결제)
      카드마다 전기 대비 증감(%)을 작은 글씨로
2줄: 월별 이용액 막대(0부터) + 건당 금액 선(보조 축, 축 이름에 '보조' 표시)
3줄: 업종별 이용액 비중(가로 막대, 큰 순), 재이용 결제 비율 월별 선
오른쪽 또는 아래: 지표 정의 4줄, 데이터 갱신 시각
''', "지표 정의는 화면에 꼭 보이게 둬요. '건당 금액'을 고객당 금액으로 읽는 사람과 거래당 금액으로 읽는 사람이 같은 회의에 앉아 있어요.", "text", note="화면 명세"),
    S('''
# 대시보드 필터를 '2025년 8월, 전체 업종'으로 두고 카드 숫자를 여기서도 계산해 같은지 확인해요.
# a1 = 8월 이용액 합
# a2 = 8월 건당 금액 (이용액 / 거래 수)
# a3 = 8월 재이용 결제 비율 (is_repeat 결제 수 / 거래 수)
# a4 = 8월 이용액 1위 업종 이름
''', "BI 도구의 기간 필터가 '8월 31일 0시까지'로 잡히는 실수가 흔해요. 여기서 계산한 값과 다르면 필터 경계를 먼저 의심해요.", note="숫자 검산"),
    S(GRADER + '''
H = {dash_H}
D = {"a1": 0, "a2": 0, "a3": 4, "a4": 0}
HINT = {"a1": "8월 1일 ~ 31일 전체, 이용액 합", "a2": "이용액 / 거래 수 (고객 수가 아님)", "a3": "is_repeat 합 / 거래 수", "a4": "업종별 8월 이용액 합의 1위"}
''' + CHECK, "대시보드 숫자를 손으로 다시 계산해 맞추는 단계예요. 네 개가 모두 PASS이고 대시보드와 같으면 통과예요.", note="숫자 검산"),
    S('''
점검표 (항목마다 예/아니오, 아니오가 있으면 고친 뒤 제출)

정의
[ ] 지표마다 정의(분자·분모·기간·제외 조건)를 화면 옆이나 툴팁에 적었다
[ ] 숫자 검산 단계의 값과 대시보드 값이 같다
읽기
[ ] 첫 화면 5초 안에 '지금 좋은가 나쁜가'가 보인다(비교 기준: 전기·목표·기준선)
[ ] 축은 0에서 시작하거나, 아니면 그렇다고 표시했다(막대는 반드시 0부터)
[ ] 단위(원·%·건)와 기간이 제목 또는 축에 있다
[ ] 색은 의미가 있을 때만(강조 1개, 나쁨 1개) 쓴다
불확실성·주의
[ ] 표본이 작은 구간이나 미확정 기간(최근 며칠, 매입 전 승인)을 표시했다
[ ] 이 대시보드로 내리면 안 되는 결론(인과 등)을 한 줄 적었다
운영
[ ] 데이터 갱신 주기와 마지막 갱신 시각이 보인다
[ ] 보는 사람 1명에게 3분 설명하고, 받은 질문을 고친 점으로 남겼다
''', "점검표를 다 채운 뒤 '보고서 리뷰' 탭에 대시보드 캡처와 지표 정의를 붙여 피드백을 받아요.", "text", note="점검표"),
]}

TASKS = T
REF = {"q1-gate": (GATE_DATA, GATE_REF), "q1-dash": (DASH_DATA, DASH_REF)}
