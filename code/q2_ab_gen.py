import pandas as pd, numpy as np
from scipy import stats
rng = np.random.default_rng(2026)
# K카드 앱 혜택 안내 화면 위치 실험(교육용 가상): A 첫 화면, B 세 번째 화면
n = {"A": 44_700, "B": 45_489}; back = {"A": 8_502, "B": 8_279}       # 7일 재방문 인원
ab = pd.concat([pd.DataFrame({"version": v, "revisit_7": rng.permutation(np.r_[np.ones(back[v], bool), np.zeros(n[v] - back[v], bool)])})
                for v in n], ignore_index=True)
ab["sessions_7"] = rng.negative_binomial(0.6, 0.6 / (0.6 + np.where(ab.version == "A", 5.2, 5.0))) + ab.revisit_7 * 3
ab.to_csv("data/kcard_app_ab.csv", index=False) if False else None
print(ab.groupby("version").agg(n=("revisit_7", "size"), revisit=("revisit_7", "mean"), sessions=("sessions_7", "mean")).round(4))
