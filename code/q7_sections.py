"""7권 '데이터 분석에서는 이렇게 써요' 절: DA마켓 저점 리뷰 → K2 보증 사고(12개월), 일별 주문 → K카드 일별 승인, 리뷰 문장 → 상담 후기 문장."""
import json, os
PD = 'warnings.simplefilter("ignore"); pd.set_option("display.unicode.east_asian_width", True); pd.set_option("display.width", 110)'
G0 = '''import pandas as pd, numpy as np, warnings
from kdata import make_guarantee
''' + PD + '''
g = make_guarantee(seed=2026).dropna(subset=["매출액"])
df = g[g.보증일자 < "2024-01-01"].copy()                                  # 보증 후 12개월을 다 지켜본 건만
df["bad"] = ((df.사고여부 == 1) & ((df.사고일자 - df.보증일자).dt.days <= 365)).astype(int)   # 분류 목표: 12개월 안 사고
df["log_sales"] = np.log(df.매출액); df["log_debt"] = np.log(df.부채비율.clip(lower=1)); df["neg"] = (df.부채비율 < 0).astype(int)
df["score"] = df.신용점수 / 100; df["age"] = df.업력; df["ceo"] = df.대표자연령
import torch, torch.nn as nn
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score'''
TR = '''
FEATS = ["score", "log_debt", "neg", "age", "log_sales", "ceo", "보증비율"]
Xtr, Xte, ytr, yte = train_test_split(df[FEATS].values.astype("float32"), df.bad.values.astype("float32"), test_size=0.3, stratify=df.bad, random_state=0)
sc = StandardScaler().fit(Xtr); Xtr, Xte = (torch.tensor(sc.transform(a), dtype=torch.float32) for a in (Xtr, Xte)); ytr_t = torch.tensor(ytr)
def train(net, opt, epochs=30, bs=256, seed=0):
    g = torch.Generator().manual_seed(seed); lossf = nn.BCEWithLogitsLoss(); hist = []
    for _ in range(epochs):
        net.train()
        for b in torch.randperm(len(Xtr), generator=g).split(bs):
            opt.zero_grad(); lossf(net(Xtr[b]).squeeze(-1), ytr_t[b]).backward(); opt.step()
        net.eval()
        with torch.no_grad(): hist.append(roc_auc_score(yte, net(Xte).squeeze(-1).numpy()))
    return hist'''
HG = G0 + '''
torch.set_num_threads(1); torch.use_deterministic_algorithms(True); torch.manual_seed(0)''' + TR
HD = '''import numpy as np, pandas as pd, torch, torch.nn as nn
from kdata import make_kcard
torch.set_num_threads(1); torch.use_deterministic_algorithms(True)
T = make_kcard(seed=2026); tx = T["txns"]
ok = tx[(tx.txn_type == "승인") & ~tx.txn_id.isin(tx.orig_txn_id)]
s = ok.set_index("approved_at").resample("D").size()["2023-10-01":"2025-08-30"]          # 일별 승인 건수(적재 중단 전까지)'''
HT = '''import numpy as np, torch, torch.nn as nn
from sklearn.metrics import roc_auc_score
torch.set_num_threads(1); torch.use_deterministic_algorithms(True)
r = np.random.default_rng(5)
POS, NEG = ["친절해요", "빨라요", "정확해요", "편해요"], ["느려요", "불친절해요", "복잡해요", "답답해요"]
FILL = ["상담", "처리", "앱", "결제", "정말", "그냥", "이번", "조금"]
def make(n):                                                           # '안'이 붙으면 뜻이 뒤집히는 상담 후기(교육용 합성 문장)
    docs, ys = [], []
    for _ in range(n):
        y = int(r.random() < .5); neg = r.random() < .5; w = r.choice((POS if neg else NEG) if y else (NEG if neg else POS))
        words = list(r.choice(FILL, r.integers(2, 5))); k = int(r.integers(0, len(words) + 1)); words[k:k] = ["안", w] if neg else [w]
        docs.append(words); ys.append(y if r.random() > 0.05 else 1 - y)   # 라벨 잡음 5%
    return docs, np.array(ys)
tr_d, tr_y = make(3000); te_d, te_y = make(1000)                         # y=1: 불만 후기
vocab = {w: i + 1 for i, w in enumerate(sorted({w for d in tr_d for w in d}))}; L_ = max(map(len, tr_d + te_d))
enc = lambda D: torch.tensor([[vocab.get(w, 0) for w in d] + [0] * (L_ - len(d)) for d in D])
Xtr, Xte, Ytr = enc(tr_d), enc(te_d), torch.tensor(tr_y, dtype=torch.float32)
def fit(net, epochs=20, seed=0):
    torch.manual_seed(seed); opt = torch.optim.Adam(net.parameters(), 0.01); g = torch.Generator().manual_seed(seed)
    for _ in range(epochs):
        for b in torch.randperm(len(Xtr), generator=g).split(64):
            opt.zero_grad(); nn.functional.binary_cross_entropy_with_logits(net(Xtr[b]), Ytr[b]).backward(); opt.step()
    with torch.no_grad(): return roc_auc_score(te_y, net(Xte).numpy())'''


