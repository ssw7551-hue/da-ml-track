"""v93 화면: 잡지처럼 읽는 틀(위쪽 메뉴·짧은 홈·한 줄기 본문). v92(git 41441f8)의 index.html에서 시작해 site/index.html을 만든다. book/*.json은 읽기만 한다."""
import json, os, re, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = subprocess.check_output(["git", "show", "41441f8:site/index.html"], cwd=R).decode()

def sub(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
def cut(a, b, new=""):
    """a부터 b 앞까지를 new로 바꾼다."""
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); i = s.index(a); j = s.index(b, i + len(a)); s = s[:i] + new + s[j:]
def fn(name, new):
    """function name(...) { … } 하나를 통째로 바꾼다(닫는 괄호는 줄 맨 앞)."""
    global s
    m = re.findall(r"^function " + name + r"\(", s, re.M); assert len(m) == 1, (name, len(m))
    i = re.search(r"^function " + name + r"\(", s, re.M).start(); j = s.index("\n}\n", i) + 3; s = s[:i] + new.strip("\n") + "\n" + s[j:]

mins = {}
for q in range(1, 9):
    for k, v in json.load(open(f"{R}/site/book/q{q}.json")).items(): mins[k] = v.get("min") or 10

# ── 머리 ──
sub("<title>빅데이터전공공부</title>\n", """<title>빅데이터전공공부</title>
<meta name="claude:search" content="데이터 분석과 머신러닝을 여덟 권으로 나눠 읽는 한국어 학습 사이트. 이어서 읽을 글을 고르고, 교재를 읽고, 코드와 연습 문제를 풀고, 메모와 간격 복습을 남긴다. 흰 바탕에 버건디 포인트를 쓴 잡지 같은 화면이다.">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
""")
sub("family=Noto+Sans+KR:wght@400;500;700;800&", "")
s = s.replace('"Noto Sans KR", "Apple SD Gothic Neo"', '"Pretendard Variable", Pretendard, "Apple SD Gothic Neo"')
sub("/* Layout: 좌측 고정 사이드바(브랜드·메뉴·진도) + 상단 경로/검색 바 + 넓은 카드형 본문. 따뜻한 회분홍 바탕에 버건디 포인트. */", "/* Layout: 위쪽 메뉴 + 흰 바탕 + 가운데 한 줄기 본문. 상자 대신 여백과 얇은 선. 버건디는 강조에만. */")
for a, b in [("--bg: #f5f2f3", "--bg: #ffffff"), ("--surface-2: #efe9ea", "--surface-2: #f7f5f5"), ("--surface-3: #e8e0e2", "--surface-3: #efebec"), ("--line: #e4d9dc", "--line: #ebe6e7"),
             ("--line-strong: #d4c2c7", "--line-strong: #d6cdd0"), ("--fg: #2b1c20", "--fg: #1d1719"), ("--fg-2: #5a4248", "--fg-2: #4b4144"), ("--muted: #a1727c", "--muted: #74696c"), ("--accent-soft: #f4e3e6", "--accent-soft: #fbeef0")]: sub(a + ";", b + ";")

# ── 틀 모양 ──
cut("/* ── 골격 ── */", ".results {", """/* ── 골격 ── */
.app { min-height: 100vh; }
.topbar { position: sticky; top: env(safe-area-inset-top, 0px); z-index: 20; background: var(--surface); border-bottom: 1px solid var(--line); }
.topin { max-width: 1288px; margin: 0 auto; min-height: 64px; display: flex; align-items: center; gap: 28px; padding-left: max(24px, env(safe-area-inset-left, 0px)); padding-right: max(24px, env(safe-area-inset-right, 0px)); }
.brand { display: flex; align-items: center; gap: 10px; min-height: 44px; padding: 0; background: none; border: 0; cursor: pointer; font-size: 1.05rem; font-weight: 800; letter-spacing: -0.02em; white-space: nowrap; }
.logo { width: 32px; height: 32px; border-radius: 9px; background: var(--accent); display: grid; place-items: center; flex: none; }
.logo img { width: 26px; height: 26px; object-fit: contain; display: block; }
.nav-group { display: flex; align-items: center; gap: 4px; margin-left: auto; }
.nav-item { min-height: 44px; padding: 0 12px; border: 0; background: none; cursor: pointer; font-size: 0.97rem; font-weight: 500; color: var(--fg-2); white-space: nowrap; border-radius: 10px; }
.nav-item:hover { color: var(--accent); }
.nav-item[aria-current="page"] { color: var(--fg); font-weight: 800; }
.nav-item .count { margin-left: 5px; font-size: 0.78rem; font-weight: 700; background: var(--accent); color: var(--accent-fg); border-radius: 999px; padding: 1px 7px; }
.more { position: relative; }
.more > summary { list-style: none; display: flex; align-items: center; color: var(--fg-2); }
.more > summary::-webkit-details-marker { display: none; }
.more-panel { position: absolute; right: 0; top: calc(100% + 8px); width: 268px; background: var(--surface); border: 1px solid var(--line); border-radius: 18px; box-shadow: 0 18px 44px rgba(29, 23, 25, 0.14); padding: 10px; display: grid; }
.more-panel .nav-item { text-align: left; }
.more-panel .nav-item:hover { background: var(--surface-2); }
.side-foot { border-top: 1px solid var(--line); margin-top: 8px; padding: 12px 12px 6px; display: grid; gap: 6px; }
.sync { display: flex; gap: 6px; align-items: center; font-size: 0.82rem; color: var(--muted); }
.sync .dot { width: 6px; height: 6px; border-radius: 50%; background: var(--line-strong); flex: none; }
.sync .dot.on { background: var(--good); }
.find-btn { width: 44px; height: 44px; margin-left: -20px; display: grid; place-items: center; border: 0; background: none; cursor: pointer; color: var(--fg-2); flex: none; border-radius: 10px; }
.find-btn:hover { color: var(--accent); }
.find-btn svg { width: 21px; height: 21px; stroke: currentColor; fill: none; stroke-width: 1.8; stroke-linecap: round; }
.search { position: relative; max-width: 720px; margin: 0 auto; padding: 4px 24px 18px; }
.search input { width: 100%; min-height: 50px; border: 0; background: var(--surface-2); border-radius: 14px; padding: 0 18px; font-size: 1.05rem; }
.crumbs { max-width: 1240px; margin: 0 auto 20px; display: flex; gap: 8px; align-items: center; font-size: 0.9rem; color: var(--muted); flex-wrap: wrap; }
.crumbs:empty { display: none; }
.crumbs b { color: var(--fg); font-weight: 600; }
.crumbs button { background: none; border: 0; padding: 0; min-height: 32px; color: inherit; cursor: pointer; }
.crumbs button:hover { color: var(--accent); }
""")
sub("top: calc(100% + 6px); left: 0; right: 0; background: var(--surface); border: 1px solid var(--line); border-radius: var(--r-md);", "top: calc(100% - 10px); left: 24px; right: 24px; z-index: 5; background: var(--surface); border: 1px solid var(--line); border-radius: var(--r-md);")
sub("main { padding-block: 40px 80px;", "main { padding-block: 48px 120px;")
sub(".view { max-width: 1180px; margin: 0 auto; display: flex; flex-direction: column; gap: 28px; }", ".view { max-width: 1240px; margin: 0 auto; display: flex; flex-direction: column; gap: 32px; }")
cut("/* ── 대시보드 ── */", ".tile {", """/* ── 홈 ── */
.feat { display: grid; grid-template-columns: minmax(0, 1.05fr) minmax(0, 1fr); width: 100%; min-height: 440px; border: 0; border-radius: 28px; overflow: hidden; padding: 0; text-align: left; cursor: pointer; background: var(--c-bg); color: var(--c-ink); }
.feat-t { padding: clamp(28px, 4.4vw, 60px); display: flex; flex-direction: column; gap: 14px; align-items: flex-start; min-width: 0; }
.feat .k { font-weight: 600; font-size: 1rem; }
.feat h1 { font-size: clamp(1.9rem, 3.8vw, 3rem); font-weight: 800; line-height: 1.25; letter-spacing: -0.03em; word-break: keep-all; }
.feat p { font-size: 1.12rem; line-height: 1.65; max-width: 34ch; word-break: keep-all; }
.feat .go { margin-top: auto; background: var(--c-ink); color: var(--c-bg); font-weight: 700; border-radius: 14px; padding: 13px 24px; }
.feat svg, .vol-c svg { display: block; width: 100%; height: 100%; }
.feat:hover .go { opacity: 0.88; }
.hsec { display: grid; grid-template-columns: minmax(0, 340px) minmax(0, 1fr); gap: 24px 60px; padding-top: 48px; }
.hsec.one { grid-template-columns: minmax(0, 1fr); }
.hsec h2 { font-size: 1.85rem; font-weight: 700; letter-spacing: -0.03em; }
.hsec-h p { color: var(--muted); font-size: 1.08rem; margin-top: 8px; word-break: keep-all; }
.hlist { display: grid; }
.hitem { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 4px 24px; align-items: baseline; border: 0; border-top: 1px solid var(--line); background: none; padding: 24px 0; text-align: left; cursor: pointer; }
.hitem:first-child { border-top: 0; padding-top: 4px; }
.hitem b { font-size: 1.3rem; font-weight: 700; letter-spacing: -0.02em; line-height: 1.4; }
.hitem:hover b { color: var(--accent); }
.hitem span { color: var(--fg-2); font-size: 1.02rem; line-height: 1.6; word-break: keep-all; }
.hitem small { grid-row: 1; grid-column: 2; color: var(--muted); font-size: 0.92rem; white-space: nowrap; }
.shelf { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 36px 22px; }
.vol-c { border: 0; background: none; padding: 0; text-align: left; cursor: pointer; display: grid; gap: 5px; align-content: start; min-width: 0; word-break: keep-all; }
.vol-c i { display: block; aspect-ratio: 4 / 3; border-radius: 18px; overflow: hidden; background: var(--c-bg); margin-bottom: 10px; }
.vol-c b { font-size: 1.13rem; font-weight: 700; letter-spacing: -0.02em; line-height: 1.4; }
mark { background: linear-gradient(transparent 58%, #f9d5da 58%); color: inherit; font-weight: 700; padding: 0 1px; }
.chap .md img { cursor: zoom-in; }
dialog.pic { max-width: none; max-height: none; width: 100vw; height: 100dvh; border: 0; padding: 0; background: #fff; overflow: auto; }
dialog.pic img { display: block; box-sizing: border-box; width: 100%; max-width: 1500px; margin: 0 auto; padding: 16px 12px; cursor: zoom-in; }
dialog.pic.big img { width: max(100%, 900px); cursor: zoom-out; }
dialog.pic p { margin: 0; padding: 20px 90px 8px 16px; min-height: 60px; color: var(--muted); font-size: 0.95rem; position: sticky; left: 0; box-sizing: border-box; width: 100vw; }
@media (min-width: 900px) { dialog.pic p { visibility: hidden; } dialog.pic img, dialog.pic.big img { cursor: default; } }
dialog.pic button { position: fixed; top: 10px; right: 12px; z-index: 1; }
.vol-c:hover b { color: var(--accent); }
.vol-c span { color: var(--fg-2); font-size: 0.95rem; line-height: 1.5; }
.vol-c small { color: var(--muted); font-size: 0.88rem; }

/* ── 접는 묶음(로드맵·연습 문제) ── */
.fold { border-top: 1px solid var(--line); scroll-margin-top: 72px; }
.fold > summary { list-style: none; display: grid; grid-template-columns: minmax(0, 1fr) auto 20px; gap: 4px 16px; align-items: baseline; padding: 24px 0; color: var(--fg); font-size: 1rem; font-weight: 400; }
.fold > summary::-webkit-details-marker { display: none; }
.fold > summary::after { content: "+"; color: var(--muted); font-size: 1.5rem; line-height: 1; text-align: right; }
.fold[open] > summary::after { content: "−"; }
.fold > summary b { font-size: 1.3rem; font-weight: 700; letter-spacing: -0.02em; }
.fold > summary:hover b { color: var(--accent); }
.fold > summary span { grid-row: 2; color: var(--fg-2); word-break: keep-all; }
.fold > summary small { color: var(--muted); font-size: 0.92rem; white-space: nowrap; }
.fold-b { display: flex; flex-direction: column; gap: 22px; padding: 0 0 36px; min-width: 0; }
.folds { display: block; border-bottom: 1px solid var(--line); }
.readtips { display: flex; gap: 10px 20px; flex-wrap: wrap; align-items: center; }
.mustpill { color: var(--accent); font-size: 0.8rem; font-weight: 700; margin-left: 8px; white-space: nowrap; }
.flowchip { font-size: 0.92rem; color: var(--muted); }
.fc-dots { display: inline-flex; gap: 4px; margin-right: 8px; vertical-align: 2px; }
.fc-dots i { width: 6px; height: 6px; border-radius: 50%; background: var(--line-strong); }
.fc-dots i.on { background: var(--accent); }
.fm-head { display: flex; justify-content: space-between; gap: 20px; align-items: flex-start; }
.fm-total { text-align: right; white-space: nowrap; display: grid; }
.fm-total .num { font-size: 1.6rem; font-weight: 700; }
.fm-grid { overflow-x: auto; }
.fm-row { display: grid; grid-template-columns: 210px minmax(380px, 1fr) 84px; gap: 14px; align-items: center; width: 100%; min-width: 700px; border: 0; background: none; padding: 5px 0; text-align: left; }
button.fm-row { cursor: pointer; }
.fm-row.here .fm-book b { color: var(--accent); }
.fm-book b, .fm-book small { display: block; line-height: 1.45; }
.fm-book small, .fm-step small, .fm-prog { color: var(--muted); font-size: 0.82rem; }
.fm-cells { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 6px; }
.fm-cell { min-height: 42px; border-radius: 9px; display: grid; place-items: center; font-weight: 600; font-size: 0.88rem; background: color-mix(in srgb, var(--accent) calc(var(--a) * 34%), var(--surface-2)); }
.fm-here { font-size: 0.8rem; color: var(--accent); font-weight: 800; }
.fm-step b, .fm-step small { display: block; line-height: 1.4; }
.fm-step b { font-size: 0.9rem; }
.fm-year { font-size: 0.88rem; font-weight: 700; padding: 16px 0 4px; }

""")
sub(".steps { display: grid;", ".page-head > .eyebrow { display: none; }\n.steps { display: grid;")
sub(".eyebrow { font-size: 0.7rem; letter-spacing: 0.18em; text-transform: uppercase;", ".eyebrow { font-size: 0.86rem;")
sub("font-size: 15px; line-height: 1.7; -webkit", "font-size: 16px; line-height: 1.7; -webkit")
sub(".page-head h1 { font-size: clamp(1.8rem, 3.2vw, 2.4rem); font-weight: 800; }", ".page-head h1 { font-size: clamp(1.9rem, 3.6vw, 2.7rem); font-weight: 800; letter-spacing: -0.03em; word-break: keep-all; }")
sub(".page-head p { color: var(--muted); max-width: 70ch; }", ".page-head p { color: var(--fg-2); max-width: 44em; font-size: 1.05rem; word-break: keep-all; }")
sub(".year-banner { border-top: 2px solid var(--accent); padding-top: 18px;", ".year-banner { padding-top: 28px;")
s = re.sub(r"letter-spacing: 0\.(?:06|1\d)em; ", "", s)

