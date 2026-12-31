"""'논문 읽기' 그림. 논문 그림을 옮기지 않고 표의 숫자나 우리 실험으로 새로 그린다.
실행: FONT_DIR=<Pretendard otf 폴더> python kdata/figs_papers.py  → site/papers/img/"""
import contextlib, glob, io, os, re, sys
from figs_exam_cs import *
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D, PINK = {}, "#e3b9c0"
def reg(n):
    def d(f): D[n] = f; return f
    return d
def out(fig, n): save(fig, f"../../papers/img/{n}.png")
def T(a, x, y, t, c=INK, fs=11, b=1, ha="center", va="center", **k): a.text(x, y, t, color=c, fontsize=fs, fontweight="bold" if b else "normal", ha=ha, va=va, **k)
def axes(h, n=1, l=.06, r=.97, b=.62, **k):
    fig, a = plt.subplots(1, n, figsize=(7.6, h), **k); fig.subplots_adjust(left=l, right=r, top=1 - .95 / h, bottom=b / h, wspace=.3); return fig, a

@reg("p-finsaber-1")
def f(n):
    fig, a = blank(3.55); w, h, x0 = .33, .17, .62                 # 가로 한 칸 = 1년, 세로 한 칸 = 종목 하나 (두 시험을 같은 축척으로)
    for i in range(5): a.add_patch(Rectangle((x0, 2.0 + i * h), w / 2 - .02, h - .025, fc=HOT))
    for y in range(20):
        for i in range(5): a.add_patch(Rectangle((x0 + y * w, .62 + i * h), w - .025, h - .025, fc=PINK))
    badge(a, .33, 2.42, 1); T(a, x0 + .34, 2.52, "FinMem의 원래 시험", INK, 12, ha="left"); T(a, x0 + .34, 2.26, "종목 5개 × 6개월", SUB, 10.5, 0, "left")
    badge(a, .33, 1.04, 2); T(a, x0, 1.68, "이 논문의 시험: 해마다 새로 뽑은 종목 5개 × 약 20년", INK, 12, ha="left")
    T(a, x0, .45, "2004년", SUB, 10, 0, "left"); T(a, x0 + 20 * w, .45, "2024년", SUB, 10, 0, "right")
    head(fig, "같은 자로 그리면 시험 범위가 이만큼 달라요", "가로 한 칸은 1년, 세로 한 칸은 종목 하나", "표 1과 4절의 시험 조건으로 새로 그린 그림"); out(fig, n)

@reg("p-finsaber-2")
def f(n):
    fig, a = axes(3.9, l=.2, r=.95, b=.75); L = ["무작위", "최근에 오른 종목", "덜 흔들린 종목", "AI가 고른 종목"]
    B, M, A = [.315, .384, .703, .389], [-.253, .025, -.228, -.292], [.094, .104, .241, -.076]        # 표 4의 샤프 비율(SPR)
    a.grid(False); a.axvline(0, color=MUTE, lw=1); a.set_yticks(range(4), L, fontsize=11.5); a.invert_yaxis(); a.set_ylim(3.72, -.75); a.set_xlim(-.42, .82); a.set_xticks([-.2, 0, .2, .4, .6], ["−0.2", "0", "0.2", "0.4", "0.6"]); a.set_xlabel("샤프 비율 (오른쪽일수록 좋아요)")
    for i in range(4):
        a.plot([min(M[i], A[i]), B[i]], [i, i], color=GRID, lw=5, zorder=1, solid_capstyle="round")
        for v, c, k in ((B[i], MUTE, "o"), (M[i], HOT, "D"), (A[i], HOT, "o")): a.plot(v, i, k, ms=11 if k == "o" else 9, color=c, mec="white", mew=1.4, zorder=4); T(a, v, i + .33, f"{v:.2f}".replace("-", "−"), INK if c == MUTE else HOT, 9.5, bbox=dict(boxstyle="square,pad=.08", fc="white", ec="none"), zorder=3)
    T(a, B[0], -.4, "그냥 들고 있기", SUB, 10.5); T(a, M[0], -.4, "FinMem", HOT, 10.5); T(a, A[0], -.4, "FinAgent", HOT, 10.5); badge(a, .5, -.4, 1); badge(a, -.37, -.4, 2)
    head(fig, "네 조건 모두 그냥 들고 있기가 앞섰어요", "종목을 뽑은 방법별 샤프 비율, 2004~2024년", "FINSABER 논문 표 4의 숫자로 새로 그린 그림"); out(fig, n)

@reg("p-reject-1")
def f(n):
    fig, a = blank(3.75); P = dict(app=(.95, 1.75), model=(2.85, 1.75), ok=(5.0, 2.45), no=(5.0, 1.0), data=(6.75, 2.45))
    def b(k, t, s, w=1.3, on=0, ls="-"):
        x, y = P[k]; a.add_patch(FancyBboxPatch((x - w / 2, y - .32), w, .64, boxstyle="round,pad=0,rounding_size=.08", fc=HOT if on else "white", ec=HOT if on else MUTE, lw=1.3, ls=ls, zorder=3)); T(a, x, y + .11, t, "white" if on else INK, 12, zorder=4); T(a, x, y - .15, s, "white" if on else SUB, 9.6, 0, zorder=4)
    b("app", "신청자", "새로 온 사람"); b("model", "모형", "갚을지 예측", on=1); b("ok", "승인", "갚았는지 알아요", 1.45); b("no", "거절", "결과를 몰라요", 1.45, ls=(0, (4, 3))); b("data", "쌓인 자료", "승인한 사람만", 1.35)
    arr(a, (1.6, 1.75), (2.2, 1.75)); arr(a, (3.5, 1.9), (4.27, 2.35)); arr(a, (3.5, 1.6), (4.27, 1.1), MUTE); arr(a, (5.73, 2.45), (6.07, 2.45))
    a.plot([6.75, 6.75, 2.85], [2.13, .42, .42], color=HOT, lw=2, zorder=1); arr(a, (2.85, .4), (2.85, 1.43), HOT, lw=2, s=0); T(a, 3.42, .62, "다시 배우기", HOT, 11)
    for i, (x, y) in enumerate(((2.85, 2.28), (5.0, 2.98), (5.98, 1.0), (4.0, .42))): badge(a, x, y, i + 1)
    head(fig, "거절한 사람은 다음 자료에서 빠져요", "모형의 결정이 모형의 다음 교과서를 바꿔요", IDEA); out(fig, n)

