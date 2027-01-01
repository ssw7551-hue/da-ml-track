"""포폴 주제 3개(지역별 보증·이번 분기 성장률·의사록 말투)의 연습용 CSV를 만든다. 전부 지어낸 숫자와 글이다(교육용 가상).
실행: python kdata/make_pfdata.py → data/virtual_*.csv. 시드와 심어 둔 규칙은 결과를 보기 전에 정했고, 여러 번 돌려도 같은 파일이 나온다."""
import os
import numpy as np, pandas as pd
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data"); SEED = 2026
def put(df, name): df.to_csv(f"{OUT}/virtual_{name}.csv", index=False, encoding="utf-8-sig", lineterminator="\n"); print(name, df.shape)

# 1) 지역별 보증 ─ 보증 파일의 칸 이름은 공공데이터포털 파일과 같게, 사업체 파일의 시도 이름은 KOSIS처럼 긴 이름으로 둔다
FULL = dict(서울="서울특별시", 부산="부산광역시", 대구="대구광역시", 인천="인천광역시", 광주="광주광역시", 대전="대전광역시", 울산="울산광역시", 세종="세종특별자치시", 경기="경기도", 강원="강원특별자치도", 충북="충청북도", 충남="충청남도", 전북="전북특별자치도", 전남="전라남도", 경북="경상북도", 경남="경상남도", 제주="제주특별자치도")
SIZE = dict(서울=1150, 부산=420, 대구=290, 인천=330, 광주=160, 대전=170, 울산=120, 세종=30, 경기=1450, 강원=190, 충북=180, 충남=240, 전북=220, 전남=230, 경북=310, 경남=390, 제주=90)   # 사업체 수(천 곳)의 대략적인 크기
def guarantee():
    r = np.random.default_rng(SEED); Y = range(2020, 2026); S = list(FULL)
    per = dict(zip(S, r.normal(720, 70, 17))); lack = dict(zip(S, r.normal(.12, .02, 17))); bad = dict(zip(S, r.normal(3.0, .4, 17)))      # 한 곳당 잔액(만원), 못 받은 비율, 사고율(%)
    per.update(경남=520, 충북=500, 강원=490, 제주=930, 울산=690); lack.update(경남=.30, 충북=.28, 강원=.05, 제주=.27, 울산=.14); bad.update(충북=6.4)   # 심어 둔 규칙
    G, B, D = {s: {"구분": s} for s in S}, [], []
    for i, y in enumerate(Y):
        for s in S:
            n = SIZE[s] * 1000 * 1.015 ** i * (1 + r.normal(0, .01)); k = (.93, 1.0, 1.06, 1.03, 1.0, 1.02)[i]
            bal = per[s] * k * (1 + r.normal(0, .03)) * n / 1e4; sup = bal * r.normal(.6, .02); l = np.clip(lack[s] + r.normal(0, .015), .01, .6); e = bad[s] + r.normal(0, .25)
            if s == "울산" and y == 2024: bal *= .8; sup *= .8; l = .24                                                            # 한 해만 튄 곳
            off = s == "세종" and y < 2022; G[s][f"{y}년 공급(기한연장 포함)(억원)"] = 0 if off else round(sup); G[s][f"{y}년 잔액" + ("" if y == 2023 else "(억원)")] = 0 if off else round(bal)
            if y < 2025: B.append((FULL[s], y, round(n)))
            if not off: D.append((s, y, round(sup / (1 - l)), round(e, 1)))
    put(pd.DataFrame(list(G.values())).sort_values("구분"), "guarantee"); put(pd.DataFrame(B, columns=["시도", "연도", "사업체수"]), "business"); put(pd.DataFrame(D, columns=["시도", "연도", "신청액(억원)", "사고율(%)"]), "demand")