def sec(intro, code, read="{READ}"):
    return f"\n### 데이터 분석에서는 이렇게 써요\n{intro}\n```python\n{code}\n```\n```output\n<<OUT>>\n```\n\n**읽기**: {read}\n"


S = {}
S["q7-micro"] = sec("손으로 만든 자동 미분을 '12개월 안 보증 사고 = σ(w·신용점수 + b)' 한 변수 모형에 써서, PyTorch autograd와 같은 기울기가 나오는지 확인해요.",
HG + '''
x1 = torch.tensor(sc.transform(df[FEATS].values)[:, 0][:2000], dtype=torch.float64); t = torch.tensor(df.bad.values[:2000], dtype=torch.float64)   # 표준화한 신용점수
w, b = -0.5, -3.0
p = 1 / (1 + np.exp(-(w * x1.numpy() + b))); gw = np.mean((p - t.numpy()) * x1.numpy()); gb = np.mean(p - t.numpy())   # 손 미분(연쇄법칙)
W, B = torch.tensor(w, dtype=torch.float64, requires_grad=True), torch.tensor(b, dtype=torch.float64, requires_grad=True)
nn.functional.binary_cross_entropy_with_logits(W * x1 + B, t).backward()
print(f"손 계산 ∂L/∂w {gw:.6f}, ∂L/∂b {gb:.6f} | autograd {W.grad.item():.6f}, {B.grad.item():.6f}")''')
S["q7-tensor"] = sec("텐서와 autograd만으로 로지스틱 회귀를 학습해, 보증 사고 AUC를 sklearn 수준까지 끌어올려요.",
HG + '''
w = torch.zeros(Xtr.shape[1], requires_grad=True); b = torch.zeros(1, requires_grad=True)
for step in range(300):
    loss = nn.functional.binary_cross_entropy_with_logits(Xtr @ w + b, ytr_t); loss.backward()
    with torch.no_grad(): w -= 0.5 * w.grad; b -= 0.5 * b.grad; w.grad.zero_(); b.grad.zero_()
with torch.no_grad(): print(f"300걸음 뒤 손실 {loss.item():.4f} | 테스트 AUC {roc_auc_score(yte, (Xte @ w + b).numpy()):.3f} | 신용점수 계수 {w[0].item():.3f} | 부채비율 계수 {w[1].item():.3f}")''')
S["q7-mlp"] = sec("은닉층 2개짜리 MLP를 표준 학습 루프로 보증 사고에 학습하고, 에폭별 테스트 AUC로 언제 멈출지 봐요.",
HG + '''
net = nn.Sequential(nn.Linear(7, 32), nn.ReLU(), nn.Linear(32, 16), nn.ReLU(), nn.Linear(16, 1))
h = train(net, torch.optim.Adam(net.parameters(), 1e-3), epochs=30)
print(f"에폭 1 {h[0]:.3f} | 최고 {max(h):.3f}(에폭 {int(np.argmax(h)) + 1}) | 마지막 {h[-1]:.3f}")''')
S["q7-optim"] = sec("같은 MLP를 SGD·모멘텀·Adam으로 학습해, 10에폭 안에 어디까지 가는지 비교해요.",
HG + '''
res = {}
for name, mk in (("SGD", lambda p: torch.optim.SGD(p, 0.05)), ("SGD+모멘텀", lambda p: torch.optim.SGD(p, 0.05, momentum=0.9)), ("Adam", lambda p: torch.optim.Adam(p, 1e-3))):
    torch.manual_seed(0); net = nn.Sequential(nn.Linear(7, 32), nn.ReLU(), nn.Linear(32, 1)); res[name] = train(net, mk(net.parameters()), epochs=10)
for k, h in res.items(): print(f"{k:10s} | 에폭 2 {h[1]:.3f} | 에폭 10 {h[-1]:.3f}")''')
S["q7-reg"] = sec("큰 MLP를 오래 학습시키면 과적합해요. 사고 건이 적은(약 6%) 보증 데이터에서 드롭아웃과 가중치 감쇠를 넣었을 때 마지막 에폭 AUC가 얼마나 지켜지는지 봐요.",
HG + '''
def big(p): return nn.Sequential(nn.Linear(7, 128), nn.ReLU(), nn.Dropout(p), nn.Linear(128, 128), nn.ReLU(), nn.Dropout(p), nn.Linear(128, 1))
for name, p, wd in (("규제 없음", 0.0, 0.0), ("드롭아웃 0.3", 0.3, 0.0), ("드롭아웃+감쇠", 0.3, 1e-3)):
    torch.manual_seed(0); net = big(p); h = train(net, torch.optim.AdamW(net.parameters(), 3e-3, weight_decay=wd), epochs=40)
    print(f"{name:12s} | 최고 {max(h):.3f} | 마지막 {h[-1]:.3f} | 하락 {max(h) - h[-1]:.3f}")''')