sub(".tutor { display: grid; grid-template-rows", ".tutor { display: grid; grid-template-columns: minmax(0, 1fr); grid-template-rows")
sub("  .card, .lab { padding: 18px; }", "  .card, .lab { padding: 18px; }\n  .card.tutor { padding: 0; }")
# ── 교재 모양 ──
cut(".book { display: grid; grid-template-columns: 270px", ".toc > summary {", """.book { display: grid; grid-template-columns: 216px minmax(0, 720px) minmax(0, 1fr); grid-template-rows: auto 1fr; column-gap: 56px; align-items: start; }
.chap-head { grid-column: 2; padding-bottom: 36px; display: grid; gap: 14px; }
.chap-head .meta { color: var(--muted); font-size: 0.97rem; }
.chap-head .meta b { color: var(--accent); }
.chap-head .sub { font-size: 1.2rem; line-height: 1.65; color: var(--fg-2); word-break: keep-all; }
.chap { grid-column: 2; }
.rail { grid-column: 1; grid-row: 1 / 3; position: sticky; top: 96px; max-height: calc(100vh - 120px); overflow-y: auto; display: grid; gap: 22px; }
.local > summary { list-style: none; color: var(--fg); font-weight: 700; font-size: 1rem; padding-bottom: 6px; }
.local > summary::-webkit-details-marker { display: none; }
.local button { display: block; width: 100%; border: 0; border-bottom: 1px solid var(--line); background: none; text-align: left; padding: 10px 0; font-size: 0.92rem; line-height: 1.5; color: var(--muted); cursor: pointer; word-break: keep-all; }
.local button:hover { color: var(--accent); }
.local button[aria-current] { color: var(--fg); font-weight: 700; border-bottom-color: var(--accent); }
.tools { display: grid; justify-items: start; }
.tools .btn { min-height: 40px; padding: 4px 0; font-size: 0.95rem; }
.memo-slot { grid-column: 3; grid-row: 1 / 3; position: sticky; top: 96px; min-width: 0; }
.memo-slot:empty { display: none; }
.next { display: grid; gap: 6px; width: 100%; text-align: left; border: 0; border-radius: 22px; background: var(--surface-2); padding: 28px 30px; cursor: pointer; }
.next small { color: var(--muted); font-size: 0.95rem; }
.next b { font-size: 1.35rem; font-weight: 700; letter-spacing: -0.02em; line-height: 1.4; }
.next:hover b { color: var(--accent); }
.next span { color: var(--fg-2); word-break: keep-all; }
dialog.tocd { width: min(460px, 100vw); max-width: none; height: 100dvh; max-height: none; margin: 0 auto 0 0; border: 0; padding: 20px 20px 40px; background: var(--surface); color: var(--fg); overflow-y: auto; }
dialog.tocd::backdrop { background: rgba(29, 23, 25, 0.38); }
.tocd-h { display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 6px; }
.tocd-h h2 { font-size: 1.35rem; }
.toc { padding-top: 12px; }
""")
cut(".toc > summary {", ".toc details.vol {")
sub("display: grid; grid-template-columns: 34px minmax(0, 1fr); gap: 4px; width: 100%; text-align: left; border: 0; background: none; padding: 5px 8px; border-radius: 8px; font-size: 0.84rem;", "display: grid; grid-template-columns: 48px minmax(0, 1fr) auto; gap: 4px; width: 100%; text-align: left; border: 0; background: none; padding: 9px 8px; border-radius: 8px; font-size: 0.95rem;")
sub(".toc .sec.read span:last-child::after", ".toc .sec.read span:nth-child(2)::after"); sub(".toc .sec.hasmemo span:last-child::before", ".toc .sec.hasmemo span:nth-child(2)::before")
sub("gap: 8px; font-size: 0.88rem; font-weight: 700; color: var(--fg); }", "gap: 8px; font-size: 1rem; font-weight: 700; color: var(--fg); }")
sub(".chap { min-width: 0; max-width: 78ch; display: flex; flex-direction: column; gap: 22px; }", ".chap { min-width: 0; display: flex; flex-direction: column; gap: 40px; }")
cut(".chap-head h1 { font-size: 1.9rem;", ".chap .md { font-size", ".chap-head h1 { font-size: clamp(1.9rem, 3.6vw, 2.6rem); font-weight: 800; letter-spacing: -0.03em; line-height: 1.3; word-break: keep-all; }\n")
sub(".chap .md { font-size: 1rem; line-height: 1.85; }", ".chap .md { font-size: 1.0625rem; line-height: 1.8; }\n.chap h2, .chap h3, .chap h4, .chap .md p, .chap .md li, .intro p, .intro li { word-break: keep-all; }\n.chap .md ol.circ { list-style: none; padding-left: 0; }")
sub(".chap .md > * + * { margin-top: 1.05em; }", ".chap .md > * + * { margin-top: 1.25em; }")
sub(".chap .md h3 { font-size: 1.14rem; font-weight: 800; margin-top: 2.3em; padding-bottom: 6px; border-bottom: 1px solid var(--line); }", ".chap .md h3 { font-size: 1.5rem; font-weight: 700; letter-spacing: -0.02em; line-height: 1.45; margin-top: 2.4em; }")
sub(".chap .md h4 { font-size: 1rem; margin-top: 1.3em; }", ".chap .md h4 { font-size: 1.15rem; font-weight: 700; margin-top: 1.9em; }")
sub(".chap .md > h3:first-child { margin-top: 0; }", ".chap .md > h3:first-child { margin-top: 0; }\n.chap [data-sec], .chap .md h3 { scroll-margin-top: 88px; }\n.chap .md > details.deep { border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); padding: 14px 0; }\n.chap .md > details.deep + details.deep { margin-top: -1px; }\n.deep > summary { color: var(--fg); font-size: 1rem; }\n.deep-tag { color: var(--muted); font-weight: 500; }\n.deep > * + * { margin-top: 1.1em; }")
sub(".goals { background: var(--accent-soft); border-radius: var(--r-md); padding: 14px 18px; }", ".goals > summary { min-height: 28px; color: var(--fg-2); font-size: 0.97rem; }")
cut(".intro { display: grid; gap: 14px; }", ".intro ul {", """.intro { display: grid; gap: 32px; padding-bottom: 36px; border-bottom: 1px solid var(--line); }
.intro h2 { font-size: 1.15rem; font-weight: 700; margin-bottom: 8px; }
.intro { font-size: 1.0625rem; }
""")
sub(".cwalk { border: 1px solid var(--line); border-left: 3px solid var(--accent); border-radius: var(--r-md); padding: 10px 16px; background: var(--surface); }", ".cwalk { border-radius: var(--r-md); padding: 14px 18px; background: var(--surface-2); }")
sub(".bsec h2 { font-size: 1.2rem; font-weight: 800; margin-bottom: 10px; }", ".bsec h2 { font-size: 1.5rem; font-weight: 700; letter-spacing: -0.02em; margin-bottom: 14px; }")
sub("border-top: 1px solid var(--line); padding-top: 18px; }\n.book-nav .btn", "align-items: center; }\n.book-nav .btn")
cut(".book.three {", ".memo-title {", """.memo { background: var(--surface); border: 1px solid var(--line); border-radius: 18px; padding: 16px; display: flex; flex-direction: column; gap: 10px; min-width: 0; max-height: calc(100vh - 130px); overflow: auto; }
""")
cut("@media (max-width: 900px) {\n  .book {", "@media (max-width: 1100px) {\n  .grid4", """@media (max-width: 1240px) {
  .memo-slot { position: fixed; right: 16px; bottom: 16px; top: auto; width: min(360px, calc(100vw - 32px)); z-index: 30; }
  .memo-slot .memo { max-height: 60vh; box-shadow: 0 18px 44px rgba(29, 23, 25, 0.18); }
  .book { grid-template-columns: 200px minmax(0, 720px); column-gap: 48px; }
}
@media (max-width: 900px) {
  .book { grid-template-columns: minmax(0, 1fr); grid-template-rows: none; }
  .chap-head, .rail, .chap { grid-column: 1; grid-row: auto; }
  .chap-head { padding-bottom: 20px; }
  .rail { position: static; max-height: none; gap: 8px; border-block: 1px solid var(--line); padding: 12px 0; margin-bottom: 32px; }
  .local > summary { min-height: 40px; padding: 8px 0 0; }
  .local > summary::after { content: " +"; color: var(--muted); }
  .local[open] > summary::after { content: " −"; }
  .tools { display: flex; flex-wrap: wrap; gap: 0 20px; }
  .feat { grid-template-columns: minmax(0, 1fr); min-height: 0; border-radius: 22px; }
  .feat svg { height: 200px; }
  .hsec { grid-template-columns: minmax(0, 1fr); padding-top: 32px; }
}
""")
cut("  .app { grid-template-columns: minmax(0, 1fr); }\n  .side { position: static;", "  main { padding-left")
cut("  .hero { grid-template-columns", "  .grid2, .grid3, .explain")
cut("  .strip { grid-template-columns: minmax(0, 1fr); }", "  .crow {")
sub("  .crumbs { display: none; }\n  .search { width: 100%; }\n", """  .topin { gap: 4px; min-height: 58px; padding-left: 16px; padding-right: 8px; }
  .brand > span:not(.logo) { display: none; }
  .nav-group { gap: 0; margin-left: auto; }
  .nav-group .nav-item { padding: 0 min(8px, 1.6vw); font-size: min(0.95rem, 3.9vw); }
  .more-panel .nav-item { padding: 0 12px; font-size: 0.97rem; }
  .nav-item { position: relative; }
  .nav-item .count { position: absolute; top: 1px; right: -5px; margin: 0; padding: 0 5px; font-size: 0.68rem; line-height: 1.5; z-index: 1; }
  .find-btn { margin-left: 0; width: 38px; }
  .more-panel { right: -40px; }
  .search { padding: 0 16px 14px; }
  .shelf { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 28px 14px; }
  .hitem { grid-template-columns: minmax(0, 1fr); }
  .hitem small { grid-row: auto; grid-column: 1; }
  .fold > summary b { font-size: 1.15rem; }
  .fm-head { flex-direction: column; }
  .fm-total { text-align: left; }
""")
cut(".side-toggle { flex: none;", ".jobpaths .card {")
cut("@media (min-width: 901px) {\n  .app { transition", "@media (max-width: 1100px) { .jobpaths")
sub("  details.goals { padding: 10px 14px; }\n  details.goals > summary { cursor: pointer; font-weight: 700; font-size: 0.9rem; min-height: 24px; }\n  details.memo:not([open]) { display: block; padding: 8px 14px; }\n", "")

