import json,hashlib,shutil,os,sys,glob
S='2f736d1a-96b0-4df4-9eea-4c681e5b8cf3'
best=None
def walk(o):
    global best
    if isinstance(o,dict):
        for v in o.values(): walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
    elif isinstance(o,str) and '"version_note"' in o and '1798007027-3367' in o and '"files"' in o:
        try: best=json.loads(o[o.index('{'):])
        except Exception as e: print('parse',e)
for l in open(sys.argv[1]):
    if '1798007027-3367' in l: walk(json.loads(l))
assert best
D=glob.glob(f'claude-0/a/*/scratchpad/artifact-files/{S}')[0]
h=lambda p:hashlib.sha256(open(p,'rb').read()).hexdigest()
bad=0;add=0
for f in best['files']:
    p='site/'+f['path']
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p),exist_ok=True); shutil.copy(D+'/'+f['path'],p); add+=1
    if h(p)!=f['sha256']: bad+=1; print('DIFF',p)
open('live_sha_v83.txt','w').write(''.join(f"{f['sha256']}  {f['path']}\n" for f in best['files']))
print('live',len(best['files']),'added',add,'bad',bad)
