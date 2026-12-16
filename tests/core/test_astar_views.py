import math

import pytest
from dijkstra_dashboard.core.algorithms.astar import AStarAlgorithm
from dijkstra_dashboard.core.graph import Graph
from dijkstra_dashboard.ui.narration import describe_step


@pytest.mark.parametrize(
    "last, direct",
    [
        (0.5, math.nextafter(1.0, math.inf)),
        (math.nextafter(0.5, 0.0), 1.0),
    ],
)
def test_improvement_with_close_projected_costs(last, direct):
    g = Graph(directed=True)
    for node in "SAT":
        g.add_node(node)
    g.add_edge("S", "A", 0.5)
    g.add_edge("A", "T", last)
    g.add_edge("S", "T", direct)
    steps = list(AStarAlgorithm().iter_steps(g, {"start": "S", "target": "T"}))
    update = next(s for s in steps if s["kind"] == "relax" and s["edge"] == ("A", "T"))
    text, role = describe_step(update, str, "astar")
    assert role == "success" and "prev[T]=A" in text
    if " < " in text:
        left, right = text.split(": ")[1].split(" →")[0].split(" < ")
        assert float(left) < float(right), text
    else:
        assert "lower cost" in text
