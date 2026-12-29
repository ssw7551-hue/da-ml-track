import warnings; warnings.filterwarnings("ignore")
"""K-데이터: 한국 금융·공공 데이터를 본뜬 교육용 가상 데이터 (numpy·pandas만, 시드 하나로 재현)

실제 데이터가 아니에요. 실제 공개 데이터의 '모양'(컬럼, 단위, 응답 형식, 함정)을 그대로 흉내 내고,
교재에서 배우는 현상을 '숨은 정답'으로 심어 두었어요. 진짜 데이터로 바꾸는 법은 '데이터 카드' 절에 있어요.

  make_kcard()         K1m 가상 카드사 DB  (고객·카드·가맹점·승인·청구·민원)        ← 공개 원본 없음, 순수 교육용
  make_app_events()    K1m 카드 앱 이벤트 로그 (GA4/Firebase 내보내기 형식)
  make_card_region()   K1  지역·업종·성별·연령대별 월 카드 소비 (공공데이터포털 집계표 형식)
  make_card_region_raw() K1 기관 두 곳의 원본 파일 (컬럼명·결측 표기·인코딩이 서로 다름)
  make_guarantee()     K2  정책금융 보증 건 단위 (신용보증기금·지역신보 공공데이터 형식)
  make_macro()         K3  월별 거시 지표 (ECOS·KOSIS 형식, 기준금리만 실제 경로 근사)
  datalab_search()     K4  네이버 데이터랩 검색어 트렌드 API 흉내 (요청마다 최댓값 100)
  make_steam_log()     K5  Steam 동접자 수집 로그 (10분 간격, 호출 실패로 빈 구간)
"""
import json
import numpy as np, pandas as pd

SIDO = ["서울", "경기", "부산", "인천", "대구", "대전", "광주", "울산", "세종",
        "강원", "충북", "충남", "전북", "전남", "경북", "경남", "제주"]
SIDO_P = np.array([.19, .26, .065, .057, .046, .029, .028, .022, .008, .03, .032, .042, .035, .035, .05, .064, .013])
SIDO_P = SIDO_P / SIDO_P.sum()
# 업종 대분류: (중분류 목록, 평균 결제액(원), 비중)
INDUSTRY = {"음식": (["한식", "카페", "패스트푸드", "주점"], 18000, .27),
            "유통": (["편의점", "대형마트", "슈퍼마켓"], 32000, .24),
            "온라인쇼핑": (["종합몰", "오픈마켓", "배달앱"], 41000, .17),
            "교통": (["주유", "택시", "대중교통"], 29000, .09),
            "의료": (["병원", "약국"], 47000, .07),
            "생활서비스": (["미용", "세탁", "통신"], 38000, .07),
            "여가": (["숙박", "여행사", "공연·영화"], 86000, .05),
            "교육": (["학원", "서적"], 152000, .04)}
AGE = ["20대", "30대", "40대", "50대", "60대이상"]


def _rid(r, n, prefix, k=9):
    """겹치지 않는 문자 ID (prefix + 숫자)"""
    x = r.choice(10 ** k, n, replace=False)
    return np.array([f"{prefix}{v:0{k}d}" for v in x])


