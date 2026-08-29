from tracing.cost_tracker import compute_cost


def test_compute_cost_basic():
    # 1M input tokens + 1M output tokens at default $3/$15 per 1M
    cost = compute_cost(1_000_000, 1_000_000)
    assert abs(cost - 18.00) < 1e-6


def test_compute_cost_zero():
    assert compute_cost(0, 0) == 0.0
