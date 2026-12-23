import json,sys; sys.path.insert(0,'code')
from sqldrill_steps import S
p='site/index.html'; s=open(p,encoding='utf-8').read()
k='"q2-sqldrill": {'; i=s.index(k); j=i+len(k)-1; d=0
for x in range(j,len(s)):
    if s[x]=='{': d+=1
    elif s[x]=='}':
        d-=1
        if d==0: break
new={"lang":"sql","note":"시간을 재고 풀어요. 한 문제에 15분이 목표예요. 아래 4개는 코딩 테스트와 실무에서 가장 자주 나오는 패턴이에요. 0단계로 K카드를 불러오면 DuckDB에서 그대로 실행돼요.",
     "steps":[{"code":c,"ex":e,"lang":"sql","note":""} for c,e in S]}
s=s[:i]+'"q2-sqldrill": '+json.dumps(new,ensure_ascii=False)+s[x+1:]
a=s.index('/* 2권 q2-sqldrill: v76 교체 전까지 DA마켓 유지 */'); b=s.index('})();',a)+len('})();')
s=s[:a]+s[b:].lstrip('\n') if s[b]=='\n' else s[:a]+s[b:]
s=s.replace('"q1-cohort", "q1-privacy"].forEach(id => { if (CODE[id] && CODE[id].steps) CODE[id].steps.unshift(KLOAD)','"q1-cohort", "q1-privacy", "q2-sqldrill"].forEach(id => { if (CODE[id] && CODE[id].steps) CODE[id].steps.unshift(KLOAD)',1)
s=s.replace('"ex": "1권 실습은 모두 같은 가상 카드사 데이터 K카드로 돌아가요.','"ex": "1·2권 실습은 같은 가상 카드사 데이터 K카드로 돌아가요.',1)
open(p,'w',encoding='utf-8').write(s)