@reg("p-reject-2")
def f(n):
    fig, A = axes(3.95, 2, l=.1, r=.93, b=.65); fig.subplots_adjust(top=.69)
    for a, t, y, o, lim, k in ((A[0], "정확도", (.818, .833), .816, (.80, .84), 1), (A[1], "재현율", (.373, .111), .367, (0, .5), 2)):       # Default 자료, GBDT (본문 4.1절, 표 1)
        a.plot([0, 1], [y[0], o], "o--", color=MUTE, lw=1.6, ms=7, zorder=2); a.plot([0, 1], y, "o-", color=HOT, lw=2.6, ms=9, mec="white", mew=1.3, zorder=3); a.set_xlim(-.28, 1.42); a.set_ylim(*lim); a.set_xticks([0, 1], ["처음", "열 번 뒤"], fontsize=11); a.set_yticks([]); a.grid(False); a.spines["bottom"].set_visible(True)
        T(a, -.06, y[0], f"{y[0]:.3f}", INK, 11, ha="right"); T(a, 1.07, y[1], f"{y[1]:.3f}", HOT, 12.5, ha="left"); T(a, 1.07, o, f"{o:.3f}", SUB, 11, ha="left"); T(a, -.02, 1.06, t, INK, 13, ha="left", transform=a.get_xaxis_transform()); badge(a, -.13, lim[0] + (lim[1] - lim[0]) * 1.06, k)
    T(A[0], .42, .8285, "승인한 사람만", HOT, 10.5, ha="right"); T(A[0], .5, .8135, "모두의 결과를 알 때", SUB, 10.5); T(A[1], .42, .2, "승인한 사람만", HOT, 10.5, ha="right"); T(A[1], .5, .405, "모두의 결과를 알 때", SUB, 10.5)
    head(fig, "정확도는 올랐는데 못 갚을 사람은 더 놓쳐요", "Default 자료, 트리 모형을 열 번 다시 학습 (두 그림의 세로 눈금은 달라요)", "The Illusion of Improvement 논문 4절과 표 1의 숫자로 새로 그린 그림"); out(fig, n)

