"""v80: API 수집 실습 4절 (q4-apiportal, q4-apikosis, q4-apidatalab, q4-apisteam). 본문 + 메타."""
CREDIT = "수집처 목록과 포트폴리오 방향은 데땃쥐(@daily.gg.zip)의 노션 가이드 「포트폴리오 데이터 총정리.zip」을 요약·재구성했어요(원문은 개인 학습용이라 옮겨 적지 않았어요)."
DOC = "> **문서 기준 코드예요.** 이 교재를 만든 환경에서는 해당 사이트에 접속할 수 없어서 실제 호출로 검증하지 못했어요. 주소·파라미터·한도는 2026년 12월 공식 문서 기준이고 바뀔 수 있으니, **사용 전 공식 문서에서 다시 확인**해요."
B, M = {}, {}

# ───────────────────────────── 1. 공공데이터포털
B["q4-apiportal"] = r'''
### 왜 직접 수집해요
포트폴리오에서 '남들이 다 쓴 캐글 CSV'와 '내가 API로 모은 한국 공공데이터'는 출발선이 달라요. 직접 모으면 **수집 조건·시점·전처리를 내가 설명할 수 있고**, 면접에서 "이 데이터는 어디서 났고 믿을 만한가요?"라는 질문에 답이 생겨요. 이 절과 다음 세 절은 수집처 네 곳(공공데이터포털, KOSIS·ECOS, 네이버 데이터랩, Steam)을 하나씩 다뤄요.

### 공공데이터포털 OpenAPI 쓰는 순서
1. **회원가입 → 원하는 데이터의 '활용신청'**. 대부분 자동 승인이고, 일부는 기관 심사가 있어요.
2. **인증키 확인**: 마이페이지에 '일반 인증키'가 Encoding·Decoding 두 가지로 보여요. `requests`처럼 파라미터를 알아서 인코딩하는 라이브러리에는 **Decoding 키**를 넘겨요. Encoding 키를 넘기면 두 번 인코딩돼 `SERVICE_KEY_IS_NOT_REGISTERED_ERROR`가 나는 경우가 많아요.
3. **개발계정과 운영계정**: 처음에는 개발계정이라 일일 호출 수가 작게(데이터마다 다름, 보통 1,000 ~ 10,000건) 묶여 있어요. 더 필요하면 활용사례를 등록하고 운영계정으로 바꿔 한도를 늘려요.
4. **문서의 요청 변수 표**를 보고 `pageNo`, `numOfRows`, 응답 형식(`type=json` 또는 `_type=json`, `returnType=json` 등 API마다 이름이 달라요)을 맞춰요.

''' + DOC + r'''

```python skip
import os, requests
KEY = os.environ["DATA_GO_KR_KEY"]                       # Decoding 키를 환경변수로 (코드·깃허브에 직접 적지 않기)
URL = "https://apis.data.go.kr/<기관코드>/<서비스명>/<오퍼레이션>"   # 활용신청한 API 문서의 '요청주소'
def call(page, rows=1000):
    r = requests.get(URL, params={"serviceKey": KEY, "pageNo": page, "numOfRows": rows, "type": "json"}, timeout=30)
    r.raise_for_status()
    body = r.json()["response"]
    assert body["header"]["resultCode"] == "00", body["header"]["resultMsg"]   # 200 OK여도 본문에 오류가 올 수 있어요
    return body["body"]
```

### 페이지를 끝까지 모으고, 행 수로 검증하기
대부분의 공공 API는 한 번에 최대 1,000행 안팎만 돌려주고, 응답에 **전체 건수(`totalCount`)**를 같이 줘요. 그래서 수집 코드는 ① 첫 페이지로 전체 건수를 알고 ② 필요한 페이지 수만큼 돌고 ③ **모은 행 수 = totalCount**인지 확인하는 세 단계예요. 아래는 K2 보증 데이터를 공공데이터포털 응답 모양으로 감싼 가짜 `call()`로 같은 루프를 돌려 봐요. 진짜 API로 바꿀 땐 `call()`만 위 함수로 바꾸면 돼요.

```python
import json, math, time, datetime as dt, pandas as pd
from kdata import make_guarantee
G = make_guarantee(seed=2026).head(2350).assign(보증일자=lambda d: d.보증일자.dt.strftime("%Y%m%d"))
def call(page, rows=1000):                                  # 공공데이터포털 응답 모양 흉내
    part = G.iloc[(page - 1) * rows: page * rows]
    items = json.loads(part.to_json(orient="records", force_ascii=False))
    return {"items": {"item": items}, "numOfRows": rows, "pageNo": page, "totalCount": len(G)}

first = call(1); total = first["totalCount"]; pages = math.ceil(total / first["numOfRows"])
rows = list(first["items"]["item"])
for p in range(2, pages + 1):
    rows += call(p)["items"]["item"]; time.sleep(0)         # 진짜 API면 0.1~0.5초 쉬어 가며
df = pd.DataFrame(rows)
meta = {"수집일시": "2026-12-04T10:00:00+09:00", "요청": {"numOfRows": 1000}, "totalCount": total, "모은 행": len(df), "페이지": pages}
print(meta); print("검증:", len(df) == total, "| 보증번호 중복:", int(df.보증번호.duplicated().sum()))
```
```output
<<OUT>>
```

**읽기**: 전체 2,350건을 1,000건씩 3페이지에 나눠 받았고, 모은 행 수가 totalCount와 같아요. 페이지 루프에서 가장 흔한 버그는 **마지막 페이지를 빼먹거나**(`range(1, pages)`), **같은 페이지를 두 번 받는 것**이라, 행 수와 키 중복을 꼭 같이 확인해요. `수집일시`와 요청 조건을 메타 정보로 남겨 두면 README의 재현성 칸이 저절로 채워져요.

### 받은 그대로(raw) 먼저 저장하기
```python skip
import pathlib, json
out = pathlib.Path("data/raw/guarantee") / dt.date.today().isoformat(); out.mkdir(parents=True, exist_ok=True)
(out / "rows.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows), encoding="utf-8")
(out / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
```
원본을 날짜별 폴더에 **고치지 않고** 쌓고, 정리(형 변환·결측 처리)는 다음 단계 코드에서 해요. 그래야 정리 규칙을 바꿔도 다시 호출하지 않고 처음부터 돌릴 수 있어요.

### 이용 조건 확인
데이터마다 **공공누리 유형**(1유형: 출처표시, 2유형: +상업적 이용 금지, 3유형: +변경 금지, 4유형: 둘 다)이 붙어 있어요. 개인 포트폴리오는 대개 비상업이라 괜찮지만, 원본 파일을 깃허브에 다시 올려도 되는지는 유형과 데이터별 조건을 확인해요. 애매하면 **원본 대신 수집 코드와 출처 링크**를 올려요.
'''
M["q4-apiportal"] = {"min": 25, "goals": ["공공데이터포털 활용신청·인증키(Encoding/Decoding)·개발/운영 계정의 차이를 설명한다", "pageNo·numOfRows·totalCount로 전체 페이지를 모으고 행 수·키 중복으로 수집을 검증한다", "받은 원본을 날짜별로 고치지 않고 저장하고, 수집 일시·조건을 메타 정보로 남긴다"],
 "practice": "공공기관 DA 직무 과제나 공모전에서 공공데이터포털은 거의 항상 나와요. '수집 코드 + 원본 폴더 + 메타 정보 + 행 수 검증'을 한 세트로 깃허브에 올리면, 분석 결과 이전에 데이터를 다루는 습관을 보여 줄 수 있어요.",
 "pitfalls": "- Encoding 키를 requests에 넘겨 두 번 인코딩되는 것(SERVICE_KEY_IS_NOT_REGISTERED_ERROR)\n- HTTP 200만 보고 본문 resultCode를 확인하지 않는 것\n- 마지막 페이지를 빼먹거나 같은 페이지를 두 번 받아 행 수가 totalCount와 다른데 모르는 것\n- 인증키를 노트북에 직접 적어 공개 저장소에 올리는 것\n- 개발계정 일일 한도를 넘겨 중간에 끊긴 데이터를 전체인 줄 아는 것\n",
 "exercises": [
  {"kind": "계산", "q": "totalCount가 48,350이고 numOfRows 최대가 1,000이에요. 필요한 호출 수는? 개발계정 일일 한도가 1,000회라면 하루에 다 받을 수 있나요? 매일 새로 받아 갱신하려면요?", "a": "$\\lceil 48{,}350 / 1{,}000 \\rceil = 49$회예요. 한도 1,000회 안이라 하루에 충분해요. 매일 전체를 다시 받아도 49회라 괜찮지만, 변경분만 받는 조건(기간 파라미터)이 있으면 그걸 써서 호출과 상대 서버 부담을 줄여요."},
  {"kind": "코드", "q": "`rows`에 모은 결과에서 '수집이 완전한지'를 확인하는 검사 세 가지를 코드로 쓰세요.", "a": "```python\nassert len(rows) == total                       # 1) 건수\nassert df.보증번호.is_unique                     # 2) 키 중복 없음(같은 페이지 두 번 받기 방지)\nassert df.보증일자.min() >= \"20190101\"          # 3) 요청한 기간 안\n```\n세 번째는 기간 파라미터를 줬을 때 기관이 범위를 넘는 행을 섞어 주는 경우를 잡아요."},
  {"kind": "해석", "q": "공공누리 제3유형 데이터를 받아 결측을 채우고 열 이름을 바꿔 깃허브에 CSV로 올리려고 해요. 괜찮나요?", "a": "3유형은 '변경 금지' 조건이 있어서, 가공한 파일을 원본처럼 재배포하는 건 조건에 걸릴 수 있어요. 원본은 올리지 말고 수집·가공 코드와 출처 링크만 올리거나, 분석 결과(집계표·그림)만 출처와 함께 올리는 쪽이 안전해요. 정확한 범위는 데이터별 이용 조건을 확인해요."},
  {"kind": "해석", "q": "HTTP 상태 코드는 200인데 데이터가 0건이에요. 무엇부터 확인하나요?", "a": "본문의 resultCode·resultMsg부터 봐요. 공공 API는 인증 오류나 파라미터 오류도 200으로 돌려주고 본문에 오류 코드를 넣는 경우가 많아요. 그다음 요청 파라미터(날짜 형식 YYYYMMDD 여부, 지역 코드)와 활용신청 승인 상태를 확인해요."}],
 "more": [{"label": "공공데이터포털 (활용신청·인증키·이용 조건)", "url": "https://www.data.go.kr/"}, {"label": "공공누리 유형 안내", "url": "https://www.kogl.or.kr/"}, {"label": CREDIT}]}

