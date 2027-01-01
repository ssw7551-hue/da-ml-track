"""포폴 주제 3개의 결과 그림. text/papers/practice.md의 코드를 그대로 돌린 값으로 그린다.
실행: FONT_DIR=<Pretendard otf 폴더> python kdata/figs_pf.py [절 이름…]  → site/book/img/"""
import tempfile
from figs_papers import *
D.clear(); SRC = "위 코드의 결과 · 교육용 가상 데이터"
def put(fig, n): save(fig, f"{n}-1.png")
def go(sec):
    t = re.search(rf"^@@ {sec} \|.*?```python\n(.*?)```", open(f"{R}/text/papers/practice.md", encoding="utf-8").read(), re.S | re.M)[1]; G, here = {}, os.getcwd()
    with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
        os.chdir(d)
        try: exec(t.replace("https://raw.githubusercontent.com/ssw7551-hue/da-ml-track/main/data/", f"{R}/data/"), G)
        finally: os.chdir(here)
    return G

@reg("q4-pfpolicy")
def f(n):
    w = go(n)["now"]; mid = w["한곳당"].median(); fig, a = axes(4.3, l=.11, r=.96, b=.72); a.add_patch(Rectangle((400, .2), mid - 400, .16, fc="#f6e9eb", zorder=0)); a.grid(False)
    a.plot([mid, mid], [0, .36], color=MUTE, lw=1, ls=(0, (4, 3)), zorder=1); a.plot([400, 1000], [.2, .2], color=MUTE, lw=1, ls=(0, (4, 3)), zorder=1)
    for s, x, y, c in zip(w.index, w["한곳당"], w["못받음"], w["후보"]):
        a.scatter(x, y, s=95 if c else 60, color=HOT if c else MUTE, ec="white", lw=1, zorder=3)
        if c or s in ("강원", "제주"): T(a, x + 11, y - (.014 if s == "울산" else 0) + (.006 if s == "충북" else 0), s + (f" (사고율 {w.loc[s, '사고율(%)']}%)" if c else ""), HOT if c else INK, 11.5, ha="left")
    T(a, 998, .208, "못 받은 비율 20%", SUB, 9.5, 0, "right", "bottom"); T(a, mid + 6, .012, "중간값", SUB, 9.5, 0, "left"); badge(a, 418, .338, 1); T(a, 436, .338, "후보", HOT, 12, ha="left"); badge(a, w.loc["강원", "한곳당"] - 22, w.loc["강원", "못받음"] + .002, 2); badge(a, w.loc["제주", "한곳당"] - 24, w.loc["제주", "못받음"], 3)
    a.set_xlim(400, 1000); a.set_xticks(range(500, 1001, 100), ["500", "600", "700", "800", "900", "1,000"]); a.set_ylim(0, .36); a.set_yticks([0, .1, .2, .3], ["0%", "10%", "20%", "30%"]); a.set_xlabel("사업체 한 곳당 보증 잔액 (만 원)"); head(fig, "잔액이 적다고 모두 후보는 아니에요", "점 하나가 시도 하나, 세로는 신청하고도 못 받은 돈의 비율 (2024년)", SRC); put(fig, n)

@reg("q4-pfinterest")
def f(n):
    G = go(n); y, st, N = G["gdp"]["속보치"], G["start"], G["n"]; g = np.array([G["nowcast"](i, y) for i in range(st, N + 1)]); e = G["past"]; h = np.array([np.quantile(e[:k], .9) for k in range(12, N + 1 - st)]); x = np.arange(12, N + 1 - st); c = g[12:]
    fig, a = axes(4.1, l=.09, r=.96, b=.6); a.fill_between(x, c - h, c + h, color="#f0d9dd", lw=0, zorder=1); a.plot(x, c, color=HOT, lw=2.2, zorder=3); a.plot(x[:-1], y.values[st + 12:], "o", color=INK, ms=5.5, mec="white", mew=.8, zorder=4); a.plot(x[-1], c[-1], "o", color=HOT, ms=11, mec="white", mew=1.4, zorder=5)
    L = list(G["x"].index[st:]); t = [i for i in x if L[i].endswith("Q1") and int(L[i][:4]) % 2 == 0]; a.set_xticks(t, [L[i][:4] + "년" for i in t]); a.axhline(0, color=MUTE, lw=.8); a.set_ylabel("분기 성장률 (%)"); a.set_yticks([-1, 0, 1, 2], ["−1", "0", "1", "2"]); a.set_xlim(x[0] - .7, x[-1] + 1.6)
    lo = int(np.argmin(y.values[st + 12:])); a.set_ylim(min(y.values[st + 12:]) - .55, max((c + h).max(), y.values[st + 12:].max()) + .55); top = a.get_ylim()[1]; badge(a, x[1], top - .22, 1); T(a, x[1] + .9, top - .22, "검은 점은 발표, 빨간 선은 어림", INK, 11, ha="left"); badge(a, x[lo] + 2.6, y.values[st + 12 + lo] - .28, 2); T(a, x[lo] + 3.4, y.values[st + 12 + lo] - .28, "갑자기 식은 2020년", INK, 11, ha="left"); badge(a, x[-1] + .1, c[-1] + h[-1] + .3, 3)
    head(fig, "평소에는 구간 안, 갑자기 바뀌면 벗어나요", "발표 전에 한 어림과 90% 구간", SRC); put(fig, n)

@reg("q4-pfpipe")
def f(n):
    G = go(n); o, d = G["out"], G["docs"]; rate = [float(re.search(r"기준금리를 ([\d.]+)%", t)[1]) for t in d["회의록"]]; v = o["점수"].values; x = np.arange(len(v))
    fig, A = plt.subplots(2, 1, figsize=(7.6, 4.6), height_ratios=[1.55, 1], sharex=True); fig.subplots_adjust(left=.11, right=.96, top=.79, bottom=.12, hspace=.32); a, b = A
    a.bar(x, v, width=.72, color=[HOT if i > 0 else COOL for i in v]); a.axhline(0, color=MUTE, lw=.8); a.set_ylabel("말투 점수"); m = max(abs(v)) * 1.35; a.set_ylim(-m, m); a.set_yticks([-.3, 0, .3], ["−0.3", "0", "0.3"]); badge(a, .1, m * .84, 1); T(a, 1.1, m * .84, "위는 매파, 아래는 비둘기파", INK, 11, ha="left")
    b.step(x, rate, where="mid", color=INK, lw=2.2); b.set_ylabel("기준금리 (%)"); b.set_ylim(min(rate) - .35, max(rate) + .75); badge(b, .1, max(rate) + .42, 2); b.set_xticks(range(0, 40, 8), [f"{y}년" for y in range(2022, 2027)]); badge(a, 38.5, m * .3, 3); a.tick_params(labelbottom=False)
    head(fig, "말투 점수와 금리는 자주 어긋나요", "회의 40번의 말투 점수와 그날 정한 기준금리", SRC); put(fig, n)

if __name__ == "__main__":
    for n in sys.argv[1:] or D: D[n](n)
