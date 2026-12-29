"""필기 대비 두 번째 그림(절마다 한 장, 26장). 실행: FONT_DIR=<Pretendard otf 폴더> python kdata/figs_exam2.py [이름 …]  → site/exam/img/*-2.png
그림 속 값은 여기서 직접 계산한다."""
import random, sys
from figs_exam_cs import *
D = {}
def reg(n):
    def d(f): D[n] = lambda: (f(n), None); return f
    return d
def T(a, x, y, t, c=INK, fs=11.5, b=1, ha="center", **k): tx(a, x, y, t, c, fs, b, ha, **k)
def row(a, x, y, V, w=.42, hot=(), dim=(), **k):
    for i, v in enumerate(V): cell(a, x + i * w, y, v, w - .02, .42, fc=HOT if i in hot else ("#f6f3f4" if i in dim else "white"), ec=HOT if i in hot else MUTE, c="white" if i in hot else ("#c4bdbf" if i in dim else INK), **k)

@reg("x-bigo-2")
def f(n):
    fig, a = blank(4.2)
    for x, k, t, s in ((.1, 1, "반복 하나", "자료만큼"), (2.45, 2, "반복 안에 반복", "자료 × 자료"), (5.2, 3, "절반씩 줄이기", "몇 번 나누나")): cap(a, x, 3.25, k, t, s)
    for i in range(8): a.add_patch(Rectangle((.2 + i * .23, 2.3), .2, .2, fc=SOFT, ec="white"))
    for i in range(8):
        for j in range(8): a.add_patch(Rectangle((2.6 + i * .23, .9 + j * .23), .2, .2, fc=HOT, ec="white"))
    m, y, k = 8, 2.3, 0
    while m >= 1: a.add_patch(Rectangle((5.35, y), m * .23 - .03, .2, fc=SOFT if m == 8 else "#c0717f", ec="white")); m //= 2; y -= .42; k += 1
    T(a, 1.1, .5, "8번", SUB, 13); T(a, 3.5, .5, "64번", HOT, 13); T(a, 6.25, .5, f"{k - 1}번", INK, 13); head(fig, "칸을 세면 일의 횟수가 보여요", "자료가 8개일 때 하는 일의 수", IDEA); out(fig, n)

@reg("x-recur-2")
def f(n):
    fig, a = blank(4.6); v = 1; X = 1.7
    for i, k in enumerate((3, 2, 1, 0)):
        y = 3.3 - i * .82; box(a, X + i * .55, y, 1.35, .46, f"fact({k})", k == 0, 12.5)
        if i < 3: arr(a, (X + i * .55 + .1, y - .23), (X + (i + 1) * .55 - .2, y - .59), INK, s=0)
    for k in range(4):
        v = v * k if k else 1; y = 3.3 - (3 - k) * .82; T(a, 5.35, y, f"{k} × {v // k} = {v}" if k else "1 (바로 답해요)", HOT if k == 3 else INK, 13)
        if k: arr(a, (5.35, y - .62), (5.35, y - .2), HOT, lw=1.8, s=0)
    badge(a, .72, 3.3, 1); T(a, .3, 2.5, "내려가며\n기다려요", SUB, 10.3, 0, "left", linespacing=1.4); badge(a, 2.45, .84, 2); badge(a, 6.7, 3.3, 3); T(a, 6.2, 2.05, "올라오며\n곱해요", SUB, 10.3, 0, "left", linespacing=1.4)
    head(fig, "내려가며 기다리고, 올라오며 답해요", "fact(3)을 부르면 일어나는 일", IDEA); out(fig, n)

@reg("x-sort-2")
def f(n):
    A = [5, 2, 9, 1, 7, 3]; p = A[-1]; L, R = [x for x in A[:-1] if x < p], [x for x in A[:-1] if x >= p]; fig, a = blank(4.8)
    cap(a, .1, 3.75, 1, "퀵: 기준값으로 갈라요", "맨 끝의 3이 기준값(피벗)"); row(a, .55, 2.85, A, hot=(5,)); arr(a, (1.6, 2.58), (1.6, 2.02), INK, s=0)
    row(a, .35, 1.72, L); cell(a, 1.45, 1.72, p, .42, .42, fc=HOT, ec=HOT, c="white"); row(a, 2.05, 1.72, R); T(a, .56, 1.3, "작은 것", SUB, 10, 0); T(a, 2.47, 1.3, "큰 것", SUB, 10, 0); T(a, 1.45, 1.3, "제자리", HOT, 10)
    l, r = [2, 5, 9], [1, 3, 7]; cap(a, 4.0, 3.75, 2, "병합: 맨 앞끼리 견줘요", "작은 쪽을 하나씩 꺼내요"); row(a, 4.4, 2.85, l, hot=(0,)); row(a, 6.1, 2.85, r, hot=(0,)); arr(a, (5.6, 2.58), (5.6, 2.02), INK, s=0); row(a, 4.55, 1.72, sorted(l + r), hot=(0,)); T(a, 4.55, 1.3, "1이 먼저", HOT, 10)
    a.plot([3.75, 3.75], [1.0, 3.9], color=GRID, lw=1.2); T(a, .15, .62, "퀵은 나눌 때, 병합은 합칠 때 일을 해요.", INK, 11.5, 1, "left"); head(fig, "일을 하는 때가 서로 달라요", "두 정렬이 한 번에 하는 일", IDEA); out(fig, n)

