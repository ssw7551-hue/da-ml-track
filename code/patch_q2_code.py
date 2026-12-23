import json,re,sys
p='site/index.html'; s=open(p,encoding='utf-8').read()
def rep(a,b,n=1):
    global s; c=s.count(a); assert c==n,(c,a[:60]); s=s.replace(a,b)
gen='''import pandas as pd, numpy as np
from scipy import stats
rng = np.random.default_rng(2026)
# K카드 앱 혜택 안내 화면 위치 실험(교육용 가상): A 첫 화면, B 세 번째 화면
n = {"A": 44_700, "B": 45_489}; back = {"A": 8_502, "B": 8_279}       # 7일 재방문 인원
ab = pd.concat([pd.DataFrame({"version": v, "revisit_7": rng.permutation(np.r_[np.ones(back[v], bool), np.zeros(n[v] - back[v], bool)])})
                for v in n], ignore_index=True)
ab["sessions_7"] = rng.negative_binomial(0.6, 0.6 / (0.6 + np.where(ab.version == "A", 5.2, 5.0))) + ab.revisit_7 * 3
a = ab.loc[ab.version == "A", "sessions_7"]
b = ab.loc[ab.version == "B", "sessions_7"]
print(a.describe(), b.describe())'''
old_step0=s[s.index('{"code": "import pandas as pd\\ncc = pd.read_csv'):]
old_step0=old_step0[:old_step0.index('"note": ""}')+len('"note": ""}')]
new0=json.dumps({"code":gen,"ex":"K카드 앱 실험 로그를 만들어요(교육용 가상, 신뢰구간 절의 실험과 같은 인원·재방문율). sessions_7은 7일 동안 앱을 연 횟수예요. 평균은 5~6회인데 최댓값이 80회 안팎인 극단값이 있는지 꼭 봐요. 진짜 실험 로그가 있으면 같은 열(version, revisit_7, sessions_7)로 바꿔 넣으면 돼요.","lang":"python","note":"0단계 · 실험 로그 만들기"},ensure_ascii=False)
rep(old_step0,new0)
rep('"note": "준비: Kaggle \'Mobile Games A/B Testing - Cookie Cats\' 데이터(cookie_cats.csv)"','"note": "K카드 앱 혜택 안내 화면 A/B 실험(교육용 가상). 0단계 코드가 데이터를 만들어요."')
rep('Welch t-검정은 두 그룹의 분산이 달라도 돼요.','Welch t-검정은 두 그룹의 분산이 달라도 돼요(출력: t 약 4.05, 평균 차이 0.10~0.28회).')
rep('tab = pd.crosstab(cc[\\"version\\"], cc[\\"retention_7\\"])','tab = pd.crosstab(ab[\\"version\\"], ab[\\"revisit_7\\"])')
rep('버전 × 7일 리텐션 교차표','버전 × 7일 재방문 교차표')
rep("'리텐션 차이 몇 %p, 신뢰구간 얼마'","'재방문율 차이 몇 %p, 신뢰구간 얼마'")
rep('base, lift = 0.19, 0.01                # 기존 7일 리텐션 19%','base, lift = 0.19, 0.01                # 기존 7일 재방문율 19%')
rep('n_a, n_b = (cc.version == \\"gate_30\\").sum(), (cc.version == \\"gate_40\\").sum()','n_a, n_b = (ab.version == \\"A\\").sum(), (ab.version == \\"B\\").sum()')
open(p,'w',encoding='utf-8').write(s)