# ───────────────────────────── 2. KOSIS + ECOS
B["q4-apikosis"] = r'''
### 두 통계 창구
- **KOSIS(국가통계포털)**: 통계청과 여러 기관의 승인통계를 모은 곳이에요. 통계표마다 **기관 ID(orgId)와 통계표 ID(tblId)**가 있고, OpenAPI는 '통계표 선택 → URL 생성' 화면에서 만든 주소를 그대로 쓰는 방식이 가장 쉬워요.
- **ECOS(한국은행 경제통계시스템)**: 금리·통화·환율·물가 같은 경제 통계예요. 주소가 `/api/StatisticSearch/{인증키}/json/kr/{시작번호}/{끝번호}/{통계표코드}/{주기}/{시작시점}/{끝시점}/{항목코드}` 꼴로 경로에 조건이 다 들어가요.

''' + DOC + r'''

```python skip
import os, requests
KEY = os.environ["ECOS_KEY"]
url = f"https://ecos.bok.or.kr/api/StatisticSearch/{KEY}/json/kr/1/1000/722Y001/M/201901/202512/0101000"   # 한국은행 기준금리(통계표·항목 코드는 ECOS '통계코드검색'에서 확인)
rows = requests.get(url, timeout=30).json()["StatisticSearch"]["row"]
```

### 받은 뒤 꼭 하는 세 가지
1. **값이 문자열이에요.** ECOS·KOSIS 모두 `DATA_VALUE`·`DT` 같은 값을 문자열로 주는 경우가 많아요. 숫자로 바꾸고, 바꾸지 못한 값(`-`, 빈칸)이 몇 개인지 세요.
2. **시점 형식을 통일해요.** `TIME`이 `202401`(월), `2024Q1`(분기), `2024`(연)처럼 주기마다 달라요. pandas Period로 바꿔 다른 표와 합쳐요.
3. **통계설명자료(메타데이터)를 읽어요.** 작성 방법·기준 연도(지수의 2020=100 같은)·개편 시점이 적혀 있어요. 기준 연도가 바뀐 시계열을 그대로 이으면 계단이 생겨요.

아래는 K3 거시 지표를 ECOS 응답 모양(값이 문자열)으로 바꾼 뒤, 정리해서 K1 카드소비 월 합계와 합쳐 봐요.

```python
import pandas as pd, numpy as np
from kdata import make_macro, make_card_region
mac = make_macro(seed=2026)
raw = [{"STAT_CODE": "722Y001", "ITEM_NAME1": "한국은행 기준금리", "UNIT_NAME": "연%", "TIME": t, "DATA_VALUE": f"{v:.2f}"}
       for t, v in zip(mac.시점, mac.기준금리)]
raw[5]["DATA_VALUE"] = "-"                                   # 실제로도 가끔 보이는 '값 없음' 표기
e = pd.DataFrame(raw)
e["value"] = pd.to_numeric(e.DATA_VALUE, errors="coerce"); e["month"] = pd.PeriodIndex(e.TIME, freq="M")
print("문자열 값:", type(raw[0]["DATA_VALUE"]).__name__, "| 숫자로 못 바꾼 값", int(e.value.isna().sum()), "개 →", e.loc[e.value.isna(), "TIME"].tolist())
R = make_card_region(seed=2026); k1 = R.groupby("기준년월").이용금액.sum()
k1.index = pd.PeriodIndex(k1.index, freq="M")
j = e.set_index("month")[["value"]].join(k1.rename("카드이용(천원)"), how="inner")
print(f"결합 결과 {len(j)}개월 ({j.index.min()} ~ {j.index.max()}) | 결합 전 ECOS {len(e)}개월, K1 {len(k1)}개월")
```
```output
<<OUT>>
```

**읽기**: ECOS 값은 문자열로 들어오고, `-` 같은 표기는 `to_numeric(errors="coerce")`로 결측이 돼요. 몇 개가 어느 시점에서 결측이 됐는지 출력해 두면 '조용히 사라진 값'을 막을 수 있어요. 두 표의 기간이 달라서 안쪽 결합(inner) 결과는 K1 기간(2019-01 ~ 2025-12)만 남아요. 결합 전후 개월 수를 같이 적는 습관이 1권 조인 점검과 같아요.

### 출처 표기
KOSIS는 출처 표기 형식을 안내하고 있어요. 보고서·README에 이 정도는 꼭 적어요.

```text
출처: 통계청, 「경제활동인구조사」, 2019.01~2025.12, 2026.12.04 검색 (KOSIS)
출처: 한국은행 경제통계시스템(ECOS), 「한국은행 기준금리」(722Y001), 2026.12.04 검색
```
검색일을 적는 이유는 통계가 **잠정치 → 확정치로 수정**되기 때문이에요. 같은 달 숫자가 나중에 바뀌어도, 내가 언제 받은 숫자로 분석했는지 남아요.
'''
M["q4-apikosis"] = {"min": 20, "goals": ["KOSIS 통계표 ID와 ECOS 경로형 주소의 구조를 읽고 필요한 통계를 찾는다", "문자열 값·시점 형식·기준 연도를 정리해 다른 데이터와 안전하게 결합한다", "출처 표기(기관·통계명·기간·검색일)를 보고서에 남긴다"],
 "practice": "금융 공공기관 DA 과제는 '우리 데이터 + 거시 지표' 결합이 기본이에요. 기준금리·물가·실업률을 ECOS·KOSIS에서 받아 합칠 때, 문자열 값과 잠정치 수정을 처리했다고 README에 적으면 실무 경험처럼 읽혀요.",
 "pitfalls": "- DATA_VALUE를 문자열 그대로 더하거나 정렬하는 것('10.0' < '9.5')\n- 기준 연도가 개편된 지수 시계열을 그대로 이어 계단을 만드는 것\n- 잠정치로 분석해 놓고 검색일을 안 적어, 나중에 숫자가 왜 다른지 설명하지 못하는 것\n- 주기(월·분기)가 다른 표를 날짜 문자열로 바로 조인하는 것\n",
 "exercises": [
  {"kind": "코드", "q": "TIME이 '2024Q1' 꼴인 분기 통계를 월별 K1과 합치려고 해요. 분기 값을 그 분기 세 달에 똑같이 붙이는 코드를 쓰세요.", "a": "```python\nq = e.assign(qtr=pd.PeriodIndex(e.TIME, freq=\"Q\"))\nk1m = k1.to_frame().assign(qtr=k1.index.asfreq(\"Q\"))\nj = k1m.merge(q[[\"qtr\", \"value\"]], on=\"qtr\", how=\"left\")\n```\n분기 값을 세 달에 나눠야 하는 합계형(예: 분기 매출)이라면 3으로 나누는 등 성격에 맞게 바꿔요."},
  {"kind": "해석", "q": "소비자물가지수를 2010년부터 받아 그렸더니 2021년에 갑자기 5% 떨어지는 계단이 보여요. 무엇을 의심하나요?", "a": "기준 연도 개편(예: 2015=100 → 2020=100)이 섞였을 가능성이 커요. 통계설명자료에서 개편 시점을 확인하고, 같은 기준 연도로 받은 시계열을 쓰거나 겹치는 기간의 비율로 연결(링크)해요."},
  {"kind": "해석", "q": "지난달 받은 실업률과 이번 달 다시 받은 실업률이 같은 달인데 0.1%p 달라요. 수집 코드가 틀렸나요?", "a": "코드보다 통계 수정(잠정치 → 확정치, 계절조정 재추정)일 가능성이 커요. 그래서 검색일을 적고 원본을 날짜별로 보관해요. 분석에는 최신 값을 쓰되, 보고서에 어떤 시점 자료인지 밝혀요."}],
 "more": [{"label": "KOSIS 공유서비스 (OpenAPI·출처 표기 안내)", "url": "https://kosis.kr/openapi/"}, {"label": "한국은행 ECOS Open API 개발 명세", "url": "https://ecos.bok.or.kr/api/"}, {"label": CREDIT}]}

