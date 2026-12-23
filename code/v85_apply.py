"""교재 글 넣기: text/qN.txt(이럴 때 써요·쉽게 말하면·코드 따라가기)와 text/qN_math.txt(수식 말풀이)를
v84 본문(git 1ca231d)에 끼워 site/book/qN.json 을 만든다. 코드·출력·수식·연습은 한 글자도 바꾸지 않는다.
사용: python3 code/v85_apply.py 1 2 …   여러 번 돌려도 결과가 같다(늘 v84에서 시작)."""
import json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "1ca231d"
CODE = re.compile(r"```(\w+)([^\n]*)\n(.*?)```", re.S)
CIRC = "①②③④⑤⑥⑦⑧⑨"
SOFT = 240                                     # 이보다 긴 글 문단은 문장 경계에서 나눈다


def read(p): return open(os.path.join(ROOT, p), encoding="utf-8").read()


def parse(q):
    out, cur = {}, None
    if not os.path.exists(os.path.join(ROOT, f"text/q{q}.txt")): return out      # 아직 안 쓴 권은 모음집 링크만 단다
    for ln in read(f"text/q{q}.txt").splitlines():
        if not ln.strip(): continue
        if ln.startswith("## "): cur = out.setdefault(ln[3:].strip(), {"walk": {}, "math": {}}); continue
        k, v = ln.split(":", 1); v = v.strip()
        if k == "use": cur["use"] = [x.strip() for x in v.split(" | ")]
        elif k == "easy": cur["easy"] = v
        else:
            assert int(k) not in cur["walk"], (q, k); cur["walk"][int(k)] = [x.strip() for x in v.split(" // ")]
    p = f"text/q{q}_math.txt"
    if os.path.exists(os.path.join(ROOT, p)):
        for ln in read(p).splitlines():
            if ln.strip():
                m = re.match(r"(\S+) \$(\d+): (.+)", ln); out[m[1]]["math"][int(m[2])] = m[3]
    return out


def gloss():
    py, sql, cur = [], [], None
    cur = py
    for ln in read("text/glossary.txt").splitlines():
        if ln == "~sql": cur = sql; continue
        if ln.strip(): a, b = ln.split(" | "); cur.append((a, b))
    return {"python": py, "sql": sql}


G = gloss()


def words(lang, code, seen, walk):
    """이 절에서 처음 나온 함수만, 단계 설명에 이미 나온 것은 빼고 최대 6개"""
    out, code = [], re.sub(r"(#|--)[^\n]*", "", code)
    for k, v in G[lang]:
        if k in seen: continue
        hit = re.search((r"\b" if lang == "sql" else "") + re.escape(k), code) if k[0] not in "." and lang == "sql" else (k in code and (k[0] == "." or re.search(r"(?<![\w.])" + re.escape(k), code)))
        if not hit: continue
        nm = k.strip(".( ")
        if nm in walk: seen.add(k); continue
        if len(out) < 6: seen.add(k); out.append((nm, v))
    return out


def split_item(ln):
    """300자 넘는 번호 항목은 가운데에 가장 가까운 문장 끝에서 나눠 같은 번호 안의 두 문단으로 만든다"""
    if len(ln) <= 300 or not re.match(r"\d+\. ", ln): return ln
    c = [m.end() for m in re.finditer(r"(?<=[요다]\.) ", ln) if ln[:m.start()].count("**") % 2 == 0 and ln[:m.start()].count("(") == ln[:m.start()].count(")")]
    if not c: return ln
    k = min(c, key=lambda x: abs(x - len(ln) / 2)); return ln[:k].rstrip() + "\n\n   " + ln[k:]


def split_long(p):
    """긴 글 문단을 문장 경계에서 나눈다. 글자는 줄바꿈 말고 바꾸지 않는다."""
    p = "\n".join(map(split_item, p.split("\n")))
    h = re.match(r"\s*(#{3,4} |!\[)[^\n]*\n+", p)              # 제목·그림 줄은 떼어 두고 아래 글만 나눈다
    if h: return h[0].rstrip("\n") + "\n\n" + split_long(p[h.end():]) if len(p) - h.end() > 160 else p
    if p.lstrip().startswith(">") and max(map(len, p.split("\n"))) > 300:      # 인용 안의 긴 ①②③ 답은 번호마다 한 줄
        return re.sub(r"(?<=[.요):다]) *(?=[" + CIRC[1:] + r"] )", "\n>\n> ", p)
    if re.match(r"\s*(\||\$\$|#|>|!\[|- |\* |\d+\. |@@)", p): return p
    n = sum(p.count(c) for c in CIRC)
    if n >= 3 and len(p) > 160 and "\n" not in p.strip().split("\n", 1)[-1] and p.find("①") < p.find("②") < p.find("③"):
        # 본문 안의 ①②③ 나열 → 줄마다 하나. '①~③'처럼 가리키는 말은 건드리지 않는다
        q = re.sub(r"(?<=[.요):다]) *(?=[" + CIRC + r"] )", "\n- ", p)
        if q.count("\n- ") >= 3:
            head, rest = q.split("\n- ", 1); return head.rstrip() + "\n\n- " + rest
    if len(p) <= SOFT or "\n" in p.strip(): return p
    sents, last, depth = [], 0, 0
    for m in re.finditer(r"(?<=[요다]\.)(\*\*)? +", p):
        a = p[:m.start()]
        if a.count("(") > a.count(")") or a.count("“") > a.count("”"): continue
        if (a + (m[1] or "")).count("**") % 2 or a.count("$") % 2 or a.count("`") % 2: continue
        sents.append(p[last:m.end()]); last = m.end()
    sents.append(p[last:])
    out, cur = [], ""
    for i, s in enumerate(sents):
        rest = sum(map(len, sents[i:]))
        if cur and (len(cur) + len(s) > 200 or (len(cur) > 90 and re.match(r"그런데|그래서|하지만|반대로|다만|다음 |그러니|또 |한편|실무", s))) and rest > 45:
            out.append(cur.rstrip()); cur = ""
        cur += s
    out.append(cur); return "\n\n".join(out)