# ── 바깥 틀 ──
logo = re.search(r'<span class="logo"><img src="data:[^>]*></span>', s).group(0)
cut('<div class="app">', '<script src="https://cdnjs', f'''<div class="app">
  <header class="topbar">
    <div class="topin">
      <button class="brand" id="brand" aria-label="홈으로">{logo}<span>빅데이터전공공부</span></button>
      <nav class="nav-group" id="nav" aria-label="메뉴"></nav>
      <button class="find-btn" id="findBtn" type="button" aria-label="개념 검색" aria-expanded="false" aria-controls="searchBox"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/></svg></button>
    </div>
    <div class="search" id="searchBox" hidden>
      <input id="search" type="search" placeholder="궁금한 개념을 검색해 보세요" autocomplete="off" aria-label="개념 검색">
      <div class="results" id="results" hidden></div>
    </div>
  </header>
  <main><div class="crumbs" id="crumbs"></div><div class="view" id="view"></div></main>
</div>
''')

# ── 메뉴·경로 ──
sub('{ id: "home", label: "학습 대시보드" }', '{ id: "home", label: "홈" }')
sub('{ id: "roadmap", label: "전체 로드맵" }', '{ id: "roadmap", label: "로드맵" }'); sub('{ id: "projects", label: "분기 프로젝트" }', '{ id: "projects", label: "프로젝트" }')
sub('{ id: "methods", label: "분석법 모음집" }', '{ id: "methods", label: "분석법" }'); sub('{ id: "review", label: "간격 복습" }', '{ id: "review", label: "복습" }')
cut("const ICONS = {", "/* ───────── 라우팅 ───────── */")
sub("let conceptId = null, tutorConcept = null, projectId = null;", 'const MAIN_TABS = ["book", "projects", "methods", "review"];\nlet conceptId = null, tutorConcept = null, projectId = null;')
fn("renderSide", r'''
function renderSide() {
  const due = dueReviews().length, nav = document.getElementById("nav"), was = nav.querySelector(".more");
  const item = t => h("button", { class: "nav-item", "aria-current": t.id === current || (current === "concept" && t.id === "roadmap") || (current === "project" && t.id === "projects") ? "page" : null, onclick: () => go(t.id) },
    t.label, t.id === "review" && due ? h("span", { class: "count" }, due) : null);
  const keep = was && was.open && was.dataset.at === current;
  nav.replaceChildren(...MAIN_TABS.map(id => item(TABS.find(t => t.id === id))),
    h("details", { class: "more", open: keep, "data-at": current }, h("summary", { class: "nav-item" }, "더보기"),
      h("div", { class: "more-panel" }, ...TABS.filter(t => t.id !== "home" && !MAIN_TABS.includes(t.id)).map(item),
        h("button", { class: "nav-item", onclick: openNotes }, noteCountLabel()),
        h("div", { class: "side-foot" }, notionRootLink() || "", h("span", { class: "sync" }, h("span", { class: "dot" + (syncLabel.on ? " on" : "") }), syncLabel.text)))));
}
''')
fn("renderCrumbs", r'''
function renderCrumbs() {
  const parts = [];
  if (current === "concept" && BY_ID[conceptId]) {
    const q = QUARTERS.find(x => x.id === BY_ID[conceptId].q);
    parts.push(h("button", { onclick: () => jumpVol(q.id) }, `← 로드맵 · ${QUARTERS.indexOf(q) + 1}권`));
  } else if (current === "project" && PROJ_BY_ID[projectId]) parts.push(h("button", { onclick: () => go("projects") }, "← 프로젝트"));
  document.getElementById("crumbs").replaceChildren(...parts);
}
''')
cut("// 사이드바 접기: 보는", "// 예상 못 한 오류는", '''// 더보기 메뉴와 검색 칸: 바깥을 누르거나 Esc면 닫는다
function openSearch(on) {
  const box = document.getElementById("searchBox"), btn = document.getElementById("findBtn");
  box.hidden = !on; btn.setAttribute("aria-expanded", on ? "true" : "false");
  if (on) document.getElementById("search").focus();
}
document.getElementById("findBtn").addEventListener("click", () => openSearch(document.getElementById("searchBox").hidden));
document.addEventListener("click", e => { const m = document.querySelector(".more[open]"); if (m && !m.contains(e.target)) m.open = false; if (!e.target.closest(".topbar")) openSearch(false); });
document.addEventListener("keydown", e => { if (e.key !== "Escape") return; const m = document.querySelector(".more[open]"); if (m) { m.open = false; m.querySelector("summary").focus(); } openSearch(false); });
''')
sub('input.value = ""; close(); input.blur(); openConcept(c.id);', 'input.value = ""; close(); input.blur(); openSearch(false); openConcept(c.id);')
sub('{ e.preventDefault(); input.focus(); }', '{ e.preventDefault(); openSearch(true); }')

