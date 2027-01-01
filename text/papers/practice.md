# 포폴 주제 3개의 따라 치기. @@ 절 | 제목. topics.md 바로 뒤에 붙는다. 자료는 kdata/make_pfdata.py가 만든 data/virtual_*.csv(교육용 가상)이고, 결과는 빌드할 때 실제로 돌려 넣는다
@@ q4-pfpolicy | 보증을 먼저 늘릴 지역 고르기
실제 자료를 다 모으기 전에 **지어낸 자료로 먼저 끝까지** 해 봐요. 코랩에 그대로 쳐도 돌아가요. [자료 파일](https://github.com/ssw7551-hue/da-ml-track/tree/main/data)은 모두 교육용 가상이에요. 보증 파일은 실제 파일과 칸 이름이 같아요.

**기준부터 적어요.** 사업체 한 곳당 잔액이 중간보다 적고, 신청한 돈의 20% 넘게 못 받은 곳을 후보로 봐요. 결과를 보고 나서 기준을 바꾸지 않아요.

```python
import pandas as pd

URL = "https://raw.githubusercontent.com/ssw7551-hue/da-ml-track/main/data/"
g = pd.read_csv(URL + "virtual_guarantee.csv")        # 보증: 시도마다 한 줄, 해마다 두 칸
b = pd.read_csv(URL + "virtual_business.csv")         # 사업체 수: 시도와 해마다 한 줄
d = pd.read_csv(URL + "virtual_demand.csv")           # 신청액과 사고율

t = g.melt(id_vars="구분", var_name="칸", value_name="금액").rename(columns={"구분": "시도"})
t["연도"] = t["칸"].str[:4].astype(int)
t["종류"] = t["칸"].str.contains("공급").map({True: "공급", False: "잔액"})
t = t.pivot(index=["시도", "연도"], columns="종류", values="금액").reset_index()
t = t[t["잔액"] > 0]                                   # 세종의 0은 '없음'이라 빼요

short = {"충청북도": "충북", "충청남도": "충남", "전라남도": "전남",
         "경상북도": "경북", "경상남도": "경남"}
b["시도"] = b["시도"].map(lambda s: short.get(s, s[:2]))
both = t.merge(b, on=["시도", "연도"], validate="1:1")
both = both.merge(d, on=["시도", "연도"], validate="1:1")
print(f"보증 {len(t)}줄 → 붙인 뒤 {len(both)}줄, 빠진 해 {set(t['연도']) - set(both['연도'])}")

both["한곳당"] = both["잔액"] * 10000 / both["사업체수"]   # 억원을 만원으로 바꿔 나눠요
both["못받음"] = 1 - both["공급"] / both["신청액(억원)"]
year = both.groupby("연도")
both["후보"] = (both["한곳당"] < year["한곳당"].transform("median")) & (both["못받음"] > 0.2)

now = both[both["연도"] == 2024].set_index("시도")
now["후보였던 해"] = both[both["연도"] >= 2022].groupby("시도")["후보"].sum()
show = now.sort_values("한곳당")[["한곳당", "못받음", "사고율(%)", "후보", "후보였던 해"]]
print(show.head(6).round({"한곳당": 0, "못받음": 2}).to_string())
```
```walk
해마다 옆으로 늘어선 칸을 `melt`로 아래로 내리고, 칸 이름에서 연도와 종류를 떼어 내요.
시도와 연도마다 공급과 잔액이 한 줄에 오게 다시 펼쳐요. 세종의 0은 자료가 없다는 뜻이라 빼요.
사업체 파일은 '충청북도', 보증 파일은 '충북'이라고 적어요. 이름을 맞춘 다음 붙여요.
붙이기 전과 뒤의 줄 수를 꼭 찍어요. 사업체 수는 2024년까지만 있어서 2025년 17줄이 빠졌어요.
기준 두 개를 모두 넘으면 후보예요. 최근 세 해 가운데 몇 해나 후보였는지도 세요.
?? melt( = 옆으로 늘어선 칸을 아래로 내려요 ;; pivot( = 아래로 쌓인 값을 옆으로 펼쳐요 ;; validate="1:1" = 짝이 하나씩이 아니면 멈춰서 알려 줘요 ;; transform("median") = 묶음마다 중간값을 구해 원래 줄에 그대로 붙여요 ;; short.get(s, s[:2]) = 목록에 있으면 그 값, 없으면 앞 두 글자를 써요
```

![한 곳당 잔액은 적고 못 받은 비율은 높은 왼쪽 위에 경남, 충북, 울산이 있는 그림](book/img/q4-pfpolicy-1.png)

**그림 읽는 순서**
1. ① 왼쪽 위가 후보예요. 잔액은 적은데 신청하고도 못 받은 돈이 많아요.
2. ② 강원은 잔액이 가장 적지만 신청한 만큼 거의 다 받았어요. 보증을 덜 찾은 거예요.
3. ③ 제주는 못 받은 비율이 높지만 이미 보증이 많이 나가 있어요.

**읽기**
- **경남**: 세 해 내내 후보예요. 먼저 늘릴 곳이에요.
- **충북**: 세 해 내내 후보지만 사고율이 6.4%예요. 중간값 3.2%의 두 배라서 심사부터 손봐야 해요.
- **울산**: 2024년 한 해만 후보예요. 한 해 숫자만 믿지 말고 더 지켜봐요.

지역 이름만 진짜이고 숫자는 모두 지어냈어요. **실제 경남이나 충북의 사정이 아니에요.** 보고서에 이 숫자를 쓰면 안 돼요.

**보고서 한 줄(가상)**: "내년 보증은 경남부터 늘리기를 제안합니다. 충북은 심사를 보완한 뒤 늘리고, 울산은 한 해 더 지켜보겠습니다."

**실제 자료로 바꿀 때**: 보증과 사업체 수는 공개 자료로 바꿀 수 있어요. 표를 정리하고 붙이는 부분은 실제 보증 파일로도 돌려 봤어요. 신청액과 사고율은 그 파일에 없어요. 구하지 못하면 보고서에 한계로 적어요.
@@ q4-pfinterest | 발표 전에 성장률 범위 내기
지어낸 월 지표 8개와 분기 성장률로 끝까지 해 봐요. 코랩에 그대로 쳐도 돌아가요. [자료 파일](https://github.com/ssw7551-hue/da-ml-track/tree/main/data)은 모두 교육용 가상이에요.

**기준부터 적어요.** 지난 평균으로 찍는 것보다 덜 빗나가야 이 방법을 써요. 채점은 처음 발표된 숫자(속보치)로 해요.

```python
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.linear_model import LinearRegression

URL = "https://raw.githubusercontent.com/ssw7551-hue/da-ml-track/main/data/"
m = pd.read_csv(URL + "virtual_monthly.csv", index_col="월", parse_dates=True)
gdp = pd.read_csv(URL + "virtual_gdp.csv", index_col="분기")

mood = ["소비심리", "기업경기"]                       # 100이 기준인 지수는 100을 빼요
x = m.pct_change() * 100                             # 나머지는 지난달보다 몇 % 늘었는지로 바꿔요
x[mood] = m[mood] - 100
x = x.dropna()
x = x[x.index.month % 3 != 0]                        # 분기의 마지막 달은 아직 안 나왔어요
x = x.groupby(x.index.to_period("Q").astype(str)).mean()

def rmse(e):
    return np.sqrt((e ** 2).mean())

def nowcast(i, y):                                   # i번째 분기를 그 전까지의 자료로만 어림해요
    z = (x[:i + 1] - x[:i].mean()) / x[:i].std()
    flow = PCA(1).fit(z[:i]).transform(z)            # 지표 8개를 흐름 하나로 줄여요
    return LinearRegression().fit(flow[:i], y[:i]).predict(flow[[i]])[0]

n, start = len(gdp), 30
for name in ["속보치", "확정치"]:
    y = gdp[name]
    guess = np.array([nowcast(i, y) for i in range(start, n)])
    plain = np.array([y[:i].mean() for i in range(start, n)])
    miss, miss0 = np.abs(y[start:] - guess), np.abs(y[start:] - plain)
    print(f"{name}: 평균으로 찍기 {rmse(miss0):.2f} | 어림 {rmse(miss):.2f}")
    if name == "속보치":
        past = miss.values

inside = [past[k] <= np.quantile(past[:k], 0.9) for k in range(12, len(past))]
half = np.quantile(past, 0.9)
now = nowcast(n, gdp["속보치"])
print(f"90% 구간이 맞은 비율 {np.mean(inside):.0%} ({len(inside)}분기)")
print(f"{x.index[n]} 성장률 어림 {now:+.1f}% (90% 구간 {now - half:+.1f} ~ {now + half:+.1f}%)")
```
```walk
심리지수는 100이 기준이라 100을 빼고, 나머지는 지난달보다 몇 % 늘었는지로 바꿔요.
분기의 마지막 달 지표는 어림하는 날에 아직 없어요. 그래서 앞 두 달만 평균 내요.
`nowcast`는 그 분기 전까지의 자료로만 배워요. 평균과 표준편차도 과거 것만 써요.
31번째 분기부터 하나씩 맞혀 보고, 속보치로 채점할 때와 나중에 고친 확정치로 채점할 때를 견줘요.
지난 오차의 90% 지점을 구간의 폭으로 써요. 그 구간이 실제로 몇 번 맞았는지도 세요.
?? pct_change( = 바로 앞 값보다 몇 % 늘었는지 구해요 ;; to_period("Q") = 날짜를 분기로 바꿔요 ;; PCA(1) = 여러 지표를 가장 잘 설명하는 흐름 하나로 줄여요 ;; flow[[i]] = i번째 줄을 표 모양 그대로 꺼내요 ;; np.quantile(a, 0.9) = 작은 순으로 줄 세워 90% 지점의 값을 찾아요
```

![속보치가 대체로 90% 구간 안에서 움직이다가 2020년에 크게 벗어나는 그림](book/img/q4-pfinterest-1.png)

**그림 읽는 순서**
1. ① 검은 점은 발표된 속보치, 빨간 선은 발표 전에 한 어림이에요.
2. ② 연한 띠가 90% 구간이에요. 경기가 갑자기 식은 2020년에는 띠를 벗어났어요.
3. ③ 마지막 빨간 점이 아직 발표되지 않은 분기예요.

**읽기**
- 평균으로 찍으면 0.65, 어림하면 0.35만큼 빗나가요. 기준을 넘었으니 써도 돼요.
- 확정치로 채점하면 0.31로 더 좋아 보여요. 하지만 그때는 볼 수 없던 숫자예요. **보고서에는 0.35를 적어요.**
- 90% 구간은 37분기 가운데 86%에서 맞았어요. 약속보다 조금 낮으니 그대로 밝혀요.

**보고서 한 줄(가상)**: "2026년 4분기 성장률은 +0.7%로 어림합니다. 90% 구간은 +0.1%에서 +1.3%입니다. 속보치로 시험한 오차는 0.35%포인트입니다."

**실제 자료로 바꿀 때**: 지표마다 나오는 날이 달라요. 어림하는 날까지 나온 것만 남겨요. 통계 화면에는 고친 숫자가 올라와 있을 수 있으니, 처음 발표된 숫자는 보도자료에서 따로 모아요.
@@ q4-pfpipe | 의사록을 저장하고 점수로 바꾸기
지어낸 은행의 지어낸 의사록 40편으로 끝까지 해 봐요. 코랩에 그대로 쳐도 돌아가요. [자료 파일](https://github.com/ssw7551-hue/da-ml-track/tree/main/data)은 모두 교육용 가상이에요. 금리를 올리자는 말은 매파, 내리자는 말은 비둘기파라고 불러요.

**기준부터 적어요.** 두 사람이 답을 붙인 200문장 가운데 2024년까지로 배우고, 2025년부터의 문장으로 채점해요. 가장 많은 답으로 찍기보다 나아야 써요.

```python
import re
from pathlib import Path
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

URL = "https://raw.githubusercontent.com/ssw7551-hue/da-ml-track/main/data/"
docs = pd.read_csv(URL + "virtual_minutes.csv")
lab = pd.read_csv(URL + "virtual_labels.csv")
raw = Path("raw")
raw.mkdir(exist_ok=True)
for day, text in zip(docs["회의일"], docs["회의록"]):
    if not (raw / f"{day}.txt").exists():            # 원본은 한 번만 저장해요
        (raw / f"{day}.txt").write_text(text, encoding="utf-8")
rows = [(f.stem, x) for f in sorted(raw.glob("*.txt"))
        for x in re.split(r"(?<=다)\.\s*", f.read_text(encoding="utf-8")) if x]
s = pd.DataFrame(rows, columns=["회의일", "문장"])

def learn(a):
    words = CountVectorizer(token_pattern=r"\S+", ngram_range=(1, 2))
    return make_pipeline(words, LogisticRegression(max_iter=1000)).fit(a["문장"], a["답1"])

old, new = lab[lab["회의일"] < "2025"], lab[lab["회의일"] >= "2025"]
hit = learn(old).predict(new["문장"]) == new["답1"]
seen = set(" ".join(old["문장"]).split())
fresh = new["문장"].map(lambda x: any(w not in seen for w in x.split()))
print(f"두 사람의 답이 같은 비율 {(lab['답1'] == lab['답2']).mean():.0%}")
plain = (new["답1"] == old["답1"].mode()[0]).mean()
print(f"가장 많은 답으로 찍기 {plain:.0%} | 모형 {hit.mean():.0%}")
print(f"아는 말만 있는 문장 {hit[~fresh].mean():.0%}")
print(f"처음 보는 말이 든 문장 {hit[fresh].mean():.0%} ({fresh.sum()}개)")

s["답"] = learn(lab).predict(s["문장"])
share = s.groupby("회의일")["답"].value_counts(normalize=True).unstack(fill_value=0)
out = pd.DataFrame({"점수": share["매파"] - share["비둘기파"]})
out["금리변화"] = docs.set_index("회의일")["금리변화"]
print(out.tail(4).round(2).to_string())
link = out["점수"].corr(out["금리변화"].shift(-1))
print(f"점수와 다음 회의 금리 변화의 상관 {link:.2f}")
```
```walk
의사록을 날짜별 파일로 저장해요. 이미 있으면 건너뛰니까 다시 돌려도 원본이 바뀌지 않아요.
문장은 '다.'로 끝날 때만 잘라요. 마침표마다 자르면 '2.25%'가 두 동강 나요.
`learn`은 한 단어와 두 단어 묶음을 세어 매파, 비둘기파, 중립을 배우게 해요.
옛 문장으로 배우고 새 문장으로 채점해요. 배운 적 없는 말이 든 문장을 따로 떼어 봐요.
마지막에는 200문장을 모두 배워 전체 문장에 답을 붙이고, 회의마다 (매파 − 비둘기파) 비율을 점수로 써요.
?? re.split( = 정한 모양이 나오는 자리마다 글을 잘라요 ;; (?<=다) = 바로 앞 글자가 '다'인 자리만 골라요 ;; set( = 겹치는 것을 빼고 모아요 ;; any( = 하나라도 참이면 참이에요 ;; value_counts(normalize=True) = 몇 개인지 대신 비율로 세요 ;; ~fresh = 참과 거짓을 뒤집어요
```

![회의마다 매긴 말투 점수 막대와 그날의 기준금리 계단이 자주 어긋나는 그림](book/img/q4-pfpipe-1.png)

**그림 읽는 순서**
1. ① 막대가 위로 가면 매파 말이 더 많았던 회의예요.
2. ② 아래 계단은 그날 정한 기준금리예요.
3. ③ 마지막 두 회의는 점수가 0인데 금리를 올렸어요. 점수 하나로 결정을 맞히기는 어려워요.

**읽기**
- 모형은 74%를 맞혔어요. 가장 많은 답으로 찍기(45%)보다 나아서 기준은 넘었어요.
- **처음 보는 말이 든 문장은 41%만 맞혔어요.** 2025년부터 '관세 부담', '집값' 같은 새 말이 나왔거든요. 해마다 새 문장에 답을 붙여 다시 가르쳐야 해요.
- 사람 둘도 92%만 같은 답을 붙였어요. 100%를 목표로 삼지 않아요.
- 다음 회의 금리 변화와의 상관은 0.27로 약해요. '금리를 맞히는 점수'가 아니라 '말투를 요약한 점수'라고 써요.

**보고서 한 줄(가상)**: "회의별 말투 점수를 자동으로 쌓았습니다. 문장 정확도는 74%이고, 새로운 말이 나오면 41%까지 떨어져 해마다 답을 새로 붙여야 합니다."

**실제 자료로 바꿀 때**: 연준 의사록은 영어라서 문장을 자르는 규칙과 답을 붙이는 기준을 새로 정해야 해요.
