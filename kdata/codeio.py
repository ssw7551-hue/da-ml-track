"""index.html의 CODE 객체를 node로 평가해 JSON으로 꺼낸다."""
import json, subprocess, re, sys
def extract(path):
    s = open(path).read()
    i = s.index("const CODE = ")
    js = r'''
const fs=require('fs'); const s=fs.readFileSync(process.argv[2],'utf8');
const i=s.indexOf('const CODE = ');
// CODE 정의 + Object.assign(CODE, …) 블록들만 모아 평가
let src='var CODE = '+s.slice(i+13, s.indexOf('\n', i))+'\n';
const re=/\nObject\.assign\(CODE, \{/g; let m;
while((m=re.exec(s))){ let j=m.index+1; let depth=0, k=s.indexOf('{', j);
  for(let p=k;p<s.length;p++){ const ch=s[p]; if(ch==='"'){ p++; while(s[p]!=='"'){ if(s[p]==='\\') p++; p++; } continue;}
    if(ch==='{')depth++; else if(ch==='}'){depth--; if(depth===0){ src+='Object.assign(CODE, '+s.slice(k,p+1)+');\n'; break;}}}}
eval(src); process.stdout.write(JSON.stringify(CODE));
'''
    open('kdata/_code.js','w').write(js)
    out = subprocess.run(["node", "kdata/_code.js", path], capture_output=True, text=True)
    if out.returncode: raise RuntimeError(out.stderr[:2000])
    return json.loads(out.stdout)
if __name__ == "__main__":
    C = extract(sys.argv[1])
    for k in sorted(C):
        if k.startswith(sys.argv[2] if len(sys.argv) > 2 else "q1"):
            st = C[k].get("steps", [])
            txt = json.dumps(C[k], ensure_ascii=False)
            print(k, "steps", len(st), "chars", len(txt), "olist" if re.search("(?i)olist|order_|customer_unique|damarket|purchase|DA마켓", txt) else "")