# ── 홈 ──
cut("function heroArt() {", "/* ───────── 로드맵 ───────── */", "const MINS = " + json.dumps(mins, separators=(",", ":")) + r''';
// 권마다 그 권에서 다루는 그림 하나: 분포, 두 집단, 회귀, 이중차분, 경사하강, 나무, 합성곱, 관리도
const COVERS = [["#f6ecee", "#8a2433", "#8a2433"], ["#8a2433", "#ffffff", "#ffd3da"], ["#e6eeec", "#1c4a45", "#b83246"], ["#241a1d", "#ffffff", "#ff8fa0"], ["#ebe7f4", "#43336f", "#b83246"], ["#f7e9df", "#6a3413", "#a3263a"], ["#1d3150", "#ffffff", "#ffb3bf"], ["#e4edf6", "#21385c", "#b83246"]];
// 얇은 선으로 그린 도판. 흐린 눈금과 넓은 면은 배경, 굵은 선 하나만 그 권의 주제
function coverArt(i) {
  const [, ink, hot] = COVERS[i], F = (n, g) => Array.from({ length: n }, (_, k) => g(k)).join(""), r1 = v => +v.toFixed(1);
  const L = (d, o = 1, w = 1.2, c = ink, x = "") => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-opacity="${o}" stroke-linejoin="round" stroke-linecap="round" ${x}/>`;
  const A = (d, c, o) => `<path d="${d}" fill="${c}" fill-opacity="${o}"/>`;
  const O = (x, y, r, c = ink, on = 0, w = 1.2) => `<circle cx="${r1(x)}" cy="${r1(y)}" r="${r}" fill="${on ? c : `var(--c-bg)`}" stroke="${c}" stroke-width="${w}"/>`;
  const P = (n, g) => "M" + Array.from({ length: n }, (_, k) => g(k).map(r1).join(" ")).join("L");
  const axis = (y = 250) => L(`M30 ${y}H372`, 0.9, 1.2) + L(F(20, k => `M${30 + k * 18} ${y}v${k % 5 ? 4 : 8}`), 0.7, 1);
  const G = (m, sd, a, x) => a * Math.exp(-(((x - m) / sd) ** 2) / 2);
  const art = [
    // 1권 분포: 가는 막대와 곡선, 중앙값과 평균
    () => { const g = x => x < 34 ? 0 : 190 * Math.exp(-((Math.log((x - 30) / 78)) ** 2) / 0.62); return axis() + F(54, k => { const x = 36 + k * 6.2, v = g(x) * (1 + 0.07 * Math.sin(k * 2.7)); return `<rect x="${r1(x)}" y="${r1(250 - v)}" width="4.2" height="${r1(v)}" fill="${ink}" fill-opacity="${x < 118 ? 0.55 : 0.2}"/>`; }) + L(P(110, k => [34 + k * 3.08, 250 - g(34 + k * 3.08)]), 1, 2.2) + L("M118 250V40", 1, 1.4, hot) + O(118, 40, 5, hot, 1) + L("M158 250V72", 0.9, 1.2, ink, 'stroke-dasharray="4 4"') + O(158, 72, 5); },
    // 2권 두 집단: 겹친 분포와 신뢰구간
    () => { const c = m => P(114, k => [30 + k * 3, 206 - G(m, 44, 150, 30 + k * 3)]), a = c(164), b = c(236); return axis(206) + A(a + "L369 206L30 206Z", ink, 0.13) + A(b + "L369 206L30 206Z", hot, 0.3) + L(a, 0.75, 1.6) + L(b, 1, 2.2, hot) + L("M164 206V56M236 206V56", 0.6, 1, ink, 'stroke-dasharray="3 4"') + L("M164 42H236M164 37v10M236 37v10", 1, 1.4) + L("M124 236H204M124 231v10M204 231v10", 0.75, 1.4) + O(164, 236, 4.5, ink, 1) + L("M196 258H276M196 253v10M276 253v10", 1, 1.4, hot) + O(236, 258, 4.5, hot, 1); },
    // 3권 회귀: 점, 잔차, 예측 띠
    () => { const y = x => 238 - (x - 40) * 0.52, pt = k => { const x = 52 + k * 9.2; return [x, y(x) + Math.sin(k * 2.3) * 24 + Math.cos(k * 5.1) * 13]; }; return axis(262) + L("M30 262V34", 0.9) + A(`M30 ${y(30) - 34}Q200 ${y(200) - 22} 372 ${y(372) - 34}V${y(372) + 34}Q200 ${y(200) + 22} 30 ${y(30) + 34}Z`, ink, 0.09) + F(34, k => { const [x, v] = pt(k); return L(`M${r1(x)} ${r1(v)}V${r1(y(x))}`, 0.45, 1); }) + L(`M30 ${y(30)}L372 ${y(372)}`, 1, 2.4, hot) + F(34, k => { const [x, v] = pt(k); return O(x, v, 3.6); }); },
    // 4권 이중차분: 두 집단 추세, 도입 시점, 가지 않은 길
    () => { const t = k => 40 + k * 24.5, c = k => 214 - k * 5 + Math.sin(k * 1.9) * 5, d = k => 174 - k * 5 + Math.sin(k * 1.9 + 0.5) * 5 - (k > 6 ? (k - 6) * 11 : 0); return axis(262) + F(5, k => L(`M30 ${54 + k * 42}H372`, 0.16, 1)) + A(`M${t(6)} ${d(6)}` + F(7, k => `L${r1(t(k + 7))} ${r1(d(k + 7))}`) + `L${t(13)} ${174 - 65}Z`, hot, 0.16) + L(`M${t(6)} 262V36`, 0.8, 1, ink, 'stroke-dasharray="3 4"') + L(P(14, k => [t(k), c(k)]), 0.7, 1.6) + L(`M${t(6)} ${r1(d(6))}L${t(13)} 109`, 0.9, 1.3, hot, 'stroke-dasharray="4 5"') + L(P(14, k => [t(k), d(k)]), 1, 2.4, hot) + F(14, k => `<circle cx="${r1(t(k))}" cy="${r1(c(k))}" r="3.2" fill="var(--c-bg)" stroke="${ink}" stroke-opacity=".8"/><circle cx="${r1(t(k))}" cy="${r1(d(k))}" r="3.6" fill="var(--c-bg)" stroke="${hot}" stroke-width="1.4"/>`); },
    // 5권 경사하강: 곡면 격자 위를 내려가는 길
    () => { const z = (u, v) => 62 * (u * u + 0.55 * v * v), p = (u, v) => [200 + (u - v) * 92, 150 + (u + v) * 44 + 58 - z(u, v)], S = 1.02; const w = f => F(17, k => L(P(25, j => f(-S + k * S / 8, -S + j * S / 12)), 0.5, 0.9)); const path = [[0.96, -0.86], [0.62, -0.74], [0.4, -0.6], [0.25, -0.46], [0.15, -0.33], [0.08, -0.21], [0.03, -0.11], [0, 0]].map(q => p(...q)); return w((a, b) => p(a, b)) + w((a, b) => p(b, a)) + L(P(8, k => path[k]), 1, 2.4, hot) + path.map((q, k) => O(q[0], q[1], k === 7 ? 6 : 4, hot, k === 7, 1.6)).join(""); },
    // 6권 나무: 갈라지는 선과 잎의 크기
    () => { const N = []; let s = ""; const g = (x, y, w, d, on) => { if (d === 5) { const v = 8 + Math.abs(Math.sin(x * 0.37)) * 30; s += `<rect x="${r1(x - 3)}" y="${y}" width="6" height="${r1(v)}" fill="${on ? hot : ink}" fill-opacity="${on ? 1 : 0.35}"/>`; return; } [-1, 1].forEach(q => { const h = on && q === [1, -1, 1, 1, -1][d], X = x + q * w; s += L(`M${r1(x)} ${y}C${r1(x)} ${y + 22} ${r1(X)} ${y + 18} ${r1(X)} ${y + 40}`, h ? 1 : 0.55, h ? 2.4 : 1.1, h ? hot : ink); g(X, y + 40, w / 2, d + 1, h); }); N.push(O(x, y, d < 2 ? 6 : 4, on ? hot : ink, on && d < 5, 1.4)); }; g(200, 32, 84, 0, 1); return s + N.join("") + L("M28 272H372", 0.5, 1); },
    // 7권 합성곱: 겹쳐 세운 특징 지도와 이어지는 수용 영역
    () => { const pl = (x, s, n, o) => { const q = (a, b) => [x + a * s * 0.5, 145 - s / 2 - a * s * 0.22 + b * s]; const po = m => "M" + m.map(v => q(...v).map(r1).join(" ")).join("L") + "Z"; return A(po([[0, 0], [1, 0], [1, 1], [0, 1]]), ink, o) + F(n + 1, k => L(`M${q(k / n, 0).map(r1).join(" ")}L${q(k / n, 1).map(r1).join(" ")}M${q(0, k / n).map(r1).join(" ")}L${q(1, k / n).map(r1).join(" ")}`, k % n ? 0.4 : 1, k % n ? 0.8 : 1.3)); }; const cell = (x, s, n, a, b, m) => { const q = (u, v) => [x + u / n * s * 0.5, 145 - s / 2 - u / n * s * 0.22 + v / n * s]; return [q(a, b), q(a + m, b), q(a + m, b + m), q(a, b + m)]; }; const c1 = cell(34, 190, 10, 5, 3, 3), c2 = cell(182, 130, 8, 3, 3, 1), c3 = cell(286, 80, 5, 2, 2, 1), po = c => "M" + c.map(v => v.map(r1).join(" ")).join("L") + "Z", j = (a, b) => L(a.map((v, k) => `M${v.map(r1).join(" ")}L${b[k].map(r1).join(" ")}`).join(""), 0.9, 1, hot); return pl(34, 190, 10, 0.07) + j(c1, c2) + pl(182, 130, 8, 0.1) + j(c2, c3) + pl(286, 80, 5, 0.14) + [c1, c2, c3].map(c => A(po(c), hot, 0.55) + L(po(c), 1, 1.6, hot)).join("") + F(5, k => O(362, 97 + k * 24, 5, k === 1 ? hot : ink, k === 1)); },
    // 8권 관리도: 정상 범위와 벗어난 점
    () => { const y = k => 150 + Math.sin(k * 1.7) * 20 + Math.cos(k * 3.1) * 12 - (k === 31 ? 92 : k > 31 ? 14 : 0), x = k => 34 + k * 8.4; return axis(262) + `<rect x="30" y="98" width="342" height="104" fill="${ink}" fill-opacity=".08"/>` + L("M30 98H372M30 202H372", 0.7, 1, ink, 'stroke-dasharray="4 4"') + L("M30 150H372", 0.5, 1) + L(P(41, k => [x(k), y(k)]), 0.95, 1.5) + F(41, k => k === 31 ? "" : O(x(k), y(k), 2.6)) + L(`M${r1(x(31))} ${r1(y(31))}V262`, 0.9, 1, hot, 'stroke-dasharray="3 4"') + O(x(31), y(31), 12, hot) + O(x(31), y(31), 5.5, hot, 1); },
  ][i]();
  const box = h("div"); box.innerHTML = `<svg viewBox="0 0 400 290" preserveAspectRatio="xMidYMid meet" aria-hidden="true">${art}</svg>`;
  return box.firstChild;
}
// 그림을 누르면 새 화면에 그림 전체를 보여 주고, 휴대폰에서는 한 번 더 누르면 커진다
document.addEventListener("click", e => {
  const im = e.target.closest && e.target.closest(".chap .md img"); if (!im) return;
  const tip = h("p", null, "그림을 누르면 더 커져요"), big = h("img", { src: im.src, alt: im.alt });
  const d = h("dialog", { class: "pic", "aria-label": im.alt || "그림 크게 보기" }, h("button", { class: "btn", type: "button" }, "닫기"), tip, big);
  d.addEventListener("click", ev => {
    if (ev.target !== big || innerWidth >= 900) return d.close();
    const x = ev.offsetX / big.clientWidth, on = d.classList.toggle("big");   // 누른 곳이 가운데 오게
    tip.textContent = on ? "옆으로 밀어서 봐요. 다시 누르면 작아져요" : "그림을 누르면 더 커져요"; d.scrollLeft = on ? x * big.clientWidth - d.clientWidth / 2 : 0;
  });
  d.addEventListener("close", () => d.remove()); document.body.append(d); d.showModal();
});
// 쉬운 말로 다시 쓴 한 줄 설명(다시 쓴 절부터)
for (const [id, g] of Object.entries({"q1-center": "큰 값 하나가 끼면 평균은 끌려가고 중앙값은 버텨요. '보통'을 말할 땐 어떤 숫자를 써야 할까요?", "q1-frame": "\"매출이 왜 이래요?\" 같은 두루뭉술한 부탁을 답할 수 있는 질문으로 바꾸는 순서예요.", "q1-kdata": "교재에 나오는 데이터 여섯 가지가 무엇을 본떴는지, 진짜 공개 데이터는 어디서 받는지 알아봐요.", "q1-olist": "고객, 카드, 가맹점, 승인, 청구, 민원. 여섯 표가 어떻게 이어지는지 보고 승인 금액과 청구 금액을 맞춰 봐요.", "q1-select": "보고 싶은 줄과 열만 골라 꺼내요. 날짜와 빈칸에서 자주 틀리는 곳도 같이 봐요.", "q1-agg": "수만 건을 업종별로 묶어 숫자 하나로 줄여요. 평균이 '무엇 하나당'인지도 헷갈리지 않게요.", "q1-join": "표 두 개를 옆으로 붙여요. 붙였더니 매출이 두 배가 되는 사고를 막는 법도 배워요.", "q1-cte": "긴 쿼리를 요리법처럼 단계로 나누고 이름을 붙여요. 어디서 틀렸는지 금방 찾아요.", "q1-pandas": "SQL로 하던 일을 파이썬으로 옮겨 봐요. 실행하기 전에 결과를 맞히는 연습도 해요.", "q1-quality": "분석하기 전에 빈칸, 중복, 말이 안 되는 값을 찾아요. 빈칸에도 이유가 있어요.", "q1-spread": "평균이 같아도 들쑥날쑥한 정도는 달라요. 그 정도를 숫자로 적는 법이에요.", "q1-dist": "숫자가 똑같아도 그림은 전혀 다를 수 있어요. 그래서 계산보다 먼저 그려 봐요.", "q1-outlier": "유난히 튀는 값을 규칙으로 찾아요. 찾았다고 바로 지우지는 않아요.", "q1-corr": "두 숫자가 얼마나 함께 움직이는지 재요. 점 하나에 속지 않는 법도 봐요.", "q1-window": "줄은 그대로 두고 옆에 순위, 앞의 값, 누적합을 적어요. 며칠 만에 다시 왔는지도 알 수 있어요.", "q1-bias": "남은 것만 보거나, 운이 나빴던 걸 잊으면 결론이 틀어져요. 두 가지 착각을 피하는 법이에요.", "q1-metric": "팀마다 매출이 다른 이유와, 숫자가 변했을 때 누구 몫이 큰지 나누는 법이에요.", "q1-funnel": "카드 신청을 하다가 사람들이 어디서 포기하는지 찾아요.", "q1-cohort": "같은 달에 시작한 고객끼리 묶어서 정말 오래 남는지 지켜봐요.", "q1-simpson": "부분에서 다 이겼는데 전체에서는 질 수 있어요. 왜 그런지, 무엇을 믿어야 하는지 봐요.", "q2-prob": "하루에 한 명도 안 샀다면 고장일까요, 우연일까요? 숫자가 생기는 모양을 알면 답할 수 있어요.", "q2-sampling": "다시 뽑으면 평균이 달라져요. 얼마나 달라질지 미리 아는 법이에요.", "q2-ci": "\"33%예요\" 대신 \"29~37%예요\"라고 말하는 법이에요. 오차까지 알려 주면 더 믿을 만해요.", "q2-test": "동전 앞면이 60번 나왔어요. 우연히 이럴 수도 있을까요? 그걸 따지는 순서예요.", "q2-ttest": "두 화면의 평균 차이가 진짜인지, 원래 이 정도는 흔들리는지 가려내요.", "q2-chisq": "요금제와 이탈처럼 분류끼리 관계가 있는지, 예상 인원과 견줘서 찾아요.", "q2-power": "실험을 시작하기 전에 몇 명, 며칠이 필요한지 계산해요. 작은 차이일수록 많이 필요해요.", "q2-multi": "스무 번 보면 하나쯤은 우연히 걸려요. 속지 않으려면 어떻게 해야 할까요?", "q2-ab": "사람을 무작위로 나눠 비교하고, 결과표를 위에서 아래로 읽고, 출시할지 정해 봐요."})) if (BY_ID[id]) BY_ID[id].gist = g;
const coverVars = i => `--c-bg:${COVERS[i][0]};--c-ink:${COVERS[i][1]}`;
const volOf = c => QUARTERS.findIndex(q => q.id === c.q);
// 이어서 읽을 절: 읽던 절이 남았으면 그 절, 아니면 그 뒤에서 안 읽은 필수 절
function readingQueue() {
  const last = BY_ID[state.book.last], from = last ? BOOK_SECS.indexOf(last) : -1;
  const todo = BOOK_SECS.filter(c => c.level === "core" && isMust(c) && !state.book.read[c.id]);
  const later = [...todo.filter(c => BOOK_SECS.indexOf(c) > from), ...todo.filter(c => BOOK_SECS.indexOf(c) < from)];
  return from >= 0 && !state.book.read[last.id] ? [last, ...later] : later;
}
function viewHome() {
  const list = readingQueue(), cur = list[0], due = dueReviews();
  const item = (c, on) => h("button", { class: "hitem", onclick: on }, h("b", null, c.title), h("span", null, c.gist), h("small", null, `${volOf(c) + 1}권 · ${MINS[c.id] || 10}분`));
  const feat = cur ? h("button", { class: "feat", style: coverVars(volOf(cur)), onclick: () => openBook(cur.id) },
      h("div", { class: "feat-t" }, h("span", { class: "k" }, `${state.book.last ? "이어서 읽기" : "여기서 시작해요"} · ${volOf(cur) + 1}권 ${secNo(cur)}`),
        h("h1", null, cur.title), h("p", null, cur.gist), h("span", { class: "go" }, `${MINS[cur.id] || 10}분 읽기`)), coverArt(volOf(cur)))
    : h("div", { class: "page-head" }, h("h1", null, "필수 절을 모두 읽었어요"), h("p", null, "이제 프로젝트와 복습으로 다져요."));
  return [feat,
    h("section", { class: "hsec one" }, h("div", { class: "hsec-h" }, h("h2", null, "여덟 권으로 배워요"), h("p", null, "1~4권은 데이터 분석가, 5~8권은 데이터 사이언티스트 과정이에요")),
      h("div", { class: "shelf" }, ...QUARTERS.map((q, i) => { const secs = BOOK_SECS.filter(c => c.q === q.id), n = secs.filter(c => state.book.read[c.id]).length;
        return h("button", { class: "vol-c", style: coverVars(i), onclick: () => jumpVol(q.id) }, h("i", null, coverArt(i)), h("b", null, `${i + 1}권. ${BOOK_LINES[i][1]}`), h("span", null, BOOK_LINES[i][2]), h("small", null, n ? `${secs.length}개 글 중 ${n}개 읽음` : `${secs.length}개 글`)); }))),
    list.length > 1 ? h("section", { class: "hsec" }, h("div", { class: "hsec-h" }, h("h2", null, "다음에 읽을 글"), h("p", null, "순서대로 읽으면 돼요")), h("div", { class: "hlist" }, ...list.slice(1, 4).map(c => item(c, () => openBook(c.id))))) : null,
    due.length ? h("section", { class: "hsec" }, h("div", { class: "hsec-h" }, h("h2", null, `오늘 복습 ${due.length}개`), h("p", null, "잊기 전에 한 번 더 떠올려요")), h("div", { class: "hlist" }, ...due.slice(0, 3).map(({ c }) => item(c, () => go("review"))))) : null];
}

''')

