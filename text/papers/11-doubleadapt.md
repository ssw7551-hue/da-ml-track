# p-doubleadapt | 모형은 얼마나 자주 다시 배워야 할까요? | 새 자료가 들어올 때마다 모형을 조금씩 고치는 방법을 만든 논문이에요. | 모형
@@cite
DoubleAdapt: A Meta-learning Approach to Incremental Learning for Stock Trend Forecasting
Zhao, Kong, Shen · KDD 2023
학회 발표 논문이에요
원문 = https://arxiv.org/abs/2306.09862
코드 = https://github.com/SJTU-DMTai/DoubleAdapt
@@easy
내비게이션 지도를 5년째 안 고치면 새 길을 몰라요. 그렇다고 어제 지나간 길만 담으면 나머지 길을 잃어버려요.
@@terms
분포 이동 = 자료가 나오는 세상이 예전과 달라지는 것
전부 다시 배우기 = 지금까지의 자료를 모두 모아 처음부터 다시 학습하는 방법
이어서 배우기 = 쓰던 모형을 새로 들어온 자료로만 조금 고치는 방법
메타러닝 = '어떻게 고쳐야 잘 맞는지'를 배우는 방법
@@body
### 왜 궁금했을까요?
모형은 만든 날부터 낡아요. 흔한 방법은 자료를 다 모아 처음부터 다시 배우는 거예요. 그런데 오래 걸려요. 새 자료로만 조금 고치면 빠르지만, **지난달과 다음 달이 다르면** 엉뚱한 쪽으로 고칠 수 있어요.

### 무엇을 했나요?
![전부 다시 배우기와 이어서 배우기를 시간 막대로 견준 그림](papers/img/p-doubleadapt-1.png)

**그림 읽는 순서**
1. ① 전부 다시 배우면 막대가 갈수록 길어져요. 매번 처음부터라 오래 걸려요.
2. ② 이어서 배우면 새 자료만 봐요. 앞 모형을 물려받아요.
3. ③ 이 논문은 물려받을 때 두 가지를 맞춰요. **새 자료**는 다음 달과 비슷하게 바꾸고, **모형의 출발점**은 고치기 쉬운 곳으로 잡아요.

중국 주식으로 20거래일마다 고치며 2017년부터 2020년 7월까지 시험했어요.

### 결과는 어땠나요?

| 방법 | 맞힌 정도(IC) | 한 해 초과 수익 | 고치는 시간 |
|---|---|---|---|
| 전부 다시 배우기 | 0.0629 | 9.3% | 6,064초 |
| 이어서 배우기 | 0.0633 | 11.7% | 58초 |
| DoubleAdapt | 0.0687 | 13.0% | 61초 |

큰 회사 300개, GRU 모형의 결과예요(표 1, 표 3). 시간이 100분의 1로 줄었는데 더 잘 맞혔어요.

### 어디까지 믿을 수 있나요?
**저자들이 밝힌 점** (논문과 코드 설명서)
- 이어서 배우기만 하면 오래전에 배운 걸 잊을 수 있어요. 그래서 한 달에 한 번은 처음부터 배우고, 그 사이에 2~3일마다 조금씩 고치라고 권해요.
- 실험 설정은 앞선 연구를 따른 거라, 실무에 가장 좋은 설정은 아니라고 해요.

**우리가 본 점**
- **갑자기 바뀔 때는 거의 도움이 안 됐어요.** 서서히 바뀔 때는 IC가 0.0643에서 0.0755로 올랐어요. 갑자기 바뀔 때는 0.0690에서 0.0699로 거의 그대로예요(표 2).
- **이어서 배우기가 늘 낫지는 않아요.** 트랜스포머 모형의 순위 상관은 전부 다시 배우기가 더 높았어요(0.0462와 0.0434, 표 1).
- **대출에는 바로 못 써요.** 주가는 다음 날 답이 나오지만, 연체는 몇 달 뒤에야 알아요.

### 따라 치기: 얼마나 최근 자료로 배울까요?
사고의 원인이 1년 뒤부터 서서히 바뀌는 세상과, 그대로인 세상을 만들어요. DoubleAdapt를 옮긴 게 아니라 '배울 기간'만 바꿔 보는 실험이에요. 숫자는 교육용 가상이에요.

