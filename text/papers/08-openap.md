# p-openap | 논문의 발견, 다시 계산해도 나올까요? | 주식 수익률을 맞힌다는 신호 319개를 처음부터 다시 계산한 논문이에요. | 시험
@@cite
Open Source Cross-Sectional Asset Pricing
Chen, Zimmermann · Critical Finance Review 2022
이 글은 2021년에 나온 미국 연준 토론 논문판을 읽고 썼어요
원문 = https://www.federalreserve.gov/econres/feds/open-source-cross-sectional-asset-pricing.htm
코드 = https://github.com/OpenSourceAP/CrossSection
@@easy
요리책대로 했을 때 같은 맛이 나는지와, 다른 손님도 맛있다고 하는지는 다른 질문이에요. 이 논문은 첫 번째 질문에 답했어요.
@@terms
신호 = 앞으로 수익률이 높을 주식을 골라 준다는 회사의 특징. 예를 들면 '값이 싼 주식'
재현 = 같은 자료와 같은 방법으로 다시 계산해 같은 결과가 나오는지 보는 일
새 자료로 확인 = 발견할 때 쓰지 않은 자료에서도 나타나는지 보는 일
t값 = 효과가 우연한 흔들림의 몇 배인지. 흔히 1.96을 넘으면 유의하다고 해요
@@body
### 왜 궁금했을까요?
2020년에 한 연구팀이 주식 신호 452개를 다시 계산했어요. 절반쯤이 유의하지 않았어요. 수익률 연구를 믿어도 되냐는 말이 나왔어요.

저자들은 의심했어요. 발견이 틀린 걸까요, 아니면 **처음부터 유의하지 않던 신호까지 넣은 걸까요?**

### 무엇을 했나요?
논문 글만 보고 신호 319개의 코드를 새로 짰어요. 그리고 원래 논문의 표를 손으로 모아 신호를 나눴어요. 원래 뚜렷했던 게 161개, 애매했던 게 44개예요. 코드와 자료는 모두 공개했어요.

![신호 452개를 원래 뚜렷했던 118개까지 좁혀 가는 그림](papers/img/p-openap-1.png)

**그림 읽는 순서**
1. ① 앞선 연구가 다시 계산한 452개예요.
2. ② 같은 신호를 사고파는 주기만 바꾼 걸 합치면 240개예요.
3. ③ 원래 논문에서 뚜렷했던 건 118개뿐이에요.
4. ④ 그중 117개가 다시 나왔어요.

### 결과는 어땠나요?
- **거의 다 다시 나왔어요.** 원래 뚜렷했던 161개 중 158개(98%)가 t값 1.96을 넘었어요.
- **크기도 비슷했어요.** 새로 구한 t값과 원래 t값을 견주니 기울기가 0.90, 설명력이 83%였어요(그림 3).
- **애매했던 44개는 여전히 애매했어요.** 그림 3에 나온 것들은 절반쯤만 1.96을 넘었어요.

### 어디까지 믿을 수 있나요?
**저자들이 밝힌 점**
- 다시 나온다고 돈을 벌 수 있는 건 아니에요. 논문이 발표된 뒤에는 수익률이 줄었어요(그림 7).
- 사고파는 비용까지 빼면 남은 수익도 거의 사라진다는 다른 연구를 소개해요.
- 수백 개를 짰으니 코드 실수가 남아 있을 수 있어요. 예전 판에서도 하나를 찾아 고쳤어요.

**우리가 본 점**
- **'뚜렷했던 신호'를 저자들이 정했어요.** 기준을 바꾸면 98%도 달라져요.
- **98%는 발견이 진짜라는 뜻이 아니에요.** 같은 기간의 자료로 다시 계산했으니, 우연히 나온 결과도 똑같이 다시 나와요. 아래에서 직접 봐요.

### 따라 치기: 재현 100%인데 절반이 사라져요
신호 1,000개를 만들고 50개에만 진짜 효과를 넣어요. 논문의 신호가 아니라 교육용 가상 자료예요.