# ── 로드맵 ──
i = s.index('  const head = h("div", { class: "page-head" },\n    h("span", { class: "eyebrow" }, "LEARNING MAP")'); j = s.index("  const mustBar", i)
guide = re.search(r'h\("p", null, ("2년을 여덟 개의 질문으로[^\n]*?")\)', s[i:j]).group(1)
s = s[:i] + '  const head = h("div", { class: "page-head" }, h("h1", null, "로드맵"), h("p", null, "2년 과정을 여덟 권으로 나눴어요. 권을 누르면 개념과 과제가 펼쳐져요."));\n' + s[j:]
sub('return h("section", { class: "qsec", id: "sec-" + q.id },\n      h("div", { class: "qsec-head" },\n        h("span", { class: "tile" }, q.tile),', 'const vi = QUARTERS.indexOf(q);\n    return h("details", { class: "fold", id: "sec-" + q.id, open: volOpen === q.id },\n      h("summary", null, h("b", null, `${vi + 1}권. ${BOOK_LINES[vi][1]}`), h("small", null, `${c.done} / ${c.total}`), h("span", null, `${q.title} · ${q.months}`)),\n      h("div", { class: "fold-b" },')
cut('        h("div", { class: "stack", style: "gap:6px" }, h("span", { class: "eyebrow" }, `${q.label} · ${q.months} · ${q.en}`)', '      h("div", { class: "qsplit" },', '        h("p", { class: "fg2" }, q.intro), h("p", { class: "small muted" }, "실습 데이터 · " + q.data), bar(c.done, c.total),\n')
sub('"비평 · 코드 리뷰 · 대시보드 · 관문"),\n            ...tasks.map(crow)) : null)));', '"비평 · 코드 리뷰 · 대시보드 · 관문"),\n            ...tasks.map(crow)) : null))));')
i = s.index("  const banner = yr => h(", s.index("function viewRoadmap()")); j = s.index("\n}\n", i)
s = s[:i] + r'''  const fold = (t, d, ...k) => h("details", { class: "fold" }, h("summary", null, h("b", null, t), h("small"), h("span", null, d)), h("div", { class: "fold-b" }, ...k));
  const steps = [["개념", "비유로 직관을 잡고, 꼭 필요한 수식만 봐요."], ["활용·근거", "현업과 연구에서 어떻게 쓰이는지 출처와 함께 봐요."], ["실습", "실습 코드를 단계별로 읽고 이해한 뒤, 직접 다시 써요."], ["리뷰", "정확성·검증·방법 선택 근거·해석을 피드백받아요."], ["인출", "지난 개념과 연결된 질문에 스스로 답해요."]];
  const sec = (t, d) => h("div", { class: "year-banner" }, h("h2", null, t), h("p", null, d));
  return [head, mustBar,
    sec("1년차 · 데이터 분석가", "SQL·통계·실험·인과로 '근거 있는 판단'을 만드는 해예요. SQL은 직접 쓰고, Python은 읽고 이해한 뒤 다시 써 봐요."), h("div", { class: "folds" }, ...secs.slice(0, 4)),
    sec("2년차 · 머신러닝·딥러닝을 쓰는 데이터 사이언티스트", "수학과 코드를 직접 써서 모형을 만들고, 딥러닝을 학습하고, 반복 측정·대용량 데이터에서 고급 통계·인과 ML로 의사결정까지 연결하는 해예요. 서비스 배포는 선택이에요. 1년차 핵심을 끝낸 뒤 시작해요."), h("div", { class: "folds" }, ...secs.slice(4)),
    sec("더 알아보기", "필요할 때만 펼쳐 보세요."), h("div", { class: "folds" },
      fold("이 과정의 목표", "무엇을 배우고 무엇이 남나요", h("p", { class: "fg2" }, "빅데이터 전공에서 배운 통계·ML을 실무 데이터 분석 역량으로 바꾸는 2년 과정이에요. 1년차는 데이터 분석가(DA), 2년차는 데이터 사이언티스트(DS)까지 가요. 모호한 비즈니스 문제를 분석 질문과 지표로 바꾸고, 왜 그 방법을 골랐는지 근거로 설명하는 힘을 길러요. 실습은 한국 금융·공공 데이터의 형식을 본뜬 교육용 가상 데이터(카드 소비·카드사 DB·정책금융 보증·거시 지표)가 중심이에요. 포트폴리오는 실제 공개 데이터로 만들어요. 1권을 끝내면 한 장 보고서로 시작해서, 4권 포폴 트랙과 캡스톤으로 키워 가요.")),
      fold("전체 지도", "분석의 다섯 걸음과 여덟 권", flowMap()),
      fold("직무별 준비 경로", "어디까지 하면 어떤 직무에 지원할 수 있나요", jobPaths()),
      fold("개념 하나를 공부하는 순서", "AI 튜터도 이 순서로 진행해요", h("div", { class: "steps" }, ...steps.map(([t, d]) => h("div", { class: "step" }, h("b", null, t), h("p", null, d))))),
      fold("로드맵 보는 법", "표시와 순서의 뜻", h("p", { class: "fg2" }, ''' + guide.replace("아래에서 직무별로", "'직무별 준비 경로'에서") + r''')))];''' + s[j:]
sub("function viewRoadmap() {", r'''let volOpen = null;
function jumpVol(id) { volOpen = id; go("roadmap"); setTimeout(() => { const el = document.getElementById("sec-" + id); if (el) el.scrollIntoView({ block: "start" }); }, 0); }
function viewRoadmap() {''')
sub('onclick: () => { go("roadmap"); setTimeout(() => { const el = document.getElementById("sec-" + q.id); if (el) el.scrollIntoView({ block: "start" }); }, 0); } },\n      h("span", { class: "fm-book" }', 'onclick: () => jumpVol(q.id) },\n      h("span", { class: "fm-book" }')
sub('h("span", { class: "eyebrow" }, "THE WHOLE MAP"), ', "")

# ── 학습 기록: 홈에 있던 시작일·계획·노션 상태 ──
sub('''    h("section", { class: "card" },
      h("span", { class: "eyebrow" }, `지난 기록 ${state.logs.length}개`),''', r'''    h("section", { class: "card" }, h("h3", null, "진도"),
      h("p", { class: "fg2" }, `${counts().total}개 개념 중 ${counts().done}개 완료 · 계획상 지금쯤 핵심 ${expectedDone()}개`), bar(counts().done, counts().total),
      h("div", { class: "row" }, h("label", { for: "startDate" }, "시작일"),
        h("input", { id: "startDate", type: "date", value: state.startedAt, style: "border:1px solid var(--line-strong);border-radius:10px;padding:8px 10px;background:var(--surface)", onchange: e => { if (e.target.value) { state.startedAt = e.target.value; save(); render(); } } }),
        notionRootLink("btn quiet"),
        mcpState === "ready" && state.notion && Object.keys(state.notion.pages || {}).length
          ? h("button", { class: "btn quiet", disabled: nJob.busy, onclick: () => syncAllStatuses() }, nJob.target === "statusSync" && nJob.busy ? nJob.step : "노션 상태 맞추기") : null),
      nJob.target === "statusSync" && (nJob.err || nJob.done) ? h("p", { class: nJob.err ? "note warn" : "note" }, nJob.err || nJob.done) : null),
    h("section", { class: "card" },
      h("span", { class: "eyebrow" }, `지난 기록 ${state.logs.length}개`),''')

# ── 교재 ──
sub("오른쪽(좁은 화면에서는 본문 위) 메모 칸에 적어 보세요.", "'메모' 버튼을 눌러 적어 보세요.")
sub('document.querySelectorAll("details.memo").forEach(d => { d.open = true; });', "showMemo(true);")
sub("const isMemoWide = () => window.innerWidth > 1280;\n", "")
s, n = re.subn(r"\n\(\(\) => \{ let wide = isMemoWide\(\)[^\n]*", "", s); assert n == 1
sub("function memoPanel(c, aside) {", "function memoPanel(c) {")
cut("  const root = aside\n", "  root.redraw =", '  const root = h("aside", { class: "memo", "data-cid": cid, "aria-label": "내 메모" }, ...inner);\n')
sub('h("div", { class: "memo-title" }, h("b", null, "내 메모"), h("span", { class: "mono muted small" }, secNo(c)))', 'h("div", { class: "memo-title" }, h("b", null, `내 메모 · ${secNo(c)}`), h("button", { class: "link", type: "button", onclick: () => showMemo(false) }, "닫기"))')
cut("function viewBook() {", "  let c = BY_ID[bookId]", r'''// 메모 칸은 버튼으로 여닫는다. 화면을 다시 그리지 않아서 읽던 자리가 그대로다
let memoOn = false;
function showMemo(on) {
  memoOn = on; const slot = document.querySelector(".memo-slot"), btn = document.getElementById("memoBtn"); if (!slot) return;
  if (on && !slot.firstChild) slot.append(memoPanel(BY_ID[bookId])); if (!on) { flushAllNotes(); slot.replaceChildren(); }
  if (btn) btn.setAttribute("aria-expanded", on ? "true" : "false");
}
function openNotes() { showNotes = true; go("book"); }
// 전체 목차는 옆에서 열리는 창으로
function openToc() {
  const c = BY_ID[bookId] || BOOK_SECS[0], d = h("dialog", { class: "tocd", "aria-label": "전체 목차", onclose: () => d.remove(), onclick: e => { if (e.target === d) d.close(); } });
  const tip = (label, on, set) => h("label", { class: "toggle" }, h("input", { type: "checkbox", checked: on, onchange: e => { set(e.target.checked); save(); render(); d.close(); openToc(); } }), label);
  d.append(h("div", { class: "tocd-h" }, h("h2", null, "전체 목차"), h("button", { class: "btn quiet", type: "button", onclick: () => d.close() }, "닫기")),
    h("p", { class: "muted small" }, `${BOOK_SECS.length}개 글 중 ${Object.keys(state.book.read).filter(id => BY_ID[id]).length}개 읽음`),
    h("div", { class: "readtips" }, tip("필수만 보기", mustOnly(), v => { state.book.mustOnly = v; }), tip("쉽게 읽기(어려운 부분 접기)", easyOn(), v => { state.book.easy = v; })),
    bookToc(c));
  d.querySelectorAll(".sec").forEach(b => b.addEventListener("click", () => d.close()));
  document.body.append(d); d.showModal();
  const here = d.querySelector('[aria-current="page"]'); if (here) here.scrollIntoView({ block: "center" });
}
// 이 절의 목차에서 지금 읽는 소제목 표시
let spyWait = false;
function spy() {
  spyWait = false; const bs = [...document.querySelectorAll(".local button")]; if (!bs.length) return;
  let k = 0; bs.forEach((b, i) => { if (b._el.getBoundingClientRect().top < 140) k = i; });
  bs.forEach((b, i) => { if (i === k) b.setAttribute("aria-current", "true"); else b.removeAttribute("aria-current"); });
}
window.addEventListener("scroll", () => { if (!spyWait) { spyWait = true; requestAnimationFrame(spy); } }, { passive: true });
function bookToc(c) {
@@TOC@@
}
function viewBook() {
  if (showNotes) return [h("div", { class: "page-head" }, h("h1", null, "내 메모"), h("div", null, h("button", { class: "btn", type: "button", onclick: () => { showNotes = false; render(); } }, "← 교재로 돌아가기"))), notesIndex()];
''')
i = s.index("  // 목차\n  const memoWide"); j = s.index("  // 본문\n  const head", i); toc = s[i:j]; s = s[:i] + s[j:]
toc = toc[toc.index("    ...QUARTERS.map((qq, vi)"):].rstrip().removesuffix(";").removesuffix(")")
s = s.replace("@@TOC@@", '  return h("div", { class: "toc" },\n' + toc + ");")
cut('  const head = h("div", { class: "chap-head" },\n    h("div", { class: "row" }, h("span", { class: "eyebrow" }, `${vol}권', "  let body;", r'''  const head = h("div", { class: "chap-head" },
    h("p", { class: "meta" }, `${vol}권 ${secNo(c)} · ${MINS[c.id] || 10}분 · `, h("b", null, c.level === "adv" ? "심화" : isMust(c) ? "필수" : "두 번째 바퀴"), read ? " · 읽음 ✓" : ""),
    h("h1", null, c.title), h("p", { class: "sub" }, c.gist));
''')
cut("      B.goals && B.goals.length ? (wide ?", "      easyFold(richMd(B.body)),", '      B.goals && B.goals.length ? h("details", { class: "goals" }, h("summary", null, `학습 목표 ${B.goals.length}개`), h("ul", null, ...B.goals.map(g => h("li", null, g)))) : null,\n')
# 로드맵에서 개념을 누르면 교재 글로 바로 간다(과제는 과제 카드로)
sub('h("button", { class: "crow", onclick: () => openConcept(x.id) }', 'h("button", { class: "crow", onclick: () => IS_TASK(x) ? openConcept(x.id) : openBook(x.id) }')
sub('btn.textContent = noteCountLabel();\n}', 'btn.textContent = noteCountLabel();\n  const mb = document.getElementById("memoBtn"); if (mb && cid === bookId) mb.textContent = has ? "메모 있음 ✎" : "메모";\n}')
sub('"YEAR 01 · 1~12개월차" : "YEAR 02 · 13~24개월차"', '"1~12개월차" : "13~24개월차"'); sub('"CONTEST · Q4를 마친 뒤"', '"4권을 마친 뒤"')
sub(".mcard > summary b { font-size: 1.05rem; }", ".mcard > summary b { font-size: 1.15rem; color: var(--fg); }")
sub("overflow-x: auto; font-family: var(--font-mono); font-size: 0.82rem; line-height: 1.6; tab-size: 4; }", "overflow-x: auto; font-family: var(--font-mono); font-size: 0.9rem; line-height: 1.65; tab-size: 4; }")
sub(".codewrap pre { font-size: 0.76rem; } }", ".codewrap pre { font-size: 0.84rem; } }")
sub("border: 1px solid var(--line); font-size: 0.84rem; line-height: 1.6; }", "border: 1px solid var(--line); font-size: 0.88rem; line-height: 1.65; }")
# 연습 문제는 펼칠 때 만든다(접힌 채로 수식을 그리면 크기가 틀어진다)
sub('B.exercises && B.exercises.length ? h("section", { class: "bsec" }, h("h2", null, "연습 문제"),\n        ...B.exercises.map((e, k) => {', r'''B.exercises && B.exercises.length ? h("details", { class: "fold exs", "data-sec": "연습 문제", ontoggle: ev => { const b = ev.currentTarget.lastChild; if (ev.currentTarget.open && !b.firstChild) { b.append(...exCards()); typesetMath(); } } },
        h("summary", null, h("b", null, `연습 문제 ${B.exercises.length}개`), h("small", null, exDone.size ? `${exDone.size}개 풀었어요` : ""), h("span", null, "읽은 내용을 바로 써 봐요")), h("div", { class: "fold-b" })) : null,''' + "\n@@EX@@")