def build(q):
    d = json.loads(subprocess.check_output(["git", "show", f"{BASE}:site/book/q{q}.json"], cwd=ROOT))
    T = parse(q); stat = dict(walk=0, miss=[], split=0, long=[])
    assert set(T) <= set(d), set(T) - set(d)
    M = {}
    for m in json.loads(read("site/book/methods.json"))["items"]:
        for k in m["secs"]: M.setdefault(k, []).append([m["id"], m["name"]])
    for sid, s in d.items():
        if sid in M: s["methods"] = M[sid]
        t = T.get(sid)
        if not t:
            if T: stat["miss"].append(sid + " 전체")
            continue
        body, stash, seen, n, i, parts, last = s["body"], [], set(), -1, 0, [], 0
        blocks = list(CODE.finditer(body)); used = set()
        while i < len(blocks):
            m = blocks[i]; end = m.end(); isc = m[1] in ("python", "sql") and " alt" not in m[2]
            if isc:
                n += 1
                if i + 1 < len(blocks) and " alt" in blocks[i + 1][2] and not body[end:blocks[i + 1].start()].strip():
                    i += 1; end = blocks[i].end()
            raw = body[m.start():end]
            if isc and n in t["walk"]:
                used.add(n); steps = list(t["walk"][n]); own = []      # 마지막 단계 뒤 '?? 이름 = 뜻 ;; …'는 직접 쓴 풀이
                if " ?? " in steps[-1]:
                    steps[-1], w = steps[-1].split(" ?? ", 1)
                    own = [tuple(x.strip() for x in y.split(" = ", 1)) for y in w.split(" ;; ")]
                    assert all(len(x) == 2 for x in own), (sid, n)
                assert "??" not in " ".join(steps), (sid, n)
                g = own + words(m[1], m[3], seen, " ".join(steps) + " " + " ".join(a for a, _ in own))
                raw += "\n```walk\n" + "\n".join(steps) + ("\n?? " + " ;; ".join(f"{a} = {b.replace(chr(96), chr(39))}" for a, b in g) if g else "") + "\n```"
                stat["walk"] += 1
            elif isc and m[3].count("\n") >= 6: stat["miss"].append(f"{sid}[{n}]")
            stash.append(raw); parts.append(body[last:m.start()] + f"\0{len(stash) - 1}\0"); last = end; i += 1
        assert used == set(t["walk"]), (sid, set(t["walk"]) - used)
        text = "".join(parts) + body[last:]
        # 수식 말풀이: 그 수식이 있는 문단이 끝난 자리에
        fs = list(re.finditer(r"\$\$(.+?)\$\$", text, re.S)); ins = {}
        for k, v in t["math"].items():
            e = fs[k].end(); j = text.find("\n\n", e); j2 = text.find("\0", e); j = min(x for x in (j, j2, len(text)) if x >= 0)
            ins.setdefault(j, []).append(v)
        for j in sorted(ins, reverse=True):
            text = text[:j].rstrip("\n") + "".join(f"\n\n> **말로 하면** {v}" for v in ins[j]) + "\n\n" + text[j:].lstrip("\n")
        ps = []
        for p in re.split(r"(\n\s*\n|\n(?=### ))", text):
            r = split_long(p) if len(p) > 160 and "\0" not in p and "$$" not in p else p
            if "\0" in p and len(p) > 160:                      # 코드가 붙어 있는 문단은 글 쪽만
                r = "".join(split_long(x) if not x.startswith("\0") else x for x in re.split(r"(\0\d+\0)", p))
            stat["split"] += r != p; ps.append(r)
        text = "".join(ps)
        for p in re.split(r"\n\s*\n|\n>\n|\n(?=\s*[-#$|>]|\d+\. )|\0\d+\0|\$\$.+?\$\$", text):
            if len(p.strip()) > 300 and not p.strip().startswith("|"): stat["long"].append((sid, len(p.strip()), p.strip()[:50]))
        s["body"] = re.sub(r"\0(\d+)\0", lambda m: stash[int(m[1])], text)
        s["use"], s["easy"] = t["use"], t["easy"]
        for f in ("practice",):
            if s.get(f): s[f] = "\n\n".join(split_long(p) for p in s[f].split("\n\n"))
    open(os.path.join(ROOT, f"site/book/q{q}.json"), "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False))
    return stat


if __name__ == "__main__":
    for q in sys.argv[1:]:
        st = build(q); print(q, "해설", st["walk"], "| 나눈 문단", st["split"], "| 빠진 것", st["miss"], "| 300자 넘음", st["long"])
