# p-master | 시험 자료를 잘못 다듬으면 성적이 얼마나 부풀까요? | 저자들이 직접 밝힌 자료 실수에서 채점의 규칙을 배워요. | 시험
@@cite
MASTER: Market-Guided Stock Transformer for Stock Price Forecasting
Li, Liu, Shen, Wang, Chen, Huang · AAAI 2024
자료 실수 이야기는 논문이 아니라 저자들의 코드 설명서(README)에 있어요
원문 = https://arxiv.org/abs/2312.15235
코드 = https://github.com/SJTU-DMTai/MASTER
@@easy
시험을 본 뒤 많이 틀린 문제를 빼고 채점하면 점수가 올라요. 실력은 그대로인데요. 자료를 다듬을 때도 같은 일이 생겨요.
@@terms
전처리 = 모형에 넣기 전에 자료를 다듬는 일
극단값 = 다른 값보다 유난히 크거나 작은 값
학습 자료와 시험 자료 = 모형이 배우는 자료와 실력을 재는 자료
IC = 날마다 예측과 실제 수익률의 상관을 구해 평균 낸 값. 높을수록 잘 맞아요
@@body
### 왜 궁금했을까요?
주식은 서로 영향을 주고받아요. 시장 분위기에 따라 쓸모 있는 지표도 달라져요. MASTER는 이 두 가지를 함께 배우는 모형이에요.

우리는 다른 이유로 골랐어요. 저자들이 자료를 공개하다가 실수를 했고, 그 과정을 **직접 적어 두었거든요.** 누구나 할 수 있는 실수라서 배울 게 많아요.

### 무엇을 했나요?
중국 주식 300개 묶음과 800개 묶음으로 시험했어요. 2020년 1분기까지로 배우고, 2020년 3분기부터 2022년까지로 채점했어요.

![학습 자료에서만 극단값을 버린 원래 규칙과 시험 자료에서도 버린 실수](papers/img/p-master-1.png)

**그림 읽는 순서**
1. ① 배울 때는 정답의 극단값 5%를 버렸어요. 튀는 값에 끌려가지 않으려고요.
2. ② 채점은 전체 종목으로 해요. 이게 원래 규칙이에요.
3. ③ 그런데 공개한 시험 자료에는 학습용 다듬기가 들어갔어요. 하루 종목의 95%만 남았어요.

### 결과는 어땠나요?
- **예측:** 300개 묶음에서 IC가 0.064였어요. 다음으로 높은 모형은 0.054예요(표 1).
- **모의투자:** 예측이 높은 30종목을 사는 방식으로 한 해 초과 수익이 0.27이었어요. 부스팅(XGBoost)은 0.23이에요(표 1).
- **전부 1등은 아니에요.** 순위를 재는 지표 여덟 개 중 여섯 개에서 1등이었어요.

### 어디까지 믿을 수 있나요?
**저자들이 밝힌 점** (README)
- 전에 공개한 검증 자료와 시험 자료가 잘못됐어요. 원래 실험은 전체 종목으로 했다고 설명해요.
- 회사 자료라 이제는 꺼낼 수 없어요. 그래서 다른 공개 자료로 다시 만들어 올렸어요.

**우리가 본 점**
- **논문 숫자가 이 실수로 나왔다는 뜻은 아니에요.** 다만 원래 자료가 없어서 밖에서는 확인할 수 없어요.
- **차이가 흔들림과 비슷해요.** 초과 수익은 0.27 ± 0.05와 0.23 ± 0.03이에요. 겹치는 구간이 있어요.
- **실수를 밝힌 건 좋은 일이에요.** 덕분에 이 자료를 쓰던 사람들이 고칠 수 있었어요.

### 따라 치기: 시험 자료까지 다듬으면
가끔 크게 튀는 정답을 만들고 세 가지로 채점해요. 논문 모형을 옮긴 게 아니라 이 실수만 떼어 본 실험이에요. 숫자는 교육용 가상이에요.