i = s.index("@@EX@@"); j = s.index('      h("section", { class: "bsec" }, h("h2", null, "더 읽기")', i); ex = s[i + 6:j]; s = s[:i].rstrip(" ") + s[j:]
ex = ex.rstrip(); assert ex.endswith("})) : null,"), ex[-40:]
sub("    const exDone = new Set(state.book.ex[c.id] || []);\n", "    const exDone = new Set(state.book.ex[c.id] || []);\n    const exCards = () => B.exercises.map((e, k) => {" + ex[:-len("})) : null,")] + "});\n")
for t in ["실무에서는", "흔한 실수"]: sub(f'h("section", {{ class: "bsec" }}, h("h2", null, "{t}")', f'h("section", {{ class: "bsec", "data-sec": "{t}" }}, h("h2", null, "{t}")')
i = s.index('  const foot = h("div", { class: "book-nav" },'); j = s.index("\n}\n", i)
s = s[:i] + r'''  const foot = h("div", { class: "stack", style: "gap:24px" },
    B ? h("div", null, h("button", { class: read ? "btn" : "btn primary", onclick: () => { bookMark(c.id, !read); if (!read && statusOf(c.id) === 0) setStatus(c.id, 1); const y = window.scrollY; render(); window.scrollTo(0, y); } }, read ? "읽음 취소" : "다 읽었어요 ✓")) : null,
    next ? h("button", { class: "next", onclick: () => openBook(next.id) }, h("small", null, `다음 글 · ${secNo(next)} · ${MINS[next.id] || 10}분`), h("b", null, next.title), h("span", null, next.gist)) : null,
    h("div", { class: "book-nav" }, prev ? h("button", { class: "btn quiet", onclick: () => openBook(prev.id) }, `← 이전 글: ${prev.title}`) : h("span"),
      h("div", { class: "row" }, h("button", { class: "btn quiet", onclick: () => openConcept(c.id) }, "개념 카드"),
        labKey && LABS[labKey] ? h("button", { class: "btn quiet", onclick: () => { labTab = labKey; go("lab"); } }, `실험실: ${LABS[labKey].name}`) : null)));
  const art = h("article", { class: "chap" }, ...body.filter(Boolean), foot);
  const heads = B ? [...art.querySelectorAll(":scope > .md > h3"), ...art.querySelectorAll(":scope > [data-sec]")] : [];
  const rail = h("div", { class: "rail" },
    heads.length ? h("details", { class: "local", open: window.innerWidth > 900 }, h("summary", null, "이 글의 목차"), ...heads.map(el => { const b = h("button", { type: "button", onclick: () => el.scrollIntoView({ block: "start" }) }, el.dataset.sec || el.textContent); b._el = el; return b; })) : null,
    h("div", { class: "tools" }, h("button", { class: "btn quiet", type: "button", onclick: openToc }, "전체 목차"),
      h("button", { id: "memoBtn", class: "btn quiet", type: "button", "aria-expanded": memoOn ? "true" : "false", onclick: () => showMemo(!memoOn) }, state.book.notes[c.id] ? "메모 있음 ✎" : "메모"),
      h("button", { class: "btn quiet", type: "button", onclick: () => openTutor(c.id) }, "튜터에게 묻기")));
  setTimeout(() => { typesetMath(); spy(); }, 0);
  return [h("div", { class: "book" }, head, rail, art, h("div", { class: "memo-slot" }, memoOn ? memoPanel(c) : null))];''' + s[j:]
fn("readingTips", "")

# ── 덜어내기(v95): 필수 60절만 먼저, 어려운 부분은 글 끝 '심화 보기' 하나로, 연습 문제는 3개 먼저 ──
MUST60 = ["q1-" + x for x in "frame kdata select agg join cte pandas quality center spread dist outlier corr window bias metric funnel cohort simpson".split()] \
    + ["q2-" + x for x in "prob sampling ci test ttest chisq power multi ab".split()] \
    + ["q3-" + x for x in "linreg diag collinear biasvar logit classeval cv leak tree feature imbal explain ts".split()] \
    + ["q4-" + x for x in "causal did cluster report pubdata story score discrim scoremon".split()] \
    + ["q5-py", "q5-numpy", "q6-sklearn", "q6-boost", "q6-tune", "q6-error", "q6-choose", "q7-mlp", "q8-llm", "q8-interview"]
assert len(set(MUST60)) == 60 and all(k in mins for k in MUST60)
cut("const MUST = new Set([", "\n", "const MUST = new Set(" + json.dumps(MUST60 + [f"q{i}-gate" for i in range(1, 9)]) + ");")

# 읽는 시간: 심화로 옮긴 부분과 연습 문제를 뺀 글자 수로 어림한다(글 1분 500자, 코드·결과 1분 1,500자)
def read_min(k, v):
    b = "".join(p for p in re.split(r"(?m)^(?=### )", v["body"]) if not p.startswith("### 더 깊이"))
    blocks = re.findall(r"(?ms)^```([^\n]*)\n(.*?)^```", b); code = sum(len(c) for l, c in blocks if l != "walk"); walk = sum(len(c) for l, c in blocks if l == "walk")
    text = re.sub(r"(?ms)^```.*?^```", "", b) + (v.get("practice") or "") + (v.get("pitfalls") or "") + (v.get("easy") or "") + "".join(v.get("use") or [])
    return max(3, round((len(text) + walk) / 500 + code / 1500))
rmins = {k: read_min(k, v) for q in range(1, 9) for k, v in json.load(open(f"{R}/site/book/q{q}.json")).items()}
cut("const MINS = ", "\n", "const MINS = " + json.dumps(rmins, separators=(",", ":")) + ";")

cut("const easyOn = ", "function flowChip", "")
s = s.replace("두 번째 바퀴", "선택")
cut("function easyFold(box) {", "function flowMap() {", r"""// 본문에서 '더 깊이'를 빼서 글 끝 '심화 보기'로 옮긴다. 내용은 그대로다
function splitDeep(box, id) {
  for (const o of box.querySelectorAll("ol")) if ([...o.children].every(l => /^\s*[①-⑨]/.test(l.textContent))) o.classList.add("circ");   // 번호가 두 번 나오지 않게
  const deep = h("div", { class: "md" }); let on = false, nd = 0;
  for (const el of [...box.children]) {
    if (/^H[1-3]$/.test(el.tagName)) {
      const t = el.textContent.trim(); on = el.tagName === "H3" && /^더 깊이/.test(t);
      if (on) { nd++; el.textContent = t.replace(/^더 깊이\s*[:：]?\s*/, ""); }
    }
    if (on) deep.append(el);
  }
  return { main: box, deep, nd };
}

""")
# 실습 탭의 kdata.py를 저장소의 kdata/kdata.py와 맞춘다: 같은 민원이 두 번 적재된 줄은 내용까지 같다(v104)
K0 = '"resolved_at": resolved.values, "status": status, "satisfaction": sat})\n'
K1 = K0 + re.search(re.escape(K0) + r"((?:.*\n){2})    return dict", open(f"{R}/kdata/kdata.py", encoding="utf-8").read())[1]
sub(json.dumps(K0, ensure_ascii=False)[1:-1], json.dumps(K1, ensure_ascii=False)[1:-1])
# 실습 탭의 SQL 단계에도 파이썬 짝을 붙인다(v103, 글은 text/code/steps.md)
for head, code in re.findall(r"^@@ \S+ \| ([^\n]+)\n(.*?)(?=^@@ |\Z)", open(f"{R}/text/code/steps.md", encoding="utf-8").read(), re.S | re.M):
    a = f'{{"code": "{head}'; assert s.count(a) == 1, (s.count(a), a)
    i = s.index(a); st, n = json.JSONDecoder().raw_decode(s[i:]); st.pop("solo", None); assert "alt" not in st
    s = s[:i] + json.dumps({**st, "alt": {"lang": "python", "code": code.strip()}}, ensure_ascii=False).replace("</", "<\\/") + s[i + n:]
# 두 언어를 숨기지 않고 위아래로 함께 보여 준다(v103)
cut("let codePref = (() =>", "function codeTabs", "// SQL과 Python으로 같은 일을 하는 코드를 위아래로 함께 보여 준다. 숨기거나 고르는 버튼은 없다\n")
fn("codeTabs", """function codeTabs(a, b) {
  return h("div", { class: "cpair", role: "group", "aria-label": "같은 일을 하는 두 언어의 코드" }, codeBlock(a.code, a.lang), codeBlock(b.code, b.lang));
}""")
cut(".ctabs { display: flex;", ".csolo { display", """.cpair { min-width: 0; }
.cpair > .codewrap + .codewrap { margin-top: 8px; }
.cpair > .codewrap .codebar > span:first-child { font-size: 0.8rem; color: var(--accent); }
""")
s = s.replace(".ctabs", ".cpair")
sub(r"```(\w+)\n((?:(?!```)[\s\S])*)```[ \t]*\n```(\w+) alt\n", r"```(\w+)(?: skip)?\n((?:(?!```)[\s\S])*)```[ \t]*\n```(\w+) alt(?: skip)?\n")
sub("교재와 로드맵에서 '필수만 보기'를 켜면 나머지는 숨겨져요(이미 시작한 개념은 그대로 보여요).", "나머지 글은 교재 목차와 로드맵의 '선택 글'에 접혀 있어요.")
sub("'심화' 표시는 선택 과목이라 진도 계산에 들어가지 않아요. 핵심을 먼저 끝내고 관심 있는 것만 골라 들으세요.", "'선택 글'은 진도 계산에 들어가지 않아요. 필수를 먼저 끝내고 관심 있는 것만 골라 읽으세요.")

