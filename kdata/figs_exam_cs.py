"""필기 대비 '전산 필기' 그림. 실행: FONT_DIR=<Pretendard otf 폴더> python kdata/figs_exam_cs.py [이름 …]  → site/exam/img/
그림 속 값은 여기서 직접 계산한다."""
import sys
import numpy as np
from figs_exam import *
C = {}
def reg(n):
    def d(f): C[n] = f; return f
    return d
def box(a, x, y, w, h, t, on=0, fs=11.5, sub=None, ec=None, fc=None):
    a.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=.07", fc=fc or (HOT if on else "white"), ec=ec or (HOT if on else INK), lw=1.3, zorder=3))
    a.text(x, y + (.12 if sub else 0), t, ha="center", va="center", fontsize=fs, fontweight="bold", color="white" if on else INK, zorder=4)
    if sub: a.text(x, y - .15, sub, ha="center", va="center", fontsize=9.6, color="white" if on else SUB, zorder=4)
def tx(a, x, y, t, c=SUB, fs=10.5, b=0, ha="left", va="center", **k): a.text(x, y, t, ha=ha, va=va, fontsize=fs, color=c, fontweight="bold" if b else "normal", **k)
WB = dict(boxstyle="round,pad=.15", fc="white", ec="none")

@reg("n-layer-1")
def layer():
    fig, a = blank(4.7); L = [("응용", []), ("전송", ["포트"]), ("네트워크", ["IP", "포트"]), ("데이터링크", ["MAC", "IP", "포트"])]; new = {"포트": "TCP 헤더", "IP": "IP 헤더", "MAC": "이더넷 헤더"}
    for i, (n, H) in enumerate(L):
        y = 3.3 - i * .82; tx(a, .15, y, n, INK, 12, 1); x = 4.35
        a.add_patch(Rectangle((x, y - .23), 1.0, .46, fc=SOFT, ec="white")); tx(a, x + .5, y, "메시지", INK, 11, 1, "center")
        for k, q in enumerate(reversed(H)): f = k == len(H) - 1; a.add_patch(Rectangle((x - (k + 1) * .98, y - .23), .98, .46, fc=HOT if f else BG, ec="white", lw=1.5)); tx(a, x - k * .98 - .49, y, new[q], "white" if f else HOT, 9.8, 1, "center")
        if i < 3: arr(a, (4.85, y - .24), (4.85, y - .58), MUTE)
    badge(a, 5.55, 3.3, 1); badge(a, 1.22, 2.48, 2); tx(a, 1.42, 2.48, "새로 붙은 것은\n빨간 칸", fs=9.6, linespacing=1.4)
    tx(a, 5.85, 2.9, "여기까지 읽는 장비", fs=10); badge(a, 5.98, 1.66, 3)
    for y, n in ((1.66, "라우터"), (.84, "L2 스위치")): box(a, 6.75, y, 1.15, .42, n)
    head(fig, "아래로 내려갈수록 봉투가 한 겹씩 늘어요", "보내는 쪽에서 메시지를 싸는 순서 · 받는 쪽은 거꾸로 벗겨요", IDEA); out(fig, "n-layer-1")

