"""필기 대비 1권(알고리즘·자료구조) 그림. 실행: FONT_DIR=<Pretendard otf 폴더> python kdata/figs_exam.py [이름 …]  → site/exam/img/
그림 속 값은 여기서 직접 계산한다."""
import math, os, sys
from collections import deque
from figstyle import *
from figstyle import OUT as _O
from matplotlib.patches import FancyBboxPatch, Rectangle
F, BG, IDEA = {}, "#fbeef0", "설명용으로 만든 그림"
os.makedirs(os.path.join(_O, "../../exam/img"), exist_ok=True)
def reg(n):
    def d(f): F[n] = f; return f
    return d
def out(fig, n): save(fig, f"../../exam/img/{n}.png")
def blank(h, W=7.6): fig, a = plt.subplots(figsize=(W, h)); fig.subplots_adjust(0, 0, 1, 1); a.set_xlim(0, W); a.set_ylim(0, h); a.axis("off"); a.set_aspect("equal"); return fig, a
def cell(a, x, y, t, w=.42, h=.42, fc="white", ec=MUTE, c=INK, fs=11, fw="bold", ls="-"): a.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc=fc, ec=ec, lw=1.1, ls=ls)); a.text(x, y, t, ha="center", va="center", color=c, fontsize=fs, fontweight=fw)
def node(a, x, y, t, on=0, r=.21, fs=11.5): a.add_patch(plt.Circle((x, y), r, fc=HOT if on else "white", ec=HOT if on else INK, lw=1.4, zorder=3)); a.text(x, y, t, ha="center", va="center", color="white" if on else INK, fontsize=fs, fontweight="bold", zorder=4)
def line(a, p, q, c=MUTE, lw=1.4, ls="-"): a.plot([p[0], q[0]], [p[1], q[1]], color=c, lw=lw, ls=ls, zorder=1, solid_capstyle="round")
def arr(a, p, q, c=INK, ls="-", lw=1.4, s=3, rad=0): a.annotate("", q, p, arrowprops=dict(arrowstyle="-|>", color=c, lw=lw, ls=ls, shrinkA=s, shrinkB=s, connectionstyle=f"arc3,rad={rad}"))
def cap(a, x, y, n, t, s=None, c=INK): badge(a, x + .14, y, n); a.text(x + .36, y, t, va="center", fontweight="bold", fontsize=12, color=c); s and a.text(x + .36, y - .27, s, va="center", fontsize=10, color=SUB)

@reg("x-bigo-1")
def bigo():
    f = [("O(log n)", lambda n: math.log2(n)), ("O(n)", lambda n: n), ("O(n log n)", lambda n: n * math.log2(n)), ("O(n²)", lambda n: n * n)]; R = [g(10000) / g(1000) for _, g in f]
    fig, a = plt.subplots(figsize=(7.6, 3.7)); fig.subplots_adjust(left=.2, right=.94, top=.76, bottom=.1); a.barh(range(4), R, color=[SOFT, SOFT, SOFT, HOT], height=.56); a.set_yticks(range(4), [n for n, _ in f], fontsize=12); a.invert_yaxis(); a.set_xticks([]); a.grid(False); a.set_xlim(0, 120)
    for i, r in enumerate(R): a.text(r + 1.5, i, f"{r:.1f}배" if r % 1 > .05 else f"{r:.0f}배", va="center", fontweight="bold", color=HOT if i == 3 else SUB, fontsize=12)
    for n, i, x in ((1, 0, 15), (2, 1, 22.5), (3, 3, 115)): badge(a, x, i, n)
    head(fig, "자료가 10배 늘면 일은 이만큼 늘어요", "자료를 1,000개에서 10,000개로 늘렸을 때 늘어난 배수", IDEA); out(fig, "x-bigo-1")

