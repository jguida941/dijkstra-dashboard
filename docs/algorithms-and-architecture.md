# Algorithms and architecture

The four algorithms run on the same graph and emit steps that the inspector can replay. Choose an algorithm based on what you want the path to minimize.

## Algorithms

| Algorithm | What it optimizes | Requirements |
| --- | --- | --- |
| [Dijkstra](../src/dijkstra_dashboard/core/algorithms/dijkstra.py) | Total edge weight | Non-negative weights |
| [Breadth-first search (BFS)](../src/dijkstra_dashboard/core/algorithms/bfs.py) | Number of edges (hops) | Ignores weights |
| [Bellman–Ford](../src/dijkstra_dashboard/core/algorithms/bellman_ford.py) | Total edge weight, including negative weights | Reports a negative cycle reachable from the start |
| [A*](../src/dijkstra_dashboard/core/algorithms/astar.py) | Total edge weight, guided by node positions | Non-negative weights and a target |

**Dijkstra** settles the unvisited node with the smallest tentative distance and relaxes its outgoing edges. A relaxation replaces the best-known route to a neighbor when the new route costs less. With a target selected, the search stops when it settles that target. Negative edge weights raise an error.

**BFS** explores nodes in first-in, first-out order. On the built-in demo from A to E, BFS takes the direct edge in one hop, with edge weight 11. Dijkstra takes A → C → E, with total weight 8. The two results illustrate what their distance tables measure.

**Bellman–Ford** relaxes every edge for up to `|V| − 1` passes, where `|V|` is the number of nodes. It processes undirected edges in both directions and stops early if a pass changes nothing. If an edge from a reachable node can still improve in the final check, the app reports a negative cycle.

**A\*** chooses the smallest priority `f = g + h` from a heap. The known route to a node costs `g`. The estimate `h` is its straight-line distance to the target multiplied by a scale chosen for this search. Moving a node can change the order of visits. Edge weights determine the cost of a route.

For example, an edge that moves 2 units closer to the target and costs 3 limits the scale to 1.5. An edge that moves sideways or away from the target imposes no limit in that direction. For undirected edges, both directions count. The search uses the smallest such limit, even for very small movements. If there is no usable limit, the scale is zero.

This makes the estimate **consistent**. On every edge from u to v, the estimate can fall by at most the edge weight. Since the target estimate is zero, the search can stop when the target is settled. The algorithm calculates one distance per node and uses the same values to bound the scale and order the queue. It keeps the scale as a ratio for comparisons. If the layout cannot provide finite distances or the scale cannot be displayed as a positive finite number, the search runs without geometric guidance.

Graph weights are stored as floating-point numbers. A\* compares their sums in exact common units and rounds only for display and result fields. Different totals can round to the same number, so the inspector can show an improvement even when a label stays the same. Dijkstra and Bellman–Ford currently round after each addition and can disagree on very close routes. If the shortest cost rounds to infinity, A\* reports a range error. A sum just above the largest finite float may still round to that value. A side node whose cost overflows remains reachable.

Preparation takes O(V + E) arithmetic operations. Each improved route adds a heap entry. Old entries are skipped after settlement. The search uses O((V + E) log(E + 2)) operations and O(V + E) space before playback and path reconstruction. Execution time depends on integer size and the number of distinct weights. In a snapshot, `frontier` lists all unsettled nodes. The heap contains pending entries for discovered nodes and can include older entries for nodes already settled.

## Architecture

| Part | How it works |
| --- | --- |
| [Graph and algorithms](../src/dijkstra_dashboard/core/) | The core contains the graph model, algorithms, sample graphs, and random generator. It runs and can be tested without Qt. PyQt6 widgets live in the [UI package](../src/dijkstra_dashboard/ui/). |
| [Step events and results](../src/dijkstra_dashboard/core/algorithms/runner.py) | Each algorithm’s `iter_steps` emits typed `visit`, `relax`, `skip`, and `final` events. `apply_steps` and `result_from_steps` use that stream to reconstruct distances, predecessors, paths, and visit order. |
| [Playback and scrubbing](../src/dijkstra_dashboard/ui/playback_controller.py) | `PlaybackController` owns the trace. Seeking to a position or stepping back replays `steps[:index]` from the beginning. The canvas draws the resulting `RenderFrame`, so reaching the same position produces the same view. |
| [Inspector](../src/dijkstra_dashboard/ui/inspector_panel.py) | Each algorithm defines pseudocode and a `step_line_map` from event kind and reason to highlighted lines. The [narration formatters](../src/dijkstra_dashboard/ui/narration.py) are pure functions with [tests that check the wording](../tests/core/test_narration.py). |
| [Undo and redo](../src/dijkstra_dashboard/ui/undo.py) | Graph edits store before-and-after snapshots on a Qt `QUndoStack`. Restoring a snapshot uses the same `set_graph` path as opening a file. |
| [Theme engine](../src/dijkstra_dashboard/ui/theme.py) | `ThemeManager` builds the Qt palette and stylesheet from immutable `Theme` definitions with per-state node and edge styles. It emits `theme_changed`, remembers the selection in a JSON config, and saves custom themes as JSON files. |

For a compact, commented walkthrough of Dijkstra, read the [teaching implementation](../lessons/shortest_path.py). It is the basis for the pseudocode in the inspector.

[Using the visualizer](usage.md) · [Quick start and screenshots](../README.md)
