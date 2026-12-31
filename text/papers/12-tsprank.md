# p-tsprank | 값을 맞히는 것과 줄을 세우는 것은 다를까요? | 둘씩 견준 결과를 모아 전체 순서를 정하는 방법을 만든 논문이에요. | 모형
@@cite
TSPRank: Bridging Pairwise and Listwise Methods with a Bilinear Travelling Salesman Model
Li, Ziser, Xie, Cohen, Ma · KDD 2025
학회 발표 논문이에요
원문 = https://arxiv.org/abs/2411.12064
코드 = https://github.com/waylonli/TSPRank-KDD2025
@@easy
달리기 심판에게 필요한 건 몇 초에 들어왔는지가 아니라 누가 먼저 왔는지예요. 먼저 점검할 10곳을 고르는 일도 그래요.
@@terms
랭킹 학습 = 값 대신 순서를 맞히도록 배우는 방법
둘씩 견주기 = 두 개를 놓고 누가 앞인지만 배우는 방법
외판원 문제 = 모든 도시를 한 번씩 들르는 가장 좋은 길을 찾는 문제
켄달 타우 = 두 순서가 얼마나 같은지 잰 값. 1이면 똑같고 0이면 아무 관계가 없어요
@@body
### 왜 궁금했을까요?
순서를 정하는 방법은 크게 둘이에요.

- **둘씩 견주기:** 배우기 쉬워요. 대신 "가가 나보다, 나가 다보다, 다가 가보다 앞"처럼 앞뒤가 안 맞는 답이 나올 수 있어요.
- **통째로 세우기:** 전체를 한 번에 봐요. 대신 배우기 까다로워요.

저자들은 둘의 좋은 점만 합치고 싶었어요.

### 무엇을 했나요?
![둘씩 견준 점수를 길의 점수로 보고 합이 가장 큰 순서를 찾는 그림](papers/img/p-tsprank-1.png)

**그림 읽는 순서**
1. ① 둘씩 견줘서 '이 다음에 저게 오면 좋은 정도'를 점수로 매겨요.
2. ② 모두를 한 번씩 지나는 길 중에서 점수 합이 가장 큰 길을 찾아요. 그 길이 곧 순서예요.

주식 순위, 문서 검색, 역사 사건 순서 맞히기에 시험했어요. 주식은 업종별로 나눠 나스닥 50개, 뉴욕 70개 업종에서 했어요.

### 결과는 어땠나요?
실제 순서와 얼마나 같은지(켄달 타우)예요. 표 1과 표 3의 숫자예요.

| 방법 | 나스닥 | 뉴욕 | 역사 사건 30개 |
|---|---|---|---|
| 둘씩 견주기(LambdaMART) | 0.0071 | 0.0054 | 0.5929 |
| 통째로 세우기(Rankformer) | 0.0110 | 0.0181 | 0.5859 |
| TSPRank | **0.0447** | **0.0422** | **0.6302** |

- **세 과제에서 고르게 좋았어요.** 한 과제에만 맞춘 방법이 아니에요.
- **주식 순위는 여전히 어려워요.** 1등도 0.04라 0에 가까워요. 네 배 좋아졌다는 말만 들으면 놓치기 쉬워요.

### 어디까지 믿을 수 있나요?
**저자들이 밝힌 점**
- 개수가 늘면 길 찾기가 아주 느려져요. 100개면 시간의 99.8%를 길 찾기에 써요. 30개 미만에 알맞아요(8절).

**우리가 본 점**
- **무엇으로 재는지에 따라 1등이 달라요.** 뉴욕에서 1등 종목을 맞힌 정도(MAP@1)는 값을 맞히는 원래 모형이 0.1791, TSPRank가 0.1392예요(표 1).
- **검색에서는 차이가 작아요.** 상위 10개 문서의 점수(NDCG@10)가 0.8884와 0.8865예요(표 2).

### 따라 치기: 위험한 10곳 고르기
달마다 회사 100곳 중 위험한 10곳을 골라 점검해요. 경기가 나쁜 달에는 모든 회사가 함께 위험해져요. 길 찾기는 빼고 '무엇을 배우게 할지'만 바꿔 보는 실험이에요. 숫자는 교육용 가상이에요.

