p = "site/index.html"; s = open(p, encoding="utf-8").read()
R = [
 ('"data": "Fashion-MNIST (torchvision) · NSMC 네이버 영화 리뷰 감성 데이터 · Olist 리뷰 텍스트"',
  '"data": "Fashion-MNIST (torchvision) · NSMC 네이버 영화 리뷰 감성 데이터 · K2 정책금융 보증(표 데이터 MLP vs 부스팅, 교육용 가상) · K카드 일별 승인(1D CNN·분위수 예측) · 상담 후기 합성 문장(순서 모형)"'),
 ('"data": "NYC TLC 연간 Trip Record (수천만 행, BigQuery 공개 데이터셋 또는 TLC 공식 Parquet) · 매장·사용자 반복 측정 데이터 · Olist 리뷰 기반 검색·RAG"',
  '"data": "K1 지역·업종 카드소비 월별 Parquet(BigQuery ML·Spark 실습, 실제로는 공공데이터포털 원본으로 교체) · K2 보증(실험 추적·DML·모니터링·공정성) · K카드 민원·가맹점 반복 측정(혼합효과·경험적 베이즈) · 카드사 FAQ·민원 기반 검색·RAG"'),
 ('수천만 행 데이터(NYC TLC 연간 또는 GA4)를 BigQuery·Spark로 처리', '대용량 데이터(K1 카드소비 Parquet로 연습한 뒤 공공데이터포털 원본 파일로 교체)를 BigQuery·Spark로 처리'),
 ('"title": "Olist 리뷰 감성 분류: 딥러닝이 정말 필요한가", "scene": "커머스 운영팀이 \'부정 리뷰를 자동으로 골라 CS에 넘기고 싶다\'고 해요.',
  '"title": "민원·후기 문장 분류: 딥러닝이 정말 필요한가", "scene": "카드사 소비자보호팀이 \'불만 민원을 자동으로 골라 담당 부서에 바로 넘기고 싶다\'고 해요.'),
 ('"data": "Olist 리뷰 텍스트 (포르투갈어, 별점을 라벨로) · NSMC 네이버 영화 리뷰 (한국어 연습용)"',
  '"data": "NSMC 네이버 영화 리뷰 (한국어, 0·1 라벨 공개, 본 학습용) · K카드 민원 유형(교육용 가상, 유형을 라벨로 한 파이프라인 연습)"'),
 ('"do": "별점 1~2를 부정, 4~5를 긍정으로 정하고(3은 제외 여부를 근거와 함께), TF-IDF + 로지스틱 기준선 점수를 먼저 재요."',
  '"do": "NSMC의 label(0 부정·1 긍정)을 그대로 쓰되 라벨 기준을 한 줄로 적고(애매한 문장 처리 규칙 포함), 금융 민원에 옮길 때 \'불만\'을 무엇으로 정의할지도 적어요. TF-IDF + 로지스틱 기준선 점수를 먼저 재요."'),
 ('"data": "NYC TLC 연간 Trip Record 또는 GA4 (BigQuery) · 선택: Q4 기업여신 확장 (OpenDART 전 상장사)"',
  '"data": "K1 지역·업종 카드소비(교육용 가상 → 공공데이터포털 원본으로 교체, BigQuery) · K2 보증·K카드 · 선택: Q4 기업여신 확장 (OpenDART 전 상장사)"'),
 ('- Q7: Fashion-MNIST(torchvision), NSMC 네이버 영화 리뷰(ratings_train.txt: id, document, label), Olist 리뷰 텍스트',
  '- Q7: Fashion-MNIST(torchvision), NSMC 네이버 영화 리뷰(ratings_train.txt: id, document, label), K2 보증(표 데이터 MLP·전이학습 2019~21 → 2022~23·업종 임베딩), K카드 일별 승인(1D CNN·분위수 예측·랜덤워크 기준선), 상담 후기 합성 문장(\'안\' 부정, LSTM·어텐션·트랜스포머). K-데이터는 교육용 가상이라 숫자를 실제 시장 수치로 인용하지 않게 안내'),
 ('- Q8: NYC TLC 연간 Trip Record(BigQuery 공개 데이터셋 또는 TLC 공식 Parquet, 테이블·열 이름은 실행 전 스키마로 확인), 매장·사용자 반복 측정 데이터(시뮬레이션 가능), 캠페인 로그(DML), Olist 리뷰 기반 검색·RAG, 선택: Q6 이탈 모형 서빙',
  '- Q8: K1 지역·업종 카드소비(BigQuery에 my_ds.card_region으로 올리거나 월별 Parquet로 Spark, 실제 공공데이터포털 파일은 열 이름을 실행 전 스키마로 확인), K2 보증(실험 추적·DML 전액 보증 효과·반기 모니터링·대표자 연령 공정성·FastAPI 서빙), K카드(민원 만족도 시도 혼합효과·가맹점 취소율 경험적 베이즈·신규 고객 다음 달 재이용 SQL·SQLite 에이전트), 카드사 FAQ·민원 기반 검색·RAG(교육용 가상 문장)'),
]
for a, b in R:
    assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
open(p, "w", encoding="utf-8").write(s); print("ok")