@reg("n-addr-1")
def addr():
    fig, a = blank(3.55); W, x0, s = 7.2, .2, 0; B = [(64, "A 60대", "/26"), (32, "B 28대", "/27"), (16, "C", "/28"), (144, "남은 주소 144개", "")]
    for i, (n, t, p) in enumerate(B):
        w = W * n / 256; x = x0 + W * s / 256; a.add_patch(Rectangle((x, 1.35), w, .8, fc=[HOT, "#c0717f", "#e3b9c0", "#f6f3f4"][i], ec="white", lw=2)); tx(a, x + w / 2, 1.75 + (.13 if p else 0), t, "white" if i < 2 else INK, 11 if i != 2 else 10, 1, "center"); p and tx(a, x + w / 2, 1.58, p, "white" if i < 2 else INK, 10, 0, "center")
        a.plot([x, x], [1.17, 1.33], color=MUTE, lw=1); tx(a, x, 1.03, f".{s}", INK, 10.5, 1, "center"); badge(a, x + .16, 2.37, min(i + 1, 3)) if i in (0, 1, 3) else None; s += n
    tx(a, .52, 2.37, "큰 부서부터"); tx(a, 3.72, 2.37, "자투리는 뒤에 남아요"); a.plot([7.4, 7.4], [1.17, 1.33], color=MUTE, lw=1); tx(a, 7.4, 1.03, ".255", INK, 10.5, 1, "center")
    tx(a, .2, .5, "C는 12대라 16칸이에요. 숫자는 198.51.100 뒤의 마지막 자리예요.", fs=10.5); head(fig, "주소 256개를 큰 부서부터 잘라 줘요", "198.51.100.0/24를 부서 세 곳에 나눈 모습", IDEA); out(fig, "n-addr-1")

def lanes(a, xs, names, top, bot):
    for x, n in zip(xs, names): box(a, x, top, 1.5, .42, n); a.plot([x, x], [top - .22, bot], color=MUTE, lw=1.3, zorder=1)
@reg("n-tcp-1")
def tcp():
    fig, a = blank(4.7); X = (2.0, 5.6); lanes(a, X, ("클라이언트", "서버"), 3.55, .45)
    for i, (d, t, s) in enumerate(((1, "SYN", "순서 번호 100"), (-1, "SYN + ACK", "순서 번호 300 · 다음엔 101번을 주세요"), (1, "ACK", "다음엔 301번을 주세요"))):
        y = 2.95 - i * .85; p, q = (X if d > 0 else X[::-1]); arr(a, (p, y), (q, y - .3), HOT, lw=2, s=0); tx(a, 3.8, y + .1, t, HOT, 12.5, 1, "center", bbox=WB, zorder=5); tx(a, 3.8, y - .42, s, INK, 10.5, 0, "center", bbox=WB, zorder=5); badge(a, 1.75 if d > 0 else 5.85, y, i + 1)
    for x, y, t in ((.2, .72, "연결됨"), (6.0, .72, "연결됨")): tx(a, x + .75, y, t, HOT, 11.5, 1, "center")
    head(fig, "세 번 인사하고 나서 데이터를 보내요", "ACK 번호는 '다음에 받고 싶은 번호'예요", IDEA); out(fig, "n-tcp-1")

@reg("n-dns-1")
def dns():
    fig, a = blank(4.9); P = {"PC": (.55, .75), "로컬 DNS": (.55, 2.35), "루트": (2.65, 3.1), "com": (2.85, 1.95), "example": (2.65, .75)}
    R = [("PC", "로컬 DNS"), ("로컬 DNS", "루트"), ("루트", "com"), ("com", "example")]; rec = R + [(v, u) for u, v in reversed(R)]
    it = [("PC", "로컬 DNS")] + [e for s in ("루트", "com", "example") for e in (("로컬 DNS", s), (s, "로컬 DNS"))] + [("로컬 DNS", "PC")]
    for x0, n, t, s, ed in ((.1, 1, "재귀: 대신 물어봐 줘요", "답이 왔던 길로 돌아와요", rec), (4.0, 2, "반복: 다음 곳만 알려 줘요", "로컬 DNS가 직접 돌아다녀요", it)):
        cap(a, x0, 3.93, n, t, s)
        for k, (u, v) in enumerate(ed):
            p, q = np.array(P[u]) + (x0, 0), np.array(P[v]) + (x0, 0); d = (q - p) / np.hypot(*(q - p)); o = np.array([-d[1], d[0]]) * .1; hw = lambda e: .3 if abs(d[1]) > abs(d[0]) * .9 else .56; A, B = p + d * hw(u) + o, q - d * hw(v) + o; arr(a, A, B, HOT if k < 4 and n == 1 or n == 2 and k % 2 == 1 or k == 0 else MUTE, lw=1.5, s=0); m = A + (B - A) * (.42 if n == 2 and 0 < k < 7 else .5); a.text(*m + o * .9, k + 1, ha="center", va="center", fontsize=10.5, fontweight="bold", color=INK, zorder=6, bbox=dict(boxstyle="circle,pad=.12", fc="white", ec="none"))
        for v, (x, y) in P.items(): box(a, x0 + x, y, .98, .38, v, v == "로컬 DNS", 10.5)
    badge(a, 3.86, .3, 3); tx(a, 4.06, .3, "둘 다 여덟 번이에요. 누가 뛰는지가 달라요."); head(fig, "누가 뛰어다니며 물어보느냐가 달라요", "www.example.com의 주소를 찾는 순서", IDEA); out(fig, "n-dns-1")