```python
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression

def month(rng, n=100):
    mood = rng.normal()                              # 그달 경기는 모든 회사에 똑같이 더해져요
    x = rng.normal(size=(n, 2))
    x[:, 0] += mood
    return x, 0.5 * x[:, 0] + 0.3 * x[:, 1] - mood + rng.normal(size=n)

def pairs(rng, x, y, k=300):
    a, b = rng.integers(len(y), size=(2, k))         # 같은 달에서 둘씩 뽑아요
    a, b = a[a != b], b[a != b]
    return x[a] - x[b], y[a] > y[b]

def stack(parts):
    return np.vstack([p[0] for p in parts]), np.concatenate([p[1] for p in parts])

def hit(score, months):                              # 고른 10곳 중 진짜 상위 10곳의 비율
    top = lambda v: np.argsort(-v)[:10]
    return np.mean([np.isin(top(score(x)), top(y)).mean() for x, y in months])

rates = []
for seed in range(20):
    rng = np.random.default_rng(seed)
    train, test = [month(rng) for _ in range(60)], [month(rng) for _ in range(60)]
    value = LinearRegression().fit(*stack(train))
    centered = [(x - x.mean(axis=0), y - y.mean()) for x, y in train]
    minus = LinearRegression().fit(*stack(centered))
    duels = [pairs(rng, x, y) for x, y in train]
    pair = LogisticRegression(fit_intercept=False).fit(*stack(duels))
    rates.append([hit(m, test) for m in (value.predict, minus.predict, pair.decision_function)])
for name, rate in zip(["값 맞히기", "달 평균을 뺀 값 맞히기", "둘씩 견주기"], np.mean(rates, axis=0)):
    print(f"{name}: 위험한 10곳 중 {rate:.0%} 적중")
```
```walk
`mood`가 그달 경기예요. 첫 번째 지표와 위험에 함께 들어가서 달끼리의 관계를 뒤섞어요.
`pairs`는 같은 달의 두 회사를 빼요. 둘 다에 똑같이 더해진 경기는 빼면 사라져요.
`hit`은 점수가 높은 10곳과 진짜 위험한 10곳이 얼마나 겹치는지 재요. 아무렇게나 고르면 10%예요.
모형 세 개를 같은 60달로 배우고, 새로운 60달로 채점해요.
?? np.argsort(-v)[:10] = 큰 순서로 앞의 10개 위치예요 ;; np.isin(a, b) = `a`의 값이 `b`에 있는지 봐요 ;; decision_function = 확률로 바꾸기 전의 점수예요. 줄 세우기에는 이것으로 충분해요
```
![달끼리 보면 내려가고 한 달 안에서는 올라가는 점 그림](papers/img/p-tsprank-2.png)

**그림 읽는 순서**
1. ① 색깔 하나가 한 달이에요. 한 달 안에서는 지표가 높을수록 위험해요.
2. ② 모든 달을 한데 모으면 이 관계가 거의 안 보여요. 값 맞히기는 이걸 배웠어요.

- 둘씩 견주면 적중이 20%에서 32%로 올라요.
- **달 평균만 빼도 똑같이 32%예요.** 특별한 모형 덕분이 아니라, 같은 달 안에서 견준 덕분이에요.

<mark>순서가 목적이면 같은 날, 같은 묶음 안에서 견주고 채점해요.</mark>

### 더 깊이: 길은 몇 개나 될까요?
`n`개를 줄 세우는 방법은 `n!`개예요.

| 개수 | 모두 해 보면 |
|---|---|
| 5개 | 120가지 |
| 10개 | 3,628,800가지 |
| 15개 | 약 1조 3천억 가지 |

그래서 논문은 전문 프로그램(Gurobi)으로 길을 찾아요. 코딩테스트에서는 '이미 고른 묶음과 마지막 하나'만 기억하는 방법을 써요. 그러면 `2ⁿ × n²`번으로 줄어서 15개도 약 740만 번이면 끝나요. 비트마스크 DP라고 불러요.
@@related
q6-recsys | q3-imbal
@@ct
점수 합이 가장 큰 순서 | 20
이름 목록 `names`와, `(앞, 뒤)`마다 점수를 적은 사전 `gain`이 있어요. 모두를 한 줄로 세울 때 이웃한 둘의 점수 합이 가장 큰 순서를 찾아 `(순서, 합)`을 돌려주는 함수 `best_order(names, gain)`을 쓰세요. 이름은 8개를 넘지 않아요. 합이 같으면 가나다순으로 앞선 순서예요. 사전에 없는 짝은 0점이에요.

```python
gain = {("가", "나"): 2, ("나", "다"): 1, ("다", "가"): 3, ("나", "가"): 1}
best_order(["나", "가", "다"], gain)      # (('다', '가', '나'), 5)
best_order(["나", "가"], {})             # (('가', '나'), 0)
```
---
```python
from itertools import permutations

def best_order(names, gain):
    best, top = None, None
    for order in permutations(sorted(names)):
        total = sum(gain.get(pair, 0) for pair in zip(order, order[1:]))
        if top is None or total > top:
            best, top = order, total
    return best, top
```
이름을 먼저 가나다순으로 두면 `permutations`도 그 순서로 나와요. 합이 더 클 때만 바꾸니 같은 점수에서는 앞선 순서가 남아요. `zip(order, order[1:])`은 이웃한 둘을 차례로 꺼내요. 8개면 40,320가지라 금방 끝나요.
@@say
질문: 점검할 회사 10곳을 고르는 문제를 어떻게 풀겠어요?
둘씩 견준 점수를 길의 점수로 보고, 합이 가장 큰 길을 찾아 전체 순서를 정하는 랭킹 방법을 제안한 논문입니다.
저는 매달 위험한 회사 10곳을 고르는 가상 자료로 확인했습니다. 값을 맞히게 하면 적중이 20%였고, 같은 달 안에서 둘씩 견주면 32%였습니다. 달 평균만 빼도 32%라, 모형보다 견주는 단위가 중요했습니다.
그래서 점검 대상을 고르는 문제에서는 오차 대신 상위 몇 곳의 적중률로 평가하고, 같은 기간 안에서 비교하겠습니다.
