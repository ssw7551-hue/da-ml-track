"""site/index.html: 옛 q1 CODE 항목 제거 + DA마켓 IIFE 교체 + K카드 CODE 블록 삽입"""
import json, re, sys
P = "site/index.html"
s = open(P, encoding="utf-8").read()
J = json.load(open("code/q1_new.json", encoding="utf-8"))
NEW, LOAD, EV0 = J["NEW"], J["LOAD"], J["EV0"]

def span(s, k):
    """'"k": {' 부터 짝 맞는 '}'까지 (문자열 인식)"""
    i = s.index('{', k)
    depth = 0; p = i
    while True:
        ch = s[p]
        if ch == '"':
            p += 1
            while s[p] != '"':
                p += 2 if s[p] == '\\' else 1
        elif ch == '{': depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0: return p + 1
        p += 1

removed = 0
for key in NEW:
    while True:
        m = re.search(re.escape(f'"{key}": {{'), s)
        if not m: break
        a, b = m.start(), span(s, m.start())
        # 뒤 쉼표 또는 앞 쉼표 제거
        if s[b:b + 2] == ', ': b += 2
        elif s[b:b + 1] == ',': b += 1
        elif s[a - 2:a] == ', ': a -= 2
        s = s[:a] + s[b:]; removed += 1

# DA마켓 IIFE: q2-sqldrill만 유지
a = s.index('/* 1권 DA마켓 전환: 실습 0단계 */')
b = s.index('Object.assign(CODE, {"q6-choose"', a)
old = s[a:b]
fl = old[old.index('const FULL = '):old.index('};\n', old.index('EV0 = ')) + 2]   # FULL, LOAD, EV0 정의
keep = ('/* 2권 q2-sqldrill: v76 교체 전까지 DA마켓 유지 */\n(function () { ' + fl.replace('EV0 = ', 'EV0_ = ', 1) +
        '\n  if (CODE["q2-sqldrill"] && CODE["q2-sqldrill"].steps) CODE["q2-sqldrill"].steps.unshift(FULL, LOAD);\n})();\n')
LOADS = ["q1-model", "q1-select", "q1-agg", "q1-join", "q1-pandas", "q1-quality", "q1-center", "q1-spread", "q1-dist",
         "q1-outlier", "q1-corr", "q1-cte", "q1-window", "q1-metric", "q1-cohort", "q1-privacy"]
APPS = ["q1-bq", "q1-event", "q1-funnel"]
newblk = ('/* 1권 K카드 전환 (v75): 실습 탭 */\nObject.assign(CODE, ' + json.dumps(NEW, ensure_ascii=False) + ');\n'
          '(function () { const KLOAD = ' + json.dumps(LOAD, ensure_ascii=False) + ', KEV0 = ' + json.dumps(EV0, ensure_ascii=False) + ';\n'
          '  ' + json.dumps(LOADS) + '.forEach(id => { if (CODE[id] && CODE[id].steps) CODE[id].steps.unshift(KLOAD); });\n'
          '  ' + json.dumps(APPS) + '.forEach(id => { if (CODE[id] && CODE[id].steps) CODE[id].steps.unshift(KEV0); });\n})();\n')
s = s[:a] + newblk + keep + s[b:]
newblk_js = newblk
assert "</script" not in json.dumps(NEW, ensure_ascii=False).lower()
open(P, "w", encoding="utf-8").write(s)
print("removed", removed, "len", len(s))