@reg("x-stack-2")
def f(n):
    fig, a = blank(4.2); cap(a, .1, 3.15, 1, "스택: 위로 넣고 위로 빼요", "나중에 넣은 C가 먼저"); cap(a, 4.0, 3.15, 2, "큐: 뒤로 넣고 앞으로 빼요", "먼저 넣은 A가 먼저")
    a.plot([1.1, 1.1, 2.3, 2.3], [2.2, .5, .5, 2.2], color=INK, lw=1.6)
    for i, c in enumerate("ABC"): cell(a, 1.7, .78 + i * .48, c, 1.05, .42, fc=HOT if c == "C" else "white", ec=HOT if c == "C" else MUTE, c="white" if c == "C" else INK, fs=13)
    arr(a, (2.0, 1.98), (2.75, 2.35), HOT, lw=2, s=0, rad=-.3); T(a, 2.95, 2.3, "빼기", HOT, 11)
    a.plot([4.7, 6.7], [1.7, 1.7], color=INK, lw=1.6); a.plot([4.7, 6.7], [1.1, 1.1], color=INK, lw=1.6)
    for i, c in enumerate("ABC"): cell(a, 5.1 + i * .6, 1.4, c, .52, .46, fc=HOT if c == "A" else "white", ec=HOT if c == "A" else MUTE, c="white" if c == "A" else INK, fs=13)
    arr(a, (4.65, 1.4), (4.1, 1.4), HOT, lw=2, s=0); T(a, 4.35, 1.72, "빼기", HOT, 11); arr(a, (7.3, 1.4), (6.75, 1.4), INK, lw=2, s=0); T(a, 7.05, 1.72, "넣기", INK, 11); head(fig, "꺼내는 쪽이 다르면 순서가 뒤집혀요", "A, B, C를 차례로 넣었을 때", IDEA); out(fig, n)

