import re
def spans(s, key_re=r'"(q[0-9]-[a-z0-9]+)":\s*\{"lang"'):
    out=[]
    for m in re.finditer(key_re,s):
        j=s.find('{',m.end()-7); depth=0; k=j
        while True:
            c=s[k]
            if c=='{':depth+=1
            elif c=='}':
                depth-=1
                if depth==0:break
            elif c=='"':
                k+=1
                while s[k]!='"':
                    if s[k]=='\\':k+=1
                    k+=1
            k+=1
        out.append((m.group(1),j,k+1))
    return out