# 교재 본문
sub("      easyFold(richMd(B.body)),", "      parts.main,")
sub("    const exDone = new Set(state.book.ex[c.id] || []);\n", "    const parts = splitDeep(richMd(B.body), c.id), exDone = new Set(state.book.ex[c.id] || []);\n")
cut('      B.exercises && B.exercises.length ? h("details", { class: "fold exs"', '    ];\n  }\n', r"""      B.exercises && B.exercises.length ? exSection() : null,
      h("details", { class: "fold deepbox", "data-sec": "심화 보기", ontoggle: ev => { if (ev.currentTarget.open) { mathQueue.push(parts.deep); typesetMath(); } } },
        h("summary", null, h("b", null, "심화 보기"), h("small"), h("span", null, [parts.nd ? `더 깊이 ${parts.nd}개` : "", "참고 자료"].filter(Boolean).join(" · ") + ". 처음엔 건너뛰어도 괜찮아요")),
        h("div", { class: "fold-b" }, parts.deep.firstChild ? parts.deep : null, h("div", { class: "md" }, h("h3", null, "참고 자료"),
          h("ul", null, h("li", null, c.ref), ...(B.more || []).map(m => h("li", null, m.url ? h("a", { href: m.url, target: "_blank", rel: "noopener noreferrer" }, m.label + " ↗") : m.label)))))),
""")
sub("    body = [\n      B.use || B.easy ?", r"""    // 처음에는 3개만. 이미 뒤쪽 문제를 풀었으면 모두 보여 준다
    const exSection = () => {
      const cards = exCards(), all = [...exDone].some(k => k > 2), rest = all ? [] : cards.slice(3);
      const more = rest.length ? h("button", { class: "btn exmore", type: "button", onclick: () => { more.replaceWith(...rest); rest.forEach(x => mathQueue.push(x)); typesetMath(); rest[0].querySelector("button").focus({ preventScroll: true }); } }, `문제 ${rest.length}개 더 풀기`) : null;
      return h("section", { class: "bsec exs", "data-sec": "연습 문제" }, h("h2", null, "연습 문제", exDone.size ? h("small", null, `${exDone.size}개 풀었어요`) : null), ...(all ? cards : cards.slice(0, 3)), more);
    };
    body = [
      B.use || B.easy ?""")
sub('h("b", null, c.level === "adv" ? "심화" : isMust(c) ? "필수" : "선택")', 'h("b", null, isMust(c) ? "필수" : "선택")')
# 이전·다음 글은 필수만 따라간다
sub("prev = BOOK_SECS[i - 1], next = BOOK_SECS[i + 1];", "prev = BOOK_SECS.slice(0, i).filter(isMust).pop(), next = BOOK_SECS.slice(i + 1).find(isMust);")

# 전체 목차·로드맵·홈: 필수만 보이고 선택은 권마다 한 줄로 접는다
sub('const c = BY_ID[bookId] || BOOK_SECS[0], d = h("dialog", { class: "tocd"', 'const c = BY_ID[bookId] || BOOK_SECS[0], mustSecs = BOOK_SECS.filter(isMust), d = h("dialog", { class: "tocd"')
cut("  const tip = (label, on, set) =>", "  d.append(h(\"div\", { class: \"tocd-h\" }")
sub("`${BOOK_SECS.length}개 글 중 ${Object.keys(state.book.read).filter(id => BY_ID[id]).length}개 읽음`", "`필수 글 ${mustSecs.length}개 중 ${mustSecs.filter(x => state.book.read[x.id]).length}개 읽었어요`")
cut('    h("div", { class: "readtips" }, tip(', "    bookToc(c));", "")
fn("bookToc", r"""
function bookToc(c) {
  const row = x => IS_TASK(x)
    ? h("button", { class: "sec task", type: "button", onclick: () => openConcept(x.id) }, h("span", null, "과제"), h("span", null, x.title + " ↗"))
    : h("button", { "data-id": x.id, class: "sec" + (state.book.notes[x.id] ? " hasmemo" : "") + (state.book.read[x.id] ? " read" : "") + (bookLoad[x.q] === "ok" && !BOOK[x.id] ? " empty" : ""), type: "button", "aria-current": x.id === c.id ? "page" : null, onclick: () => openBook(x.id) },
        h("span", null, secNo(x)), h("span", null, x.title));
  return h("div", { class: "toc" }, ...QUARTERS.map((qq, vi) => {
    const all = CONCEPTS.filter(x => x.q === qq.id), must = all.filter(isMust), opt = all.filter(x => !isMust(x)), secs = must.filter(x => !IS_TASK(x));
    const months = [...new Set(all.map(x => x.month))].sort((a, b) => a - b);
    return h("details", { class: "vol", open: qq.id === c.q },
      h("summary", null, h("span", null, `${vi + 1}권 · ${qq.sub}`), h("small", null, `${secs.filter(x => state.book.read[x.id]).length}/${secs.length}`)),
      ...months.flatMap((m, mi) => { const list = must.filter(x => x.month === m); return list.length ? [h("div", { class: "chap-h" }, `${vi + 1}.${mi + 1}장 · ${m}개월차`), ...list.map(row)] : []; }),
      opt.length ? h("details", { class: "optsec", open: opt.includes(c) }, h("summary", null, `선택 글 ${opt.length}개`), ...opt.map(row)) : null);
  }));
}
""")
cut('  const mustBar = h("div", { class: "readtips" }', "  const secs = QUARTERS.map(q => {", "")
sub("  return [head, mustBar,\n", "  return [head,\n")
sub("const list = CONCEPTS.filter(c => c.q === q.id && (!mustOnly() || showInMust(c))), c = counts(list);", "const every = CONCEPTS.filter(c => c.q === q.id), list = every.filter(isMust), opt = every.filter(x => !isMust(x)), c = counts(list);")
sub('x.level === "adv" ? h("span", { class: "pill", style: "margin-left:8px;vertical-align:1px" }, "심화") : null, isMust(x) ? h("span", { class: "mustpill" }, "필수") : null)', "null)")
sub('h("small", null, `${c.done} / ${c.total}`), h("span", null, `${q.title} · ${q.months}`)', 'h("small", null, `필수 ${c.done} / ${c.total}`), h("span", null, `${q.title} · ${q.months}`)')
sub('''            h("div", { class: "month-h" }, `${m}개월차`),
            ...theory.filter(x => x.month === m).map(crow)))),''', '''            h("div", { class: "month-h" }, `${m}개월차`),
            ...theory.filter(x => x.month === m).map(crow))),
          opt.length ? h("details", { class: "optsec" }, h("summary", null, `선택 ${opt.length}개`), ...opt.map(crow)) : null),''')
sub("비평 · 코드 리뷰 · 대시보드 · 관문\")", "관문\")")
sub("const secs = BOOK_SECS.filter(c => c.q === q.id), n = secs.filter(c => state.book.read[c.id]).length;", "const secs = BOOK_SECS.filter(c => c.q === q.id && isMust(c)), n = secs.filter(c => state.book.read[c.id]).length;")
sub("n ? `${secs.length}개 글 중 ${n}개 읽음` : `${secs.length}개 글`", "n ? `필수 ${secs.length}개 중 ${n}개 읽음` : `필수 글 ${secs.length}개`")
sub('BOOK_SECS.filter(c => c.level === "core" && isMust(c) && !state.book.read[c.id])', "BOOK_SECS.filter(c => isMust(c) && !state.book.read[c.id])")
sub('CORE.find(c => MUST.has(c.id) && statusOf(c.id) !== 2)', 'CONCEPTS.find(c => MUST.has(c.id) && statusOf(c.id) !== 2)')
sub("exp += CORE.filter(c => c.month === month).length", "exp += CONCEPTS.filter(c => isMust(c) && c.month === month).length")
sub("`${counts().total}개 개념 중 ${counts().done}개 완료 · 계획상 지금쯤 핵심 ${expectedDone()}개`), bar(counts().done, counts().total)", "`필수 글 60개와 관문 8개, 모두 ${mustN.total}개 중 ${mustN.done}개 완료 · 계획상 지금쯤 ${expectedDone()}개`), bar(mustN.done, mustN.total)")
sub("function viewLog() {\n", "function viewLog() {\n  const mustN = counts(CONCEPTS.filter(isMust));\n")