```python
import numpy as np
from sklearn.linear_model import LinearRegression

def day(rng, n):
    x = rng.normal(size=(n, 5))
    return x, 0.3 * x[:, 0] + 0.2 * x[:, 1] + 0.7 * rng.standard_t(3, size=n)

def drop_extreme(x, y, share=0.05):
    low, high = np.quantile(y, [share / 2, 1 - share / 2])       # 정답을 봐야 알 수 있어요
    keep = (y >= low) & (y <= high)
    return x[keep], y[keep]

def grade(model, x, y):
    guess = model.predict(x)
    return np.mean((guess - y) ** 2), np.corrcoef(guess, y)[0, 1]

result = []
for seed in range(20):
    rng = np.random.default_rng(seed)
    train, test = day(rng, 300), day(rng, 20000)
    plain = LinearRegression().fit(*train)
    trimmed = LinearRegression().fit(*drop_extreme(*train))
    easy_test = drop_extreme(*test)                              # 어려운 문제를 뺀 시험지예요
    result.append([grade(plain, *test), grade(trimmed, *test), grade(trimmed, *easy_test)])

names = ["안 버림", "학습에서만 버림", "시험에서도 버림(실수)"]
for name, (error, corr) in zip(names, np.mean(result, axis=0)):
    print(f"{name}: 오차 {error:.2f} | 상관 {corr:.2f}")
```
```walk
`day`는 하루치 자료예요. `standard_t(3)`이 가끔 아주 크게 튀는 값을 만들어요.
`drop_extreme`은 정답의 양 끝을 2.5%씩 버려요. 정답을 알아야 할 수 있는 일이에요.
`grade`는 오차와 상관을 함께 재요. 오차는 작을수록, 상관은 클수록 좋아요.
같은 모형 `trimmed`를 두 가지 시험 자료로 채점해요. 모형은 그대로인데 점수만 달라져요.
?? standard_t(3) = 정규분포보다 끝이 두꺼워서 튀는 값이 자주 나오는 분포예요 ;; .fit(*train) = 묶음을 풀어서 `fit(x, y)`처럼 넣어요 ;; np.corrcoef(a, b)[0, 1] = 두 값의 상관을 구해요
```
![시험 정답의 분포에서 양 끝 5%가 오차의 절반 넘게 차지하는 그림](papers/img/p-master-2.png)

**그림 읽는 순서**
1. ① 가운데 회색은 남긴 95%예요.
2. ② 양 끝 빨간색은 5%뿐이에요. 그런데 오차 제곱의 절반 넘게 여기서 나와요.

- 학습에서만 버리면 오차가 거의 그대로예요.
- 시험에서도 버리면 오차가 절반 아래로 떨어져요. **어려운 문제를 뺀 것뿐이에요.**

<mark>정답을 봐야 할 수 있는 다듬기는 학습 자료에서만 해요.</mark>

### 더 깊이: 무엇을 어느 자료에서 해도 될까요?

| 다듬기 | 학습 자료 | 시험 자료 |
|---|---|---|
| 지표의 중앙값과 퍼짐 구하기 | 여기서 구해요 | 학습에서 구한 값을 그대로 써요 |
| 너무 큰 지표를 정한 선에서 자르기 | 해도 돼요 | 같은 선이면 해도 돼요 |
| 정답의 극단값 버리기 | 해도 돼요 | 하면 안 돼요 |
| 정답이 빈 줄 빼기 | 빼요 | 채점에서 빼고, 몇 줄인지 적어요 |

MASTER 저자들도 지표의 중앙값은 학습 자료에서 구해 시험 자료에 그대로 썼다고 적었어요(README의 Preprocessing).
@@related
q3-leak | q8-pipeline
@@ct
날마다 순위 상관 구하기 | 25
`(날짜, 예측, 실제)`가 담긴 목록 `rows`가 있어요. 날마다 예측 순위와 실제 순위의 상관을 구하고, 그 평균을 소수 셋째 자리까지 돌려주는 함수 `rank_ic(rows)`를 쓰세요. 하루에 두 줄 이상 있고, 같은 날에 같은 값은 없어요.

순위 상관은 `1 − 6 × (순위 차이의 제곱합) ÷ (n × (n² − 1))`이에요.

```python
day1 = [("1일", 0.3, 5), ("1일", 0.1, 1), ("1일", 0.2, 3)]
day2 = [("2일", 0.9, 1), ("2일", 0.5, 2), ("2일", 0.7, 4)]
rank_ic(day1 + day2)      # 0.25   (1일은 1.0, 2일은 -0.5)
```
---
```python
def ranks(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    place = [0] * len(values)
    for rank, i in enumerate(order):
        place[i] = rank
    return place

def rank_ic(rows):
    days = {}
    for day, guess, real in rows:
        days.setdefault(day, ([], []))
        days[day][0].append(guess)
        days[day][1].append(real)
    total = 0
    for guess, real in days.values():
        n = len(guess)
        gap = sum((a - b) ** 2 for a, b in zip(ranks(guess), ranks(real)))
        total += 1 - 6 * gap / (n * (n * n - 1))
    return round(total / len(days), 3)
```
날짜로 먼저 묶고, 묶음마다 순위를 매겨요. 전체를 한꺼번에 줄 세우면 날마다 다른 시장 분위기가 섞여요. 하루 `n`개를 줄 세우는 데 `n log n`이 걸려요.
@@say
질문: 전처리 때문에 시험 성적이 부풀었는지 어떻게 알아내겠어요?
주가 예측 모형 MASTER의 저자들은 공개한 시험 자료에 학습용 전처리가 잘못 들어가, 하루 종목의 95%만 남았다고 직접 밝혔습니다.
저는 가상 자료로 이 실수만 따로 재현했습니다. 같은 모형인데도 시험 자료에서 극단값 5%를 버리자 오차가 1.46에서 0.66으로 좋아 보였습니다.
그래서 저는 전처리마다 정답이 필요한지부터 확인하고, 정답이 필요한 전처리는 학습 자료에만 적용하겠습니다.