# ─────────────────────────────────────────────────────────── K1m 가상 카드사 DB
def make_kcard(seed=2026, n_people=15000):
    """가상 카드사 DB (2023-09 ~ 2025-08, 2025-09 이후는 적재 중단으로 몇 건만)

    숨은 정답
    - 단위 함정: 한 사람이 카드를 여러 장(약 12%) → card_id로 세면 고객 수가 부풀려짐. 실제 사람은 person_id
    - 1:N 구조: 할부 거래는 청구(billing) 행이 회차마다 생김 → 승인과 청구를 바로 조인하면 행 증식
    - 취소: 취소 거래는 음수 금액의 별도 행(orig_txn_id로 원거래 연결)
    - 품질: 처리완료인데 완료일 결측, complaint_id 중복, 결제액 0원, 완료일 < 접수일, 승인·청구 합계 불일치(약 1%)
    - 적시성: 2025-09 이후 거래 급감(적재 중단) / 2024-11 초 세일 행사 주간 급증과 민원 처리 지연
    - 활성화: 기간 안 신규 발급 카드는 첫 사용까지 걸리는 날과 휴면 비율이 발급 채널마다 다름(앱이 가장 빠름)
    - 신호: 민원이 처리기한보다 늦게 끝날수록 만족도 하락. 응답은 불만 고객이 더 많이 남김(응답 편향)
    """
    r = np.random.default_rng(seed)
    # ── 고객(사람)
    pid = _rid(r, n_people, "P", 8)
    age = r.choice(AGE, n_people, p=[.17, .22, .25, .22, .14])
    sido = r.choice(SIDO, n_people, p=SIDO_P)
    join = pd.Timestamp("2015-01-01") + pd.to_timedelta(r.integers(0, 3800, n_people), unit="D")
    customers = pd.DataFrame({"person_id": pid, "gender": r.choice(["M", "F"], n_people),
                              "age_band": age, "sido": sido, "join_date": join.normalize()})
    # ── 카드: 사람당 1장(88%) 또는 2~3장
    n_cards = 1 + (r.random(n_people) < 0.12) * r.integers(1, 3, n_people)
    owner = np.repeat(np.arange(n_people), n_cards)
    N_C = len(owner)
    issue = pd.Timestamp("2023-09-01") - pd.to_timedelta(r.integers(0, 1500, N_C), unit="D")
    # 신규 발급 일부(앱 퍼널·코호트용): 기간 안 발급
    new = r.random(N_C) < 0.35
    issue = np.where(new, pd.Timestamp("2023-09-01") + pd.to_timedelta((r.random(N_C) ** 0.8 * 720).astype(int), unit="D"), issue)
    issue = pd.DatetimeIndex(issue)
    cards = pd.DataFrame({"card_id": _rid(r, N_C, "C", 9), "person_id": pid[owner],
                          "product": r.choice(["신용", "체크"], N_C, p=[.62, .38]),
                          "issue_date": issue.normalize(),
                          "issue_channel": r.choice(["앱", "웹", "영업점", "제휴"], N_C, p=[.46, .18, .2, .16])})
    # ── 가맹점
    n_m = 1500
    ind_names = list(INDUSTRY); ind_p = np.array([INDUSTRY[k][2] for k in ind_names]); ind_p /= ind_p.sum()
    m_l = r.choice(ind_names, n_m, p=ind_p)
    m_m = np.array([r.choice(INDUSTRY[k][0]) for k in m_l])
    merchants = pd.DataFrame({"merchant_id": _rid(r, n_m, "M", 7), "industry_l": m_l, "industry_m": m_m,
                              "sido": r.choice(SIDO, n_m, p=SIDO_P)})
    merchants.loc[r.choice(n_m, 25, replace=False), "industry_m"] = None              # 업종 결측
    m_pop = 1 / np.arange(1, n_m + 1) ** 0.9; r.shuffle(m_pop); m_pop /= m_pop.sum()  # 인기 가맹점 쏠림
    # ── 승인 거래: 카드마다 활동성이 다름, 시간 흐름에 따라 성장
    start, end = pd.Timestamp("2023-09-01"), pd.Timestamp("2025-08-31")
    days = (end - start).days
    activity = r.gamma(0.9, 1.0, N_C)
    n_tx = 60000
    card_pick = r.choice(N_C, n_tx, p=activity / activity.sum())
    u = r.random(n_tx) ** 0.7
    ts = start + pd.to_timedelta((u * days * 86400).astype(int), unit="s")
    # 첫 사용(활성화)까지 걸리는 날: 채널마다 다르고, 일부는 끝내 안 씀(휴면). 기간 안 신규 발급 카드에만 적용
    ch = cards["issue_channel"].values
    lag_mean = pd.Series({"앱": 3.0, "웹": 6.0, "영업점": 12.0, "제휴": 20.0})[ch].values
    never = r.random(N_C) < pd.Series({"앱": .10, "웹": .16, "영업점": .24, "제휴": .33})[ch].values
    act = issue + pd.to_timedelta(np.where(new, r.exponential(lag_mean) * 86400, 3600).astype(int), unit="s")
    act = pd.DatetimeIndex(np.where(new & never, pd.Timestamp("2100-01-01"), act))
    keep = (ts >= act[card_pick]) & (ts <= end + pd.Timedelta(days=1))
    card_pick, ts = card_pick[keep], ts[keep]
    first = np.where(new & (act <= end))[0]                                              # 활성화한 신규 카드의 첫 결제
    card_pick = np.r_[card_pick, first]; ts = pd.DatetimeIndex(np.r_[ts.values, act[first].values])
    sale = r.choice(N_C, 1800, p=activity / activity.sum())                            # 2024-11 세일 주간 급증
    ts_sale = pd.Timestamp("2024-11-01") + pd.to_timedelta(r.integers(0, 10 * 86400, 1800), unit="s")
    late = r.choice(N_C, 24)                                                            # 2025-09 이후 적재 중단
    ts_late = pd.Timestamp("2025-09-01") + pd.to_timedelta(r.integers(0, 45 * 86400, 24), unit="s")
    card_pick = np.r_[card_pick, sale, late]; ts = pd.DatetimeIndex(np.r_[ts.values, ts_sale.values, ts_late.values])
    o = np.argsort(ts.values); card_pick, ts = card_pick[o], ts[o]
    N = len(ts)
    mer = r.choice(n_m, N, p=m_pop)
    online_sale = (ts >= pd.Timestamp("2024-11-01")) & (ts < pd.Timestamp("2024-11-11"))
    mer[online_sale] = r.choice(np.where(m_l == "온라인쇼핑")[0], online_sale.sum())
    base = np.array([INDUSTRY[k][1] for k in m_l])[mer]
    amount = (base * np.exp(r.normal(0, 0.75, N)) / 100).round() * 100
    amount[r.choice(N, 6, replace=False)] = 0                                           # 품질: 0원
    is_credit = (cards["product"].values[card_pick] == "신용")
    inst = np.where(is_credit & (amount >= 50000),
                    r.choice([0, 2, 3, 6, 12], N, p=[.55, .15, .15, .1, .05]), 0)
    channel = np.where(np.isin(m_l[mer], ["온라인쇼핑"]), r.choice(["온라인", "간편결제"], N, p=[.45, .55]),
                       r.choice(["오프라인", "간편결제"], N, p=[.85, .15]))
    txn_id = _rid(r, N, "T", 10)
    txns = pd.DataFrame({"txn_id": txn_id, "card_id": cards.card_id.values[card_pick],
                         "merchant_id": merchants.merchant_id.values[mer], "approved_at": ts,
                         "amount": amount.astype(int), "installment": inst, "channel": channel,
                         "txn_type": "승인", "orig_txn_id": None})
    # 취소(약 2.5%): 음수 금액 별도 행
    ci = np.sort(r.choice(N, int(N * 0.025), replace=False))
    canc = txns.iloc[ci].copy()
    canc["orig_txn_id"] = canc.txn_id.values
    canc["txn_id"] = _rid(r, len(ci), "X", 10)
    canc["approved_at"] = canc.approved_at + pd.to_timedelta(r.integers(600, 5 * 86400, len(ci)), unit="s")
    canc["amount"] = -canc.amount
    canc["txn_type"] = "취소"
    txns = pd.concat([txns, canc]).sort_values("approved_at").reset_index(drop=True)
    # ── 청구(1:N): 할부면 회차마다 한 행, 일시불은 1행. 할인 적용 거래는 할인액만큼 덜 청구
    ok = txns[(txns.txn_type == "승인") & ~txns.txn_id.isin(canc.orig_txn_id)]
    k = np.maximum(ok.installment.values, 1)
    rows = np.repeat(np.arange(len(ok)), k)
    seq = np.concatenate([np.arange(1, x + 1) for x in k])
    disc = np.where(r.random(len(ok)) < 0.08, (ok.amount.values * 0.05).round(-1), 0)
    due = ok.amount.values - disc
    mism = r.random(len(ok)) < 0.011                                                   # 품질: 합계 불일치
    due = np.where(mism, due * r.uniform(0.9, 1.1, len(ok)), due)
    per = (due / k).round()
    bill_amt = per[rows]
    billing = pd.DataFrame({"txn_id": ok.txn_id.values[rows], "bill_seq": seq,
                            "bill_month": (ok.approved_at.dt.to_period("M").values[rows] + seq).astype(str),
                            "bill_amount": bill_amt.astype(int), "discount": np.where(seq == 1, disc[rows], 0).astype(int)})
    # ── 민원: 처리기한(유형별) 대비 늦을수록 만족도 하락, 응답은 불만 쪽이 더 많이
    n_cp = 9000
    cp_card = r.choice(N_C, n_cp, p=activity / activity.sum())
    recv = start + pd.to_timedelta((r.random(n_cp) ** 0.75 * days * 86400).astype(int), unit="s")
    sale_cp = (recv >= pd.Timestamp("2024-11-01")) & (recv < pd.Timestamp("2024-11-25"))
    ctype = r.choice(["결제오류", "부정사용", "수수료", "혜택·포인트", "앱 오류"], n_cp, p=[.28, .14, .16, .27, .15])
    limit = pd.Series(ctype).map({"결제오류": 5, "부정사용": 10, "수수료": 7, "혜택·포인트": 7, "앱 오류": 3}).values
    far = np.isin(customers.sido.values[owner[cp_card]], ["강원", "제주", "전남", "경북"])
    mult = pd.Series(ctype).map({"결제오류": .9, "부정사용": 1.8, "수수료": 1.1, "혜택·포인트": 1.1, "앱 오류": .6}).values   # 부정사용은 조사가 길고 들쭉날쭉
    took = np.maximum(0.3, r.gamma(2.2, 2.2 * mult, n_cp) + 2.0 * far + sale_cp * r.gamma(2, 3.5, n_cp) + r.normal(0, 1, n_cp))
    resolved = recv + pd.to_timedelta((took * 86400).astype(int), unit="s")
    due_at = (recv + pd.to_timedelta(limit, unit="D")).normalize() + pd.Timedelta(hours=18)
    status = np.where(recv > pd.Timestamp("2025-08-20"), r.choice(["처리완료", "처리중"], n_cp, p=[.3, .7]), "처리완료")
    resolved = pd.Series(resolved).where(status == "처리완료")
    miss = r.choice(np.where(status == "처리완료")[0], 8, replace=False)
    resolved.iloc[miss] = pd.NaT                                                        # 품질: 완료인데 완료일 없음
    back = r.choice(np.where(resolved.notna())[0], 5, replace=False)
    resolved.iloc[back] = recv[back] - pd.to_timedelta(r.integers(1, 4, 5), unit="D")   # 품질: 완료일 < 접수일
    late_d = (resolved - pd.Series(due_at)).dt.total_seconds().values / 86400
    late_c = np.clip(np.nan_to_num(late_d, nan=0), 0, 20)
    mu = 4.2 - 0.16 * late_c - 0.4 * (ctype == "부정사용") - 1.2 * (status != "처리완료")
    sat = np.clip(np.round(mu + r.normal(0, 0.85, n_cp)), 1, 5)
    p_resp = 0.22 + 0.1 * (sat <= 2) + 0.004 * late_c * 10 / 2                         # 불만일수록 응답 많음
    sat = np.where((r.random(n_cp) < np.clip(p_resp, 0, .9)) & (status == "처리완료"), sat, np.nan)   # 설문은 처리 완료 뒤에만
    cid = _rid(r, n_cp, "Q", 8)
    dup = r.choice(n_cp, 60, replace=False); cid[dup[30:]] = cid[dup[:30]]              # 품질: 같은 complaint_id
    complaints = pd.DataFrame({"complaint_id": cid, "card_id": cards.card_id.values[cp_card],
                               "complaint_type": ctype, "received_at": recv, "due_at": due_at,
                               "resolved_at": resolved.values, "status": status, "satisfaction": sat})
    first = np.arange(n_cp); a, b = dup[:30], dup[30:]; first[np.maximum(a, b)] = np.minimum(a, b)
    complaints = complaints.iloc[first].reset_index(drop=True)                          # 품질: 같은 민원이 두 번 적재됨(내용까지 같음)
    return dict(customers=customers, cards=cards, merchants=merchants, txns=txns,
                billing=billing, complaints=complaints)


