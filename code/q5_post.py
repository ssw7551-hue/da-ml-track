"""5권: 절 교체 밖의 문구 수정."""
P = {}
P["q5-test"] = [
    ("body", "├─ src/olist/", "├─ src/kcard/"),
    ("body", "노트북은 `from olist.metrics import aov`처럼", "노트북은 `from kcard.metrics import avg_ticket`처럼"),
    ("body", '''# src/olist/metrics.py
def aov(revenue: float, orders: int) -> float:
    if orders <= 0:
        raise ValueError("orders must be positive")
    return revenue / orders''', '''# src/kcard/metrics.py
def avg_ticket(amount: float, n_txn: int) -> float:      # 건당 평균 이용금액
    if n_txn <= 0:
        raise ValueError("n_txn must be positive")
    return amount / n_txn'''),
    ("body", '''from olist.metrics import aov

def test_aov_basic():
    assert aov(300.0, 3) == 100.0

def test_aov_zero_orders():
    with pytest.raises(ValueError):
        aov(100.0, 0)

@pytest.mark.parametrize("rev, n, expected", [(0, 1, 0), (10, 4, 2.5)])
def test_aov_cases(rev, n, expected):
    assert aov(rev, n) == pytest.approx(expected)''', '''from kcard.metrics import avg_ticket

def test_avg_ticket_basic():
    assert avg_ticket(300.0, 3) == 100.0

def test_avg_ticket_zero_txn():
    with pytest.raises(ValueError):
        avg_ticket(100.0, 0)

@pytest.mark.parametrize("amt, n, expected", [(0, 1, 0), (10, 4, 2.5)])
def test_avg_ticket_cases(amt, n, expected):
    assert avg_ticket(amt, n) == pytest.approx(expected)'''),
    ("body", '''def test_join_keeps_grain(orders, pays):
    out = add_payments(orders, pays)
    assert len(out) == len(orders)
    assert out.order_id.is_unique''', '''def test_join_keeps_grain(txns, cards):
    out = add_card_info(txns, cards)
    assert len(out) == len(txns)
    assert out.txn_id.is_unique'''),
    ("body", "한 고객 여러 주문", "한 고객 여러 거래"),
]
P["q5-py"] = [
    ("meta", "주문 목록 `[(주문ID, 고객ID, 금액), ...]`을 받아 고객별 주문 수와 총액을 `{고객ID: (주문 수, 총액)}`으로", "거래 목록 `[(거래ID, 고객ID, 금액), ...]`을 받아 고객별 거래 수와 총액을 `{고객ID: (거래 수, 총액)}`으로"),
    ("meta", "주문 목록 `[(주문ID, 고객ID, 금액), ...]`에서 고객별 '첫 주문 금액'과 '주문 수'를 `{고객ID: (첫 금액, 주문 수)}`로", "거래 목록 `[(거래ID, 고객ID, 금액), ...]`에서 고객별 '첫 거래 금액'과 '거래 수'를 `{고객ID: (첫 금액, 거래 수)}`로"),
    ("meta", "주문 시각 기준으로 먼저 정렬", "승인 시각 기준으로 먼저 정렬"),
]
P["q5-linalg"] = [("body", "(예: 총액 = 상품가 + 배송비)", "(예: 청구액 = 이용금액 − 할인액)")]
P["q5-mle"] = [("body", "# 시간당 주문 수", "# 시간당 승인 건수"), ("body", "시간당 주문 수가 '평소대로 3.0건'인지", "시간당 승인 건수가 '평소대로 3.0건'인지")]