```python
import numpy as np

def t_value(returns):                       # 평균이 흔들림의 몇 배인지
    return returns.mean(axis=0) / (returns.std(axis=0, ddof=1) / np.sqrt(len(returns)))

MONTHS, SIGNALS, REAL = 120, 1000, 50
true_mean = np.zeros(SIGNALS)
true_mean[:REAL] = 0.25                     # 앞의 50개만 진짜예요

table = []
for seed in range(20):
    rng = np.random.default_rng(seed)
    first = rng.normal(true_mean, 1, (MONTHS, SIGNALS))      # 발견할 때 쓴 자료
    later = rng.normal(true_mean, 1, (MONTHS, SIGNALS))      # 그 뒤에 쌓인 자료
    for line in (1.96, 3.0):
        found = t_value(first) > line
        again = (t_value(first)[found] > line).mean()
        still = (t_value(later)[found] > 1.96).mean()
        table.append([found.sum(), found[:REAL].sum(), again, still])

result = np.array(table).reshape(20, 2, 4).mean(axis=0)
for line, (found, real, again, still) in zip((1.96, 3.0), result):
    print(f"기준 {line:.2f}: 발견 {found:.0f}개 중 진짜 {real:.0f}개"
          f" | 같은 자료로 재현 {again:.0%} | 새 자료에서도 유의 {still:.0%}")
```
```walk
`t_value`는 신호마다 t값을 구해요. 세로 한 줄이 신호 하나예요.
신호 1,000개 중 앞의 50개에만 진짜 효과를 넣어요.
`first`에서 찾은 신호를 `later`에서 다시 봐요. 두 자료의 진짜 효과는 똑같아요.
`again`은 같은 자료로 다시 계산한 비율이에요. 당연히 전부 다시 나와요.
기준을 3.0으로 올리면 찾는 수는 줄고, 새 자료에서도 남는 비율은 올라가요.
?? axis=0 = 세로로 계산해요. 여기서는 신호마다 ;; found[:REAL].sum() = 찾은 것 중 진짜 신호가 몇 개인지 세요 ;; reshape(20, 2, 4) = 20번 × 기준 2개 × 값 4개로 모양을 바꿔요
```
![처음 t값과 새 자료의 t값을 점으로 견준 그림](papers/img/p-openap-2.png)

**그림 읽는 순서**
1. ① 세로선 오른쪽이 처음 자료에서 '발견'한 신호예요.
2. ② 빨간 점은 진짜 신호예요. 새 자료에서도 대부분 0보다 위에 있어요.
3. ③ 회색 점은 우연히 넘은 신호예요. 새 자료에서는 0 근처로 돌아가요.

<mark>같은 자료로 다시 나왔다는 건 계산이 맞다는 뜻이지, 효과가 진짜라는 뜻은 아니에요.</mark>

### 더 깊이: 우연히 넘는 신호는 몇 개일까요?
진짜 효과가 없는 신호 950개도 t값이 1.96을 넘을 수 있어요. 한쪽으로만 보면 그 확률이 2.5%예요.

$$950 \times 0.025 \approx 24$$

위 결과에서도 발견 65개 중 가짜가 26개였어요. 기준을 3.0으로 올리면 확률이 약 0.13%라 가짜는 한두 개만 남아요. 대신 진짜 신호도 절반 넘게 놓쳐요. 기준을 올리는 데는 값이 있어요.
@@related
q2-multi | q8-track
@@ct
두 번 모두 넘은 신호 | 15
신호 이름과 t값을 담은 사전 `first`와 `later`가 있어요. `first`에서 `line`을 넘은 신호를 '발견'이라고 해요. `(발견한 수, later에서도 line을 넘은 비율, 부호가 뒤집힌 신호 이름 목록)`을 돌려주는 함수 `check(first, later, line)`을 쓰세요. 비율은 소수 둘째 자리까지, 이름은 가나다순이에요. `later`에 없는 신호는 못 넘은 것으로 세요. 발견이 없으면 비율은 `None`이에요.

```python
first = {"배당": 2.5, "크기": 3.1, "거래량": 2.0, "금리": 0.4}
later = {"배당": 2.2, "크기": -0.3, "금리": 2.4}
check(first, later, 1.96)      # (3, 0.33, ['크기'])
```
---
```python
def check(first, later, line):
    found = [name for name, t in first.items() if t > line]
    if not found:
        return 0, None, []
    kept = sum(later.get(name, 0) > line for name in found)
    flipped = sorted(name for name in found if later.get(name, 0) < 0)
    return len(found), round(kept / len(found), 2), flipped
```
`later.get(name, 0)`은 이름이 없으면 0을 줘요. `later[name]`으로 쓰면 '거래량'에서 멈춰요. '금리'는 새 자료에서만 넘었으니 발견에 넣지 않아요. 사전에서 찾는 건 한 번에 끝나서 신호 수만큼만 걸려요.
@@say
질문: 다시 나온 결과와 믿을 수 있는 결과는 어떻게 다른가요?
주식 수익률 신호를 다시 계산해, 원래 뚜렷했던 161개 중 98%가 다시 유의하다는 것을 보이고 코드와 자료를 공개한 논문입니다.
저는 재현과 새 자료 확인이 다르다는 점을 가상 자료로 봤습니다. 신호 1,000개 중 1.96을 넘은 것은 같은 자료로는 모두 다시 나왔지만, 새 자료에서는 절반만 남았습니다.
그래서 분석을 보고할 때 몇 개를 시험했는지 적고, 코드로 재현되는지와 새 기간에서도 유지되는지를 나누어 말하겠습니다.