# ───────────────────────────── 3. 네이버 데이터랩
B["q4-apidatalab"] = r'''
### 데이터랩 숫자는 '검색 건수'가 아니에요
네이버 데이터랩 검색어 트렌드 API는 **요청 하나 안에서 가장 큰 값을 100으로 둔 상대 비율(ratio)**을 돌려줘요. 그래서
- 같은 키워드도 **같이 넣은 다른 키워드가 바뀌면 숫자가 바뀌고**,
- 한 번에 주제어 묶음을 **최대 5개**까지만 넣을 수 있어서(묶음당 검색어 20개), 키워드가 6개 이상이면 요청을 나눠야 해요.

요청을 나눠 받은 결과를 그냥 이어 붙이면, 서로 다른 100을 기준으로 한 숫자를 섞게 돼요. 해결책은 **모든 요청에 같은 '기준 키워드'를 넣고**, 그 키워드 값으로 눈금을 맞추는 거예요.

$$\text{환산값} = \text{이번 요청의 값} \times \frac{\text{첫 요청의 기준 키워드 값}}{\text{이번 요청의 기준 키워드 값}}$$

''' + DOC + r'''

```python skip
import os, json, requests
H = {"X-Naver-Client-Id": os.environ["NAVER_ID"], "X-Naver-Client-Secret": os.environ["NAVER_SECRET"], "Content-Type": "application/json"}
def datalab(body):
    r = requests.post("https://openapi.naver.com/v1/datalab/search", headers=H, data=json.dumps(body), timeout=30)
    r.raise_for_status(); return r.json()
```

### 기준 키워드로 두 요청 이어 붙이기
교재의 `datalab_search()`는 위 API와 같은 요청·응답 모양에 같은 규칙(묶음 5개, 요청마다 최댓값 100)을 흉내 내요. 금융상품 키워드 8개를 두 요청으로 나눠 받고, 두 요청 모두에 '예금'을 기준으로 넣어요.

```python fig q4-datalab-anchor.png
import pandas as pd, matplotlib.pyplot as plt
from kdata import datalab_search as datalab
def req(words):
    body = {"startDate": "2022-01-01", "endDate": "2025-06-30", "timeUnit": "month", "keywordGroups": [{"groupName": w, "keywords": [w]} for w in words]}
    res = datalab(body)
    return pd.DataFrame({r["title"]: {d["period"]: d["ratio"] for d in r["data"]} for r in res["results"]}).fillna(0)
A = req(["예금", "금리", "적금", "주택담보대출", "신용대출"])
B = req(["예금", "ISA", "연금저축", "파킹통장", "전세대출"])
k = A["예금"] / B["예금"]                                       # 달마다 눈금 비율
Bc = B.mul(k, axis=0)                                            # B를 A 눈금으로 환산
print(f"요청별 최댓값: A {A.values.max():.0f}({A.max().idxmax()}), B {B.values.max():.0f}({B.max().idxmax()}) | 기준 '예금' 평균 A {A['예금'].mean():.1f} vs B {B['예금'].mean():.1f}")
C = req(["예금", "ISA"])                                          # 검증: 둘을 한 요청에 같이 넣은 결과
ratio_true = (C["ISA"] / C["예금"]).mean(); ratio_raw = (B["ISA"] / A["예금"]).mean(); ratio_conv = (Bc["ISA"] / A["예금"]).mean()
print(f"ISA/예금 비율: 한 요청(정답) {ratio_true:.3f} | 그냥 이어 붙임 {ratio_raw:.3f} | 기준 키워드 환산 {ratio_conv:.3f}")
fig, ax = plt.subplots(1, 2, figsize=(9, 3.2), sharey=True)
for a, (t, d) in zip(ax, [("그냥 이어 붙임", B), ("'예금' 기준으로 환산", Bc)]):
    a.plot(pd.to_datetime(A.index), A["예금"], label="예금 (요청 A)"); a.plot(pd.to_datetime(d.index), d["ISA"], label="ISA (요청 B)")
    a.set_title(t); a.legend(fontsize=8)
ax[0].set_ylabel("ratio")
plt.tight_layout()
```
```output
<<OUT>>
```
![기준 키워드 환산 전후](book/img/q4-datalab-anchor.png)

**읽기**: 두 요청 모두 최댓값은 100이지만 1등이 달라요(A는 '금리', B는 '예금'). 그래서 같은 '예금'이 A에서는 평균 56.3, B에서는 83.5로 찍혀요. 그냥 이어 붙이면 ISA ÷ 예금 비율이 0.438로, 한 요청에 같이 넣은 정답(0.295)보다 약 1.5배 부풀어요. '예금'으로 환산하면 0.295로 정답과 같아져요. 기준 키워드는 **모든 기간에 값이 0이 아니고, 너무 크지도 작지도 않은** 키워드로 골라요(값이 0인 달에는 비율을 못 구해요).

### 그 밖의 함정
- **0인 구간은 응답에서 빠질 수 있어요.** 기간 전체 달력과 맞춰 0을 채워요(위 코드의 `fillna(0)`).
- **연령 코드**는 1~11(5세 단위, 1 = 0~12세 … 11 = 60세 이상)이에요. 보고서의 '20대·30대'와 경계가 다르니 묶을 때 주의해요.
- 데이터랩은 **관심도**지 수요·가입이 아니에요. '검색이 늘었다 = 가입이 늘었다'로 쓰지 않아요.
'''
M["q4-apidatalab"] = {"min": 25, "goals": ["데이터랩 ratio가 요청마다 최댓값을 100으로 둔 상대 지수라는 점을 설명한다", "묶음 5개 제한 때문에 나눈 요청을 기준 키워드로 같은 눈금으로 환산하고, 한 요청 결과와 대조해 검증한다", "0 구간 누락·연령 코드·관심도와 수요의 차이 같은 해석 함정을 피한다"],
 "practice": "'금융상품 관심도' 포트폴리오의 핵심 차별점이 바로 이 환산이에요. 환산 전후 그래프를 나란히 넣고 '한 요청에 같이 넣은 값과 비교해 오차 몇 %'를 적으면, 데이터의 한계를 알고 다룬다는 걸 한눈에 보여 줄 수 있어요.",
 "pitfalls": "- 나눠 받은 요청의 ratio를 그대로 이어 붙이는 것\n- 기준 키워드로 값이 0인 달이 있는 키워드를 고르는 것(나눗셈 불가)\n- ratio를 검색 건수나 가입 수처럼 해석하는 것\n- 응답에서 빠진 0 구간을 채우지 않아 기간이 어긋나는 것\n",
 "exercises": [
  {"kind": "계산", "q": "요청 A에서 기준 키워드 값이 40, 요청 B에서 같은 달 기준 키워드 값이 80이에요. 요청 B의 'ISA' 값이 30이면 A 눈금으로 환산한 값은?", "a": "$30 \\times 40 / 80 = 15$예요. B에서는 더 큰 키워드가 없어서 기준 키워드가 상대적으로 크게(80) 찍혔고, 그만큼 B의 모든 값이 A보다 부풀어 있었던 거예요."},
  {"kind": "해석", "q": "기준 키워드로 '청년도약계좌'를 골랐더니 환산값이 이상하게 튀어요. 왜일까요?", "a": "이 키워드는 출시 전에는 0이고 출시 직후 급증했다 빠지는 모양이라, 0이거나 아주 작은 달에 나눗셈이 불안정해져요. 기준 키워드는 전 기간에 꾸준히 검색되는 일반어(예: '금리', '예금')가 좋아요."},
  {"kind": "코드", "q": "키워드 12개를 기준 키워드 하나와 함께 받으려면 요청이 몇 번 필요해요? 요청 목록을 만드는 코드를 쓰세요.", "a": "기준 키워드가 한 자리를 차지하니 요청마다 새 키워드는 4개예요. $\\lceil 12/4 \\rceil = 3$번이에요.\n```python\nkws = [...]  # 12개\nreqs = [[\"금리\"] + kws[i:i + 4] for i in range(0, len(kws), 4)]\n```"}],
 "more": [{"label": "네이버 개발자센터: 데이터랩 검색어 트렌드 API", "url": "https://developers.naver.com/docs/serviceapi/datalab/search/search.md"}, {"label": "네이버 데이터랩 (웹 화면에서 먼저 탐색)", "url": "https://datalab.naver.com/"}, {"label": CREDIT}]}

