import json, sys
sys.path.insert(0, "code"); from cspan import spans
p = "site/index.html"; s = open(p, encoding="utf-8").read()
def rep_in(entry, pairs):
    t = json.dumps(entry, ensure_ascii=False)
    for a, b in pairs:
        A = json.dumps(a, ensure_ascii=False)[1:-1]; B = json.dumps(b, ensure_ascii=False)[1:-1]
        n = t.count(A); assert n >= 1, (a[:60], n); t = t.replace(A, B)
    return json.loads(t)
LLM = [
 ("class ReviewTag(BaseModel):\n    topic: Literal[\"배송\", \"품질\", \"가격\", \"서비스\", \"기타\"]\n    negative: bool",
  "class MemoTag(BaseModel):\n    topic: Literal[\"처리 지연\", \"결제 오류\", \"수수료\", \"혜택\", \"기타\"]\n    negative: bool"),
 ("주제는 다섯 개 중 하나, 부정 여부는", "주제는 다섯 개 중 하나, 불만 여부는"),
 ("-> ReviewTag | None", "-> MemoTag | None"),
 ("다음 이커머스 리뷰(포르투갈어)의 주제와 부정 여부를 분류해.", "다음 카드 민원 메모의 주제와 불만 여부를 분류해."),
 ("output_format=ReviewTag", "output_format=MemoTag"),
 ("sample = rev.sample(100, random_state=0)\nsample[\"llm\"] = [tag(t) for t in sample.review_comment_message]",
  "sample = q.sample(100, random_state=0)                # q: 텍스트 분석 절 실습 탭의 민원 메모 표\nsample[\"llm\"] = [tag(t) for t in sample.memo]"),
 ("별점 라벨과의 일치율을 재고", "만족도 라벨(1~2점 = 불만)과의 일치율을 재고"),
]
REV = [
 ("ALLOWED = [\"배송\", \"품질\", \"가격\", \"기타\"]", "ALLOWED = [\"지연\", \"결제\", \"수수료\", \"기타\"]"),
 ("T = {\"배송\": [\"배송이 너무 늦어요\", \"택배가 안 와요\", \"도착이 일주일 걸렸어요\"], \"품질\": [\"금방 고장 났어요\", \"마감이 엉망이에요\", \"재질이 별로예요\"],\n     \"가격\": [\"너무 비싸요\", \"가격 대비 별로예요\", \"할인이 없네요\"], \"기타\": [\"그냥 그래요\", \"문의 답이 없어요\", \"포장은 괜찮아요\"]}",
  "T = {\"지연\": [\"환불이 너무 늦어요\", \"처리가 일주일째 안 돼요\", \"답변이 아직 없어요\"], \"결제\": [\"결제가 두 번 됐어요\", \"승인이 자꾸 거절돼요\", \"취소했는데 청구됐어요\"],\n     \"수수료\": [\"연회비가 너무 비싸요\", \"수수료 설명이 없었어요\", \"할부 이자가 생각보다 커요\"], \"기타\": [\"그냥 문의드려요\", \"카드 디자인 바꾸고 싶어요\", \"주소 변경했어요\"]}"),
 ("reviews = pd.DataFrame({\"review_comment_message\":", "reviews = pd.DataFrame({\"memo\":"),
 ("다음 예시처럼 리뷰를 배송/품질/가격/기타 중 하나로 분류해.", "다음 예시처럼 민원 메모를 지연/결제/수수료/기타 중 하나로 분류해."),
 ("리뷰: {text}", "메모: {text}"),
 ("split(\"리뷰: \")", "split(\"메모: \")"),
 ("(예: '배송 지연', '배송.')", "(예: '지연 문제', '지연.')"),
 ("out = g.choice([out + \" 지연\", out + \".\", f\"'{out}'\"])", "out = g.choice([out + \" 문제\", out + \".\", f\"'{out}'\"])"),
 ("사람 라벨(label_human)이 붙은 연습 리뷰 600건과", "사람 라벨(label_human)이 붙은 연습 민원 메모 600건과"),
 ("같은 리뷰도 실행마다", "같은 메모도 실행마다"),
 ("EVAL[\"llm\"] = EVAL.review_comment_message.map(label)", "EVAL[\"llm\"] = EVAL.memo.map(label)"),
 ("print(\"배송 불만 비율:\", round((EVAL.llm == \"배송\").mean(), 3))", "print(\"처리 지연 불만 비율:\", round((EVAL.llm == \"지연\").mean(), 3))"),
 ("이 '배송 불만 비율'이 맞는지 무엇으로 알 수 있을까요? 출력이 '배송'이 아니라 '배송 지연'이나 '배송.'으로 오면",
  "이 '처리 지연 불만 비율'이 맞는지 무엇으로 알 수 있을까요? 출력이 '지연'이 아니라 '지연 문제'나 '지연.'으로 오면"),
 ("허용 라벨 밖의 출력('배송 지연', '배송.')을", "허용 라벨 밖의 출력('지연 문제', '지연.')을"),
 ("LLM 리뷰 분류 노트북", "LLM 민원 분류 노트북"),
]
out = s; done = []
for key, a, b in sorted(spans(s), key=lambda x: -x[1]):
    if key == "q4-llm": e = rep_in(json.loads(s[a:b]), LLM)
    elif key == "q4-review" and a > 300000: e = rep_in(json.loads(s[a:b]), REV)
    elif key == "q4-review": e = rep_in(json.loads(s[a:b]), [("LLM 리뷰 분류 노트북", "LLM 민원 분류 노트북")])
    else: continue
    out = out[:a] + json.dumps(e, ensure_ascii=False) + out[b:]; done.append((key, a))
open(p, "w", encoding="utf-8").write(out); print(done)