@reg("x-heap-2")
def f(n):
    P = [(1.1, 2.62), (.58, 1.92), (1.62, 1.92), (.3, 1.22), (.86, 1.22), (1.4, 1.22)]; S = [[90, 50, 70, 20, 40, 30], [30, 50, 70, 20, 40], [70, 50, 30, 20, 40]]
    h = S[1][:]; k = max((1, 2), key=lambda k: h[k]); h[0], h[k] = h[k], h[0]; assert h == S[2]; fig, a = blank(4.2)
    for q, (h, t, on) in enumerate(zip(S, ("맨 위 90을 빼요", "맨 끝 30을 위로", "더 큰 70과 바꿔요"), (0, 0, 2))):
        x0 = .1 + q * 2.5; cap(a, x0 + .05, 3.1, q + 1, t)
        for j in range(1, len(h)): g = P[(j - 1) // 2]; w = q == 2 and j == 2; line(a, (x0 + P[j][0], P[j][1] - .2), (x0 + g[0], g[1] - .2), HOT if w else MUTE, 2.6 if w else 1.4)
        for j, v in enumerate(h): node(a, x0 + P[j][0], P[j][1] - .2, v, j == on, .23, 11)
    T(a, .3, .5, "50이 아니라 70과 바꿔야 부모가 자식보다 커요.", SUB, 11, 0, "left"); head(fig, "뺄 때는 맨 끝을 올리고 내려보내요", "최대 힙에서 가장 큰 값을 꺼내는 장면", IDEA); out(fig, n)

@reg("x-hash-2")
def f(n):
    random.seed(5); K = random.sample(range(10, 99), 12); fig, a = blank(4.3)
    for x0, k, m, t in ((.1, 1, 12, "칸 12개: 적재율 1"), (4.0, 2, 3, "칸 3개: 적재율 4")):
        C = [[] for _ in range(m)]
        for v in K: C[v % m].append(v)
        L = max(map(len, C)); cap(a, x0, 3.25, k, t, f"가장 긴 줄 {L}"); w = 3.3 / m if m > 3 else .55
        for j, c in enumerate(C):
            x = x0 + .3 + j * w; a.add_patch(Rectangle((x - w * .42, .5), w * .84, .12, fc=INK, ec="none"))
            for i, _ in enumerate(c): a.add_patch(Rectangle((x - w * .42, .68 + i * .27), w * .84, .23, fc=HOT if len(c) == L else SOFT, ec="white"))
    print([v % 12 for v in K]); head(fig, "칸이 모자라면 줄이 길어져요", "키 12개를 나눠 담은 모습 · 막대가 높을수록 오래 찾아요", IDEA); out(fig, n)

@reg("x-graph-2")
def f(n):
    N = {"A": "BC", "B": "A", "C": "AD", "D": "C"}; P = {"A": (.75, 2.45), "B": (.35, 1.45), "C": (1.45, 1.75), "D": (1.45, .85)}; fig, a = blank(4.0)
    for u in N:
        for v in N[u]: line(a, P[u], P[v])
    for u, (x, y) in P.items(): node(a, x, y, u)
    cap(a, 2.25, 3.15, 1, "인접 행렬", "이어지면 1"); cap(a, 5.1, 3.15, 2, "인접 리스트", "이웃만 적어요")
    for j, u in enumerate(N):
        T(a, 2.95 + j * .45, 2.4, u, SUB); T(a, 2.5, 1.98 - j * .45, u, SUB)
        for i, v in enumerate(N): on = v in N[u]; cell(a, 2.95 + i * .45, 1.98 - j * .45, int(on), .43, .43, fc=HOT if on else "white", c="white" if on else MUTE)
        T(a, 5.35, 2.1 - j * .5, u, SUB)
        for i, v in enumerate(N[u]): arr(a, (5.5 + i * .7, 2.1 - j * .5), (5.78 + i * .7, 2.1 - j * .5), MUTE, s=0); cell(a, 6.0 + i * .7, 2.1 - j * .5, v, .4, .38, fc=BG, ec=HOT, c=HOT)
    head(fig, "같은 그래프를 두 가지로 적어요", "행렬은 빈칸(0)까지 모두 자리를 차지해요", IDEA); out(fig, n)

@reg("x-mst-2")
def f(n):
    seen, pk = {"S"}, []
    while len(seen) < 6: u, v, w = min(((u, v, w) for u, v, w in E if (u in seen) != (v in seen)), key=lambda e: e[2]); pk.append((u, v, w)); seen |= {u, v}
    fig, a = blank(4.75); net(a, {(u, v) for u, v, _ in pk}, .1, 1); seen = {"S"}; T(a, 6.05, 3.7, "붙인 순서", INK, 12, 1, "left")
    for i, (u, v, w) in enumerate(pk): u, v = (u, v) if u in seen else (v, u); seen.add(v); badge(a, 6.15, 3.3 - i * .42, i + 1); T(a, 6.38, 3.3 - i * .42, f"{u} → {v} ({w})", HOT, 11.5, 1, "left")
    T(a, 6.05, 1.05, f"합계 {sum(w for *_, w in pk)}", INK, 13, 1, "left"); head(fig, "프림은 한 덩어리를 넓혀 가요", "S에서 시작해, 덩어리 밖으로 나가는 가장 싼 선을 붙여요", "교육용 가상 지점"); out(fig, n); print(pk)

@reg("x-short-2")
def f(n):
    fig, a = blank(4.4); Pq = {"S": (.7, 2.0), "B": (1.9, 1.0), "A": (3.0, 2.0)}
    for x0, k, t, s in ((0, 1, "A를 먼저 확정해요", "가장 가까운 A(2)를 확정했어요"), (3.9, 2, "뒤늦게 더 짧은 길", "5 − 4 = 1인데 못 고쳐요")):
        cap(a, x0 + .1, 3.4, k, t, s)
        for u, v, w in (("S", "A", 2), ("S", "B", 5), ("B", "A", -4)):
            hot = k == 2 and "B" in (u, v) or k == 1 and u + v == "SA"; p, q = Pq[u], Pq[v]; d = np.array(q) - p; d = d / np.hypot(*d) * .25; arr(a, (x0 + p[0] + d[0], p[1] + d[1]), (x0 + q[0] - d[0], q[1] - d[1]), HOT if hot else MUTE, lw=2.6 if hot else 1.4, s=0); T(a, x0 + (p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + (.2 if v == "A" and u == "S" else 0), str(w).replace("-", "−"), HOT if hot else SUB, 12.5, bbox=WB, zorder=5)
        for u, (x, y) in Pq.items(): node(a, x0 + x, y, u, u == ("A" if k == 1 else "B"), .25, 12.5)
    T(a, .2, .4, "답은 1인데 다익스트라는 2라고 해요.", HOT, 11.5, 1, "left"); head(fig, "음수 길이 있으면 너무 일찍 확정해 버려요", "S에서 A까지 가는 길 · B에서 A로 가는 선이 −4", IDEA); out(fig, n)

@reg("x-dp-2")
def f(n):
    fig, a = blank(4.7); cnt = {}
    def go(k, x, y, w, seen):
        rep = k in cnt; cnt[k] = cnt.get(k, 0) + 1
        for c, dx in ((k - 1, -w), (k - 2, w)):
            if k > 1: line(a, (x, y), (x + dx, y - .72))
        if k > 1: go(k - 1, x - w, y - .72, w * .52, 0); go(k - 2, x + w, y - .72, w * .52, 0)
        a.add_patch(plt.Circle((x, y), .2, fc="#e3b9c0" if rep else "white", ec=HOT if rep else INK, lw=1.3, zorder=3)); T(a, x, y, k, HOT if rep else INK, 11.5, zorder=4)
    go(5, 3.85, 3.55, 1.7, 0); badge(a, 3.4, 3.55, 1); T(a, 5.75, 3.55, "붉은 동그라미는\n이미 푼 문제", HOT, 11, 1, "left", linespacing=1.4); badge(a, 5.55, 3.55, 2); T(a, .1, 3.3, f"동그라미 {sum(cnt.values())}개", INK, 11.5, 1, "left"); T(a, .1, 3.02, f"서로 다른 문제는 {len(cnt)}개", SUB, 10.5, 0, "left")
    head(fig, "같은 문제를 자꾸 다시 풀어요", "피보나치 5번째 수를 재귀로 구할 때 · 숫자는 몇 번째 수인지", IDEA); out(fig, n); print(cnt)

@reg("n-layer-2")
def f(n):
    fig, a = blank(4.4)
    for x0, k, t, s in ((.1, 1, "요청: 모두에게 물어요", "10.0.0.7 쓰는 분 누구세요?"), (4.0, 2, "응답: 나에게만 답해요", "저예요. 제 MAC 주소는 …")):
        cap(a, x0, 3.4, k, t, s); box(a, x0 + .55, 1.55, .9, .5, "내 PC", 1); 
        for j, (y, nm) in enumerate(((2.5, "10.0.0.5"), (1.55, "10.0.0.7"), (.6, "10.0.0.9"))):
            me = j == 1; box(a, x0 + 2.75, y, 1.15, .46, nm, 0, 11, ec=HOT if me else MUTE, fc=BG if me and k == 2 else "white")
            if k == 1: arr(a, (x0 + 1.02, 1.55 + (y - 1.55) * .2), (x0 + 2.15, y), HOT, lw=1.8, s=0)
            elif me: arr(a, (x0 + 2.15, y), (x0 + 1.02, y), HOT, lw=2.4, s=0)
    head(fig, "ARP는 크게 묻고 조용히 답해요", "IP 주소는 아는데 MAC 주소를 모를 때", IDEA); out(fig, n)

@reg("n-addr-2")
def f(n):
    fig, a = blank(4.6)
    for y, t, p in ((3.2, "PC 1", "192.168.0.11 : 5001"), (2.1, "PC 2", "192.168.0.12 : 5001")): box(a, .95, y, 1.7, .56, t, 0, 12, p); arr(a, (1.82, y), (3.05, 2.75), HOT, lw=1.8, s=0)
    box(a, 3.75, 2.65, 1.3, .8, "공유기", 1, 13, "주소를 바꿔요"); arr(a, (4.42, 2.65), (5.75, 2.65), HOT, lw=1.8, s=0); box(a, 6.6, 2.65, 1.6, .56, "인터넷 서버", 0, 12); T(a, 5.08, 2.95, "203.0.113.9", INK, 10.3); badge(a, 2.45, 3.3, 1); badge(a, 5.08, 3.25, 2)
    badge(a, .3, 1.6, 3); T(a, .5, 1.6, "공유기가 적어 두는 표", INK, 11.5, 1, "left")
    for j, (p, q) in enumerate((("안쪽 주소", "바깥 주소"), ("192.168.0.11 : 5001", "203.0.113.9 : 40001"), ("192.168.0.12 : 5001", "203.0.113.9 : 40002"))):
        for x, v in ((1.45, p), (4.0, q)): cell(a, x, 1.3 - j * .32, v, 2.55, .32, fc=BG if j == 0 else "white", c=HOT if j == 0 else INK, fs=10.3, fw="bold" if j == 0 else "normal")
    T(a, 5.5, .98, "답이 오면\n표를 보고 되돌려요", SUB, 10.3, 0, "left", linespacing=1.4); head(fig, "주소 하나를 여럿이 나눠 써요", "사설 IP를 쓰는 PC 두 대가 바깥으로 나갈 때(NAT)", IDEA); out(fig, n)

@reg("n-tcp-2")
def f(n):
    ev = {8: 1, 12: 2}; c, s, L = 1, 16, []
    for t in range(1, 17):
        L.append(c); e = ev.get(t)
        if e: s = c // 2; c = s if e == 1 else 1
        elif c < s: c = min(c * 2, s)
        else: c += 1
    fig, a = plt.subplots(figsize=(7.6, 4.3)); fig.subplots_adjust(left=.09, right=.97, top=.77, bottom=.15); a.plot(range(1, 17), L, "o-", color=HOT, lw=2.4, ms=6); a.set_xlabel("몇 번째 바퀴"); a.set_ylabel("한 번에 보내는 양"); a.set_ylim(0, 24); a.set_xticks(range(1, 17)); a.set_xlim(.5, 16.6)
    for x, y, k, t, h in ((1.0, 12.5, 1, "2배씩", "left"), (4.6, 20.6, 2, "1씩", "left"), (8.6, 19.5, 3, "중복 ACK: 절반", "left"), (12.5, 13, 4, "시간 초과: 1로", "left")): badge(a, x, y, k); a.text(x + .4, y, t, va="center", fontweight="bold", fontsize=11.5)
    head(fig, "늘리다가 막히면 줄여요", "TCP가 보내는 양(혼잡 윈도우)의 변화", IDEA); out(fig, n); print(L)

@reg("n-dns-2")
def f(n):
    fig, a = blank(3.4); S = [("DNS", "주소 찾기", "이름을 IP로"), ("TCP", "연결하기", "세 번 인사"), ("TLS", "잠그기", "인증서와 열쇠"), ("HTTP", "주고받기", "요청과 응답"), ("화면", "그리기", "HTML 해석")]
    for i, (t, u, s) in enumerate(S):
        x = .8 + i * 1.5; box(a, x, 1.6, 1.2, .72, t, i in (0, 3), 14, u); badge(a, x, 2.2, i + 1); T(a, x, 1.02, s, SUB, 10.5, 0)
        if i < 4: arr(a, (x + .62, 1.6), (x + .88, 1.6), INK, lw=1.8, s=0)
    head(fig, "이름을 치고 화면이 나올 때까지 다섯 걸음", "https 주소를 열 때의 순서", IDEA); out(fig, n)

@reg("d-sql-2")
def f(n):
    fig, a = blank(4.5); br = ["시청", "해운대", "둔산"]; ln = {"시청": 3, "해운대": 2, "둔산": 0}
    def tab(x, y, H, R, hot=()):
        for j, r in enumerate([H] + R):
            for i, v in enumerate(r): cell(a, x + i * .95, y - j * .36, v, .95, .36, fc=BG if j == 0 else (HOT if j - 1 in hot else "white"), c=HOT if j == 0 else ("white" if j - 1 in hot else INK), fs=10.8)
    T(a, 1.15, 3.35, "지점과 대출 건수", INK, 11.5); tab(.7, 2.95, ["지점", "대출"], [[b, f"{ln[b]}건"] for b in br])
    for y, k, t, R, hot in ((3.35, 1, "JOIN: 짝이 있는 것만", [[b, ln[b]] for b in br if ln[b]], ()), (1.75, 2, "LEFT JOIN: 지점은 모두", [[b, ln[b]] for b in br], (2,))): cap(a, 3.6, y, k, t); tab(4.3, y - .4, ["지점명", "건수"], R, hot); arr(a, (2.3, 2.3), (3.6, y - .75), MUTE, lw=1.8, s=0)
    T(a, 5.95, .62, "0건인 지점도 남아요", HOT, 10.5, 1, "left"); T(a, .25, .75, "건수는 COUNT(l.대출번호)로 세요", SUB, 10.5, 0, "left"); head(fig, "짝이 없는 줄을 남기느냐가 달라요", "대출이 없는 둔산 지점이 어떻게 되는지 보세요", "교육용 가상 자료"); out(fig, n)

@reg("d-norm-2")
def f(n):
    fig, a = blank(4.5); H = ["고객번호", "상품코드", "상품명", "고객등급"]; R = [["101", "L1", "전세대출", "골드"], ["101", "D2", "정기예금", "골드→VIP"], ["102", "L1", "전세대출", "실버"], ["104", "?", "", "골드"]]
    for j, r in enumerate([H] + R):
        y = 3.3 - j * .46
        for i, v in enumerate(r): bad = (j, i) in ((1, 3), (2, 3), (4, 1)) or j == 3; cell(a, .7 + i * 1.12, y, v, 1.12, .46, fc="#f3e3e6" if j == 0 else (BG if bad else "white"), c=HOT if j == 0 or bad else INK, fs=11, ls="--" if j == 4 else "-")
    for y, k, t, s in ((2.95, 1, "갱신 이상", "한 줄만 고쳐서\n등급이 둘이 됐어요"), (2.05, 2, "삭제 이상", "이 줄을 지우면 102의\n등급까지 사라져요"), (1.15, 3, "삽입 이상", "상담한 상품이 없어서\n못 넣어요")): badge(a, 5.1, y + .1, k); T(a, 5.3, y + .1, t, HOT, 12, 1, "left"); T(a, 5.3, y - .27, s, SUB, 9.8, 0, "left", linespacing=1.35)
    T(a, .15, .72, "고객 등급을 상담 표에 함께 적어서 생긴 일이에요.", INK, 11.3, 1, "left"); head(fig, "같은 말을 여러 번 적으면 세 가지가 꼬여요", "상담 기록에 고객 등급까지 담은 표", "교육용 가상 자료"); out(fig, n)

@reg("d-tx-2")
def f(n):
    fig, a = blank(4.4); X = 5.1; arr(a, (1.2, .75), (7.4, .75), MUTE, s=0); T(a, 1.25, .5, "시간", SUB, 10, 0)
    for y, t, x1, x2, on in ((2.7, "T1", 1.4, 3.9, 0), (1.65, "T2", 2.4, X, 1)): T(a, .6, y, t, INK, 13); a.add_patch(FancyBboxPatch((x1, y - .2), x2 - x1, .4, boxstyle="round,pad=0,rounding_size=.05", fc="#e3b9c0" if on else SOFT, ec="white")); T(a, (x1 + x2) / 2, y, "아직 하던 중" if on else "값을 고쳐요", INK, 11)
    T(a, 4.0, 2.7, "COMMIT", INK, 11, 1, "left"); a.plot([X, X], [.75, 3.2], color=INK, lw=2, ls="--"); T(a, X, 3.32, "장애", INK, 12)
    box(a, 6.4, 2.7, 1.9, .62, "Redo: 다시 하기", 0, 12, "새 값을 적어요"); box(a, 6.4, 1.65, 1.9, .62, "Undo: 되돌리기", 1, 12, "옛 값으로 돌려요"); badge(a, .25, 2.7, 1); badge(a, .25, 1.65, 2); head(fig, "커밋했으면 Redo, 못 했으면 Undo", "장애가 난 뒤 로그를 보고 되살리는 방법", IDEA); out(fig, n)

@reg("s-crypto-2")
def f(n):
    fig, a = blank(4.7)
    for y, k, t, s, k1, k2, w, on in ((3.65, 1, "숨기기", "받는 사람만 열 수 있어요", "받는 사람의\n공개키", "받는 사람의\n개인키", ("잠가요", "열어요"), 1), (1.85, 2, "서명하기", "누가 보냈는지 확인해요", "보낸 사람의\n개인키", "보낸 사람의\n공개키", ("서명해요", "확인해요"), 1)):
        cap(a, .1, y, k, t); T(a, 1.55, y, s, SUB, 10.5, 0, "left"); q = y - .82; box(a, .8, q, 1.1, .5, "보낸 사람", 0, 11); box(a, 6.75, q, 1.1, .5, "받는 사람", 0, 11)
        for x, m, v in ((2.5, k1, w[0]), (5.05, k2, w[1])): h = "개인키" in m; a.add_patch(FancyBboxPatch((x - .62, q - .33), 1.24, .66, boxstyle="round,pad=0,rounding_size=.07", fc=HOT if h else BG, ec=HOT, lw=1.3)); T(a, x, q, m, "white" if h else HOT, 11, linespacing=1.35); T(a, x, q - .5, v, INK, 10.5)
        for p, r in ((1.38, 1.85), (3.15, 4.4), (5.7, 6.17)): arr(a, (p, q), (r, q), INK, lw=1.8, s=0)
    head(fig, "진한 칸(개인키)은 주인만 가져요", "무엇을 하느냐에 따라 쓰는 열쇠가 반대예요", IDEA); out(fig, n)

@reg("s-attack-2")
def f(n):
    fig, a = blank(4.6); cap(a, .1, 3.55, 1, "보통 연결", "ACK가 와서 자리를 비워요"); cap(a, 4.0, 3.55, 2, "SYN 플러딩", "ACK가 안 와서 자리가 꽉 차요")
    for x0, L in ((.1, (("SYN", 1), ("SYN+ACK", -1), ("ACK", 1))), (4.0, (("SYN", 1), ("SYN", 1), ("SYN", 1)))):
        for x, t in ((.55, "손님" if x0 < 1 else "공격자"), (2.45, "서버")): box(a, x0 + x, 2.8, .95, .36, t, 0, 11); a.plot([x0 + x] * 2, [.95, 2.6], color=MUTE, lw=1.2, zorder=1)
        for i, (t, d) in enumerate(L): y = 2.3 - i * .5; p = (x0 + .57, y); q = (x0 + 2.43, y - .12); arr(a, p if d > 0 else (q[0], y), q if d > 0 else (p[0], y - .12), HOT if x0 > 1 else INK, lw=1.8, s=0); T(a, x0 + 1.5, y + .1, t, HOT if x0 > 1 else INK, 10.8, bbox=WB, zorder=5)
        for j in range(5): on = x0 > 1; a.add_patch(Rectangle((x0 + 1.55 + j * .3, .52), .26, .26, fc=HOT if on else "white", ec=HOT if on else MUTE, lw=1.1))
        T(a, x0 + 1.4, .65, "기다리는 자리", SUB, 10, 0, "right")
    head(fig, "마지막 인사를 안 하고 자리만 차지해요", "TCP 연결의 빈틈을 노린 공격", IDEA); out(fig, n)

@reg("e-dev-2")
def f(n):
    fig, a = blank(4.6); cap(a, .1, 3.55, 1, "폭포수: 한 번에 차례로", "끝에 가서야 결과를 봐요"); cap(a, 4.0, 3.55, 2, "애자일: 짧게 되풀이", "바퀴마다 결과를 보여 줘요")
    for i, t in enumerate(("분석", "설계", "구현", "시험")): box(a, .75 + i * .72, 2.65 - i * .55, .8, .38, t, i == 3, 11.5); i < 3 and arr(a, (.75 + i * .72 + .42, 2.65 - i * .55), (.75 + (i + 1) * .72, 2.65 - (i + 1) * .55 + .2), INK, s=0, rad=-.4)
    for i in range(3):
        x = 4.55 + i * 1.12; t = np.linspace(2.2, -3.6, 60); a.plot(x + .4 * np.cos(t), 1.95 + .4 * np.sin(t), color=HOT, lw=2.2); arr(a, (x + .4 * np.cos(-3.4), 1.95 + .4 * np.sin(-3.4)), (x + .4 * np.cos(-3.75), 1.95 + .4 * np.sin(-3.75)), HOT, lw=2.2, s=0); T(a, x, 1.95, f"{i + 1}바퀴", INK, 10.5); arr(a, (x, 1.5), (x, 1.15), INK, s=0); cell(a, x, .92, "결과", .72, .36, fc=HOT, ec=HOT, c="white", fs=10.8)
    a.plot([3.8, 3.8], [.6, 3.7], color=GRID, lw=1.2); head(fig, "결과를 언제 볼 수 있느냐가 달라요", "붉은 칸이 손에 쥐는 결과", IDEA); out(fig, n)

@reg("e-design-2")
def f(n):
    fig, a = blank(4.5)
    for x0, k, t, s, good in ((.1, 1, "나쁜 설계", "안은 흩어지고 밖은 얽혔어요", 0), (4.0, 2, "좋은 설계", "안은 뭉치고 밖은 한 줄이에요", 1)):
        cap(a, x0, 3.45, k, t, s); O = np.array([[.35, 1.9], [.95, 1.9], [.35, 1.2], [.95, 1.2]]); M = [O + (x0 + .1, 0), O + (x0 + 2.0, 0)]
        for m, nm in zip(M, ("모듈 A", "모듈 B")): a.add_patch(FancyBboxPatch((m[0][0] - .32, .85), 1.25, 1.4, boxstyle="round,pad=0,rounding_size=.08", fc="#faf7f8", ec=INK, lw=1.3, zorder=0)); T(a, m[0][0] + .3, .62, nm, INK, 11)
        I = [(0, 1), (0, 2), (1, 3), (2, 3), (0, 3), (1, 2)] if good else [(0, 1)]; X = [(1, 0)] if good else [(1, 0), (1, 2), (3, 0), (3, 2)]
        for m in M:
            for i, j in I: line(a, m[i], m[j], INK, 1.6)
        for i, j in X: line(a, M[0][i], M[1][j], HOT, 1.8)
        for m in M:
            for p in m: a.add_patch(plt.Circle(p, .12, fc="white", ec=INK, lw=1.3, zorder=3))
    T(a, .2, .22, " ", fs=5); T(a, 7.4, .3, "검은 선이 응집도, 붉은 선이 결합도", HOT, 11, 1, "right"); head(fig, "안은 뭉치고, 밖은 적게 얽혀야 해요", "동그라미는 함수, 선은 서로 기대는 관계", IDEA); out(fig, n)

@reg("o-sched-2")
def f(n):
    hold, most, fr = {"P1": 4, "P2": 2, "P3": 1}, {"P1": 9, "P2": 4, "P3": 6}, 3; fig, a = blank(4.2); left = set(hold); i = 0; y = 3.05
    while True:
        T(a, .45, y, f"{fr}개", HOT, 14)
        for j in range(10): a.add_patch(Rectangle((.95 + j * .28, y - .14), .25, .28, fc=HOT if j < fr else "#f1ecee", ec="white"))
        if not left: T(a, 4.1, y, "모두 끝났어요 → 안전", HOT, 12, 1, "left"); break
        p = min(q for q in left if most[q] - hold[q] <= fr); badge(a, 4.15, y, i + 1); T(a, 4.38, y + .1, f"{p}에 {most[p] - hold[p]}개를 빌려줘 끝내요", INK, 12, 1, "left"); T(a, 4.38, y - .16, f"쥐고 있던 {hold[p]}개가 돌아와요", SUB, 10.3, 0, "left"); fr += hold[p]; left.remove(p); arr(a, (.45, y - .18), (.45, y - .55), MUTE, s=0); y -= .75; i += 1
    assert fr == 10; head(fig, "끝낼 수 있는 것부터 끝내면 자원이 늘어요", "남은 자원 3개로 시작 · 붉은 칸이 지금 남은 자원", IDEA); out(fig, n)

@reg("o-mem-2")
def f(n):
    ad, sz, PT = 3217, 1000, {0: 5, 1: 2, 2: 6, 3: 8}; p, o = divmod(ad, sz); fig, a = blank(4.5); T(a, 1.05, 3.55, "논리 주소", SUB, 11); cell(a, .7, 3.12, p, .7, .5, fc=HOT, ec=HOT, c="white", fs=15); cell(a, 1.45, 3.12, o, .8, .5, fs=15); badge(a, .2, 3.12, 1); T(a, .7, 2.72, "페이지", HOT, 10.3); T(a, 1.45, 2.72, "위치", SUB, 10.3)
    T(a, 3.75, 3.55, "페이지 표", SUB, 11); badge(a, 2.75, 3.55, 2)
    for j, (k, v) in enumerate(PT.items()):
        for x, q in ((3.35, k), (4.15, v)): cell(a, x, 3.12 - j * .42, q, .8, .42, fc=BG if k == p else "white", ec=HOT if k == p else MUTE, c=HOT if k == p else INK, fs=13)
    arr(a, (.7, 2.55), (2.92, 3.12 - 3 * .42), HOT, lw=2, s=0, rad=.25); T(a, 6.2, 3.55, "물리 주소", SUB, 11); badge(a, 5.2, 3.12, 3); cell(a, 5.85, 3.12, PT[p], .7, .5, fc=HOT, ec=HOT, c="white", fs=15); cell(a, 6.6, 3.12, o, .8, .5, fs=15); arr(a, (4.58, 3.12 - 3 * .42), (5.85, 2.84), HOT, lw=2, s=0, rad=.25)
    T(a, .2, 1.05, f"{ad} = {p} × {sz} + {o}   →   {PT[p]} × {sz} + {o} = {PT[p] * sz + o}", INK, 12.5, 1, "left"); T(a, .2, .7, "위치는 그대로 두고 앞부분만 바꿔요.", SUB, 10.8, 0, "left"); head(fig, "페이지 번호만 진짜 자리로 바꿔요", "페이지 하나가 1,000칸이라고 할 때", IDEA); out(fig, n)

@reg("p-lang-2")
def f(n):
    fig, a = blank(3.9)
    for y, t, k in ((2.75, "a", 1), (1.95, "b", 1), (.85, "c", 2)): cell(a, 1.0, y, t, .7, .5, fs=15); q = (3.6, 2.35) if k == 1 else (3.6, .85); arr(a, (1.38, y), (2.72, q[1]), HOT if k == 1 else INK, lw=2, s=0)
    box(a, 3.6, 2.35, 1.7, .56, "\"bank\"", 0, 14, ec=HOT, fc=BG); box(a, 3.6, .85, 1.7, .56, "\"bank\"", 0, 14); T(a, 1.95, 1.05, "new", SUB, 11)
    badge(a, 4.95, 2.6, 1); T(a, 5.15, 2.6, "a == b  →  true", INK, 12.5, 1, "left"); T(a, 5.15, 2.3, "같은 곳을 봐요", SUB, 10.5, 0, "left"); badge(a, 4.95, 1.75, 2); T(a, 5.15, 1.75, "a == c  →  false", INK, 12.5, 1, "left"); T(a, 5.15, 1.45, "글자는 같지만 다른 곳", SUB, 10.5, 0, "left"); badge(a, 4.95, .9, 3); T(a, 5.15, .9, "a.equals(c)  →  true", HOT, 12.5, 1, "left"); T(a, 5.15, .6, "글자만 비교해요", SUB, 10.5, 0, "left")
    head(fig, "==는 같은 곳인지, equals는 같은 글자인지", "자바에서 문자열 세 개를 만들었을 때", IDEA); out(fig, n)

@reg("a-arch-2")
def f(n):
    fig, a = blank(4.4)
    for x0, k, t, s, G in ((.1, 1, "RAID 0", "나눠 써요 · 고장 0개", [["1", "3", "5"], ["2", "4", "6"]]), (2.35, 2, "RAID 1", "복사해요 · 고장 1개", [["1", "2", "3"], ["1", "2", "3"]]), (4.6, 3, "RAID 5", "패리티를 흩어요 · 고장 1개", [["1", "3", "P"], ["2", "P", "5"], ["P", "4", "6"]])):
        cap(a, x0, 3.5, k, t, s)
        for i, g in enumerate(G):
            x = x0 + .5 + i * .85; a.add_patch(FancyBboxPatch((x - .36, .72), .72, 1.95, boxstyle="round,pad=0,rounding_size=.1", fc="#faf7f8", ec=INK, lw=1.3, zorder=0))
            for j, v in enumerate(g): h = v == "P" or t == "RAID 1" and i == 1; cell(a, x, 2.33 - j * .6, "패리티" if v == "P" else v, .6, .5, fc=HOT if h else "white", ec=HOT if h else MUTE, c="white" if h else INK, fs=10 if v == "P" else 13)
    T(a, .2, .42, "숫자는 자료 조각, 붉은 칸은 고장에 대비한 몫이에요.", SUB, 10.8, 0, "left"); head(fig, "붉은 칸만큼 덜 쓰고, 대신 고장을 견뎌요", "자료를 디스크에 나눠 담는 세 방법", IDEA); out(fig, n)

@reg("i-ai-2")
def f(n):
    TP, FP, FN, TN = 40, 20, 10, 130; fig, a = blank(4.7)
    for x0, k, t, hot, s, v in ((.75, 1, "정밀도: 가로로 봐요", ((0, 0), (0, 1)), "이상이라고 한 것 중 진짜", TP / (TP + FP)), (4.6, 2, "재현율: 세로로 봐요", ((0, 0), (1, 0)), "진짜 이상 중 찾은 것", TP / (TP + FN))):
        cap(a, x0 - .6, 3.8, k, t, s); T(a, x0 + .75, 3.0, "실제 이상", SUB, 10); T(a, x0 + 1.95, 3.0, "실제 정상", SUB, 10)
        for j, r in enumerate(((TP, FP), (FN, TN))):
            T(a, x0 - .28, 2.5 - j * .72, ("이상\n예측", "정상\n예측")[j], SUB, 10, 0, linespacing=1.3)
            for i, q in enumerate(r): h = (j, i) in hot; m = (j, i) == (0, 0); cell(a, x0 + .75 + i * 1.2, 2.5 - j * .72, q, 1.18, .7, fc=HOT if m else (BG if h else "white"), ec=HOT if h else MUTE, c="white" if m else (HOT if h else MUTE), fs=16)
        o = FP if k == 1 else FN; T(a, x0 + 1.35, 1.0, f"{TP} ÷ ({TP} + {o}) = {v:.1%}", HOT, 13)
    head(fig, "분자는 같고, 나누는 쪽이 달라요", "이상 거래 200건 중 맞힌 40건을 무엇으로 나눌까", "교육용 가상 숫자"); out(fig, n)

if __name__ == "__main__":
    for n in sys.argv[1:] or D: D[n]()
