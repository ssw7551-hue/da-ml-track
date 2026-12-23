"""남은 커머스 표현 위치 덤프: python v81_scan.py > ../v81/scan.txt"""
import json,re,sys,collections
W=r"주문|객단가|배송|장바구니|판매자|쇼핑|찜|리뷰|재고|매장|구매|상품|택배|물류|입점|셀러"
KEEP=r"코드 리뷰|쿼리 리뷰|리뷰어|리뷰받|리뷰 코멘트|보고서 리뷰|리뷰를 (받|쓴|요청)|PR|카드 상품|금융상품|대출 상품|보증 상품|상품기획|상품 조건|어트리뷰션|Attribution|동료 리뷰|재현성 리뷰|지표 리뷰|모형 리뷰|리뷰 체크리스트|리뷰할 때|리뷰에서|리뷰가|리뷰 양식|리뷰해|배포 전 리뷰|NSMC|영화 리뷰"
root='site/'
tot=collections.Counter()
for q in range(1,9):
    d=json.load(open(f'{root}book/q{q}.json'))
    for k,v in d.items():
        s=json.dumps(v,ensure_ascii=False)
        hs=[]
        for m in re.finditer(W,s):
            ctx=s[max(0,m.start()-30):m.end()+30]
            if re.search(KEEP,s[max(0,m.start()-8):m.end()+8]): continue
            hs.append(ctx.replace('\\n','⏎'))
        if hs:
            tot[k]=len(hs); print(f'## {k} ({len(hs)})')
            for h in hs[:400]: print('   ',h)
s=open(root+'index.html').read()
hs=[]
for m in re.finditer(W,s):
    if re.search(KEEP,s[max(0,m.start()-8):m.end()+8]): continue
    hs.append((m.start(),s[max(0,m.start()-40):m.end()+30].replace('\n','⏎')))
print(f'## index.html ({len(hs)})')
for p,h in hs: print('   ',p,h)
print('TOTAL',sum(tot.values())+len(hs), 'sections',len(tot), file=sys.stderr)
for k,n in tot.most_common(): print(k,n,file=sys.stderr)
