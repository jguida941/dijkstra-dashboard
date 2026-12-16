"""All displays should agree on the order of the represented costs."""

from dijkstra_dashboard.ui.narration import describe_step, describe_summary


def test_comparison_preserves_distinct_costs():
    step = dict(kind="relax", edge=("S", "T"), node="T", old_distance=1234567.0, new_distance=1234566.5)
    text = describe_step(step, str, "astar")[0]
    assert "1234566.5 < 1234567" in text, text
    step.update(kind="skip", old_distance=1234566.5, new_distance=1234567.0)
    assert "1234567 ≥ 1234566.5" in describe_step(step, str, "astar")[0]


def test_integer_comparisons():
    step = dict(kind="relax", node="T", edge=("A", "T"), old_distance=4, new_distance=3)
    assert describe_step(step, str, "astar") == ("Relax A→T: 3 < 4 → update, prev[T]=A.", "success")
    step.update(kind="skip", old_distance=3, new_distance=4)
    assert "4 ≥ 3" in describe_step(step, str, "astar")[0]


def test_visit():
    step = dict(kind="visit", node="B", new_distance=float("inf"), payload={"h": 0.0, "f": float("inf")})
    text = describe_step(step, str, "astar")[0]
    assert "d=overflow" in text and "f=overflow" in text and "h=0" in text, text


def test_ordinary_visit():
    step = dict(kind="visit", node="B", new_distance=4, payload={"h": 1, "f": 5})
    assert describe_step(step, str, "astar")[0] == "Visit B (d=4, f=5, h=1)."


def test_summary_cost():
    summary = dict(algorithm="astar", distance=1234566.5, path=["S", "T"])
    assert describe_summary(summary, str)[0][0] == "Path: S → T (cost 1234566.5)"
