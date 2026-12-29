"""'논문 읽기' 그림. 논문 그림을 옮기지 않고 표의 숫자나 우리 실험으로 새로 그린다.
실행: FONT_DIR=<Pretendard otf 폴더> python kdata/figs_papers.py  → site/papers/img/"""
import contextlib, io, re, sys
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
    code = re.findall(r"```python\n(.*?)```", open(f"{R}/text/papers/03-ncdenow.md", encoding="utf-8").read(), re.S)[0]; s = io.StringIO()
    with contextlib.redirect_stdout(s): exec(code, {})
    v = [float(x) for x in re.findall(r"\d\.\d{3}", s.getvalue())]; base, one, raw = v[0], v[1::2], v[2::2]; assert len(v) == 7, v
    fig, a = axes(3.9, l=.06, r=.72, b=.65); k = [1, 2, 3]; a.set_xlim(.75, 3.12); a.set_ylim(.18, .45); a.set_yticks([]); a.grid(False); a.spines["bottom"].set_visible(True); a.set_xticks(k, [f"{i}개월치" for i in k], fontsize=11)
    a.axhline(base, color=INK, lw=1.3, ls=(0, (4, 3))); a.plot(k, raw, "o-", color=MUTE, lw=2, ms=8, mec="white"); a.plot(k, one, "o-", color=HOT, lw=2.8, ms=10, mec="white", mew=1.4)
    for i in range(3): T(a, k[i], raw[i] + .017, f"{raw[i]:.3f}", SUB, 10.5); T(a, k[i], one[i] - .018, f"{one[i]:.3f}", HOT, 11.5)
    for y, t, c in ((base, f"평균으로 찍기 {base:.3f}", INK), (raw[2], "지표 33개 그대로", SUB), (one[2], "흐름 하나", HOT)): T(a, 3.2, y, t, c, 11.5, ha="left", clip_on=False)
    badge(a, .86, one[0], 1); badge(a, .86, raw[0], 2)
    head(fig, "흐름 하나로 줄이면 더 일찍, 더 잘 맞혀요", "이번 분기 지표를 본 달수별 오차(RMSE), 낮을수록 좋아요", "위 코드의 결과 · 교육용 가상 데이터"); out(fig, n)

if __name__ == "__main__":
    os.makedirs(f"{R}/site/papers/img", exist_ok=True)
    for n in sys.argv[1:] or D: D[n](n)