# 2) 성장률 ─ 눈에 안 보이는 경기 흐름 하나를 월 지표 8개와 분기 성장률이 따라간다. 속보치는 확정치보다 흐릿하다
def growth():
    r = np.random.default_rng(SEED + 1); M = pd.period_range("2007-01", "2026-11", freq="M"); flow = np.zeros(len(M))
    for t in range(1, len(M)): flow[t] = .85 * flow[t - 1] + r.normal(0, .5)
    hit = (M >= "2020-02") & (M <= "2020-05"); flow[hit] -= 2.5                                                                # 갑자기 식은 넉 달
    K = {"생산": (.5, 1.0), "수출": (1.0, 2.5), "소매판매": (.4, 1.0), "소비심리": (.9, 2.0), "기업경기": (.8, 1.8), "카드이용": (.5, 1.0), "고용": (.15, .3), "전력": (.3, 1.2)}   # 흐름을 따르는 세기, 잡음
    m = pd.DataFrame({"월": M.astype(str)})
    for k, (a, b) in K.items(): g = a * flow + r.normal(0, b, len(M)) + (.15 if k not in ("소비심리", "기업경기") else 0); lv = 100 * np.cumprod(1 + g / 100); m[k] = (100 + g * 2 if k in ("소비심리", "기업경기") else lv).round(1)
    q = pd.Series(flow, M)[:"2026-09"]; q = q.groupby(q.index.asfreq("Q")).mean(); final = .6 + .45 * q + r.normal(0, .15, len(q)); first = final + r.normal(0, .2, len(q))
    put(m, "monthly"); put(pd.DataFrame({"분기": q.index.astype(str), "속보치": first.round(1).values, "확정치": final.round(1).values}), "gdp")

# 3) 의사록 ─ 지어낸 은행의 지어낸 회의록. 2025년부터 새 말(관세·집값)이 나와서 옛 문장만 배운 모형이 낯설어한다
HOT, COOL = ["소비자물가가", "근원물가가", "임금이", "가계대출이", "소비가"], ["실업률이", "연체율이", "재고가", "불확실성이", "폐업이"]
HOT2, COOL2 = ["집값이", "환율이", "수입물가가"], ["관세 부담이", "미분양이"]
UP, DOWN = ["빠르게 늘었다", "오름세를 이어 갔다", "예상보다 높아졌다", "다시 커졌다"], ["빠르게 줄었다", "내림세를 이어 갔다", "예상보다 낮아졌다", "한풀 꺾였다"]
FLAT = ["위원들은 해외 경제 상황을 점검하였다", "관련 부서가 금융시장 동향을 보고하였다", "위원들은 다음 회의에서 자료를 더 살펴보기로 하였다", "성장률은 지난 전망과 비슷하였다", "일부 위원은 통계의 작성 방법을 물었다", "자금시장은 대체로 안정된 모습이었다"]
def minutes():
    r = np.random.default_rng(SEED + 2); days = [f"{y}-{m:02d}-15" for y in range(2022, 2027) for m in (1, 2, 4, 5, 7, 8, 10, 11)]; s, rate, Dc, Lb = .5, 2.0, [], []
    pick = lambda x: x[r.integers(len(x))]
    for d in days:
        s = .8 * s + r.normal(0, .35); new = d >= "2025"; L = []
        for _ in range(int(r.integers(28, 37))):
            u = r.random()
            if u < .35: L.append((pick(FLAT), "중립")); continue
            hawk = r.random() < 1 / (1 + np.exp(-2 * s)); up = r.random() < .6; pool = (HOT if hawk == up else COOL) + ((HOT2 if hawk == up else COOL2) * 2 if new else [])
            t = f"{pick(pool)} {pick(UP if up else DOWN)}"
            if r.random() < .2: t = f"{pick(['재고가', '소비가', '실업률이'])} {pick(['늘었으나', '줄었으나'])} {t}"                         # 앞뒤가 다른 말
            L.append((t, "매파" if hawk else "비둘기파"))
        step = .25 if s > .45 else -.25 if s < -.45 else 0.0; rate += step
        Dc.append((d, " ".join(f"{t}." for t, _ in L[:3]) + f" 위원회는 기준금리를 {rate:.2f}%로 " + ("올리기로" if step > 0 else "내리기로" if step < 0 else "유지하기로") + " 하였다. " + " ".join(f"{t}." for t, _ in L[3:]), step))
        for i in r.choice(len(L), 5, replace=False):
            t, a = L[i]; two = [a if r.random() > .05 else pick([x for x in ("매파", "비둘기파", "중립") if x != a]) for _ in range(2)]; Lb.append((d, t, *two))             # 사람도 가끔 다르게 본다
    put(pd.DataFrame(Dc, columns=["회의일", "회의록", "금리변화"]), "minutes"); put(pd.DataFrame(Lb, columns=["회의일", "문장", "답1", "답2"]), "labels")
if __name__ == "__main__": os.makedirs(OUT, exist_ok=True); guarantee(); growth(); minutes()
