"""2권: 절 교체 밖의 문구 수정. (field, old, new). field = body | meta(JSON 문자열 안에서 교체, 따옴표·줄바꿈 없는 조각만)"""
CC_NOTE = "K카드 앱 실험(가상)"
P = {}
P["q2-ci"] = [
    ("body", "### 비율과 비율 차이: Cookie Cats 예\nCookie Cats는 게임의 첫 관문 위치를 30레벨(A)과 40레벨(B)로 나눠 실험한 공개 데이터예요. 공개 분석들에서 알려진 7일 리텐션은 A 19.02%(44,700명), B 18.20%(45,489명)예요(직접 데이터로 확인해 보세요).",
     "### 비율과 비율 차이: 카드 앱 실험 예\nK카드 앱에서 혜택 안내 화면을 첫 화면(A)에 둘지 세 번째 화면(B)에 둘지 나눠 실험했다고 해요(교육용 가상 실험). 7일 안에 앱을 다시 연 비율(7일 재방문율)은 A 19.02%(44,700명), B 18.20%(45,489명)예요."),
    ("body", "# 출력: 0.0082 0.0031 0.0133   → 30레벨이 0.3~1.3%p 높다", "# 출력: 0.0082 0.0031 0.0133   → A가 0.3~1.3%p 높다"),
    ("meta", "Cookie Cats A/B 데이터 (Kaggle)", "Kohavi, Tang & Xu, Trustworthy Online Controlled Experiments (2020) 3장"),
    ("meta", "https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing", "https://experimentguide.com/"),
    ("meta", "DataFrame `df`(version, retention_7: True/False)로 버전별 리텐션과", "DataFrame `df`(version: A/B, revisit_7: True/False)로 버전별 7일 재방문율과"),
    ("meta", "g = df.groupby(\\\"version\\\")[\\\"retention_7\\\"]", "g = df.groupby(\\\"version\\\")[\\\"revisit_7\\\"]"),
    ("meta", "g.loc[\\\"gate_30\\\"], g.loc[\\\"gate_40\\\"]", "g.loc[\\\"A\\\"], g.loc[\\\"B\\\"]"),
]
P["q2-chisq"] = [
    ("body", "### Cookie Cats 7일 리텐션", "### 카드 앱 실험의 7일 재방문"),
    ("body", "tab = np.array([[8502, 36198],     # gate_30: 유지, 이탈\n                [8279, 37210]])    # gate_40",
     "tab = np.array([[8502, 36198],     # A(혜택 안내 첫 화면): 재방문, 미방문\n                [8279, 37210]])    # B(세 번째 화면)"),
    ("body", "(칸 수는 공개된 비율 19.02%·18.20%로 복원한 값이에요.)", "(신뢰구간 절의 K카드 앱 가상 실험과 같은 숫자예요. 재방문율 19.02%·18.20%.)"),
]
P["q2-srm"] = [
    ("body", "print(stats.chisquare([44700, 45489]))      # Cookie Cats 공개 데이터의 그룹 인원", "print(stats.chisquare([44700, 45489]))      # 카드 앱 가상 실험의 그룹 인원 (50:50 설계)"),
    ("body", "Cookie Cats는 약 9만 명에서 0.4%p 차이인데 $p \\approx 0.009$예요. 데이터 수집 방식이 공개되지 않아 원인은 알 수 없지만,",
     "이 실험은 약 9만 명에서 두 그룹 비중이 49.6% 대 50.4%인데 $p \\approx 0.009$예요. 가상 데이터라 원인을 정해 두진 않았지만,"),
]