@reg("d-sql-1")
def sql():
    fig, a = blank(4.3); S = [("FROM · JOIN", "대출과 지점을 붙여요", 5, "줄"), ("WHERE", "신용 대출을 빼요", 3, "줄"), ("GROUP BY", "지점마다 묶어요", 2, "묶음"), ("HAVING", "두 건 이상만 남겨요", 1, "묶음"), ("SELECT", "이름, 건수, 합계", 1, "줄"), ("ORDER BY", "합계가 큰 순서로", 1, "줄")]
    for i, (n, t, k, u) in enumerate(S):
        y = 3.22 - i * .52; h = n in ("WHERE", "HAVING"); box(a, 1.35, y, 1.6, .38, n, h); tx(a, 2.4, y, t, INK, 11.5)
        for j in range(k): a.add_patch(Rectangle((4.75 + j * .36, y - .13), .3, .26, fc=HOT if h else SOFT, ec="white"))
        tx(a, 6.72, y, f"{k}{u}", HOT if h else SUB, 11.5, 1); i in (0, 2, 4) and badge(a, .32, y, i // 2 + 1)
        if i < 5: arr(a, (1.35, y - .18), (1.35, y - .35), MUTE, s=0, lw=1.1)
    head(fig, "쓰는 순서와 실행되는 순서가 달라요", "본문의 SQL 하나가 처리되는 순서 · 오른쪽은 남은 줄이나 묶음", "교육용 가상 자료"); out(fig, "d-sql-1")

@reg("d-norm-1")
def norm():
    fig, a = blank(5.35); K = ["고객번호", "상품코드", "상담일", "상품명", "고객등급", "우대율"]; X = [.75 + i * 1.22 for i in range(6)]; y = 3.35
    for i, k in enumerate(K): cell(a, X[i], y, k, 1.12, .42, fc=BG if i < 2 else "white", ec=HOT if i < 2 else INK, c=HOT if i < 2 else INK)
    def dep(s, t, yy, n, c, up=1):
        e = y + .21 * up
        for q in s: line(a, (X[q], e), (X[q], yy), c, 1.6)
        line(a, (min(X[q] for q in s), yy), (X[t], yy), c, 1.6); arr(a, (X[t], yy), (X[t], e), c, lw=1.6, s=0); return n
    dep([0, 1], 2, 3.92, 1, INK); badge(a, 2.55, 3.92, 1); tx(a, 3.35, 3.92, "둘 다 알아야 정해져요")
    X0 = X[:]; X[1] += .15; dep([1], 3, 2.9, 2, HOT, -1); X[1] = X0[1]; dep([0], 4, 2.62, 2, HOT, -1); badge(a, 1.4, 2.62, 2); X[4] += .2; dep([4], 5, 2.9, 3, HOT, -1); X[4] = X0[4]; badge(a, 6.3, 2.62, 3); tx(a, 1.62, 2.36, "기본키의 일부만 봐요", HOT, 10); tx(a, 6.48, 2.62, "건너서 정해져요", HOT, 9.8)
    arr(a, (3.8, 2.2), (3.8, 1.78), INK, lw=1.8, s=0); tx(a, 4.0, 2.0, "네 표로 나눠요", INK, 11, 1)
    for x, n, c in ((1.0, "상담", ["고객번호", "상품코드", "상담일"]), (2.9, "상품", ["상품코드", "상품명"]), (4.75, "고객", ["고객번호", "고객등급"]), (6.6, "등급", ["고객등급", "우대율"])):
        tx(a, x, 1.52, n, INK, 12, 1, "center")
        for j, k in enumerate(c): key = j == 0 or (n == "상담" and j == 1); cell(a, x, 1.18 - j * .34, k, 1.25, .34, fc=BG if key else "white", ec=MUTE, c=HOT if key else INK, fs=10.5)
    head(fig, "누가 누구를 정하는지 보고 나눠요", "화살표는 '이걸 알면 저게 정해진다' · 붉은 칸이 기본키", IDEA); out(fig, "d-norm-1")

@reg("d-tx-1")
def txn():
    fig, a = blank(4.5); b = 100; r1 = b; r2 = b; w1 = r1 + 30; w2 = r2 - 20; X = [1.75 + i * 1.62 for i in range(4)]
    for y, n in ((3.05, "T1 (+30)"), (2.05, "T2 (−20)"), (.95, "저장된 잔액")): tx(a, .1, y, n, INK, 11.5, 1); a.plot([1.15, 7.45], [y, y], color=GRID, lw=1.2, zorder=0)
    for i, (y, t, s, on) in enumerate(((3.05, f"읽기 {r1}", None, 0), (2.05, f"읽기 {r2}", None, 0), (3.05, f"쓰기 {w1}", f"{r1} + 30", 0), (2.05, f"쓰기 {w2}", f"{r2} − 20", 1))):
        box(a, X[i], y, 1.25, .52, t, on, 11.5, s); v = (b, b, w1, w2)[i]; rd = i < 2; p, q = (X[i], 1.22), (X[i], y - .27); arr(a, *((p, q) if rd else (q, p)), HOT if i == 3 else MUTE, lw=1.6, s=0); cell(a, X[i], .95, v, .9, .5, fc=BG if i == 3 else "white", ec=HOT if i == 3 else MUTE, c=HOT if i == 3 else INK, fs=14)
    badge(a, 1.0, 3.42, 1); badge(a, X[2] - .8, 3.42, 2); badge(a, X[3] - .8, 2.42, 3); arr(a, (1.2, .42), (7.4, .42), MUTE, s=0); tx(a, 1.2, .2, "시간", fs=9.8); tx(a, 7.4, .2, f"맞는 답은 {b + 30 - 20}", HOT, 11, 1, "right")
    head(fig, "T1이 더한 30이 사라졌어요", "잔액 100을 둘이 동시에 고칠 때 · 갱신 손실", "교육용 가상 자료"); out(fig, "d-tx-1")

@reg("s-crypto-1")
def crypto():
    fig, a = blank(4.75); X = (1.3, 6.3); lanes(a, X, ("브라우저", "서버"), 3.6, .35)
    for i, (y, d, t, s) in enumerate(((2.95, -1, "인증서 + 공개키", "인증 기관의 서명으로 진짜인지 확인해요"), (2.05, 0, "둘만 아는 세션 키 나누기", "공개키 기술을 써요 · 느려서 한 번만"), (1.1, 0, "세션 키로 잠근 대화", "대칭키라 빨라요 · 끝나면 버려요"))):
        c = HOT if i < 2 else INK; a.annotate("", (X[0], y - .05), (X[1], y - .05), arrowprops=dict(arrowstyle="-|>" if d else "<|-|>", color=c, lw=2, shrinkA=0, shrinkB=0)); tx(a, 3.8, y + .16, t, c, 12.5, 1, "center"); tx(a, 3.8, y - .27, s, SUB, 10.3, 0, "center"); badge(a, X[0] + .3, y + .18, i + 1)
    for x in X:
        for y, on in ((1.62, 1), (.62, 0)): a.add_patch(plt.Circle((x - .08, y), .1, fc="white", ec=HOT, lw=2, zorder=4)) if on else None; on and a.plot([x + .02, x + .27], [y, y], color=HOT, lw=2, zorder=4); on and a.plot([x + .2, x + .2], [y, y - .09], color=HOT, lw=2, zorder=4)
    head(fig, "열쇠는 공개키로 나누고, 대화는 대칭키로 해요", "HTTPS가 연결될 때 일어나는 일을 간단히 줄인 그림", IDEA); out(fig, "s-crypto-1")

@reg("s-attack-1")
def attack():
    fig, a = blank(4.75)
    for x0, n, t, s, nodes, ar in ((.1, 1, "XSS: 브라우저가 속아요", "사이트에 심은 스크립트를 실행해요", (("공격자", 0), ("게시판", 0), ("사용자 브라우저", 1)), ((0, 1, "스크립트가\n든 글"), (1, 2, "글을 열면\n스크립트 실행"))), (3.95, 2, "CSRF: 서버가 속아요", "쿠키만 보고 본인인 줄 알아요", (("공격자 페이지", 0), ("로그인한 브라우저", 0), ("은행 서버", 1)), ((0, 1, "몰래 보낼\n요청이 든 화면"), (1, 2, "이체 요청 +\n로그인 쿠키")))):
        cap(a, x0, 3.75, n, t, s); Y = [2.95, 1.85, .75]
        for (m, on), y in zip(nodes, Y): box(a, x0 + 1.05, y, 1.75, .44, m, on, 11.5)
        for u, v, m in ar: arr(a, (x0 + 1.05, Y[u] - .22), (x0 + 1.05, Y[v] + .22), HOT, lw=2, s=0); tx(a, x0 + 1.22, (Y[u] + Y[v]) / 2, m, INK, 10.3, linespacing=1.35)
        tx(a, x0 + 2.05, .75, ("쿠키를\n훔쳐요", "원치 않는\n이체")[n - 1], HOT, 10.5, 1, linespacing=1.35)
    a.plot([3.75, 3.75], [.4, 3.9], color=GRID, lw=1.2); badge(a, 3.75, .3, 3); tx(a, 3.95, .28, "빨간 칸이 속는 쪽이에요", fs=10.3); head(fig, "이름은 비슷해도 속는 쪽이 달라요", "XSS와 CSRF에서 일이 벌어지는 순서", IDEA); out(fig, "s-attack-1")

@reg("e-dev-1")
def dev():
    T = {"A": (4, "", "요구 분석"), "B": (3, "A", "화면 설계"), "C": (6, "A", "자료 설계"), "D": (5, "B", "화면 개발"), "E": (7, "C", "서버 개발"), "F": (3, "DE", "통합 시험")}; e = {}
    for t, (d, p, _) in T.items(): e[t] = max((e[q] for q in p), default=0) + d
    l = {t: max(e.values()) for t in T}
    for t in reversed(T):
        for q in T[t][1]: l[q] = min(l[q], l[t] - T[t][0])
    fig, a = blank(4.35); P = {"A": (.95, 2.0), "B": (2.85, 2.8), "D": (4.75, 2.8), "C": (2.85, 1.2), "E": (4.75, 1.2), "F": (6.65, 2.0)}
    for t, (d, p, n) in T.items():
        for q in p: k = l[t] == e[t] and l[q] == e[q]; (x, y), (u, v) = P[q], P[t]; arr(a, (x + .68, y), (u - .68, v), HOT if k else MUTE, lw=3 if k else 1.5, s=0)
    for t, (x, y) in P.items(): d, _, n = T[t]; k = l[t] == e[t]; box(a, x, y, 1.36, .62, f"{t} {n}", k, 11.3, f"{d}일"); tx(a, x, y + .46, f"{e[t]}일째 끝", INK, 10.5, 1, "center"); tx(a, x, y - .47, f"여유 {l[t] - e[t]}일", HOT if k else SUB, 10.3, 0, "center")
    badge(a, .32, 2.46, 1); badge(a, 7.25, 1.53, 2); badge(a, 3.8, 1.42, 3); tx(a, .27, .4, f"굵은 길 A → C → E → F가 임계 경로예요. 모두 {max(e.values())}일이에요.", HOT, 11.5, 1); print(e, l); head(fig, "가장 긴 길이 전체 기간을 정해요", "앱을 만드는 여섯 작업 · 여유가 0인 작업은 하루도 늦으면 안 돼요", "교육용 가상 일정"); out(fig, "e-dev-1")

@reg("e-design-1")
def design():
    fig, a = blank(3.75); S = [(-1, 0, "오류"), (0, 7, "무료"), (7, 19, "할인"), (19, 65, "일반"), (65, 80, "우대")]; W = [.95, 1.35, 1.6, 1.9, 1.4]; x = .2; y = 1.75; col = ["#f6f3f4", "#e3b9c0", "#eed3d8", "#f6f3f4", "#e3b9c0"]; mid = [-5, 3, 12, 40, 70]; edges = []
    for (lo, hi, t), w, c, m in zip(S, W, col, mid):
        a.add_patch(Rectangle((x, y - .3), w, .6, fc=c, ec="white", lw=2)); tx(a, x + w / 2, y, t, INK, 12, 1, "center"); tx(a, x + w / 2, y + .62, m, INK, 13, 1, "center"); arr(a, (x + w / 2, y + .5), (x + w / 2, y + .32), INK, s=0); x += w; edges.append((x, hi))
    for ex, h in edges[:-1]:
        for d, v in ((-.2, h - 1), (.2, h)): arr(a, (ex + d, y - .55), (ex + d * .35, y - .31), HOT, s=0); tx(a, ex + d, y - .7, v, HOT, 12.5, 1, "center")
    badge(a, .3, y + .98, 1); tx(a, .5, y + .98, "동치 분할: 구간마다 하나", INK, 11, 1); badge(a, .3, .5, 2); tx(a, .5, .5, "경계값 분석: 경계의 바로 앞과 그 값", HOT, 11, 1); head(fig, "구간에서 하나, 경계에서 둘씩 골라요", "나이로 요금을 정하는 함수의 테스트 값 · 칸 너비는 실제 비율이 아니에요", IDEA); out(fig, "e-design-1")

@reg("o-sched-1")
def sched():
    J = {"P1": (0, 7), "P2": (1, 4), "P3": (2, 1), "P4": (3, 3)}
    def run(key):
        t, L, G = 0, dict(J), []
        while L: p = min([p for p in L if L[p][0] <= t], key=key); d = L.pop(p)[1]; G.append((p, t, d)); t += d
        return G
    def rr(q=2):
        t, L, G, Q, N = 0, {p: b for p, (_, b) in J.items()}, [], deque(), list(J)
        def come():
            while N and J[N[0]][0] <= t: Q.append(N.pop(0))
        come()
        while Q: p = Q.popleft(); u = min(q, L[p]); G.append((p, t, u)); t += u; L[p] -= u; come(); L[p] and Q.append(p)
        return G
    fig, a = blank(4.6); K = {"P1": "#e9e4e5", "P2": "#e3b9c0", "P3": HOT, "P4": "#c0717f"}; u = .36; x0 = 1.05
    for i, (n, G) in enumerate((("FCFS", run(lambda p: J[p][0])), ("SJF", run(lambda p: J[p][1])), ("RR", rr()))):
        y = 3.0 - i * 1.0; end = {p: s + d for p, s, d in G}; w = sum(end[p] - J[p][0] - J[p][1] for p in J) / 4; badge(a, .25, y, i + 1); tx(a, .42, y, n, INK, 12, 1)
        for p, s, d in G: a.add_patch(Rectangle((x0 + s * u, y - .24), d * u, .48, fc=K[p], ec="white", lw=1.8)); tx(a, x0 + (s + d / 2) * u, y, p, "white" if p in ("P3", "P4") else INK, 10.5, 1, "center"); tx(a, x0 + (s + d) * u, y - .38, s + d, SUB, 9.5, 0, "center")
        tx(a, x0, y - .38, 0, SUB, 9.5, 0, "center"); tx(a, 6.55, y + .1, "평균 대기", fs=9.8); tx(a, 6.55, y - .13, f"{w:g}", HOT if i == 1 else INK, 13, 1); print(n, G, w)
    head(fig, "같은 일도 순서에 따라 기다림이 달라요", "막대는 CPU가 일한 순서 · 아래 숫자는 시각", IDEA); out(fig, "o-sched-1")

@reg("o-mem-1")
def mem():
    seq = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
    def go(how):
        slot, used, came, O = [None] * 3, {}, {}, []
        for i, p in enumerate(seq):
            hit = p in slot
            if not hit:
                if None in slot: k = slot.index(None)
                else: nx = lambda q: next((j for j in range(i + 1, 12) if seq[j] == q), 99); k = slot.index({"FIFO": min(slot, key=came.get), "LRU": min(slot, key=used.get), "OPT": max(sorted(slot, key=came.get, reverse=True)[::-1], key=nx)}[how])
                slot[k] = p; came[p] = i
            used[p] = i; O.append((slot[:], None if hit else k))
        return O
    fig, a = blank(5.6); X = lambda i: 1.25 + i * .44; tx(a, .15, 4.55, "찾는 순서", INK, 11, 1)
    for i, p in enumerate(seq): tx(a, X(i), 4.55, p, INK, 12.5, 1, "center")
    badge(a, X(11) + .4, 4.55, 1)
    for j, h in enumerate(("FIFO", "LRU", "OPT")):
        O = go(h); y0 = 3.95 - j * 1.32; n = sum(k is not None for _, k in O); tx(a, .15, y0 - .38, h, INK, 13, 1); tx(a, 6.65, y0 - .25, "부재", fs=10); tx(a, 6.65, y0 - .52, f"{n}번", HOT, 13.5, 1); print(h, n)
        j < 2 and badge(a, 7.35, y0 - .38, j + 2)
        for i, (s, k) in enumerate(O):
            for r in range(3): f = k == r; cell(a, X(i), y0 - r * .38, "" if s[r] is None else s[r], .4, .35, fc=HOT if f else "white", ec=HOT if f else "#e4dfe0", c="white" if f else INK, fs=10.8)
    head(fig, "무엇을 내보내느냐에 따라 부재가 달라져요", "자리가 3개일 때 · 붉은 칸이 새로 가져온 페이지(페이지 부재)", IDEA); out(fig, "o-mem-1")

@reg("p-lang-1")
def lang():
    fig, a = blank(4.3); box(a, 1.2, 2.75, 1.7, .62, "Account a", 0, 13, "이름표의 형"); box(a, 1.2, 1.15, 1.7, .62, "new Saving()", 1, 12.5, "실제 객체"); arr(a, (1.2, 2.44), (1.2, 1.46), INK, lw=2, s=0); tx(a, 1.32, 1.95, "가리켜요", fs=10.3)
    for i, (y, c, r, ok) in enumerate(((3.0, "a.show()", "적금 보기, 금리 3", 1), (2.3, "a.show(7)", "계좌 보기 7", 0), (1.6, "a.name", "계좌", 0))): tx(a, 3.35, y, c, INK, 13, 1); arr(a, (4.65, y), (5.05, y), HOT if ok else MUTE, lw=1.8, s=0); tx(a, 5.2, y + .1, r, HOT if ok else INK, 12.5, 1); tx(a, 5.2, y - .16, ("실제 객체를 따라가요", "부모에게 물려받았어요", "이름표의 형을 따라가요")[i], fs=9.8)
    badge(a, .2, 2.75, 1); badge(a, .2, 1.15, 2); badge(a, 3.12, 1.6, 3); tx(a, 3.12, .75, "메서드는 실제 객체, 변수는 이름표의 형", HOT, 12, 1); head(fig, "이름표와 실제 물건을 따로 봐요", "Account a = new Saving(); 다음에 부르면 나오는 것", IDEA); out(fig, "p-lang-1")

@reg("a-arch-1")
def arch():
    r = np.linspace(.7, 1, 100); f = lambda r: 2 + (1 - r) * 80; fig, a = plt.subplots(figsize=(7.6, 4.0)); fig.subplots_adjust(left=.1, right=.95, top=.76, bottom=.15); a.plot(r * 100, f(r), color=HOT, lw=2.6)
    for x, dx, dy, n in ((.95, 88.4, 15.5, 1), (.99, 94.8, 11.5, 2)): v = f(x); a.plot(x * 100, v, "o", color=HOT, ms=8); a.annotate(f"{x:.0%} → {v:.1f}ns", (x * 100, v), (dx, dy), fontweight="bold", fontsize=12, color=INK, arrowprops=dict(arrowstyle="-", color=MUTE)); badge(a, dx - .7, dy + .4, n)
    a.set_xlabel("캐시에서 찾은 비율(적중률, %)"); a.set_ylabel("평균 접근 시간(ns)"); a.set_xlim(70, 100.6); a.set_ylim(0, 27); head(fig, "끝의 몇 %가 큰 차이를 만들어요", "캐시 2ns, 못 찾으면 80ns가 더 걸릴 때", IDEA); out(fig, "a-arch-1")

@reg("i-ai-1")
def ai():
    fig, ax = plt.subplots(1, 3, figsize=(7.6, 3.8), sharey=True); fig.subplots_adjust(left=.05, right=.97, top=.66, bottom=.2, wspace=.12); w = np.linspace(-1.5, 7.5, 200)
    for i, (a, e, t) in enumerate(zip(ax, (.05, .3, 1.05), ("너무 작아요", "알맞아요", "너무 커요"))):
        p = [0.0]
        for _ in range(5): p.append(p[-1] - e * 2 * (p[-1] - 3))
        p = np.array(p); a.plot(w, (w - 3) ** 2, color=MUTE, lw=1.6); a.plot(p, (p - 3) ** 2, "o-", color=HOT, lw=1.5, ms=6); a.plot(p[0], 9, "o", color=INK, ms=8, zorder=5); a.set_ylim(-1.2, 20); a.set_xlim(-2.2, 8.2); a.set_yticks([]); a.set_xticks([0, 3, 6]); a.grid(False); a.set_title(f"        학습률 {e:g}\n        {t}", loc="left", fontsize=11.5, fontweight="bold", color=HOT if i == 1 else INK, linespacing=1.4); a.annotate(f"{i + 1}", (.05, 1.12), xycoords="axes fraction", ha="center", va="center", color="white", fontweight="bold", fontsize=10, bbox=dict(boxstyle="circle,pad=.25", fc=INK, ec="none")); a.set_xlabel("w")
    ax[0].text(.35, 9.4, "출발", fontsize=10, color=INK, fontweight="bold"); head(fig, "걸음의 크기가 결과를 바꿔요", "(w − 3)²의 바닥을 찾아 다섯 걸음 간 모습", IDEA); out(fig, "i-ai-1")

if __name__ == "__main__":
    for n in sys.argv[1:] or C: C[n]()