```python
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

def month(rng, t, drift, n=400):
    x = rng.normal(size=(n, 3))
    turn = drift * max(t - 12, 0) / 24               # 1년 뒤부터 0에서 1로 움직여요
    risk = 1.2 * ((1 - turn) * x[:, 0] + turn * x[:, 1]) + 0.5 * x[:, 2] - 1.5
    return x, rng.random(n) < 1 / (1 + np.exp(-risk))

WAYS = {"처음 1년만": lambda t: (0, 12), "지금까지 전부": lambda t: (0, t),
        "최근 6달": lambda t: (t - 6, t), "지난달만": lambda t: (t - 1, t)}

def score(way, drift, seed):
    rng = np.random.default_rng(seed)
    data = [month(rng, t, drift) for t in range(36)]
    auc = []
    for t in range(30, 36):                          # 마지막 여섯 달을 한 달씩 맞혀요
        past = data[slice(*way(t))]
        x, y = np.vstack([p[0] for p in past]), np.concatenate([p[1] for p in past])
        guess = LogisticRegression().fit(x, y).predict_proba(data[t][0])[:, 1]
        auc.append(roc_auc_score(data[t][1], guess))
    return np.mean(auc)

for drift, world in ((1, "바뀌는 세상"), (0, "그대로인 세상")):
    print(world, end="")
    for name, way in WAYS.items():
        print(f" | {name} {np.mean([score(way, drift, s) for s in range(10)]):.3f}", end="")
    print()
```
```walk
`turn`이 0이면 첫 번째 변수가, 1이면 두 번째 변수가 사고의 원인이에요. 1년 뒤부터 조금씩 넘어가요.
`WAYS`는 `t`번째 달을 맞힐 때 몇 번째 달부터 몇 번째 달 앞까지 배울지 정해요.
한 달을 맞히고, 다음 달에는 그만큼 밀어서 다시 배워요. 미래는 절대 안 봐요.
세상이 바뀔 때와 그대로일 때를 따로 견줘요. AUC는 0.5면 찍기, 1이면 만점이에요.
?? slice(a, b) = `[a:b]`와 같은 자르기예요 ;; lambda t: (t - 6, t) = 이름 없는 짧은 함수예요 ;; predict_proba(x)[:, 1] = 사고가 날 확률이에요
```
![달마다 네 방법의 AUC가 벌어지는 선 그림](papers/img/p-doubleadapt-2.png)

**그림 읽는 순서**
1. ① 처음 1년만 배운 모형은 갈수록 떨어져요.
2. ② 지금까지 전부 배운 모형도 떨어져요. 오래된 자료가 발목을 잡아요.
3. ③ 최근 여섯 달로 배우면 버텨요.

세상이 그대로면 네 방법이 거의 같고, 지난달만 본 쪽이 조금 낮아요. 자료가 적어서예요. 얼마나 최근만 볼지는 **세상이 얼마나 빨리 바뀌는지**에 달려 있어요.

<mark>모형을 바꾸기 전에, 지금 모형과 새 모형을 같은 달 자료로 견줘요.</mark>

### 더 깊이: 두 겹으로 배운다는 말
DoubleAdapt는 안쪽과 바깥쪽에서 두 번 배워요.

$$\theta' = \phi - \alpha \nabla L_{\text{이번 달}}(\phi), \qquad \phi \leftarrow \phi - \beta \nabla L_{\text{다음 달}}(\theta')$$

- **안쪽:** 출발점 $\phi$에서 시작해 이번 달 자료로 한 걸음 고쳐요. 그 결과가 $\theta'$예요.
- **바깥쪽:** 고친 모형이 다음 달을 잘 맞혔는지 보고, 출발점 자체를 옮겨요.

이번 달을 잘 맞히는 게 목표가 아니에요. **한 걸음 고친 뒤 다음 달을 잘 맞히는 출발점**을 찾는 거예요. 새 자료를 다음 달처럼 바꾸는 방법도 바깥쪽에서 함께 배워요.
@@related
q8-monitor | q4-scoremon
@@ct
사고가 충분히 쌓인 가장 짧은 기간 | 25
달마다 난 사고 건수 목록 `bad`가 있어요. `t`번째 달까지의 자료로 배울 때, 사고가 `need`건 이상 들어가는 **가장 짧은 최근 기간**의 시작 위치를 달마다 구하는 함수 `starts(bad, need)`를 쓰세요. 위치는 0부터 세고, 아직 모자란 달은 `None`이에요. `need`는 1 이상이에요. 목록 길이의 몇 배 안에서 끝나게 쓰세요.

```python
starts([3, 5, 2, 4, 6], 7)      # [None, 0, 1, 1, 3]
starts([1, 0, 1], 5)            # [None, None, None]
```
---
```python
def starts(bad, need):
    out, start, total = [], 0, 0
    for count in bad:
        total += count
        while total - bad[start] >= need:
            total -= bad[start]
            start += 1
        out.append(start if total >= need else None)
    return out
```
새 달을 더하고, 맨 앞 달을 빼도 `need`건이 남으면 앞을 줄여요. 두 위치가 뒤로만 움직여서 모두 합쳐 `2n`번이면 끝나요. 이런 방법을 투 포인터라고 해요. 달마다 처음부터 다시 더하면 `n²`번이 걸려요. 드문 사고를 배울 때는 '최근 6달'보다 '사고 100건이 쌓인 기간'처럼 정하는 편이 안전해요.
@@say
질문: 모형을 얼마나 자주 다시 학습하겠어요?
새 자료가 들어올 때마다 모형을 조금씩 고치되, 자료와 모형의 출발점을 함께 맞춰 분포 이동에 버티게 한 논문입니다.
저는 사고 원인이 서서히 바뀌는 가상 자료로 확인했습니다. 지금까지의 자료를 모두 쓴 모형은 AUC가 0.65였고, 최근 여섯 달만 쓴 모형은 0.76이었습니다.
그래서 재학습 주기를 정할 때는 세상이 바뀌는 속도와 답이 나오는 시점을 먼저 보고, 새 모형이 같은 기간에서 지금 모형보다 나을 때만 바꾸겠습니다.
