from __future__ import annotations

import math
from heapq import heappop, heappush
from typing import Iterable

from .base import AlgorithmParam, AlgorithmResult, AlgorithmSpec, AlgorithmStep, PathfindingAlgorithm
from .registry import register_algorithm
from .runner import result_from_steps
from ..errors import AlgorithmError
from ..graph import Graph


class AStarAlgorithm(PathfindingAlgorithm):
    spec = AlgorithmSpec(
        name="astar",
        description="A* with spatial heuristic (needs target)",
        inputs=[
            AlgorithmParam(name="start", type="node_id", required=True),
            AlgorithmParam(name="target", type="node_id", required=True),
        ],
        output_kind="single_path",
        constraints={"non_negative": True, "requires_target": True},
    )
    pseudocode = [
        "function a_star(graph, start, target):",
        "  for each node v: g[v] = ∞",
        "  g[start] = 0",
        "  open = {start}  (ordered by f = g + h)",
        "  while open is not empty:",
        "    u = open node with smallest f = g + h",
        "    if u is settled: continue",
        "    settle u  (remove from open)",
        "    if u = target: break",
        "    for each edge (u, v, weight):",
        "      if v is settled: skip edge",
        "      if g[u] + weight < g[v]:",
        "        g[v] = g[u] + weight; prev[v] = u; queue v",
        "      else: keep g[v]  (no improvement)",
        "  return g, prev",
    ]
    step_line_map = {
        ("visit", None): [5, 7],
        ("relax", None): [11, 12],
        ("skip", "visited"): [10],
        ("skip", "worse"): [11, 13],
        ("final", "target_found"): [8, 14],
        ("final", "unreachable"): [4, 14],
        ("final", None): [14],
    }

    @staticmethod
    def _prepare(
        graph: Graph, target: str
    ) -> tuple[int, dict[float, int], dict[str, int], float]:
        """Bound the change in distance to this target across each edge.

        For h(v) = c * radius(v), consistency requires c * (radius(u) -
        radius(v)) <= weight(u, v). Only a positive decrease constrains c.
        Keep the limiting ratio as integers so even rounded radii are safe.
        """
        edges = graph.edges()
        goal = graph.get_node_position(target)
        radius = {node.id: math.dist((node.x, node.y), goal) for node in graph.nodes()}
        if not all(map(math.isfinite, radius.values())):
            radius = dict.fromkeys(radius, 0.0)

        weights = {e.weight for e in edges}
        unit, ticks = _units(weights | set(radius.values()))
        distance = {node: ticks[r] for node, r in radius.items()}
        numerator, denominator = 0, 0
        for edge in edges:
            if edge.weight < 0:
                raise AlgorithmError("A* does not support negative weights.")
            drop = distance[edge.start] - distance[edge.end]
            if not graph.directed:
                drop = abs(drop)
            weight = ticks[edge.weight]
            if drop > 0 and (not denominator or weight * denominator < numerator * drop):
                numerator, denominator = weight, drop

        scale = _display(numerator, denominator) if denominator else 0.0
        if not scale or not math.isfinite(scale):
            return unit, ticks, dict.fromkeys(radius, 0), 0.0

        # Share the denominator between g and h. No rounded quotient enters the queue.
        cost = {w: ticks[w] * denominator for w in weights}
        h = {node: r * numerator for node, r in distance.items()}
        return unit * denominator, cost, h, scale

    def solve(self, graph: Graph, params: dict) -> AlgorithmResult:
        steps = list(self.iter_steps(graph, params))
        return result_from_steps(steps, graph.get_nodes(), params["start"], params["target"], "single_path")

    def iter_steps(self, graph: Graph, params: dict,
                   mode: str = "delta") -> Iterable[AlgorithmStep]:
        start = params.get("start")
        if start is None:
            raise AlgorithmError("Missing required parameter: start")
        target = params.get("target")
        if target is None:
            raise AlgorithmError("A* requires a target.")

        adjacency = graph.to_adjacency_dict()
        if start not in adjacency:
            raise AlgorithmError(f"Start node '{start}' not found.")
        if target not in adjacency:
            # Guard here (unlike Dijkstra's tolerant miss) because the heuristic
            # needs the target's position; a raw lookup would raise ValueError
            # past the UI's AlgorithmError handler.
            raise AlgorithmError(f"Target node '{target}' not found.")

        unit, cost, h, scale = self._prepare(graph, target)

        unvisited = set(adjacency)
        g: dict[str, int] = {start: 0}
        # Lower priorities replace older entries lazily. Each node settles once.
        queue = [(h[start], start != target, h[start], start)]

        def distance(node: str) -> float:
            return _display(g[node], unit) if node in g else math.inf

        while queue:
            priority, _, estimate, current = heappop(queue)
            if current not in unvisited:
                continue
            unvisited.remove(current)
            current_g = g[current]
            if current == target and not math.isfinite(distance(current)):
                raise AlgorithmError("Shortest path cost exceeds the floating-point range.")

            payload = {"h": _display(estimate, unit), "f": _display(priority, unit)}
            if mode == "snapshot":
                payload["distances"] = {v: distance(v) for v in adjacency}
                payload["frontier"] = list(unvisited)

            yield {
                "kind": "visit",
                "node": current,
                "edge": None,
                "old_distance": None,
                "new_distance": distance(current),
                "payload": payload,
            }

            if current == target:
                break

            for neighbor, weight in adjacency[current]:
                new_g = current_g + cost[weight]
                old = distance(neighbor)
                kind = "skip"
                if neighbor not in unvisited:
                    details = {"reason": "visited"}
                elif neighbor in g and new_g >= g[neighbor]:
                    details = {"reason": "worse"}
                else:
                    kind = "relax"
                    g[neighbor] = new_g
                    heappush(queue, (new_g + h[neighbor], neighbor != target, h[neighbor], neighbor))
                    details = None
                    if mode == "snapshot":
                        details = {"distances": {v: distance(v) for v in adjacency}}
                yield {
                    "kind": kind,
                    "node": neighbor,
                    "edge": (current, neighbor),
                    "old_distance": old,
                    "new_distance": _display(new_g, unit),
                    "payload": details,
                }

        final_distance = distance(target)
        reason = "target_found" if final_distance < float("inf") else "unreachable"
        yield {
            "kind": "final",
            "node": target,
            "edge": None,
            "old_distance": None,
            "new_distance": final_distance,
            "payload": {"reason": reason, "heuristic_scale": scale},
        }


def _units(values: Iterable[float]) -> tuple[int, dict[float, int]]:
    """Binary floats have power-of-two denominators, so the largest is a common denominator."""
    ratios = {v: v.as_integer_ratio() for v in values}
    unit = max((den for _, den in ratios.values()), default=1)
    return unit, {v: num * (unit // den) for v, (num, den) in ratios.items()}


def _display(ticks: int, unit: int) -> float:
    try:
        return ticks / unit
    except OverflowError:
        return math.inf


try:
    register_algorithm(AStarAlgorithm.spec, AStarAlgorithm)
except ValueError:
    pass