@reg("x-recur-1")
def bs():
    A = [3, 7, 11, 15, 18, 22, 26, 29, 33, 38, 41, 47, 52, 58, 64]; lo, hi, i = 0, 14, 0; fig, a = blank(4.75)
    while lo <= hi:
        m = (lo + hi) // 2; y = 3.42 - i * .88; badge(a, .25, y, i + 1)
        for j, v in enumerate(A): live = lo <= j <= hi; cell(a, .8 + j * .455, y, v, .41, .44, fc=HOT if j == m else ("white" if live else "#f6f3f4"), ec=HOT if j == m else (INK if live else "#e4dfe0"), c="white" if j == m else (INK if live else "#c4bdbf"), fs=10.5)
        s = "찾았어요" if A[m] == 41 else (f"{A[m]} < 41 → 왼쪽을 버려요" if A[m] < 41 else f"{A[m]} > 41 → 오른쪽을 버려요"); a.text(.8 + m * .455, y - .37, s, ha="center", va="center", fontsize=10.2, color=HOT, fontweight="bold")
        if A[m] == 41: break
        lo, hi = (m + 1, hi) if A[m] < 41 else (lo, m - 1); i += 1
    head(fig, "15개에서 네 번 만에 찾았어요", "정렬된 숫자에서 41 찾기 · 빨간 칸이 지금 보는 가운데 값", IDEA); out(fig, "x-recur-1")