S["q7-cnn"] = sec("K카드 일별 승인 건수 28일 조각에서 '다음 주에 급증할지'를 1D CNN으로 예측해요. 합성곱이 최근 패턴을 잡는지 MLP와 비교해요.",
HD + '''
from sklearn.metrics import roc_auc_score
s = s.values.astype("float32"); r = np.random.default_rng(0)
S = np.concatenate([s * r.uniform(0.6, 1.4) + r.normal(0, 3, len(s)) for _ in range(30)])   # 비슷한 카드사 지점 30곳 흉내
X = np.stack([S[i - 28:i] for i in range(28, len(S) - 7)]); y = np.array([S[i:i + 7].mean() > 1.15 * S[i - 7:i].mean() for i in range(28, len(S) - 7)]).astype("float32")
X = ((X - X.mean(1, keepdims=True)) / (X.std(1, keepdims=True) + 1e-6)).astype("float32"); cut = int(len(X) * .8)
Xt, Xv, yt = torch.tensor(X[:cut]), torch.tensor(X[cut:]), torch.tensor(y[:cut])
def fit(net):
    torch.manual_seed(0); opt = torch.optim.Adam(net.parameters(), 3e-3); g = torch.Generator().manual_seed(0)
    for _ in range(8):
        for b in torch.randperm(len(Xt), generator=g).split(256): opt.zero_grad(); nn.functional.binary_cross_entropy_with_logits(net(Xt[b]).squeeze(-1), yt[b]).backward(); opt.step()
    with torch.no_grad(): return roc_auc_score(y[cut:], net(Xv).squeeze(-1).numpy())
torch.manual_seed(0); cnn = nn.Sequential(nn.Unflatten(1, (1, 28)), nn.Conv1d(1, 16, 7, padding=3), nn.ReLU(), nn.AdaptiveMaxPool1d(4), nn.Flatten(), nn.Linear(64, 1))
torch.manual_seed(0); mlp = nn.Sequential(nn.Linear(28, 64), nn.ReLU(), nn.Linear(64, 1))
print(f"표본 {len(X):,}개 | 급증 비율 {y.mean():.3f} | 검증 AUC: 1D CNN {fit(cnn):.3f} | MLP {fit(mlp):.3f}")''')
S["q7-transfer"] = sec("'큰 데이터로 미리 학습한 층을 작은 데이터에 재사용'하는 효과를 봐요. 2019~2021년 보증 전체로 사전학습한 MLP를, 금리 인상기가 낀 2022~2023년 보증 1,500건으로 미세조정해 2022~2023년 나머지로 평가해요.",
G0 + '''
torch.set_num_threads(1); torch.use_deterministic_algorithms(True)
FEATS = ["score", "log_debt", "neg", "age", "log_sales", "ceo", "보증비율"]
yr = df.보증일자.dt.year; old, new = df[yr <= 2021], df[yr >= 2022].sample(frac=1, random_state=0)
sc = StandardScaler().fit(old[FEATS]); T_ = lambda d: (torch.tensor(sc.transform(d[FEATS]), dtype=torch.float32), torch.tensor(d.bad.values, dtype=torch.float32))
(Xo, yo), (Xs, ys), (Xv, yv) = T_(old), T_(new.iloc[:1500]), T_(new.iloc[1500:])
def fit(model, params, X, y, steps, lr):
    opt = torch.optim.Adam(params, lr)
    for _ in range(steps): opt.zero_grad(); nn.functional.binary_cross_entropy_with_logits(model(X).squeeze(-1), y).backward(); opt.step()
    with torch.no_grad(): return roc_auc_score(yv.numpy(), model(Xv).squeeze(-1).numpy())
torch.manual_seed(0); body = nn.Sequential(nn.Linear(7, 32), nn.ReLU()); pre = nn.Sequential(body, nn.Linear(32, 1))
print(f"2019~21로 사전학습만: {fit(pre, pre.parameters(), Xo, yo, 300, 1e-2):.3f}")
torch.manual_seed(1); scratch = nn.Sequential(nn.Linear(7, 32), nn.ReLU(), nn.Linear(32, 1))
print(f"2022~23 1,500건으로 처음부터: {fit(scratch, scratch.parameters(), Xs, ys, 300, 1e-2):.3f} | 사전학습 + 전체 미세조정(작은 학습률): {fit(pre, pre.parameters(), Xs, ys, 100, 1e-3):.3f}")''')
S["q7-embed"] = sec("업종(범주)을 원-핫 대신 학습되는 임베딩으로 넣고, 보증 사고를 맞히도록 학습한 업종 벡터끼리의 거리로 '위험이 비슷한 업종'을 읽어요.",
G0 + '''
torch.set_num_threads(1); torch.use_deterministic_algorithms(True); torch.manual_seed(0)
inds = sorted(df.업종.unique()); iid = torch.tensor(df.업종.map({s: i for i, s in enumerate(inds)}).values)
num = torch.tensor(((df[["score", "log_debt"]] - df[["score", "log_debt"]].mean()) / df[["score", "log_debt"]].std()).values, dtype=torch.float32); t = torch.tensor(df.bad.values, dtype=torch.float32)
emb = nn.Embedding(len(inds), 2); head = nn.Linear(4, 1); opt = torch.optim.Adam(list(emb.parameters()) + list(head.parameters()), 0.05)
for _ in range(300): opt.zero_grad(); nn.functional.binary_cross_entropy_with_logits(head(torch.cat([emb(iid), num], 1)).squeeze(-1), t).backward(); opt.step()   # 사고 예측
E = emb.weight.detach().numpy(); D = pd.DataFrame(np.linalg.norm(E[:, None] - E[None], axis=2), inds, inds)
near = lambda s: {k: round(float(v), 2) for k, v in D[s].drop(s).sort_values().head(2).items()}
print("숙박및음식점업과 가까운 업종:", near("숙박및음식점업")); print("정보통신업과 가까운 업종:", near("정보통신업"))''')
S["q7-rnn"] = sec("'안 친절해요'처럼 순서가 뜻을 바꾸는 상담 후기 문장(교육용 합성)을, 순서를 무시하는 평균 임베딩과 순서를 읽는 LSTM으로 비교해요.",
HT + '''
class Bag(nn.Module):
    def __init__(s): super().__init__(); s.e = nn.Embedding(len(vocab) + 1, 16, padding_idx=0); s.o = nn.Linear(16, 1)
    def forward(s, x): m = (x > 0).unsqueeze(-1).float(); return s.o((s.e(x) * m).sum(1) / m.sum(1)).squeeze(-1)
class RNN(nn.Module):
    def __init__(s): super().__init__(); s.e = nn.Embedding(len(vocab) + 1, 16, padding_idx=0); s.l = nn.LSTM(16, 16, batch_first=True); s.o = nn.Linear(16, 1)
    def forward(s, x): h, _ = s.l(s.e(x)); return s.o(h.max(1).values).squeeze(-1)
torch.manual_seed(0); a = fit(Bag()); torch.manual_seed(0); b = fit(RNN())
print(f"평균 임베딩(순서 무시) AUC {a:.3f} | LSTM(순서 읽음) AUC {b:.3f}")''')
S["q7-attn"] = sec("같은 상담 후기 과제에 셀프 어텐션 한 층을 써서, 모형이 '안' 다음 단어에 주의를 주는지 가중치로 확인해요.",
HT + '''
class Att(nn.Module):
    def __init__(s): super().__init__(); s.e = nn.Embedding(len(vocab) + 1, 16, padding_idx=0); s.p = nn.Embedding(L_, 16); s.a = nn.MultiheadAttention(16, 1, batch_first=True); s.o = nn.Linear(16, 1)
    def forward(s, x, ret=False):
        h = s.e(x) + s.p(torch.arange(x.shape[1])); z, w = s.a(h, h, h, key_padding_mask=(x == 0)); out = s.o(z.max(1).values).squeeze(-1)
        return (out, w) if ret else out
torch.manual_seed(0); net = Att(); auc = fit(net)
with torch.no_grad():
    _, w = net(Xte, ret=True); ids = Xte.numpy(); an = vocab["안"]
    pos = [(i, j) for i in range(len(ids)) for j in range(L_ - 1) if ids[i, j] == an]
    to_next = np.mean([w[i, j, j + 1].item() for i, j in pos]); base = np.mean([1 / (ids[i] > 0).sum() for i, _ in pos])
print(f"AUC {auc:.3f} | '안' 위치가 바로 다음 단어에 준 주의 평균 {to_next:.3f} (균등하면 {base:.3f})")''')
S["q7-transformer"] = sec("트랜스포머 인코더 블록 하나의 파라미터 수를 세고, 같은 상담 후기 과제에서 몇 개의 파라미터로 어느 정도 성능이 나오는지 봐요.",
HT + '''
class TF(nn.Module):
    def __init__(s): super().__init__(); s.e = nn.Embedding(len(vocab) + 1, 16, padding_idx=0); s.p = nn.Embedding(L_, 16); s.b = nn.TransformerEncoderLayer(16, 2, 32, dropout=0.0, batch_first=True); s.o = nn.Linear(16, 1)
    def forward(s, x): return s.o(s.b(s.e(x) + s.p(torch.arange(x.shape[1])), src_key_padding_mask=(x == 0)).max(1).values).squeeze(-1)
torch.manual_seed(0); net = TF(); n_block = sum(p.numel() for p in net.b.parameters()); auc = fit(net)
print(f"인코더 블록 파라미터 {n_block:,}개(어텐션 + 피드포워드 + 정규화) | 전체 {sum(p.numel() for p in net.parameters()):,}개 | AUC {auc:.3f}")''')
S["q7-tabular"] = sec("K2 보증 사고 예측에서 MLP와 부스팅을 같은 분할로 비교해 '이 표 데이터에 딥러닝이 필요한가'에 답해요.",
HG + '''
from sklearn.ensemble import HistGradientBoostingClassifier
torch.manual_seed(0); net = nn.Sequential(nn.Linear(7, 64), nn.ReLU(), nn.Linear(64, 32), nn.ReLU(), nn.Linear(32, 1))
h = train(net, torch.optim.Adam(net.parameters(), 1e-3), epochs=20)
gb = HistGradientBoostingClassifier(max_depth=3, random_state=0).fit(Xtr.numpy(), ytr)
print(f"MLP 최고 AUC {max(h):.3f} (에폭 {int(np.argmax(h)) + 1}) | 부스팅 {roc_auc_score(yte, gb.predict_proba(Xte.numpy())[:, 1]):.3f}")''')
S["q7-tsdl"] = sec("K카드 일별 승인 건수 예측에서 '분위수(10%·50%·90%)'를 함께 내는 작은 신경망을 학습하고, 10~90% 구간이 실제로 80%를 담는지 확인해요.",
HD + '''
torch.manual_seed(0); s = s.values.astype("float32")
X = np.stack([s[i - 14:i] for i in range(14, len(s))]); y = s[14:]; sc = X.mean(1, keepdims=True); Xn, yn = X / sc, y / sc[:, 0]
cut = len(X) - 90; Xt, Xv = torch.tensor(Xn[:cut]), torch.tensor(Xn[cut:]); yt = torch.tensor(yn[:cut])
qs = torch.tensor([0.1, 0.5, 0.9]); net = nn.Sequential(nn.Linear(14, 32), nn.ReLU(), nn.Linear(32, 3)); opt = torch.optim.Adam(net.parameters(), 3e-3)
for _ in range(400):
    opt.zero_grad(); e = yt.unsqueeze(1) - net(Xt); (torch.maximum(qs * e, (qs - 1) * e)).mean().backward(); opt.step()   # 핀볼 손실
with torch.no_grad(): P = net(Xv).numpy() * sc[cut:]
inside = ((y[cut:] >= P[:, 0]) & (y[cut:] <= P[:, 2])).mean()
print(f"마지막 90일 | 10~90% 구간 안 비율 {inside:.3f}(목표 0.8) | 중앙값 MAE {np.abs(y[cut:] - P[:, 1]).mean():.1f}건 | 구간 평균 폭 {(P[:, 2] - P[:, 0]).mean():.1f}건")''')
S["q7-finxai"] = sec("논문 방법을 우리 데이터에 옮기기 전의 첫 점검: K카드 일별 승인 건수에서 '어제와 같다(랜덤워크)'를 이기는 게 얼마나 어려운지 봐요.",
HD + '''
d = pd.DataFrame({"y": s.astype(float)}); d["rw"] = d.y.shift(1); d["ma7"] = d.y.shift(1).rolling(7).mean(); d["dow7"] = d.y.shift(7)
d = d.dropna(); te = d.iloc[-120:]
print({k: round(float(np.mean((te.y - te[k]) ** 2)), 1) for k in ("rw", "ma7", "dow7")}, "(최근 120일 MSE: 어제 / 7일 평균 / 지난주 같은 요일)")''')

R_ = os.path.join(os.path.dirname(__file__), "q7_read.json")
if os.path.exists(R_):
    for k, v in json.load(open(R_, encoding="utf-8")).items(): S[k] = S[k].replace("{READ}", v)
