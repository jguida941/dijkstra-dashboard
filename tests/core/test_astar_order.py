"""Minimum total weight must survive coordinate and cost representation changes."""

import json
import math
from fractions import Fraction

from dijkstra_dashboard.core.algorithms.astar import AStarAlgorithm
from dijkstra_dashboard.core.graph import Graph


def _two_routes(positions, weights, direct):
    nodes = "S" + "ABCDEF"[: len(weights) - 1] + "T"
    graph = Graph(directed=True)
    for name, x in zip(nodes, positions, strict=True):
        graph.add_node(name, x=x, y=0)
    for a, b, weight in zip(nodes[:-1], nodes[1:], weights, strict=True):
        graph.add_edge(a, b, weight)
    graph.add_edge("S", "T", direct)
    graph = Graph.from_dict(json.loads(json.dumps(graph.to_dict())))
    costs = {(a, b): Fraction(w) for a, b, w in graph.get_edges()}
    assert len(costs) == len(weights) + 1
    totals = {nodes: sum(costs[pair] for pair in zip(nodes, nodes[1:])), "ST": costs["S", "T"]}
    result = AStarAlgorithm().solve(graph, {"start": "S", "target": "T"})
    return totals, "".join(result.path), result.distance


def test_cost_order():
    n = 2**53
    cases = [
        ([0, 1.5e-9, 2e-9], [1, 0], 1.1),
        ([0, 1.5e-9, 2e-9], [1, 0.01], 1.1),
        ([1e-13, 0, 9e-12], [0.5, 3], math.nextafter(3.5, math.inf)),
        ([0] * 6, [n, 1, 1, 1, 1], n + 2),
        ([0, 1, 0, -(n + 2)], [3, 1, n + 2], n + 8),
        ([5, 4, 3, 2, 0], [n + 2, 1, 1, 2], n + 8),
        ([0, 0, 0, 0, 3, 2, 1, 0], [n, 3, 3, 3, 1, 1, 1], n + 14),
    ]
    results = [_two_routes(*case) for case in cases]
    wrong = [
        (costs, route, value)
        for costs, route, value in results
        if costs.get(route) != min(costs.values()) or value != float(min(costs.values()))
    ]
    assert not wrong, wrong


def test_direct_indirect_and_tied_routes():
    for direct in (1, 2, 3):
        costs, route, value = _two_routes([0, 1, 2], [1, 1], direct)
        assert costs[route] == value == min(2, direct)
    n = 2**53
    assert _two_routes([0] * 6, [1, 1, 1, 1, n], n + 2)[1:] == ("ST", n + 2)


def test_guidance():
    for shift in (0.0, 0.25, 0.5):
        graph = Graph(True)
        for v, x in zip("SABT", [0, 1, 2, 4]):
            graph.add_node(v, x=x + shift)
        for a, b, w in [("S", "A", 1), ("S", "B", 1), ("A", "T", 3), ("B", "T", 3)]:
            graph.add_edge(a, b, w)
        visits = {
            s["node"]: s["payload"]["h"]
            for s in AStarAlgorithm().iter_steps(graph, dict(start="S", target="T"))
            if s["kind"] == "visit"
        }
        assert (visits["A"], visits["B"], list(visits)) == (1.5, 1.0, list("SBAT")), repr(visits)


def test_guidance_on_a_single_edge():
    graph = Graph(True)
    for v, x in zip("ST", [0, 4]):
        graph.add_node(v, x=x)
    graph.add_edge("S", "T", 4)
    steps = list(AStarAlgorithm().iter_steps(graph, dict(start="S", target="T")))
    assert steps[0]["payload"]["h"] == 4 and steps[-1]["payload"]["heuristic_scale"] == 1


def test_near_goal_estimate():
    graph = Graph(True)
    for node, x in zip("SAT", (-(2.0**70), -1.0, 0.0)):
        graph.add_node(node, x=x)
    graph.add_edge("S", "A", 1)
    graph.add_edge("A", "T", 1)
    graph.add_edge("S", "T", 3)
    visits = {
        s["node"]: s["payload"]["h"]
        for s in AStarAlgorithm().iter_steps(graph, dict(start="S", target="T"))
        if s["kind"] == "visit"
    }
    assert visits["A"] == 2.0**-70


def test_only_edges_approaching_the_goal_constrain_guidance():
    for directed, edge, expected in [
        (True, ("C", "D"), 1),
        (True, ("T", "D"), 1),
        (True, ("C", "T"), 0),
        (False, ("T", "D"), 0),
    ]:
        graph = Graph(directed)
        for node, x, y in [("S", 0, 0), ("A", 1, 0), ("T", 2, 0), ("B", 0, 1), ("C", 2, 1), ("D", 2, -1)]:
            graph.add_node(node, x=x, y=y)
        for start, end, cost in [("S", "A", 1), ("A", "T", 1), ("S", "T", 3), ("S", "B", 0.1)]:
            graph.add_edge(start, end, cost)
        graph.add_edge(*edge, 0)
        steps = list(AStarAlgorithm().iter_steps(graph, {"start": "S", "target": "T"}))
        assert steps[-1]["new_distance"] == 2
        assert steps[-1]["payload"]["heuristic_scale"] == expected
        visits = [s["node"] for s in steps if s["kind"] == "visit"]
        assert ("B" in visits) == (expected == 0)


def test_weights_survive_rescaling_and_graph_edits():
    graph = Graph(True)
    for node in "SAT":
        graph.add_node(node)
    graph.add_edge("S", "A", 1)
    graph.add_edge("A", "T", 0.01)
    graph.add_edge("S", "T", 1.1)
    algorithm = AStarAlgorithm()
    params = {"start": "S", "target": "T"}
    for scale in (1.0, 1e-9, 2.0**-500):
        graph.set_node_position("A", 1.5 * scale, 0)
        graph.set_node_position("T", 2 * scale, 0)
        assert algorithm.solve(graph, params).path == ["S", "A", "T"]
    graph.update_edge("A", "T", 1)
    assert algorithm.solve(graph, params).path == ["S", "T"]