# ───────────────────────────── 4. Steam
B["q4-apisteam"] = r'''
### 왜 게임 API로 연습해요
금융·공공 데이터는 대부분 월·일 단위로 이미 집계돼 나와요. 반면 Steam의 동시접속자 API(`ISteamUserStats/GetNumberOfCurrentPlayers`)는 **지금 이 순간 값**만 줘서, 시계열을 만들려면 **내가 주기적으로 불러 쌓아야** 해요. 호출 한도·실패·재시도·빈 구간 처리를 한 번에 연습하기 좋은 '수집 파이프라인 연습장'이에요. 분석 주제가 금융이어도, 이 기술은 그대로 옮겨 써요.

''' + DOC + r'''

```python skip
import requests
def players(appid):
    r = requests.get("https://api.steampowered.com/ISteamUserStats/GetNumberOfCurrentPlayers/v1/", params={"appid": appid}, timeout=10)
    return r.status_code, (r.json() if r.ok else None)
```

### 1. 한도부터 계산해요
Steam Web API 이용약관은 **하루 10만 회** 안팎을 기준으로 안내해 왔어요(사용 전 공식 확인). 게임 3개를 10분마다 부르면 하루 $3 \times 144 = 432$회로 한도의 0.4%예요. 한도보다 중요한 건 **상대 서버에 부담을 주지 않는 간격**과 **실패했을 때 몰아서 재시도하지 않는 것**이에요.

### 2. 실패하면 기다렸다가 다시(지수 백오프)
```python
import numpy as np, pandas as pd
from kdata import steam_current_players
r = np.random.default_rng(7); waits = []
def fetch(appid, at, tries=3):
    for k in range(tries):
        st, js = steam_current_players(appid, at, r)
        if st == 200: return js["response"]["player_count"], k
        waits.append(2 ** k)                                   # 1초, 2초, 4초 … 기다렸다 재시도 (여기선 기록만)
    return None, tries
ts = pd.date_range("2025-06-20", periods=144 * 3, freq="10min")
res = [fetch(730, t) for t in ts]
fails_first = sum(k > 0 for _, k in res); lost = sum(v is None for v, _ in res)
print(f"호출 시점 {len(ts)}번 | 첫 시도 실패 {fails_first}번 → 재시도로 살린 값 {fails_first - lost}개, 끝내 못 받은 값 {lost}개 | 총 대기 {sum(waits)}초")
```
```output
<<OUT>>
```

### 3. 같은 걸 두 번 부르지 않기(캐싱)
같은 시점·같은 게임을 다시 부르면 값이 달라질 뿐 아니라 한도도 낭비해요. 수집기는 **(appid, 수집 시각)을 키로 원본을 저장**하고, 다시 돌릴 때 이미 있는 키는 건너뛰어요.

```python skip
import json, pathlib
def cached_fetch(appid, at):
    p = pathlib.Path(f"data/raw/steam/{appid}/{at:%Y%m%d%H%M}.json")
    if p.exists(): return json.loads(p.read_text())
    st, js = players(appid); p.parent.mkdir(parents=True, exist_ok=True)
    rec = {"requested_at": at.isoformat(), "status": st, "body": js}; p.write_text(json.dumps(rec)); return rec
```

### 4. 빈 구간을 정직하게 다루기
한 달치 수집 로그(`make_steam_log`)에는 429·500 실패와 수집기 중단 시간이 섞여 있어요. 실패한 칸은 결측으로 두고, **짧은 구멍은 보간해도 되지만 긴 구멍은 보간하지 않고 '수집 중단'으로 표시**해요.

```python
from kdata import make_steam_log
log = make_steam_log(seed=2026)
s = log[log.appid == 730].set_index("requested_at").player_count
full = s.reindex(pd.date_range(s.index.min(), s.index.max(), freq="10min"))      # 달력 맞추기: 빠진 행 되살리기
isna = full.isna(); run = isna.groupby((~isna).cumsum()).transform("sum").where(isna, 0)   # 칸마다 자기가 속한 구멍의 길이
filled = full.interpolate(limit_area="inside").where(run <= 2)                      # 20분(2칸) 이하 구멍만 채움
print(f"기대 {len(full):,}칸 | 실제 행 {len(s):,} | 결측 {int(isna.sum())}칸(실패 {int(s.isna().sum())} + 행 자체 없음 {len(full) - len(s)})")
print(f"가장 긴 구멍 {int(run.max())}칸 = {int(run.max()) * 10 / 60:.1f}시간 ({run.idxmax()} UTC부터) | 보간 후 남은 결측 {int(filled.isna().sum())}칸")
print(f"수집 커버리지 {1 - isna.mean():.3%}")
```
```output
<<OUT>>
```

**읽기**: 기대한 10분 칸 중 일부는 호출 실패로 값이 비었고, 일부는 **행 자체가 없어요**(수집기가 꺼진 시간). 로그 행만 세면 두 번째 종류를 놓치기 때문에 반드시 달력과 맞춰요. 20분 이하 구멍만 보간하면 수집기 중단 구간(33칸, 5.5시간)과 다른 긴 구멍은 결측(34칸)으로 남아, 그래프에서 끊긴 채로 보여요. 그게 정직한 그래프예요. pandas의 `interpolate(limit=2)`는 긴 구멍의 앞 2칸까지 채워 버리니, 위처럼 구멍 길이(`run`)로 직접 거르는 게 안전해요. README에는 **커버리지(%)와 가장 긴 구멍**을 적어요.

### SteamDB는 어떻게 써요
SteamDB 같은 집계 사이트는 **탐색과 내 수집 값의 육안 대조**에만 써요. 자동으로 긁어 오는 건 사이트 정책상 막혀 있거나 금지된 경우가 많고, 남의 가공 데이터를 내 수집 결과처럼 쓰는 것도 문제가 돼요.
'''
M["q4-apisteam"] = {"min": 25, "goals": ["호출 주기와 대상 수로 하루 호출량을 계산하고 한도·상대 서버 부담을 함께 판단한다", "실패한 호출을 지수 백오프로 재시도하고, (대상, 시각) 키로 원본을 캐싱한다", "수집 로그를 달력과 맞춰 실패 결측과 수집 중단 구간을 구분하고, 짧은 구멍만 보간한다"],
 "practice": "'수집 파이프라인' 포트폴리오는 분석 결과보다 운영 기록이 핵심이에요. 커버리지(%), 가장 긴 구멍, 재시도로 살린 값 수를 매일 남기는 표를 README 맨 위에 두면, 데이터 엔지니어링 감각을 보여 줄 수 있어요.",
 "pitfalls": "- 실패하면 바로 연달아 재시도해 한도와 상대 서버를 괴롭히는 것\n- 로그 행만 세서 수집기가 꺼진 시간(행 자체가 없음)을 놓치는 것\n- 긴 수집 중단 구간까지 선형 보간해 없는 데이터를 만들어 내는 것\n- 시각을 UTC와 KST 섞어 저장하는 것(저녁 피크가 아침으로 보임)\n- SteamDB 같은 집계 사이트를 자동으로 긁어 오는 것\n",
 "exercises": [
  {"kind": "계산", "q": "게임 20개를 5분마다 수집하고, 실패율이 2%이고 실패하면 최대 3번까지 시도해요. 하루 예상 호출 수는? 하루 10만 회 기준의 몇 %인가요?", "a": "기본 호출 $20 \\times 288 = 5{,}760$회예요. 재시도는 첫 실패 2%에서 한 번 더, 그중 2%가 또 한 번 더라 대략 $5{,}760 \\times (1 + 0.02 + 0.0004) \\approx 5{,}878$회, 기준의 약 5.9%예요."},
  {"kind": "코드", "q": "수집 로그에서 '연속 결측이 3칸(30분) 이상인 구간'의 시작·끝·길이를 표로 뽑는 코드를 쓰세요.", "a": "```python\ng = (~isna).cumsum()\nholes = full[isna].groupby(g[isna]).apply(lambda x: pd.Series({\"start\": x.index.min(), \"end\": x.index.max(), \"len\": len(x)}))\nprint(holes.unstack().query(\"len >= 3\"))\n```"},
  {"kind": "해석", "q": "동접자 그래프에서 매일 오전 6시쯤(KST)이 가장 높게 나와요. 이상한 점이 있나요?", "a": "게임 접속은 보통 저녁에 높아요. 수집 시각을 UTC로 저장해 놓고 KST로 착각했을 가능성이 커요(UTC 21시 = KST 오전 6시). 저장은 UTC로 통일하고, 그릴 때만 시간대를 바꿔요."}],
 "more": [{"label": "Steam Web API 이용약관", "url": "https://steamcommunity.com/dev/apiterms"}, {"label": "Steamworks 문서: GetNumberOfCurrentPlayers", "url": "https://partner.steamgames.com/doc/webapi/ISteamUserStats"}, {"label": CREDIT}]}