@reg("x-sort-1")
def sort():
    fig, a = blank(5.0); W = 3.2
    for x0, n, t, s in ((.15, 1, "병합 정렬: 늘 반으로", "세 번 나누면 끝나요"), (4.05, 2, "퀵 정렬의 최악: 하나씩만", "일곱 번 나눠야 끝나요")): cap(a, x0, 3.98, n, t, s, HOT if n == 2 else INK)
    for d in range(4):
        k = 2 ** d
        for j in range(k): w = W / k; a.add_patch(FancyBboxPatch((.2 + j * w + .025, 3.05 - d * .38), w - .05, .27, boxstyle="round,pad=0,rounding_size=.04", fc=SOFT, ec="white")); a.text(.2 + j * w + w / 2, 3.185 - d * .38, 8 // k, ha="center", va="center", fontsize=9.8, color=INK)
    for d in range(8):
        n = 8 - d; w = W / 8; a.add_patch(FancyBboxPatch((4.1 + .025, 3.05 - d * .38), w * n - .05, .27, boxstyle="round,pad=0,rounding_size=.04", fc="#e3b9c0", ec="white")); a.text(4.1 + w * n / 2, 3.185 - d * .38, n, ha="center", va="center", fontsize=9.8, color=INK)
        if d: a.add_patch(FancyBboxPatch((4.1 + w * n + .025, 3.05 - d * .38), w - .05, .27, boxstyle="round,pad=0,rounding_size=.04", fc=HOT, ec="white"))
    a.text(.2, 1.42, "층이 적어서 빨라요", fontsize=11, fontweight="bold", va="center"); badge(a, 1.98, 1.42, 3); a.text(.2, 1.12, "나누기 3번 × 한 층에 약 n번\n→ n log n", fontsize=10.2, color=SUB, va="top", linespacing=1.6)
    a.text(5.78, .78, "하나(피벗)만\n떨어져 나가요", fontsize=10.2, color=HOT, va="center", linespacing=1.5)
    head(fig, "한쪽으로 쏠리면 나누는 횟수가 늘어나요", "막대의 숫자는 그 조각에 든 자료의 개수 · 자료 8개", IDEA); out(fig, "x-sort-1")

T, POS = {"A": ("B", "C"), "B": ("D", "E"), "C": (None, "F")}, {"A": (1.1, 2.55), "B": (.62, 1.85), "C": (1.58, 1.85), "D": (.32, 1.15), "E": (.92, 1.15), "F": (1.88, 1.15)}
@reg("x-stack-1")
def trav():
    def walk(n, h):
        if n is None: return ""
        l, r = T.get(n, (None, None)); L, R = walk(l, h), walk(r, h); return [n + L + R, L + n + R, L + R + n][h]
    fig, a = blank(4.35)
    for h, (t, s) in enumerate((("전위", "루트를 맨 먼저"), ("중위", "루트를 가운데"), ("후위", "루트를 맨 나중"))):
        x0 = .1 + h * 2.5; o = walk("A", h); cap(a, x0 + .12, 3.42, h + 1, f"{t}: {s}")
        for p, ks in T.items():
            for k in ks:
                if k: line(a, (x0 + POS[p][0], POS[p][1]), (x0 + POS[k][0], POS[k][1]))
        for n, (x, y) in POS.items(): node(a, x0 + x, y, n, n == "A"); a.text(x0 + x + .27, y + .19, o.index(n) + 1, fontsize=11, fontweight="bold", color=HOT, ha="center", va="center", zorder=5)
        a.text(x0 + 1.1, .58, " ".join(o), ha="center", va="center", fontsize=13, fontweight="bold")
    head(fig, "이름은 루트를 읽는 때를 말해요", "빨간 숫자가 읽는 순서 · 왼쪽 가지는 늘 오른쪽보다 먼저예요", IDEA); out(fig, "x-stack-1")

@reg("x-heap-1")
def heap():
    P = [(1.1, 2.62), (.58, 1.92), (1.62, 1.92), (.3, 1.22), (.86, 1.22), (1.4, 1.22)]; S = [[70, 50, 30, 20, 40, 90]]; i = 5; at = [5]
    while i and S[-1][(i - 1) // 2] < S[-1][i]: h = S[-1][:]; p = (i - 1) // 2; h[p], h[i] = h[i], h[p]; S.append(h); i = p; at.append(i)
    fig, a = blank(4.35)
    for k, (h, t) in enumerate(zip(S, ("맨 끝에 넣어요", "30과 바꿔요", "70과 바꿔요"))):
        x0 = .1 + k * 2.5; cap(a, x0 + .12, 3.42, k + 1, t)
        for j in range(1, 6): q = P[(j - 1) // 2]; hot = k and j == at[k - 1]; line(a, (x0 + P[j][0], P[j][1]), (x0 + q[0], q[1]), HOT if hot else MUTE, 2.6 if hot else 1.4)
        for j, v in enumerate(h): node(a, x0 + P[j][0], P[j][1], v, j == at[k], .23, 11)
        for j, v in enumerate(h): cell(a, x0 + .22 + j * .345, .5, v, .345, .32, fc=BG if j == at[k] else "white", c=HOT if j == at[k] else SUB, fs=9.8)
    a.text(.3, .84, "배열로 담은 모습", fontsize=9.5, color=SUB, va="center"); head(fig, "새 값은 부모보다 크면 위로 올라가요", "최대 힙에 90을 넣는 장면 · 아래 칸은 배열에 담긴 순서", IDEA); out(fig, "x-heap-1"); assert S[-1] == [90, 50, 70, 20, 40, 30], S

@reg("x-hash-1")
def hsh():
    m, K = 7, [15, 22, 8, 10, 5]; ch = [[] for _ in range(m)]; tb = [None] * m
    for k in K:
        ch[k % m].append(k); i = 0
        while tb[(k + i) % m] is not None: i += 1
        tb[(k + i) % m] = k
    fig, a = blank(4.75); cap(a, .1, 3.8, 1, "체이닝", "같은 칸에 이어 붙여요"); cap(a, 4.05, 3.8, 2, "선형 탐사", "옆의 빈칸으로 가요")
    for j in range(m):
        y = 3.16 - j * .4
        for x in (.42, 4.4): a.text(x, y, j, ha="center", va="center", fontsize=10, color=MUTE)
        cell(a, .78, y, "", .4, .36, fc="#f6f3f4")
        for q, k in enumerate(ch[j]): x = 1.42 + q * .72; arr(a, (x - (.62 if q == 0 else .46), y), (x - .24, y), MUTE, lw=1.1, s=0); cell(a, x, y, k, .44, .32, fc="white" if q == 0 else BG, ec=INK if q == 0 else HOT, c=INK if q == 0 else HOT)
        k = tb[j]; mv = k is not None and k % m != j; cell(a, 4.86, y, "" if k is None else k, .56, .36, fc=BG if mv else "white", ec=HOT if mv else (INK if k is not None else MUTE), c=HOT if mv else INK)
        if mv: a.text(5.34, y, f"원래 {k % m}번에서 밀렸어요", va="center", fontsize=10.2, color=HOT, fontweight="bold" if k == 10 else "normal")
        if k == 10: badge(a, 7.26, y, 3)
    head(fig, "같은 칸에 몰렸을 때 푸는 방법은 둘이에요", "15, 22, 8, 10, 5를 차례로 넣어요 · 자리 = 7로 나눈 나머지", IDEA); out(fig, "x-hash-1"); print(ch, tb)

G = {"S": "AB", "A": "SCD", "B": "SE", "C": "AF", "D": "A", "E": "BF", "F": "CE"}
@reg("x-graph-1")
def graph():
    P = {"S": (1.65, 3.0), "A": (.95, 2.25), "B": (2.45, 2.25), "C": (.45, 1.4), "D": (1.45, 1.4), "E": (2.55, 1.4), "F": (1.5, .62)}
    d, q = {"S": 0}, deque("S")
    while q:
        u = q.popleft()
        for v in G[u]:
            if v not in d: d[v] = d[u] + 1; q.append(v)
    o, tr = [], []
    def dfs(u):
        o.append(u)
        for v in G[u]:
            if v not in o: tr.append(u + v); dfs(v)
    dfs("S"); fig, a = blank(5.0); C = [HOT, "#c0717f", "#e9c9cf", "white"]
    for x0, n, t, s, order in ((.1, 1, "BFS: 가까운 곳부터", "색이 옅을수록 먼 겹이에요", list(d)), (3.95, 2, "DFS: 한 길로 끝까지", "굵은 선을 따라 들어가요", o)):
        cap(a, x0, 3.95, n, t, s)
        for u in G:
            for v in G[u]:
                if u < v: w = n == 2 and (u + v in tr or v + u in tr); line(a, (x0 + P[u][0], P[u][1]), (x0 + P[v][0], P[v][1]), HOT if w else MUTE, 3 if w else 1.3)
        for u, (x, y) in P.items():
            fc = C[d[u]] if n == 1 else ("white" if u != "S" else HOT); a.add_patch(plt.Circle((x0 + x, y), .23, fc=fc, ec=HOT if n == 1 or u == "S" else INK, lw=1.4, zorder=3)); a.text(x0 + x, y, u, ha="center", va="center", fontweight="bold", fontsize=11.5, color="white" if fc in (HOT, C[1]) else INK, zorder=4)
            a.text(x0 + x + (.33 if u != 'F' else .4), y + (.2 if u != 'F' else -.02), order.index(u) + 1, ha="center", va="center", fontsize=12, fontweight="bold", color=INK, zorder=5)
    badge(a, 3.78, 3.0, 3); a.text(3.78, 2.72, "숫자는\n들른 순서", ha="center", va="top", fontsize=9.8, color=SUB, linespacing=1.4); head(fig, "같은 그래프도 들르는 순서가 달라요", "S에서 시작하고, 이웃은 알파벳 순서로 봐요", "교육용 가상 계좌"); out(fig, "x-graph-1"); print(list(d), o)

E = [("S", "A", 4), ("S", "B", 2), ("A", "B", 1), ("A", "C", 5), ("B", "C", 8), ("B", "D", 10), ("C", "D", 2), ("C", "E", 6), ("D", "E", 3)]
Q = {"S": (.6, 1.85), "A": (2.0, 2.85), "B": (2.0, .85), "C": (4.0, 2.85), "D": (4.0, .85), "E": (5.4, 1.85)}
def net(a, on, dx=0, lab=None):
    for u, v, w in E:
        p, q = Q[u], Q[v]; h = (u, v) in on; line(a, (p[0] + dx, p[1]), (q[0] + dx, q[1]), HOT if h else "#cfc8ca", 4 if h else 1.4); t = .33 if (u, v) == ("B", "C") else .5; x, y = p[0] + (q[0] - p[0]) * t + dx, p[1] + (q[1] - p[1]) * t
        a.text(x, y, w, ha="center", va="center", fontsize=12, fontweight="bold", color=HOT if h else MUTE, zorder=2, bbox=dict(boxstyle="round,pad=.18", fc="white", ec="none"))
    for u, (x, y) in Q.items(): node(a, x + dx, y, u, u == "S" and lab, .25, 12.5)
@reg("x-mst-1")
def mst():
    b = {v: v for v in Q}; pick, rej = [], []
    def fd(v):
        while b[v] != v: v = b[v]
        return v
    for u, v, w in sorted(E, key=lambda e: e[2]):
        if len(pick) == 5: break
        x, y = fd(u), fd(v)
        if x != y: b[x] = y; pick.append((u, v, w))
        else: rej.append((u, v, w))
    fig, a = blank(4.75); net(a, {(u, v) for u, v, _ in pick}, .1); x = 6.2; a.text(x, 3.7, "고른 순서", fontweight="bold", va="center"); rows = sorted(pick + rej, key=lambda e: e[2]); badge(a, x - .2, 3.3, 1)
    for i, (u, v, w) in enumerate(rows): r = (u, v, w) in rej; y = 3.3 - i * .42; a.text(x + .02, y, f"{u}–{v} ({w})", va="center", fontsize=11.5, fontweight="bold", color=MUTE if r else HOT); r and (a.text(x + .78, y, "버림", va="center", fontsize=10.5, color=INK), badge(a, x - .2, y, 2)); (u, v) == ("A", "C") and badge(a, x - .2, y, 3)
    a.text(x, .72, f"합계 {sum(w for *_, w in pick)}", fontsize=13, fontweight="bold", va="center"); head(fig, "싼 선부터 고르고, 고리가 생기면 버려요", "숫자는 두 지점을 잇는 비용 · 굵은 선이 고른 선", "교육용 가상 지점"); out(fig, "x-mst-1"); print(pick, rej)

@reg("x-short-1")
def short():
    D = {v: 99 for v in Q}; D["S"] = 0; pv = {}
    for _ in Q:
        for u, v, w in E + [(v, u, w) for u, v, w in E]:
            if D[u] + w < D[v]: D[v] = D[u] + w; pv[v] = u
    tr = {(u, v) for u, v, _ in E if pv.get(v) == u or pv.get(u) == v}; fig, a = blank(4.75, 7.6); net(a, tr, .75, 1)
    for u, (x, y) in Q.items(): dx, dy = {"S": (0, -.47), "A": (0, .45), "C": (0, .45), "B": (0, -.45), "D": (0, -.45), "E": (0, -.47)}[u]; a.text(x + .75 + dx, y + dy, f"거리 {D[u]}", ha="center", va="center", fontsize=12, fontweight="bold", color=INK)
    badge(a, .75, 3.3, 1); a.text(.95, 3.3, "4가 아니라 2 + 1", va="center", fontsize=10.5, color=SUB); badge(a, 5.55, 2.95, 2); a.text(5.75, 2.95, "굵은 선만 따라가요", va="center", fontsize=10.5, color=SUB); badge(a, 6.62, 1.38, 3)
    head(fig, "바로 가는 길보다 돌아가는 길이 짧을 수 있어요", "S에서 각 지점까지 · 굵은 선이 가장 짧은 길", "교육용 가상 지점"); out(fig, "x-short-1"); print(D, tr)

@reg("x-dp-1")
def dp():
    N = 8; t = [0] + [99] * N
    for n in range(1, N + 1): t[n] = 1 + min(t[n - c] for c in (1, 4, 6) if c <= n)
    fig, a = blank(4.3); X = lambda n: .62 + n * .79; y = 1.75
    for n in range(N + 1): h = n == N; b = n == 4; cell(a, X(n), y, t[n], .72, .6, fc=HOT if h else (BG if b else "white"), ec=HOT if h or b else MUTE, c="white" if h else (HOT if b else INK), fs=15); a.text(X(n), y - .5, f"{n}원", ha="center", va="center", fontsize=10.8, color=SUB)
    for c, yy, dx in ((1, 2.42, -.2), (4, 2.8, 0), (6, 3.18, .2)): h = c == 4; k, lw = (HOT, 2.4) if h else (MUTE, 1.3); line(a, (X(N - c), y + .34), (X(N - c), yy), k, lw); line(a, (X(N - c), yy), (X(N) + dx, yy), k, lw); arr(a, (X(N) + dx, yy), (X(N) + dx, y + .3), k, lw=lw, s=0)
    for c, yy in ((1, 2.42), (4, 2.8), (6, 3.18)): a.text(X(N - c / 2) - (.0 if c > 1 else .1), yy, f"+{c}원", ha="center", va="center", fontsize=10.5, fontweight="bold", color=HOT if c == 4 else SUB, bbox=dict(boxstyle="round,pad=.15", fc="white", ec="none"))
    badge(a, .4, 2.42, 1); a.text(.6, 2.42, "작은 금액부터", va="center", fontsize=10.8, color=SUB); badge(a, 7.38, 3.18, 2); badge(a, .62, .72, 3); a.text(.84, .72, "4원(한 개)에 4원을 더하는 길이 가장 적어요 → 두 개", va="center", fontsize=11.5, fontweight="bold", color=HOT)
    head(fig, "앞에 적어 둔 답으로 8원을 바로 구해요", "1원·4원·6원짜리로 만드는 가장 적은 개수", IDEA); out(fig, "x-dp-1"); print(t)

if __name__ == "__main__":
    for n in sys.argv[1:] or F: F[n]()