def check_kcard(T):
    """명세 대조: 심은 성질이 들어갔는지 숫자로 확인"""
    c, cd, t, b, q = T["customers"], T["cards"], T["txns"], T["billing"], T["complaints"]
    return {"사람": len(c), "카드": len(cd), "승인·취소 행": len(t), "청구 행": len(b), "민원 행": len(q),
            "카드 2장 이상 사람 비율": round(float((cd.groupby("person_id").size() > 1).mean()), 3),
            "청구 2행 이상 거래 비율": round(float((b.groupby("txn_id").size() > 1).mean()), 3),
            "취소 행": int((t.txn_type == "취소").sum()),
            "처리완료·완료일 결측": int(((q.status == "처리완료") & q.resolved_at.isna()).sum()),
            "완료일<접수일": int((q.resolved_at < q.received_at).sum()),
            "0원 승인": int((t.amount == 0).sum()),
            "중복 complaint_id 행": int(q.complaint_id.duplicated().sum()),
            "2025-09 이후 거래": int((t.approved_at >= "2025-09-01").sum()),
            "만족도 응답률": round(float(q.satisfaction.notna().mean()), 3)}


def make_app_events(seed=2026, n_users=6000):
    """카드 앱 이벤트 로그 (2024-11-01 ~ 2025-01-31, GA4/Firebase BigQuery 내보내기 형식)
    퍼널: screen_view → card_detail_view → apply_start → identity_verify → apply_submit
    event_params는 [{key, value{string_value,int_value}}] 리스트. 앱(mobile)과 웹(desktop)의 단계별 전환이 다름"""
    r = np.random.default_rng(seed + 1)
    rows = []
    start = pd.Timestamp("2024-11-01")
    users = [f"{r.integers(10**9, 10**10)}.{r.integers(10**9, 10**10)}" for _ in range(n_users)]
    device = r.choice(["mobile", "desktop"], n_users, p=[.72, .28])
    screens = ["/home", "/benefit", "/card/list", "/card/detail/101", "/card/detail/202", "/event", "/mypage"]
    for i, uid in enumerate(users):
        app = device[i] == "mobile"
        for s in range(1 + r.poisson(0.7)):
            t = start + pd.Timedelta(seconds=int(r.integers(0, 92 * 86400)))
            sid = int(r.integers(10**9, 2 * 10**9))
            steps = ["screen_view"]
            if r.random() < (0.44 if app else 0.31): steps.append("card_detail_view")
            if len(steps) == 2 and r.random() < (0.23 if app else 0.27): steps.append("apply_start")
            if len(steps) == 3 and r.random() < (0.57 if app else 0.41): steps.append("identity_verify")
            if len(steps) == 4 and r.random() < (0.83 if app else 0.77): steps.append("apply_submit")
            for name in ["screen_view"] * r.poisson(2) + steps:
                t = t + pd.Timedelta(seconds=int(r.gamma(2, 40)))
                params = [{"key": "ga_session_id", "value": {"string_value": None, "int_value": sid}},
                          {"key": "screen_name", "value": {"string_value": screens[int(r.integers(0, len(screens)))], "int_value": None}}]
                rows.append((t.strftime("%Y%m%d"), int(t.value // 1000), name, uid, device[i], params))
    ev = pd.DataFrame(rows, columns=["event_date_raw", "event_timestamp", "event_name", "user_pseudo_id", "device_category", "event_params"])
    ev.insert(0, "event_date", pd.to_datetime(ev.pop("event_date_raw")).dt.strftime("%Y-%m-%d"))
    return ev.sort_values("event_timestamp").reset_index(drop=True)


# ─────────────────────────────────────────────────────────── K1 지역·업종 카드 소비 집계
def _month_index(a="2019-01", b="2025-12"):
    return pd.period_range(a, b, freq="M")


def make_card_region(seed=2026):
    """월 × 시도 × 업종대분류 × 성별 × 연령대 카드 이용 집계 (2019-01 ~ 2025-12)
    컬럼: 기준년월('YYYYMM' 문자열)·시도명·업종대분류·성별·연령대·이용건수·이용금액(천원)

    숨은 정답
    - 계절성: 설·추석 달 유통·음식 증가, 12월 온라인쇼핑 증가, 7~8월 여가 증가
    - 2020-03 ~ 2021-12 여가 급감(감염병 시기), 온라인쇼핑은 계단식 증가
    - 가상 정책(실제 아님): '지역화폐 할인 확대' — 강원·전북·전남·경북 4개 도의 음식·유통 업종에 2023-07부터 약 +6%
    - 금액 분포는 오른쪽 꼬리(로그 정규에 가까움)
    """
    r = np.random.default_rng(seed + 10)
    M = _month_index(); ind = list(INDUSTRY)
    idx = pd.MultiIndex.from_product([M, SIDO, ind, ["남", "여"], AGE], names=["m", "sido", "ind", "sex", "age"])
    df = idx.to_frame(index=False)
    t = (df.m.dt.year - 2019) * 12 + df.m.dt.month - 1
    mon = df.m.dt.month.values
    pop = pd.Series(SIDO_P, SIDO)[df.sido].values
    share = pd.Series({k: v[2] for k, v in INDUSTRY.items()})[df.ind].values
    age_w = pd.Series([.8, 1.1, 1.25, 1.1, .75], AGE)[df.age].values
    sex_w = np.where(df.sex == "여", 1.04, 0.96)
    base = 3.6e9 * pop * share * age_w * sex_w * (1 + 0.035) ** (t / 12)
    holiday = np.isin(df.m.astype(str), ["2019-02", "2019-09", "2020-01", "2020-10", "2021-02", "2021-09", "2022-01", "2022-09",
                                         "2023-01", "2023-09", "2024-02", "2024-09", "2025-01", "2025-10"])
    season = 1 + 0.12 * holiday * np.isin(df.ind, ["유통", "음식"]) + 0.15 * (mon == 12) * (df.ind == "온라인쇼핑") \
               + 0.2 * np.isin(mon, [7, 8]) * (df.ind == "여가") - 0.04 * (mon == 2)
    covid = (df.m >= pd.Period("2020-03", "M")) & (df.m <= pd.Period("2021-12", "M"))
    shock = 1 - 0.42 * covid * (df.ind == "여가") - 0.08 * covid * (df.ind == "음식") \
              + 0.22 * (df.m >= pd.Period("2020-03", "M")) * (df.ind == "온라인쇼핑")
    treat = df.sido.isin(["강원", "전북", "전남", "경북"]) & df.ind.isin(["음식", "유통"])
    post = df.m >= pd.Period("2023-07", "M")
    policy = 1 + 0.06 * (treat & post)
    region_trend = pd.Series(r.normal(0, 0.004, len(SIDO)), SIDO)[df.sido].values * t.values
    amt = base * season * shock * policy * np.exp(region_trend + r.normal(0, 0.03, len(df)))
    avg = pd.Series({k: v[1] for k, v in INDUSTRY.items()})[df.ind].values * np.exp(r.normal(0, 0.05, len(df)))
    cnt = np.maximum(1, np.round(amt / avg * 1000)).astype(int)
    out = pd.DataFrame({"기준년월": df.m.dt.strftime("%Y%m"), "시도명": df.sido, "업종대분류": df.ind,
                        "성별": df.sex, "연령대": df.age, "이용건수": cnt, "이용금액": np.round(amt).astype(np.int64)})
    return out


def make_card_region_raw(seed=2026):
    """같은 집계를 두 기관이 서로 다른 모양으로 낸 원본 파일 (bytes)
    A기관: CSV(cp949), 영문 대문자 컬럼, 금액 단위 천원, 결측은 '-'
    B기관: CSV(utf-8-sig), 한글 컬럼, 금액 단위 원, 성별 'M/F', 일부 연령대 표기 '60대 이상'
    반환: {"A_card_2024.csv": bytes, "B_card_2024.csv": bytes}"""
    r = np.random.default_rng(seed + 11)
    d = make_card_region(seed)
    d = d[d.기준년월.str.startswith("2024")]
    a = d[d.시도명.isin(SIDO[:9])].rename(columns={"기준년월": "BASE_YM", "시도명": "CTPRVN_NM", "업종대분류": "INDUTY_NM",
                                                  "성별": "SEXDSTN", "연령대": "AGRDE", "이용건수": "USE_CNT", "이용금액": "USE_AMT"})
    a = a.astype({"USE_CNT": object, "USE_AMT": object})
    a.loc[a.sample(frac=0.004, random_state=1).index, "USE_AMT"] = "-"
    b = d[d.시도명.isin(SIDO[9:])].copy()
    b["이용금액"] = b.이용금액 * 1000
    b["성별"] = b.성별.map({"남": "M", "여": "F"})
    b["연령대"] = b.연령대.replace({"60대이상": "60대 이상"})
    b = b.rename(columns={"기준년월": "년월", "시도명": "시도", "업종대분류": "업종", "이용금액": "이용금액(원)"})
    b.loc[b.sample(frac=0.003, random_state=2).index, "이용건수"] = np.nan
    return {"A_card_2024.csv": a.to_csv(index=False).encode("cp949"),
            "B_card_2024.csv": b.to_csv(index=False).encode("utf-8-sig")}


# ─────────────────────────────────────────────────────────── K2 정책금융 보증
KSIC = {"제조업": .26, "도매및소매업": .24, "숙박및음식점업": .14, "건설업": .1,
        "정보통신업": .08, "전문과학기술서비스업": .07, "운수및창고업": .06, "기타서비스업": .05}


def make_guarantee(seed=2026, n=30000):
    """보증 건 단위 데이터 (보증일자 2019-01 ~ 2024-12, 보증 후 12개월 사고 여부)
    컬럼: 보증번호·보증일자·업종·시도·기업규모·업력·매출액(백만원)·부채비율(%)·신용점수·대표자연령·보증금액(백만원)·보증비율(%)·사고여부·사고일자

    숨은 정답 (평균 사고율 약 5%)
    - 부채비율↑·신용점수↓ → 사고↑ (로그 선형), 업력은 U자(2년 미만·30년 이상이 높음)
    - 숙박및음식점업·건설업이 높음, 정보통신업이 낮음
    - 빈티지 충격: 2022-07 ~ 2023-06 보증분은 금리 인상기로 사고율이 약 1.6배 (특히 부채비율 높은 곳)
    - 2024년 하반기 보증분은 관측 12개월이 안 차서 사고여부가 덜 익음(우측 절단) → 사고율이 낮아 보이는 함정
    - 매출액 결측 약 3%(신생 기업일수록), 부채비율 극단값(자본잠식 음수 포함)
    """
    r = np.random.default_rng(seed + 20)
    d0 = pd.Timestamp("2019-01-01"); span = (pd.Timestamp("2024-12-31") - d0).days
    date = d0 + pd.to_timedelta(r.integers(0, span + 1, n), unit="D")
    ind = r.choice(list(KSIC), n, p=np.array(list(KSIC.values())) / sum(KSIC.values()))
    size = r.choice(["소상공인", "소기업", "중기업"], n, p=[.55, .33, .12])
    age_y = np.round(np.clip(r.gamma(1.6, 5.5, n), 0.2, 45), 1)
    sales = np.round(np.exp(r.normal(6.0, 1.1, n) + 0.9 * (size == "소기업") + 2.0 * (size == "중기업") + 0.15 * np.log1p(age_y)), 1)
    debt = np.round(np.exp(r.normal(4.9, 0.7, n)), 1)
    neg = r.random(n) < 0.012
    debt[neg] = -np.round(r.uniform(5, 300, neg.sum()), 1)                               # 자본잠식(음수)
    score = np.round(np.clip(r.normal(720, 95, n) - 0.12 * (np.clip(debt, 0, 900) - 150) + 4 * np.minimum(age_y, 10), 350, 1000)).astype(int)
    ceo = np.clip(np.round(r.normal(49, 9.5, n)), 23, 80).astype(int)
    amt = np.round(np.clip(sales * r.uniform(0.08, 0.3, n), 5, 3000), 0)
    ratio = r.choice([85, 90, 95, 100], n, p=[.45, .3, .15, .1])
    z_debt = (np.log(np.clip(debt, 1, None)) - 4.9) / 0.7
    z_score = (score - 720) / 95
    vint = (date >= pd.Timestamp("2022-07-01")) & (date < pd.Timestamp("2023-07-01"))
    ind_eff = pd.Series({"숙박및음식점업": .45, "건설업": .35, "도매및소매업": .1, "제조업": 0, "운수및창고업": .1,
                         "기타서비스업": .15, "전문과학기술서비스업": -.15, "정보통신업": -.35})[ind].values
    logit = (-3.35 + 0.55 * z_debt - 0.75 * z_score + 0.9 * (age_y < 2) + 0.35 * (age_y > 30) + ind_eff
             + 0.47 * vint + 0.25 * vint * (z_debt > 1) + 1.1 * neg - 0.25 * (size == "중기업"))
    p = 1 / (1 + np.exp(-logit))
    y = r.random(n) < p
    acc_day = date + pd.to_timedelta(r.integers(30, 365, n), unit="D")
    cutoff = pd.Timestamp("2025-06-30")
    y = y & (acc_day <= cutoff)                                                          # 아직 관측 안 된 사고는 0으로 보임
    sales_obs = sales.copy(); sales_obs[r.random(n) < 0.02 + 0.08 * (age_y < 1)] = np.nan
    out = pd.DataFrame({"보증번호": _rid(r, n, "G", 9), "보증일자": date.normalize(), "업종": ind,
                        "시도": r.choice(SIDO, n, p=SIDO_P), "기업규모": size, "업력": age_y,
                        "매출액": sales_obs, "부채비율": debt, "신용점수": score, "대표자연령": ceo,
                        "보증금액": amt, "보증비율": ratio, "사고여부": y.astype(int),
                        "사고일자": pd.Series(acc_day).where(y).dt.normalize().values})
    return out.sort_values("보증일자").reset_index(drop=True)


# ─────────────────────────────────────────────────────────── K3 거시 지표
# 한국은행 기준금리 변경(실제 경로를 월 단위로 근사, 시행 월 기준)
_BOK = [("2010-01", 2.00), ("2010-07", 2.25), ("2010-11", 2.50), ("2011-01", 2.75), ("2011-03", 3.00), ("2011-06", 3.25),
        ("2012-07", 3.00), ("2012-10", 2.75), ("2013-05", 2.50), ("2014-08", 2.25), ("2014-10", 2.00), ("2015-03", 1.75),
        ("2015-06", 1.50), ("2016-06", 1.25), ("2017-11", 1.50), ("2018-11", 1.75), ("2019-07", 1.50), ("2019-10", 1.25),
        ("2020-03", 0.75), ("2020-05", 0.50), ("2021-08", 0.75), ("2021-11", 1.00), ("2022-01", 1.25), ("2022-04", 1.50),
        ("2022-05", 1.75), ("2022-07", 2.25), ("2022-08", 2.50), ("2022-10", 3.00), ("2022-11", 3.25), ("2023-01", 3.50),
        ("2024-10", 3.25), ("2024-11", 3.00), ("2025-02", 2.75), ("2025-05", 2.50)]


def make_macro(seed=2026):
    """월별 거시 지표 (2010-01 ~ 2025-12). 기준금리는 실제 결정 경로를 월 단위로 근사, 나머지는 생성값(실제 통계 아님)
    컬럼: 시점(YYYYMM)·기준금리·주담대금리·소비자물가지수(2020=100)·실업률·가계대출잔액(조원)·원달러환율"""
    r = np.random.default_rng(seed + 30)
    M = _month_index("2010-01", "2025-12")
    br = pd.Series(np.nan, index=M)
    for m, v in _BOK: br[pd.Period(m, "M")] = v
    br = br.ffill()
    n = len(M); t = np.arange(n)
    mort = br.values + 1.6 + 0.15 * np.sin(t / 9) + np.cumsum(r.normal(0, 0.03, n)) * 0.3
    mort = pd.Series(mort, index=M).shift(2).bfill().values                            # 시장금리는 기준금리를 2개월쯤 뒤따름
    infl = 0.0015 + 0.0035 * ((M >= pd.Period("2021-06", "M")) & (M <= pd.Period("2023-03", "M"))) + r.normal(0, 0.0015, n)
    cpi = 100 * np.exp(np.cumsum(infl)); cpi = cpi / cpi[M.get_loc(pd.Period("2020-06", "M"))] * 100
    unemp = 3.6 + 0.3 * np.sin(2 * np.pi * (M.month.values - 2) / 12) * -1 + 0.9 * ((M >= pd.Period("2020-03", "M")) & (M <= pd.Period("2021-03", "M"))) \
            - 0.006 * t / 12 + r.normal(0, 0.12, n)
    g = 0.0055 - 0.0018 * (br.values - 1.5) + r.normal(0, 0.002, n)
    hh = 750 * np.exp(np.cumsum(g))
    anc = {"2010-01": 1150, "2014-06": 1030, "2016-02": 1210, "2018-04": 1070, "2020-03": 1230, "2021-05": 1120,
           "2022-10": 1420, "2023-07": 1280, "2024-04": 1370, "2024-12": 1450, "2025-12": 1420}
    ax = [M.get_loc(pd.Period(k, "M")) for k in anc]
    fx = np.interp(t, ax, list(anc.values())) + np.cumsum(r.normal(0, 6, n)) * 0.5 + r.normal(0, 8, n)
    return pd.DataFrame({"시점": M.strftime("%Y%m"), "기준금리": br.values, "주담대금리": np.round(mort, 2),
                         "소비자물가지수": np.round(cpi, 2), "실업률": np.round(unemp, 1),
                         "가계대출잔액": np.round(hh, 1), "원달러환율": np.round(fx, 1)})


# ─────────────────────────────────────────────────────────── K4 네이버 데이터랩 흉내
_KW = {"예금": (60, "rate"), "적금": (75, "rate"), "정기예금": (35, "rate"), "파킹통장": (18, "rate"),
       "주택담보대출": (55, "mort"), "주담대": (25, "mort"), "전세대출": (40, "mort"), "신용대출": (45, "credit"),
       "청년도약계좌": (0, "youth"), "청년희망적금": (0, "youth2"), "ISA": (20, "isa"), "연금저축": (22, "pension"),
       "금리": (90, "rate"), "기준금리": (30, "rate"), "카드추천": (28, "card"), "체크카드": (24, "card"),
       "신용점수": (33, "credit"), "연말정산": (40, "tax"), "소비쿠폰": (0, "coupon"), "지역화폐": (14, "local")}


def _latent(kw, days, r):
    base, kind = _KW.get(kw, (10, "other"))
    t = np.arange(len(days)); doy = days.dayofyear.values; dow = days.dayofweek.values
    br = pd.Series({pd.Period(m, "M"): v for m, v in _BOK}).sort_index()
    rate = br.reindex(pd.period_range("2010-01", "2026-12", freq="M")).ffill().reindex(days.to_period("M")).values
    v = np.full(len(days), float(base))
    if kind == "rate": v = v * (1 + 0.45 * (rate - 1.5))
    if kind == "mort": v = v * (1 + 0.25 * (rate - 1.5)) * (1 + 0.12 * np.isin(days.month, [3, 9]))
    if kind == "youth": v = np.where(days >= "2023-06-15", 120 * np.exp(-(days - pd.Timestamp("2023-06-15")).days.values / 40) + 15, 0)
    if kind == "youth2": v = np.where((days >= "2022-02-21") & (days < "2022-03-15"), 160, 0) + np.where(days >= "2022-03-15", 6, 0) + np.where(days >= "2024-02-01", 18 * np.exp(-np.clip((days - pd.Timestamp("2024-02-21")).days.values, 0, None) / 25), 0)
    if kind == "isa": v = v * (1 + 1.5 * ((days >= "2016-03-14") & (days < "2016-04-30"))) * (1 + 0.4 * (days.year >= 2021))
    if kind == "pension": v = v * (1 + 0.8 * (days.month == 12))
    if kind == "tax": v = v * (0.2 + 2.5 * np.isin(days.month, [1]) + 1.0 * np.isin(days.month, [12, 2]))
    if kind == "card": v = v * (1 + 0.15 * np.sin(2 * np.pi * doy / 365))
    if kind == "coupon": v = np.where((days >= "2025-06-20") & (days < "2025-10-01"), 80 * np.exp(-np.abs((days - pd.Timestamp("2025-07-21")).days.values) / 18), 0)
    if kind == "local": v = v * (1 + 0.6 * ((days >= "2020-04-01") & (days < "2020-09-01")))
    v = v * (1 + 0.08 * (dow < 5)) * np.exp(r.normal(0, 0.06, len(days)))
    return np.clip(v, 0, None)


def datalab_search(body, seed=2026):
    """네이버 데이터랩 검색어 트렌드 API(POST /search-trend/v1/search)의 응답을 흉내 낸 함수
    body: {"startDate","endDate","timeUnit"(date|week|month),"keywordGroups":[{"groupName","keywords":[...]}], "device","gender","ages"}
    규칙(실제 API와 같음): 주제어 묶음 최대 5개·묶음당 검색어 최대 20개, 시작일 2016-01-01 이후,
    응답 ratio는 '이 요청 안에서' 가장 큰 구간 값을 100으로 둔 상대 비율. 값이 0인 구간은 응답에서 빠질 수 있음"""
    groups = body["keywordGroups"]
    if len(groups) > 5: raise ValueError("keywordGroups는 최대 5개예요 (HTTP 400)")
    if any(len(g["keywords"]) > 20 for g in groups): raise ValueError("묶음당 검색어는 최대 20개예요 (HTTP 400)")
    s, e = pd.Timestamp(body["startDate"]), pd.Timestamp(body["endDate"])
    if s < pd.Timestamp("2016-01-01"): raise ValueError("startDate는 2016-01-01 이후여야 해요 (HTTP 400)")
    days = pd.date_range(s, e, freq="D")
    unit = body.get("timeUnit", "date")
    ages = body.get("ages") or []
    age_w = 1.0
    if ages:  # 연령 코드 1~11: 3=19-24, 4=25-29, 5=30-34 ... 젊은 층 비중을 거칠게 반영
        age_w = len(ages) / 11
    sums = {}
    for g in groups:
        tot = np.zeros(len(days))
        for kw in g["keywords"]:
            rr = np.random.default_rng(seed + sum(map(ord, kw)))
            full = pd.date_range("2016-01-01", "2026-12-31", freq="D")
            lat = pd.Series(_latent(kw, full, rr), index=full).loc[s:e].values
            if ages and _KW.get(kw, (0, ""))[1] in ("youth", "youth2"):
                lat = lat * (3.0 if set(ages) & {"3", "4"} else 0.2)
            tot += lat * age_w
        ser = pd.Series(tot, index=days)
        if unit == "week": ser = ser.groupby(ser.index.to_period("W-SUN").start_time).sum()
        elif unit == "month": ser = ser.groupby(ser.index.to_period("M").start_time).sum()
        sums[g["groupName"]] = (g, ser)
    mx = max(float(ser.max()) for _, ser in sums.values()) or 1.0
    results = []
    for name, (g, ser) in sums.items():
        data = [{"period": d.strftime("%Y-%m-%d"), "ratio": round(float(v / mx * 100), 5)} for d, v in ser.items() if v > 0]
        results.append({"title": name, "keywords": g["keywords"], "data": data})
    return {"startDate": body["startDate"], "endDate": body["endDate"], "timeUnit": unit, "results": results}


# ─────────────────────────────────────────────────────────── K5 Steam 동접자 수집 로그
def steam_current_players(appid, at, r):
    """ISteamUserStats/GetNumberOfCurrentPlayers 호출 흉내. (http_status, json 또는 None)"""
    at = pd.Timestamp(at)
    if r.random() < 0.012: return 429, None                                              # 호출 한도 초과
    if r.random() < 0.006: return 500, None
    base = {730: 900000, 570: 620000, 1172470: 95000, 2358720: 130000, 1086940: 60000}.get(appid, 20000)
    hour = (at.hour + 9) % 24                                                              # KST 기준 저녁에 많음
    diurnal = 0.62 + 0.38 * np.cos(2 * np.pi * (hour - 21) / 24)
    weekend = 1.12 if at.dayofweek >= 5 else 1.0
    sale = 1.0 + 0.35 * ((at >= pd.Timestamp("2025-06-26")) & (at < pd.Timestamp("2025-07-10"))) * np.exp(-(at - pd.Timestamp("2025-06-26")).days / 6)
    n = int(base * diurnal * weekend * sale * np.exp(r.normal(0, 0.03)))
    return 200, {"response": {"player_count": n, "result": 1}}


def make_steam_log(appids=(730, 570, 1172470), start="2025-06-15", days=30, every_min=10, seed=2026):
    """10분 간격으로 수집한 로그. 실패한 호출(429·500)과 점검 시간(통째로 비는 구간)이 섞여 있음
    컬럼: requested_at(UTC)·appid·http_status·player_count"""
    r = np.random.default_rng(seed + 40)
    ts = pd.date_range(start, periods=int(days * 24 * 60 / every_min), freq=f"{every_min}min")
    outage = (ts >= pd.Timestamp("2025-07-01 22:00")) & (ts < pd.Timestamp("2025-07-02 03:30"))   # 수집기 중단
    rows = []
    for t, off in zip(ts, outage):
        if off: continue
        for a in appids:
            st, js = steam_current_players(a, t, r)
            rows.append((t, a, st, js["response"]["player_count"] if js else np.nan))
    return pd.DataFrame(rows, columns=["requested_at", "appid", "http_status", "player_count"])


if __name__ == "__main__":
    import time
    t = time.time(); T = make_kcard(); print(check_kcard(T), round(time.time() - t, 1), "s")
    t = time.time(); E = make_app_events(); print(E.shape, E.event_name.value_counts().to_dict(), round(time.time() - t, 1), "s")
    t = time.time(); R = make_card_region(); print(R.shape, round(time.time() - t, 1), "s"); print(R.head(3).to_string())
    raw = make_card_region_raw(); print({k: len(v) for k, v in raw.items()})
    t = time.time(); G = make_guarantee(); print(G.shape, G.사고여부.mean().round(4), round(time.time() - t, 1), "s")
    print(G.groupby(G.보증일자.dt.year).사고여부.mean().round(4).to_dict())
    print(make_macro().tail(3).to_string())
    res = datalab_search({"startDate": "2022-01-01", "endDate": "2025-11-30", "timeUnit": "month",
                          "keywordGroups": [{"groupName": "예적금", "keywords": ["예금", "적금"]}, {"groupName": "청년도약", "keywords": ["청년도약계좌"]}]})
    print([max(d["ratio"] for d in g["data"]) for g in res["results"]])
    S = make_steam_log(); print(S.shape, S.http_status.value_counts().to_dict())
