"""v84: 닫는 ** 앞이 문장부호이고 뒤가 조사일 때 별표가 그대로 보이던 오류 수정. 원본 v84/base/index.html(v83) → site/index.html"""
s = open('v84/base/index.html', encoding='utf-8').read()
def sub(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60])
    s = s.replace(a, b)
sub('function md(text) {\n', r'''// '**위양성률(FDR)**을'처럼 문장부호와 조사가 맞닿으면 마크다운이 굵게로 안 읽는다. 그런 것만 <strong>으로 바꾼다
const isWordCh = c => /[\p{L}\p{N}]/u.test(c || ""), isPunctCh = c => !!c && !/[\p{L}\p{N}\s]/u.test(c);
const fixBold = t => t.replace(/(?<![\\*])\*\*(?![\s*])((?:(?!\*\*|\n\s*\n)[\s\S])+?)(?<![\s\\*])\*\*(?!\*)/g, (m, x, i, all) =>
  (isPunctCh([...x].pop()) && isWordCh(all[i + m.length])) || (isPunctCh(x[0]) && isWordCh(all[i - 1])) ? `<strong>${x}</strong>` : m);
function fixBoldMd(text) { // 코드 안의 **(제곱)는 건드리지 않는다
  const code = [];
  const t = String(text || "").replace(/```[\s\S]*?(?:```|$)|`[^`\n]+`/g, m => { code.push(m); return `@@C${code.length - 1}@@`; });
  return fixBold(t).replace(/@@C(\d+)@@/g, (m, i) => code[+i] ?? m);
}
function md(text) {
''')
sub('window.marked.parse(text || "", { breaks: true })', 'window.marked.parse(fixBoldMd(text), { breaks: true })')
sub('''  let t = src
    .replace(/```[\\s\\S]*?```/g''', '''  let t = fixBold(src
    .replace(/```[\\s\\S]*?```/g''')
sub('''취소선이 되지 않게
    .replace(/@@C''', '''취소선이 되지 않게
  ).replace(/@@C''')
open('site/index.html', 'w', encoding='utf-8').write(s)
