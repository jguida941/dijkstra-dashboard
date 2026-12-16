"""Paths reflect reachability even when their projected costs exceed float range."""

import sys

from dijkstra_dashboard.core.algorithms.astar import AStarAlgorithm
from dijkstra_dashboard.core.graph import Graph


def _solve(a, b, direct=None):
    graph = Graph(True)
    for node in "SABT":
        graph.add_node(node)
    graph.add_edge("S", "A", a)
    graph.add_edge("A", "B", b)
    if direct is not None:
        graph.add_edge("S", "B", direct)
    return AStarAlgorithm().solve(graph, {"start": "S", "target": "T" if direct is None else "B"})


def test_projected_path():
    result = _solve(sys.float_info.max, sys.float_info.max)
    assert result.visited_order == ["S", "A", "B"]
    assert result.distances["B"] == result.distances["T"] == float("inf")
    assert result.paths["B"] == ["S", "A", "B"] and not result.paths["T"]


def test_side_path_and_direct_route():
    result = _solve(1, 2)
    assert result.paths["B"] == ["S", "A", "B"] and not result.paths["T"]
    assert _solve(1, 2, 2).path == ["S", "B"]
    assert _solve(1, 2, 4).path == ["S", "A", "B"]


def test_range_error_does_not_mean_disconnected():
    import pytest
    from dijkstra_dashboard.core.errors import AlgorithmError

    largest = sys.float_info.max
    graph = Graph(True)
    for node in "SAT":
        graph.add_node(node)
    graph.add_edge("S", "A", largest / 2)
    graph.add_edge("A", "T", largest)
    params = {"start": "S", "target": "T"}
    with pytest.raises(AlgorithmError, match="range"):
        AStarAlgorithm().solve(graph, params)
    graph.add_edge("S", "T", largest)
    result = AStarAlgorithm().solve(graph, params)
    assert result.path == ["S", "T"] and result.distance == largest