RAW = [
 ["q4-apiportal", "q4", 10, "eng", "API 수집 1: 공공데이터포털 OpenAPI", "활용신청과 인증키, 개발·운영 계정 한도를 이해하고, 페이지를 끝까지 모아 totalCount·키 중복으로 수집을 검증한 뒤 원본을 날짜별로 저장한다.", "공공기관 DA 과제와 공모전의 기본 재료예요. 직접 모은 데이터는 출처·시점·조건을 설명할 수 있어서 포트폴리오의 신뢰가 달라져요.", "공공데이터포털 개발가이드 (data.go.kr)", "도서관에서 책을 한 번에 10권씩만 빌려 주면, 전집이 몇 권인지 먼저 묻고 그만큼 여러 번 다녀오는 것과 같아요.", "HTTP 200만 보고 본문의 오류 코드를 확인하지 않거나, 모은 행 수를 totalCount와 맞춰 보지 않는 것."],
 ["q4-apikosis", "q4", 10, "eng", "API 수집 2: KOSIS·ECOS 통계 받기", "통계표 ID·경로형 주소로 통계를 받고, 문자열 값·시점 형식·기준 연도를 정리해 결합한 뒤 출처와 검색일을 표기한다.", "거시 지표는 금융 분석의 외생변수예요. 통계가 잠정치에서 수정된다는 점까지 다루면 실무 수준의 데이터 관리가 돼요.", "KOSIS 공유서비스·한국은행 ECOS Open API 개발 명세", "계량컵마다 눈금 단위가 다르면, 붓기 전에 단위부터 맞춰야 하는 것과 같아요.", "DATA_VALUE 문자열을 그대로 계산하거나, 기준 연도가 바뀐 지수를 그대로 이어 붙이는 것."],
 ["q4-apidatalab", "q4", 11, "eng", "API 수집 3: 네이버 데이터랩과 기준 키워드 환산", "요청마다 최댓값을 100으로 둔 상대 지수를, 모든 요청에 넣은 기준 키워드로 같은 눈금으로 환산하고 한 요청 결과와 대조해 검증한다.", "금융상품 관심도 분석의 핵심 재료예요. 환산을 모르면 나눠 받은 결과를 잘못 이어 붙여 엉뚱한 결론을 내요.", "네이버 개발자센터 데이터랩 검색어 트렌드 API 문서", "반마다 1등 점수를 100점으로 바꿔 매긴 성적표를 합치려면, 두 반이 같이 본 학생 한 명의 점수로 눈금을 맞춰야 해요.", "나눠 받은 요청의 ratio를 그대로 이어 붙이거나, ratio를 검색 건수처럼 읽는 것."],
 ["q4-apisteam", "q4", 11, "eng", "API 수집 4: 주기 수집·재시도·빈 구간 (Steam 연습장)", "호출 한도를 계산하고, 실패를 지수 백오프로 재시도하고, 원본을 캐싱하고, 수집 로그를 달력과 맞춰 수집 중단 구간을 정직하게 표시한다.", "순간 값만 주는 API로 시계열을 만들려면 직접 쌓아야 해요. 이 기술은 금융·공공 API 자동 수집에도 그대로 써요.", "Steam Web API 이용약관·Steamworks ISteamUserStats 문서", "매시간 강수량계를 직접 읽어 적는 관측소예요. 못 읽은 시간은 빈칸으로 두지, 지어내서 채우지 않아요.", "긴 수집 중단 구간까지 보간해 없던 데이터를 만들어 내거나, 실패하자마자 연달아 재시도하는 것."],
]