# 모양
cut(".chap .md > details.deep { border-top", ".intro { display: grid;", """.deepbox { border-bottom: 1px solid var(--line); }
.deepbox .md + .md { border-top: 1px solid var(--line); padding-top: 28px; }
.exmore { margin-top: 14px; }
.exs h2 small { color: var(--muted); font-size: 0.92rem; font-weight: 500; margin-left: 8px; letter-spacing: 0; }
.optsec { margin-top: 8px; }
.optsec > summary { cursor: pointer; padding: 12px 10px; min-height: 44px; color: var(--muted); font-size: 0.95rem; }
.optsec > summary:hover { color: var(--accent); }
""")
# ── 직접 치기·가리고 써 보기·코딩테스트(v105). 교재 데이터의 typ·ct가 있는 절에만 나온다 ──
sub('function codeBlock(text, lang) {', r"""// 가리고 써 보기: 맨 앞의 준비 줄(불러오기·예시 표)은 미리 적어 주고, 쓴 글을 원래 코드와 낱말 단위로 견준다
const drafts = {}, preOf = new Map();
const TOK = { python: /#[^\n]*|("(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*'|[\w가-힣]+|[^\s\w가-힣])/g, sql: /--[^\n]*|("[^"\n]*"|'[^'\n]*'|`[^`\n]*`|[\w가-힣]+|[^\s\w가-힣])/g };
function tokens(text, lang) {
  const src = String(text).replace(/[‘’]/g, "'").replace(/[“”]/g, '"'), out = [];
  for (const m of src.matchAll(TOK[lang] || TOK.python)) if (m[1] && !(lang === "sql" && m[1] === ";")) {
    const quoted = /^["'`]/.test(m[1]) && m[1].length > 1;
    out.push({ t: quoted ? '"' + m[1].slice(1, -1).replace(/\s+/g, " ") + '"' : m[1] === "'" ? '"' : lang === "sql" ? m[1].toUpperCase() : m[1], at: m.index, n: m[1].length });
  }
  return out;
}
function compareCode(want, got, lang) {
  const A = tokens(want, lang), B = tokens(got, lang), n = A.length, m = B.length, L = Array.from({ length: n + 1 }, () => new Uint16Array(m + 1));
  for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) L[i][j] = A[i].t === B[j].t ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
  const miss = []; let i = 0, j = 0;
  while (i < n) { if (j < m && A[i].t === B[j].t && L[i][j] === L[i + 1][j + 1] + 1) { i++; j++; } else if (j < m && L[i][j + 1] >= L[i + 1][j]) j++; else miss.push(A[i++]); }
  return { miss, extra: m - L[0][0] };
}
function setupLines(text) {
  const fixed = preOf.get(text); if (fixed) return text.split("\n").slice(0, fixed).join("\n") + "\n";
  const lines = text.split("\n"), out = []; let k = 0;
  while (k < lines.length) {
    let e = k, s = lines[k]; const open = x => (x.replace(/"[^"]*"|'[^']*'|#.*$/gm, "").match(/[([{]/g) || []).length - (x.replace(/"[^"]*"|'[^']*'|#.*$/gm, "").match(/[)\]}]/g) || []).length;
    while (open(s) > 0 && e + 1 < lines.length) s += "\n" + lines[++e];
    if (!/^\s*$|^(#|--|import |from |pd\.set_option|globals\(\))|make_\w+\(|^\w+(, \w+)* = (pd\.(DataFrame|Series)\(|np\.(array|random\.default_rng)\(|[[{\d])/.test(s)) break;
    out.push(s); k = e + 1;
  }
  return lines.slice(k).some(x => x.trim()) && out.some(x => x.trim()) ? out.join("\n").trimEnd() + "\n" : "";
}
function rewritePanel(text, lang, close) {
  const pre = setupLines(text), res = h("div", { class: "rew-r", role: "status" });
  const ta = h("textarea", { class: "rew-t", rows: Math.min(18, text.split("\n").length + 2), spellcheck: "false", autocapitalize: "off", autocomplete: "off", autocorrect: "off", "aria-label": "기억해서 쓰는 코드",
    oninput: () => { drafts[text] = ta.value; },
    onkeydown: ev => {   // 줄을 바꾸면 들여쓰기를 이어 준다
      if (ev.key !== "Enter" || ev.isComposing || ev.shiftKey) return; ev.preventDefault();
      const at = ta.selectionStart, line = ta.value.slice(0, at).split("\n").pop(), ind = line.match(/^ */)[0] + (lang === "python" && /:\s*$/.test(line) ? "    " : "");
      ta.setRangeText("\n" + ind, at, ta.selectionEnd, "end"); drafts[text] = ta.value;
    } });
  ta.value = drafts[text] != null ? drafts[text] : pre;
  const check = () => {
    if (!ta.value.slice(ta.value.startsWith(pre) ? pre.length : 0).trim()) { res.replaceChildren(h("p", null, "아직 쓴 코드가 없어요. 기억나는 줄부터 써 봐요.")); return; }
    const { miss, extra } = compareCode(text, ta.value, lang), code = h("code"); let at = 0;
    miss.forEach(x => { code.append(text.slice(at, x.at), h("mark", null, text.slice(x.at, x.at + x.n))); at = x.at + x.n; }); code.append(text.slice(at));
    res.replaceChildren(...(!miss.length && !extra ? [h("p", null, h("b", null, "그대로 다 썼어요!"), " 이제 코랩에서 실행해 봐요.")]
      : [h("p", null, h("b", null, miss.length ? "내 코드에 없는 부분을 표시했어요." : "원래 코드는 다 들어 있고, 더 쓴 부분이 있어요."), " 글자가 달라도 결과가 같으면 맞은 거예요. 코랩에서 실행해 비교해 봐요."), ...(miss.length ? [h("pre", null, code)] : [])]));
  };
  return h("div", { class: "rew" }, h("p", { class: "rew-h" }, pre ? "준비 줄은 적어 뒀어요. 그 아래를 기억해서 써 봐요." : "기억해서 써 봐요. 막히면 코드 아래 설명만 살짝 봐도 좋아요."), ta,
    h("div", { class: "row" }, h("button", { class: "btn primary", type: "button", onclick: check }, "확인하기"), h("button", { class: "btn quiet", type: "button", onclick: close }, "원래 코드 보기")), res);
}
let typOf = null;   // 지금 그리는 본문에서 코드 글 → 't'(직접 치기)·'c'(복사)
function typMap(body, typ, pre) {
  const m = new Map(); let i = 0;
  for (const x of String(body).matchAll(/^```(\S*)[^\n]*\n([\s\S]*?)^```/gm)) if (x[1] !== "walk" && x[1] !== "output") { const t = x[2].replace(/\n$/, ""); if (pre && pre[i]) preOf.set(t, pre[i]); m.set(t, typ[i++]); }
  return m;
}
function typedMd(body, typ, pre) { typOf = typ ? typMap(body, typ, pre) : null; try { return richMd(body); } finally { typOf = null; } }
function codeBlock(text, lang) {""")
sub('''  return h("div", { class: "codewrap" }, h("div", { class: "codebar" }, h("span", null, LANG_LABEL[lang] || lang), copy), h("pre", null, code));''',
r"""  const ty = typOf && typOf.get(text), pre = h("pre", null, code);
  if (ty !== "t" && ty !== "c") return h("div", { class: "codewrap" }, h("div", { class: "codebar" }, h("span", null, LANG_LABEL[lang] || lang), copy), pre);
  const box = h("div", { class: "codewrap" });
  const back = () => { box.lastChild.replaceWith(pre); copy.hidden = hide.hidden = false; hide.focus({ preventScroll: true }); };
  const hide = h("button", { class: "copy", type: "button", hidden: ty === "c", onclick: () => { const r = rewritePanel(text, lang, back); pre.replaceWith(r); copy.hidden = hide.hidden = true; r.querySelector("textarea").focus({ preventScroll: true }); } }, "가리고 써 보기");
  box.append(h("div", { class: "codebar typed" }, h("span", null, LANG_LABEL[lang] || lang), h("span", { class: ty === "t" ? "ty on" : "ty" }, ty === "t" ? "직접 치기" : "복사해도 돼요"), hide, copy), pre);
  return box;""")
sub('''  if (tabs.length) box.querySelectorAll("p")''', r"""  if (typOf) box.querySelectorAll("pre > code[class*=language-]:not(.language-output)").forEach(el => {
    const t = el.textContent.replace(/\n$/, ""); if (/^[tc]$/.test(typOf.get(t) || "")) el.parentElement.replaceWith(codeBlock(t, el.className.match(/language-(\S+)/)[1]));
  });
  if (tabs.length) box.querySelectorAll("p")""")
sub("splitDeep(richMd(B.body), c.id)", "splitDeep(typedMd(B.body, B.typ, B.pre), c.id)")
sub('      h("details", { class: "fold deepbox",', r"""      B.ct ? ctSection(c, B.ct) : null,
      h("details", { class: "fold deepbox",""")
sub("function bookToc(c) {", r"""// 코딩테스트 연습: 문제와 맞는 결과만 보이고 풀이는 접어 둔다
function ctSection(c, list) {
  const done = new Set((state.book.ct || {})[c.id] || []), small = h("small"), count = () => { small.textContent = done.size ? `${done.size}개 풀었어요` : `${list.length}문제 · ${list.reduce((a, x) => a + x.min, 0)}분`; };
  count();
  return h("details", { class: "fold ctbox", "data-sec": "코딩테스트 연습", ontoggle: ev => { if (ev.currentTarget.open) typesetMath(); } },
    h("summary", null, h("b", null, "코딩테스트 연습"), small, h("span", null, "이 글에서 배운 걸로 푸는 시험형 문제예요. 시간을 재고 풀어 봐요")),
    h("div", { class: "fold-b" }, h("p", { class: "muted" }, "코드를 보지 말고 빈 코랩 칸에서 풀어요.", list.some(x => x.lang === "SQL") ? [" SQL은 이 글의 표를 불러온 다음 ", h("code", null, "import duckdb"), ", ", h("code", null, 'duckdb.sql(\'\'\'SELECT …\'\'\').df()'), "로 실행해요. pandas로 풀어도 좋아요."] : ""),
      ...list.map((x, k) => {
        const ans = h("div", { class: "ans", hidden: true }, h("span", { class: "eyebrow" }, "풀이"), richMd(x.a));
        const card = h("div", { class: "ex" + (done.has(k) ? " done" : "") }, h("div", { class: "ex-head" }, h("b", null, x.lang), h("span", { class: "pill" }, `${x.min}분`)), h("h3", null, x.t), richMd(x.q),
          h("div", { class: "row" }, h("button", { class: "btn quiet", type: "button", "aria-expanded": "false", onclick: ev => { ans.hidden = !ans.hidden; ev.currentTarget.textContent = ans.hidden ? "풀이 보기" : "풀이 접기"; ev.currentTarget.setAttribute("aria-expanded", String(!ans.hidden)); } }, "풀이 보기"),
            h("label", { class: "toggle" }, h("input", { type: "checkbox", checked: done.has(k), onchange: ev => { if (ev.target.checked) done.add(k); else done.delete(k); state.book.ct = { ...(state.book.ct || {}), [c.id]: [...done].sort((a, b) => a - b) }; card.classList.toggle("done", ev.target.checked); count(); save(); } }), "풀었어요")), ans);
        return card;
      })));
}
function bookToc(c) {""")
sub("myans: { ...(s.book.myans || {}) } }", "myans: { ...(s.book.myans || {}) }, ct: { ...(s.book.ct || {}) } }")
sub(".deepbox { border-bottom:", """.codebar.typed { justify-content: flex-start; flex-wrap: wrap; gap: 6px 8px; padding: 6px 8px 6px 14px; }
.codebar.typed .copy { min-height: 32px; padding: 2px 10px; font-size: 0.78rem; }
.ty { margin-right: auto; font-size: 0.78rem; font-weight: 600; color: var(--muted); }
.ty.on { color: var(--accent); background: var(--accent-soft); border-radius: 999px; padding: 2px 9px; }
.rew { padding: 14px 16px; display: grid; gap: 10px; min-width: 0; }
.rew > * { min-width: 0; }
.rew-h, .rew-r p { margin: 0; font-size: 0.92rem; line-height: 1.6; }
.rew-t { width: 100%; box-sizing: border-box; font-family: var(--font-mono); font-size: 16px; line-height: 1.6; padding: 10px 12px; border: 1px solid var(--line-strong); border-radius: var(--r-sm); background: var(--surface); color: var(--fg); resize: vertical; white-space: pre; overflow-x: auto; tab-size: 4; }
.rew-t:focus { outline: 2px solid var(--accent); outline-offset: 1px; }
.rew-r:empty { display: none; }
.rew-r pre { padding: 10px 0 0; }
.rew-r mark { background: var(--accent-soft); color: var(--accent); text-decoration: underline; text-underline-offset: 3px; border-radius: 3px; padding: 0 1px; }
.ctbox .ex h3 { margin: 0; font-size: 1.08rem; }
.ctbox .ex + .ex { margin-top: 14px; }
.ctbox .ex > .md { min-width: 0; }
.deepbox { border-bottom:""")
# 교재 글 맨 위의 공부 순서. 접으면 다른 글에서도 접힌 채로 둔다. 코드나 코딩테스트가 없는 글에서는 그 단계를 뺀다
sub('      B.use || B.easy ? h("div", { class: "intro" },', '      studyHow(B),\n      B.use || B.easy ? h("div", { class: "intro" },')
sub("function ctSection(c, list) {", r"""function studyHow(B) {
  const typ = B.typ || "", steps = [["먼저 읽어요", "무엇을 배우는지 보고 본문을 끝까지 읽어요. '심화 보기'는 건너뛰어도 괜찮아요."]];
  if (typ.includes("t")) steps.push(["보면서 쳐요", "'직접 치기' 코드를 코랩에 그대로 쳐요. 실행하기 전에 결과를 먼저 예상해요." + (typ.includes("c") ? " '복사해도 돼요'는 복사하면 돼요." : "")],
    ["안 보고 써요", "'가리고 써 보기'를 눌러 기억만으로 다시 써요. 막힌 줄은 본문에서 다시 찾아봐요."]);
  steps.push(["문제를 풀어요", B.ct ? "연습 문제를 푼 다음, 코딩테스트 문제는 시간을 재고 풀어요. 풀이는 내 답을 쓴 뒤에 열어요." : "연습 문제를 풀어요. 풀이는 내 답을 쓴 뒤에 열어요."]);
  return h("details", { class: "how", open: state.book.how !== false, ontoggle: ev => { const on = ev.currentTarget.open; if (on !== (state.book.how !== false)) { state.book.how = on; save(); } } },
    h("summary", null, "이렇게 공부해요"), h("ol", null, ...steps.map(([t, d]) => h("li", null, h("b", null, t), h("span", null, d)))));
}
function ctSection(c, list) {""")
sub("ct: { ...(s.book.ct || {}) } }", "ct: { ...(s.book.ct || {}) }, how: s.book.how !== false }")
sub(".deepbox { border-bottom:", """.how { background: var(--accent-soft); border-radius: 18px; padding: 8px 22px; margin-bottom: 36px; }
.how > summary { min-height: 44px; display: flex; align-items: center; cursor: pointer; font-weight: 700; list-style: none; }
.how > summary::-webkit-details-marker { display: none; }
.how > summary::after { content: "펼치기"; margin-left: auto; font-size: 0.88rem; font-weight: 500; color: var(--muted); }
.how[open] > summary::after { content: "접기"; }
.how ol { list-style: none; counter-reset: s; margin: 4px 0 14px; padding: 0; display: grid; gap: 12px; }
.how li { counter-increment: s; display: grid; grid-template-columns: 24px 104px minmax(0, 1fr); gap: 2px 10px; line-height: 1.6; word-break: keep-all; }
.how li::before { content: counter(s); font-weight: 700; color: var(--accent); }
.how li span { color: var(--fg-2); }
@media (max-width: 640px) { .how { padding: 6px 16px; margin-bottom: 28px; } .how li { grid-template-columns: 20px minmax(0, 1fr); } .how li span { grid-column: 2; } }
.deepbox { border-bottom:""")
open(f"{R}/site/index.html", "w").write(s)
print("site/index.html", len(s.encode()))
