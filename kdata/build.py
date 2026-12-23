"""절 본문 빌더: ```python / ```python alt 블록을 차례로 한 네임스페이스에서 실행하고,
다음 ```output 블록을 그 사이에 찍힌 출력으로 채운다. 두 번 실행해 출력이 같은지 확인한다.

규칙
- ```python skip  : 실행하지 않음 (설명용 조각). 화면에는 python으로 보임
- ```python fig NAME.png : 실행 후 현재 그림을 book/img/NAME.png 로 저장
- ```output        : 직전 output 이후 실행된 블록들의 stdout 전부
- 그림: 코드 안에서 savefig(IMG("q1-xxx.png")) 로 저장 → book/img/ 에 생김
"""
import io, os, re, sys, json, contextlib, traceback, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FENCE = re.compile(r"```([^\n]*)\n(.*?)```", re.S)
IMG_DIR = os.path.join(HERE, "..", "out", "book", "img")


def _prelude(ns):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    plt.rcParams["font.family"] = "NanumGothic"
    plt.rcParams["axes.unicode_minus"] = False
    os.makedirs(IMG_DIR, exist_ok=True)
    ns["IMG"] = lambda name: os.path.join(IMG_DIR, name)
    ns["__name__"] = "__chapter__"
    import pandas as pd, warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        pd.reset_option("all")


def run_body(body, cid="?"):
    blocks = list(FENCE.finditer(body))
    ns = {}
    _prelude(ns)
    outs, buf = [], io.StringIO()
    langs = [(m.group(1).strip().split() or [""])[0] for m in blocks]
    for bi, m in enumerate(blocks):
        info = m.group(1).strip().split()
        lang = info[0] if info else ""
        code = m.group(2)
        if lang == "python" and "skip" not in info:
            nxt = next((l for l in langs[bi + 1:] if l != "sql"), None)
            sink = buf if nxt == "output" else io.StringIO()      # 바로 뒤에 output이 없으면 출력은 버림
            try:
                with contextlib.redirect_stdout(sink):
                    exec(compile(code, f"<{cid}>", "exec"), ns)
            except Exception:
                raise RuntimeError(f"[{cid}] 실행 오류\n--- code ---\n{code}\n--- tb ---\n{traceback.format_exc()}")
            import matplotlib.pyplot as plt
            if "fig" in info:
                name = info[info.index("fig") + 1]
                plt.gcf().savefig(ns["IMG"](name), dpi=110, bbox_inches="tight", facecolor="white")
            plt.close("all")
        elif lang == "output":
            outs.append(buf.getvalue().rstrip("\n"))
            buf = io.StringIO()
    return outs


def fill(body, outs):
    """<<OUT>> 자리만 채운다. 이미 값이 적힌 output 블록(시간 측정 등 고정 출력)은 그대로 둔다."""
    it = iter(outs)
    def rep(m):
        info = m.group(1).strip()
        if info.split()[:1] == ["output"]:
            o = next(it)
            return f"```output\n{o}\n```" if m.group(2).strip() == "<<OUT>>" else m.group(0)
        return m.group(0)
    return FENCE.sub(rep, body)


def _placeholders(body):
    return [m.group(2).strip() == "<<OUT>>" for m in FENCE.finditer(body) if (m.group(1).strip().split() or [""])[0] == "output"]


def build(body, cid):
    o1 = run_body(body, cid)
    o2 = run_body(body, cid)
    ph = _placeholders(body)
    bad = [i for i, (a, b, p) in enumerate(zip(o1, o2, ph)) if p and a != b]
    if bad:
        raise RuntimeError(f"[{cid}] 재실행 출력 불일치: output 블록 {bad}")
    return fill(body, o1), o1


if __name__ == "__main__":
    src = sys.argv[1]
    d = json.load(open(src))
    for cid, ch in d.items():
        body, outs = build(ch["body"], cid)
        print(cid, "outputs", len(outs))