@reg("p-ncdenow-1")
def f(n):
    fig, a = blank(3.5); X = [.6, 2.3, 4.0, 5.7]; y = 1.35
    a.add_patch(Rectangle((X[0], y - .16), X[3] - X[0], .32, fc=BG, zorder=0)); a.plot([.4, 7.3], [y, y], color=INK, lw=1.6, zorder=1)
    for x in X: a.plot([x, x], [y - .16, y + .16], color=INK, lw=1.6)
    for i in range(3):
        T(a, (X[i] + X[i + 1]) / 2, y - .38, f"{i + 1}번째 달", SUB, 10.5, 0)
        for j in range(3 * (i + 1)): a.add_patch(Rectangle((X[i + 1] - .52 + (j % 3) * .17, y + .28 + (j // 3) * .17), .145, .145, fc=PINK))
    T(a, 1.36, 1.78, "나온 지표", SUB, 10.5, 0, "right"); badge(a, .45, 1.78, 1)
    T(a, 5.7, y - .38, "분기 끝", INK, 11); a.plot(6.95, y, "o", ms=13, color=HOT, zorder=4); T(a, 6.95, 1.78, "GDP 첫 발표", HOT, 12); badge(a, 6.95, 2.12, 2); T(a, 6.95, y - .38, "약 30일 뒤", HOT, 10.5)
    a.annotate("", (6.78, .62), (.6, .62), arrowprops=dict(arrowstyle="<->", color=HOT, lw=1.6)); T(a, 3.75, .42, "GDP를 모르는 동안 지표로 어림해요: 나우캐스팅", HOT, 11.5); badge(a, .38, .62, 3)
    head(fig, "GDP를 기다리는 동안에도 지표는 쌓여요", "한 분기 안에서 자료가 나오는 순서", IDEA); out(fig, n)

@reg("p-ncdenow-2")
def f(n):
    v = [float(x) for x in re.findall(r"\d\.\d{3}", run("03")[1])]; base, one, raw = v[0], v[1::2], v[2::2]; assert len(v) == 7, v
    fig, a = axes(3.9, l=.06, r=.72, b=.65); k = [1, 2, 3]; a.set_xlim(.75, 3.12); a.set_ylim(.18, .45); a.set_yticks([]); a.grid(False); a.spines["bottom"].set_visible(True); a.set_xticks(k, [f"{i}개월치" for i in k], fontsize=11)
    a.axhline(base, color=INK, lw=1.3, ls=(0, (4, 3))); a.plot(k, raw, "o-", color=MUTE, lw=2, ms=8, mec="white"); a.plot(k, one, "o-", color=HOT, lw=2.8, ms=10, mec="white", mew=1.4)
    for i in range(3): T(a, k[i], raw[i] + .017, f"{raw[i]:.3f}", SUB, 10.5); T(a, k[i], one[i] - .018, f"{one[i]:.3f}", HOT, 11.5)
    for y, t, c in ((base, f"평균으로 찍기 {base:.3f}", INK), (raw[2], "지표 33개 그대로", SUB), (one[2], "흐름 하나", HOT)): T(a, 3.2, y, t, c, 11.5, ha="left", clip_on=False)
    badge(a, .86, one[0], 1); badge(a, .86, raw[0], 2)
    head(fig, "흐름 하나로 줄이면 더 일찍, 더 잘 맞혀요", "이번 분기 지표를 본 달수별 오차(RMSE), 낮을수록 좋아요", "위 코드의 결과 · 교육용 가상 데이터"); out(fig, n)

def src(n): return re.findall(r"```python\n(.*?)```", open(glob.glob(f"{R}/text/papers/{n}-*.md")[0], encoding="utf-8").read(), re.S)[0]     # 글에 실린 코드
def run(n):                                                      # 글의 코드를 그대로 돌려 (변수들, 출력)을 준다
    G, o = {}, io.StringIO()
    with contextlib.redirect_stdout(o): exec(src(n), G)
    return G, o.getvalue()
CODE = "위 코드의 결과 · 교육용 가상 데이터"; WH = dict(boxstyle="square,pad=.1", fc="white", ec="none")
def pill(a, x, y, w, h, t, s="", on=0, fs=12, ls="-", ec=None):
    a.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=.08", fc=HOT if on else "white", ec=HOT if on else ec or MUTE, lw=1.3, ls=ls, zorder=3)); T(a, x, y + (.13 if s else 0), t, "white" if on else INK, fs, zorder=4)
    if s: T(a, x, y - .14, s, "white" if on else SUB, 9.8, 0, zorder=4)

@reg("p-guarantee-1")
def f(n):
    fig, a = blank(3.3); y = 1.35; pill(a, 1.45, y, 1.7, .9, "가 회사", "보증을 섰어요", fs=13); pill(a, 6.15, y, 1.7, .9, "나 회사", "빚을 못 갚아요", on=1, fs=13)
    arr(a, (2.4, y + .24), (5.2, y + .24), INK, lw=1.6); T(a, 3.8, y + .5, "“못 갚으면 내가 갚을게요”", INK, 11.5); badge(a, 2.62, y + .5, 1); badge(a, 6.15, y + .72, 2)
    arr(a, (5.2, y - .24), (2.4, y - .24), HOT, lw=2.6); T(a, 3.8, y - .5, "대신 갚아야 할 빚이 넘어와요", HOT, 11.5); badge(a, 5.05, y - .52, 3)
    head(fig, "위험은 보증과 반대 방향으로 번져요", "검은 화살표는 보증, 빨간 화살표는 위험", IDEA); out(fig, n)

@reg("p-guarantee-2")
def f(n):
    N = ["로지스틱 회귀", "SVM", "랜덤 포레스트", "가까운 이웃", "+ 불균형 처리", "+ 보증 관계"]; P, C = [.54, .59, .59, .64, .72, .81], [.63, .65, .67, .76, .75, .75]     # 표 1
    fig, A = axes(4.1, 2, l=.2, r=.95, b=.3); fig.subplots_adjust(top=.74, wspace=.12)
    for a, V, t in ((A[0], P, "정밀도"), (A[1], C, "재현율")):
        a.barh(range(6), V, height=.6, color=[GRID] * 4 + [MUTE, HOT]); a.set_ylim(5.6, -.6); a.set_xlim(0, 1); a.set_xticks([]); a.set_yticks(range(6), N if a is A[0] else [""] * 6, fontsize=11.5); a.grid(False); a.set_title(t, loc="left", fontsize=13, fontweight="bold", pad=6)
        for i, v in enumerate(V): T(a, v + .02, i, f"{v:.2f}", HOT if i == 5 else INK if i == 4 else SUB, 12 if i > 3 else 11, i > 3, "left")
    badge(A[0], .08, 4, 1); badge(A[0], .08, 5, 2); head(fig, "보증 관계를 더하자 헛짚는 일이 줄었어요", "모형별 연체 예측 성적, 높을수록 좋아요", "Prediction Defaults for Networked-guarantee Loans 논문 표 1의 숫자로 새로 그린 그림"); out(fig, n)

@reg("p-hawkish-1")
def f(n):
    fig, a = blank(3.75); badge(a, .35, 2.72, 1); T(a, .58, 2.72, "문서", INK, 12, ha="left"); badge(a, 2.3, 2.72, 2); T(a, 2.53, 2.72, "문장마다 이름표", INK, 12, ha="left"); badge(a, 5.55, 2.72, 3); T(a, 5.78, 2.72, "문서 점수", INK, 12, ha="left")
    for i, t in enumerate(("의사록", "기자회견", "연설")): pill(a, .95, 2.2 - i * .6, 1.35, .46, t, fs=11.5)
    for i, (t, k, c) in enumerate((("물가가 다시 오르고 있어요", "매파", 1), ("금리를 더 올릴 수 있어요", "매파", 1), ("일자리가 줄고 있어요", "비둘기파", 0), ("다음 회의는 6월이에요", "중립", 2))):
        y = 2.28 - i * .45; T(a, 2.2, y, t, INK, 10.5, 0, "left"); a.add_patch(FancyBboxPatch((4.22, y - .15), .78, .3, boxstyle="round,pad=0,rounding_size=.08", fc=(INK, HOT, "white")[c], ec=(INK, HOT, MUTE)[c], lw=1.2)); T(a, 4.61, y, k, SUB if c == 2 else "white", 10)
    arr(a, (1.68, 1.6), (2.1, 1.6), MUTE); arr(a, (5.08, 1.6), (5.5, 1.6), MUTE)
    T(a, 6.45, 1.98, "(2 − 1) ÷ 4", INK, 15); T(a, 6.45, 1.52, "+0.25", HOT, 24); T(a, 6.45, 1.1, "매파 쪽이에요", SUB, 10.5, 0)
    a.plot([.35, 7.25], [.68, .68], color=GRID, lw=1); T(a, .35, .45, "매파: 금리를 올리자는 쪽    비둘기파: 금리를 내리자는 쪽", SUB, 10.5, 0, "left")
    head(fig, "문장에 이름표를 붙이고, 문서 점수로 모아요", "예시 문장은 새로 지었어요", IDEA); out(fig, n)

@reg("p-hawkish-2")
def f(n):
    N = ["단어 규칙", "LSTM", "양방향 LSTM", "ChatGPT(안 가르침)", "BERT", "RoBERTa", "큰 RoBERTa"]; V = [.4966, .4917, .5387, .5872, .6310, .6755, .7171]       # 표 5, Combined 열
    fig, a = axes(3.95, l=.24, r=.93, b=.3); a.barh(range(7), V, height=.58, color=[MUTE] + [GRID] * 5 + [HOT]); a.set_ylim(6.6, -.6); a.set_xlim(0, .82); a.set_xticks([]); a.set_yticks(range(7), N, fontsize=11.5); a.grid(False)
    for i, v in enumerate(V): T(a, v + .012, i, f"{v:.2f}", HOT if i == 6 else INK if i == 0 else SUB, 12, i in (0, 6), "left")
    badge(a, .035, 0, 1); badge(a, .035, 6, 2); head(fig, "더 가르친 큰 모형이 단어 규칙을 앞섰어요", "문장 분류의 F1, 높을수록 좋아요 (대표 모형 7개만)", "Trillion Dollar Words 논문 표 5의 숫자로 새로 그린 그림"); out(fig, n)

@reg("p-aci-1")
def f(n):
    fig, a = blank(3.75); pill(a, 1.35, 1.6, 1.9, .8, "오늘의 구간", "지난 오차로 만들어요", fs=12.5); pill(a, 3.9, 1.6, 1.75, .8, "실제 값 확인", "구간 안에 들었나요?", fs=12.5); pill(a, 6.45, 2.32, 1.75, .74, "넓혀요", "0.9걸음", on=1, fs=13); pill(a, 6.45, .92, 1.75, .74, "좁혀요", "0.1걸음", fs=13)
    arr(a, (2.32, 1.6), (3.0, 1.6)); arr(a, (4.8, 1.78), (5.55, 2.25), HOT, lw=2); arr(a, (4.8, 1.42), (5.55, .98)); T(a, 4.98, 2.24, "빗나감", HOT, 11); T(a, 5.0, .98, "맞음", INK, 11)
    a.plot([7.33, 7.45, 7.45, 1.35], [2.32, 2.32, .32, .32], color=MUTE, lw=1.4, zorder=1); a.plot([7.33, 7.45], [.92, .92], color=MUTE, lw=1.4); arr(a, (1.35, .31), (1.35, 1.19), MUTE, s=0); T(a, 2.75, .47, "내일 또 되풀이해요", SUB, 10.5, 0)
    for i, (x, y) in enumerate(((.52, 2.12), (3.12, 2.12), (5.68, 2.78), (5.68, 1.38))): badge(a, x, y, i + 1)
    head(fig, "한 번 빗나가면 크게 넓히고, 맞으면 조금 좁혀요", "목표 포함률이 90%일 때", IDEA); out(fig, n)

@reg("p-aci-2")
def f(n):
    G, _ = run("05"); k = 100; day = np.arange(500 + k, 2001); fig, a = axes(3.95, l=.13, r=.81, b=.68)
    for step, c, lw, t in ((0, MUTE, 2.2, "폭 고정"), (.02, HOT, 2.6, "폭을 고침")):
        v = np.convolve(np.mean([G["run"](step, s)[0] for s in range(20)], axis=0), np.ones(k) / k, "valid"); a.plot(day, v, color=c, lw=lw); T(a, 2025, v[-1] + (.012 if step == 0 else -.012), t, SUB if step == 0 else HOT, 11.5, ha="left", clip_on=False)
        if step == 0: lo = v.min()
    a.axhline(.9, color=INK, lw=1.1, ls=(0, (4, 3))); a.axvspan(1000, 1500, color=BG, zorder=0); T(a, 1250, 1.035, "오차가 2.5배로 커진 동안", SUB, 10.5, 0)
    a.set_ylim(.48, 1.07); a.set_yticks([.5, .7, .9], ["50%", "70%", "약속 90%"]); a.set_xlim(600, 2000); a.set_xticks([1000, 1500, 2000], ["1,000일", "1,500일", "2,000일"]); badge(a, 1035, lo + .02, 1); badge(a, 1175, .93, 2); badge(a, 1690, 1.03, 3)
    head(fig, "폭을 고치면 바뀐 세상에서도 90%로 돌아와요", "최근 100일의 포함률, 가상 자료를 20번 바꿔 평균", CODE); out(fig, n)

@reg("p-master-1")
def f(n):
    fig, a = blank(4.0); X = {"tr": 2.0, "te": 5.05}; w, e, h = 2.0, .16, .42
    T(a, X["tr"] + w / 2, 3.05, "학습 자료", INK, 12); T(a, X["te"] + w / 2, 3.05, "시험 자료", INK, 12)
    for y, t, s, cut in ((2.4, "원래 규칙", "", 0), (1.15, "공개한 자료", "실수가 들어갔어요", 1)):
        T(a, .2, y + (.12 if s else 0), t, HOT if cut else INK, 12.5, ha="left"); s and T(a, .2, y - .15, s, HOT, 10, 0, "left")
        for k in X:
            x, drop = X[k], k == "tr" or cut; a.add_patch(Rectangle((x + e, y - h / 2), w - 2 * e, h, fc=GRID)); T(a, x + w / 2, y, "95%" if drop else "100%", INK, 11.5)
            for q in (x, x + w - e): a.add_patch(Rectangle((q, y - h / 2), e, h, fc="white" if drop else GRID, ec=HOT if drop else GRID, lw=1.2 if drop else 0, ls=(0, (3, 2)) if drop else "-"))
            T(a, x + w / 2, y - .42, "극단값 5%를 버려요" if drop else "전체 종목으로 채점해요", HOT if k == "te" and cut else SUB, 10.5, k == "te" and cut)
    badge(a, X["tr"] - .02, 2.75, 1); badge(a, X["te"] - .02, 2.75, 2); badge(a, X["te"] - .02, 1.5, 3); T(a, .2, .42, "점선 칸이 버린 부분이에요", SUB, 10, 0, "left")
    head(fig, "시험에서는 어려운 문제를 빼면 안 돼요", "칸 하나는 하루의 모든 종목, 양 끝은 정답이 아주 크거나 작은 종목", "저자들의 코드 설명서 내용을 바탕으로 새로 그린 그림"); out(fig, n)

@reg("p-master-2")
def f(n):
    G, _ = run("07"); E, Y = [], []
    for sd in range(20):
        g = np.random.default_rng(sd); tr, te = G["day"](g, 300), G["day"](g, 20000); Y.append(te[1]); E.append((G["LinearRegression"]().fit(*G["drop_extreme"](*tr)).predict(te[0]) - te[1]) ** 2)
    lo, hi = np.quantile(Y[0], [.025, .975]); sh = np.mean([e[(y < np.quantile(y, .025)) | (y > np.quantile(y, .975))].sum() / e.sum() for y, e in zip(Y, E)])
    fig, A = axes(4.05, 2, l=.05, r=.95, b=.78, width_ratios=[2.1, 1]); a, b = A; v = Y[0]; bins = np.r_[np.linspace(-6, lo, 12), np.linspace(lo, hi, 27)[1:], np.linspace(hi, 6, 12)[1:]]; h, _ = np.histogram(v, bins); d = np.diff(bins); mid = bins[:-1] + d / 2; a.bar(mid, h / d, d * .92, color=[HOT if m < lo or m > hi else GRID for m in mid]); a.set_yticks([]); a.grid(False); a.set_xlim(-6, 6); a.set_xticks([-5, 0, 5], ["−5", "0", "5"]); a.set_xlabel("시험 정답(가상 수익률)")
    top = (h / d).max(); T(a, 0, top * .45, "남긴 95%", INK, 12); badge(a, 0, top * .62, 1); T(a, -4.2, top * .3, "버린 2.5%", HOT, 11); T(a, 4.2, top * .3, "버린 2.5%", HOT, 11); badge(a, 4.2, top * .44, 2); a.set_ylim(0, top * 1.05)
    for i, (t, q) in enumerate((("종목 수", .05), ("오차 제곱", sh))): b.bar(i, 1 - q, .6, color=GRID); b.bar(i, q, .6, bottom=1 - q, color=HOT); T(b, i, 1 - q / 2 if q > .2 else 1.055, f"{q:.0%}", "white" if q > .2 else HOT, 13)
    b.set_xticks([0, 1], ["종목 수", "오차 제곱"], fontsize=11); b.set_yticks([]); b.grid(False); b.set_ylim(0, 1.12); b.set_xlim(-.55, 1.55); print("오차 몫", round(sh, 3))
    head(fig, "양 끝 5%가 오차의 절반을 넘게 만들어요", "왼쪽은 시험 정답의 분포, 오른쪽은 양 끝이 차지하는 몫", CODE); out(fig, n)

@reg("p-openap-1")
def f(n):
    fig, a = blank(3.6); R4 = ((452, "앞선 연구가 다시 계산한 신호"), (240, "사고파는 주기만 다른 것을 합치면"), (118, "원래 논문에서 뚜렷했던 것"), (117, "그중 다시 나온 것"))
    for i, (v, t) in enumerate(R4): y = 2.55 - i * .6; badge(a, .32, y, i + 1); T(a, .55, y, t, INK, 11.5, 0, "left"); a.add_patch(Rectangle((3.65, y - .19), v / 452 * 3.1, .38, fc=HOT if i > 1 else GRID)); T(a, 3.75 + v / 452 * 3.1, y, f"{v}개", HOT if i > 1 else SUB, 13, ha="left")
    head(fig, "'절반이 재현 안 된다'는 분모의 문제였어요", "앞선 연구의 신호 452개를 원래 논문과 하나씩 맞춰 본 결과", "Open Source Cross-Sectional Asset Pricing 논문의 숫자로 새로 그린 그림"); out(fig, n)

@reg("p-openap-2")
def f(n):
    G, _ = run("08"); g = np.random.default_rng(3); m = G["true_mean"]; x, y = (G["t_value"](g.normal(m, 1, (G["MONTHS"], G["SIGNALS"]))) for _ in "ab"); real = m > 0; on = x > 1.96
    fig, a = axes(4.3, l=.1, r=.96, b=.68); a.scatter(x[~on], y[~on], s=9, color=GRID, zorder=2); a.scatter(x[on & ~real], y[on & ~real], s=52, color=MUTE, ec="white", lw=1, zorder=3); a.scatter(x[on & real], y[on & real], s=60, color=HOT, ec="white", lw=1, zorder=4)
    a.axvline(1.96, color=INK, lw=1.3, ls=(0, (4, 3))); a.axhline(0, color=MUTE, lw=1); a.set_xlim(-3.2, 5.6); a.set_ylim(-3.4, 6.2); a.set_xticks([0, 1.96, 4], ["0", "1.96", "4"]); a.set_yticks([0, 2, 4], ["0", "2", "4"]); a.set_xlabel("처음 자료의 t값"); a.set_ylabel("새 자료의 t값"); a.grid(False)
    badge(a, 1.96, 5.7, 1); T(a, 2.2, 5.7, "여기부터 '발견'", INK, 11, ha="left"); badge(a, 4.35, 4.75, 2); T(a, 4.55, 4.75, "진짜 신호", HOT, 11.5, ha="left"); badge(a, 3.35, -2.6, 3); T(a, 3.55, -2.6, "우연히 넘은 신호", SUB, 11.5, ha="left")
    head(fig, "우연히 넘은 신호는 새 자료에서 0으로 돌아가요", "점 하나가 신호 하나, 신호 1,000개 중 50개만 진짜", CODE); out(fig, n)

@reg("p-memory-1")
def f(n):
    fig, a = blank(3.3); y, c = 1.3, 4.7; a.add_patch(Rectangle((.4, y - .3), c - .4, .6, fc=GRID)); a.add_patch(Rectangle((c, y - .3), 2.4, .6, fc=PINK)); a.plot([c, c], [y - .62, y + .85], color=INK, lw=1.6); T(a, c, y + 1.0, "학습 마감일", INK, 12)
    T(a, (.4 + c) / 2, y, "AI가 이미 읽은 기간", INK, 12.5); T(a, c + 1.2, y, "처음 보는 기간", HOT, 12.5); arr(a, (.4, y - .45), (7.25, y - .45), MUTE); T(a, 7.2, y - .62, "시간", SUB, 10, 0, "right")
    badge(a, 1.05, y + .52, 1); T(a, 1.28, y + .52, "답지를 보고 푼 시험", SUB, 11.5, ha="left"); badge(a, 5.05, y + .52, 2); T(a, 5.28, y + .52, "진짜 시험", HOT, 11.5, ha="left")
    head(fig, "채점은 학습 마감일 뒤에서만 믿을 수 있어요", "언어모형이 글을 배운 기간과 시험 기간", IDEA); out(fig, n)

@reg("p-memory-2")
def f(n):
    N, F, B = ["성장률(GDP)", "물가", "실업률", "10년 금리"], [96.27, 98.02, 99.26, 98.52], [40.0, 47.06, 52.94, 29.41]                 # 표 1
    fig, a = axes(3.8, l=.18, r=.95, b=.35); a.set_xlim(0, 108); a.set_ylim(3.55, -1.0); a.set_yticks(range(4), N, fontsize=12); a.set_xticks([]); a.grid(False)
    for i in range(4): a.plot([B[i], F[i]], [i, i], color=GRID, lw=6, zorder=1, solid_capstyle="round"); a.plot(F[i], i, "o", ms=13, color=MUTE, mec="white", mew=1.4); a.plot(B[i], i, "o", ms=13, color=HOT, mec="white", mew=1.4); T(a, F[i] + 2.2, i, f"{F[i]:.0f}%", SUB, 11.5, ha="left"); T(a, B[i] - 2.4, i, f"{B[i]:.0f}%", HOT, 12.5, ha="right")
    badge(a, 86.5, -.62, 1); T(a, 90, -.62, "마감일 앞", SUB, 11.5, ha="left"); badge(a, 33, -.62, 2); T(a, 36.5, -.62, "마감일 뒤", HOT, 11.5, ha="left")
    head(fig, "마감일을 지나자 맞힌 비율이 뚝 떨어졌어요", "정해 둔 선보다 높은지 낮은지를 맞힌 비율", "The Memorization Problem 논문 표 1의 숫자로 새로 그린 그림"); out(fig, n)

@reg("p-stockmixer-1")
def f(n):
    fig, a = blank(3.95); y0 = 1.65
    for i, (x, t, s) in enumerate(((.3, "지표 섞기", "한 종목 안에서"), (2.75, "시간 섞기", "앞의 날 → 뒤의 날만"), (5.25, "종목 섞기", "시장 대표를 거쳐서"))): badge(a, x + .12, 2.92, i + 1); T(a, x + .36, 2.92, t, INK, 12.5, ha="left"); T(a, x + .36, 2.64, s, SUB, 10.2, 0, "left")
    L = ("시가", "고가", "저가", "종가")
    for i, t in enumerate(L): cell(a, .72, 2.15 - i * .42, t, .72, .36, fs=10.5); arr(a, (1.1, 2.15 - i * .42), (1.62, 1.52), HOT if i == 3 else MUTE)
    a.add_patch(plt.Circle((1.82, 1.52), .19, fc=HOT, zorder=3)); T(a, 1.82, 1.02, "섞은 값", SUB, 10, 0)
    for i in range(5): cell(a, 3.0 + i * .42, 1.2, ("1", "2", "3", "…", "16")[i], .36, .36, fs=10.5, fc=HOT if i == 4 else "white", c="white" if i == 4 else INK, ec=HOT if i == 4 else MUTE)
    for i in range(4): arr(a, (3.0 + i * .42, 1.4), (4.68, 1.4), HOT, lw=1.5, rad=-.55, s=0)
    T(a, 3.84, .82, "지난 16일", SUB, 10, 0)
    for i in range(4):
        y = 2.2 - i * .42; node(a, 5.55, y, "", r=.13); node(a, 7.15, y, "", r=.13)
        for j in range(2): line(a, (5.55, y), (6.35, 1.85 - j * .6), GRID, 1.6); line(a, (7.15, y), (6.35, 1.85 - j * .6), GRID, 1.6)
    for j in range(2): node(a, 6.35, 1.85 - j * .6, "", 1, r=.17)
    T(a, 5.55, .62, "종목", SUB, 10, 0); T(a, 6.35, .82, "시장 대표", HOT, 10.2); T(a, 7.15, .62, "종목", SUB, 10, 0)
    for x in (2.35, 4.98): a.plot([x, x], [.55, 3.0], color=GRID, lw=1)
    head(fig, "세 방향으로 한 번씩, 차례로 섞어요", "StockMixer가 자료를 섞는 순서", IDEA); out(fig, n)

@reg("p-stockmixer-2")
def f(n):
    v = np.array([float(x) for x in re.findall(r"0\.\d{3}", run("10")[1])]).reshape(3, 3); assert v.shape == (3, 3); fig, a = axes(4.0, l=.06, r=.77, b=.65); k = [0, 1, 2]
    for j, (t, c, ls, lw) in enumerate((("직선", INK, (0, (4, 3)), 1.8), ("작은 나무", HOT, "-", 2.8), ("큰 나무", MUTE, "-", 2.6))): a.plot(k, v[:, j], color=c, ls=ls, lw=lw, marker="o", ms=8, mec="white", mew=1.2); T(a, 2.08, v[2, j], f"{t} {v[2, j]:.3f}", SUB if j == 2 else c, 11.5, ha="left", clip_on=False)
    T(a, 0, v[0, 2] - .011, f"{v[0, 2]:.3f}", SUB, 11); T(a, 0, v[0, 1] + .012, f"{v[0, 1]:.3f}", HOT, 11); a.set_xlim(-.18, 2.05); a.set_ylim(.012, .148); a.set_yticks([]); a.grid(False); a.spines["bottom"].set_visible(True); a.set_xticks(k, ["1,000개", "5,000개", "50,000개"], fontsize=11); a.set_xlabel("배운 자료 수")
    badge(a, .16, v[0, 2] - .001, 1); badge(a, 1.86, v[1, 2] + (v[2, 2] - v[1, 2]) * .86, 2); badge(a, 1.25, v[1, 0] + (v[2, 0] - v[1, 0]) * .25, 3); print(v)
    head(fig, "큰 모형은 자료가 많아져야 힘을 써요", "예측과 실제의 상관, 높을수록 좋아요", CODE); out(fig, n)

@reg("p-doubleadapt-1")
def f(n):
    fig, a = blank(3.9); u = .29; badge(a, .32, 2.95, 1); T(a, .55, 2.95, "전부 다시 배우기", INK, 12.5, ha="left"); badge(a, 4.32, 2.95, 2); T(a, 4.55, 2.95, "이어서 배우기", INK, 12.5, ha="left")
    for i in range(4):
        y = 2.45 - i * .5; T(a, .3, y, f"{i + 1}번째", SUB, 10.5, 0, "left"); a.add_patch(Rectangle((.95, y - .15), u * (6 + i), .3, fc=GRID)); a.add_patch(Rectangle((.95 + u * (5 + i), y - .15), u, .3, fc=MUTE))
        x = 4.5 + i * .68; a.add_patch(Rectangle((x, y - .15), u * 1.4, .3, fc=HOT))
        if i < 3: arr(a, (x + u * 1.4 + .02, y - .02), (x + .68 + u * .7, y - .34), HOT, lw=1.6, s=0, rad=-.35)
    a.add_patch(Rectangle((.95, .42), .2, .16, fc=GRID)); T(a, 1.22, .5, "옛 자료", SUB, 10, 0, "left"); a.add_patch(Rectangle((1.95, .42), .2, .16, fc=MUTE)); T(a, 2.22, .5, "새 자료", SUB, 10, 0, "left")
    badge(a, 6.12, 2.5, 3); T(a, 6.32, 2.5, "물려받을 때", HOT, 11, ha="left"); T(a, 6.32, 2.26, "자료와 출발점을", SUB, 10, 0, "left"); T(a, 6.32, 2.04, "함께 맞춰요", SUB, 10, 0, "left"); a.plot([3.98, 3.98], [.42, 3.0], color=GRID, lw=1)
    head(fig, "새 자료만 보고, 앞 모형을 물려받아요", "막대 길이는 한 번 배울 때 보는 자료의 양", IDEA); out(fig, n)

@reg("p-doubleadapt-2")
def f(n):
    G, _ = run("11"); ms = np.arange(12, 36); V = {k: [] for k in G["WAYS"]}
    for sd in range(20):
        g = np.random.default_rng(sd); D_ = [G["month"](g, t, 1) for t in range(36)]
        for k, w in G["WAYS"].items(): V[k].append([G["roc_auc_score"](D_[t][1], G["LogisticRegression"]().fit(np.vstack([p[0] for p in D_[slice(*w(t))]]), np.concatenate([p[1] for p in D_[slice(*w(t))]])).predict_proba(D_[t][0])[:, 1]) for t in ms])
    fig, a = axes(4.0, l=.08, r=.8, b=.66); S = dict(zip(V, ((MUTE, 2.2, "-"), (INK, 2, (0, (4, 3))), (HOT, 2.8, "-"), (PINK, 2, "-")))); sm = lambda v: np.convolve(np.pad(np.mean(v, 0), 1, mode="edge"), np.ones(3) / 3, "valid")
    for k in ("지난달만", "처음 1년만", "지금까지 전부", "최근 6달"):
        v = sm(V[k]); c, lw, ls = S[k]; a.plot(ms + 1, v, color=c, lw=lw, ls=ls); T(a, 36.5, v[-1] + dict(zip(V, (0, 0, .011, -.013)))[k], k, {MUTE: SUB, PINK: "#b9808a"}.get(c, c), 11, ha="left", clip_on=False)
    for i, k in enumerate(("처음 1년만", "지금까지 전부", "최근 6달")): badge(a, 31, sm(V[k])[18] + (-.0 if i < 2 else .022), i + 1)
    a.set_xlim(13, 36); a.set_ylim(.53, .83); a.set_yticks([.6, .7, .8], ["0.6", "0.7", "0.8"]); a.set_xticks([13, 24, 36], ["13달째", "24달째", "36달째"])
    head(fig, "세상이 바뀌면 옛 자료가 발목을 잡아요", "다음 달을 맞힌 AUC, 가상 자료를 20번 바꿔 평균", CODE); out(fig, n)

@reg("p-tsprank-1")
def f(n):
    from itertools import permutations
    fig, a = blank(3.95); P = {"가": (.75, 2.45), "나": (2.65, 2.45), "다": (.75, .95), "라": (2.65, .95)}; W = {("가", "나"): 1, ("나", "라"): 4, ("라", "가"): 3, ("가", "다"): 5, ("다", "라"): 1, ("나", "다"): 2}
    best = max(permutations(P), key=lambda o: sum(W.get(p, 0) for p in zip(o, o[1:]))); on = set(zip(best, best[1:])); tot = sum(W[p] for p in on)
    for (p, q), w in W.items():
        (x, y), (u, v) = P[p], P[q]; d = np.hypot(u - x, v - y); sx, sy = (u - x) / d * .29, (v - y) / d * .29; h = (p, q) in on; arr(a, (x + sx, y + sy), (u - sx, v - sy), HOT if h else MUTE, lw=2.4 if h else 1.2, s=0); t = .5 if {p, q} not in ({"가", "라"}, {"나", "다"}) else .3
        T(a, x + (u - x) * t, y + (v - y) * t, str(w), HOT if h else SUB, 12, bbox=dict(boxstyle="circle,pad=.18", fc="white", ec="none"), zorder=4)
    for k, (x, y) in P.items(): node(a, x, y, k, r=.25, fs=13)
    badge(a, .3, 3.0, 1); T(a, .53, 3.0, "둘씩 견준 점수", INK, 12, ha="left"); badge(a, 3.95, 3.0, 2); T(a, 4.18, 3.0, "점수 합이 가장 큰 길", INK, 12, ha="left")
    for i, k in enumerate(best):
        x = 4.35 + i * .92; node(a, x, 1.95, k, 1, r=.25, fs=13); T(a, x, 1.5, f"{i + 1}등", SUB, 10.5, 0)
        if i < 3: arr(a, (x + .28, 1.95), (x + .64, 1.95), HOT, lw=2.2, s=0); T(a, x + .46, 2.2, str(W[(k, best[i + 1])]), HOT, 12)
    T(a, 5.73, .95, " + ".join(str(W[p]) for p in zip(best, best[1:])) + f" = {tot}", HOT, 16); print(best, tot)
    head(fig, "모두를 한 번씩 지나는 가장 좋은 길이 순서예요", "화살표의 숫자는 '이 다음에 저게 오면 좋은 정도'", IDEA); out(fig, n)

@reg("p-tsprank-2")
def f(n):
    g = np.random.default_rng(4); fig, a = axes(4.1, l=.09, r=.86, b=.66); X, Y = [], []
    for mood, c in zip((-1.35, -.45, .45, 1.35), (INK, MUTE, PINK, HOT)):          # 코드의 month와 같은 식, 달의 경기만 고르게 벌려 놓음
        x = g.normal(size=(45, 2)); x[:, 0] += mood; y = .5 * x[:, 0] + .3 * x[:, 1] - mood + g.normal(size=45) * .55; X.append(x[:, 0]); Y.append(y); a.scatter(x[:, 0], y, s=30, color=c, ec="white", lw=.7, zorder=3); q = np.array([mood - 1.5, mood + 1.5]); a.plot(q, .5 * q - mood, color=c, lw=3, zorder=4)
    b, k = np.polyfit(np.concatenate(X), np.concatenate(Y), 1); q = np.array([-4.4, 4.4]); a.plot(q, b * q + k, color=INK, lw=1.6, ls=(0, (4, 3)), zorder=5); T(a, 4.55, b * 4.4 + k, "모두 모은 선", INK, 11, ha="left", clip_on=False); print("모은 기울기", round(b, 3))
    a.set_xlim(-4.6, 4.5); a.set_ylim(-3.2, 4.3); a.set_xticks([]); a.set_yticks([]); a.set_xlabel("지표"); a.set_ylabel("위험"); a.grid(False); badge(a, -1.6, 3.75, 1); T(a, -1.3, 3.75, "한 달 안에서는 올라가요", INK, 11, ha="left"); badge(a, 4.15, b * 4.1 + k, 2)
    head(fig, "한 달 안에서 봐야 관계가 보여요", "색 하나가 한 달, 점 하나가 회사", "코드의 가상 자료와 같은 식으로 그린 그림 · 교육용"); out(fig, n)

if __name__ == "__main__":
    os.makedirs(f"{R}/site/papers/img", exist_ok=True)
    for n in sys.argv[1:] or D: D[n](n)
