import math
from itertools import combinations

import pytest
from PyQt6.QtCore import QPoint, Qt
from PyQt6.QtTest import QTest

from dijkstra_dashboard.core.graph import Graph
from dijkstra_dashboard.ui.main_window import MainWindow


def test_long_weight_leaves_node_accessible(qtbot, monkeypatch):
    window = MainWindow()
    qtbot.addWidget(window)
    graph = Graph(True)
    for name, x, y in [("S", 0, 0), ("T", 180, 0), ("X", 40, -20), ("V", 180, 120), ("B", 0, 120)]:
        graph.add_node(name, x=x, y=y)
    weight = math.nextafter(2.0, 0.0)
    graph.add_edge("S", "T", weight)
    graph.add_edge("S", "B", 1)
    graph.add_edge("B", "T", 2)
    view = window.graph_view
    view.set_graph(graph)
    window.show()
    qtbot.waitExposed(window)
    edge = view.edges["S", "T"]
    assert not edge.label.collidesWithItem(view.nodes["X"])
    assert edge.label.toolTip() == edge.toolTip() == str(weight)
    assert edge.label._text.startswith("≈")
    assert len(edge.label._text) < len(str(weight))
    clicked = []
    monkeypatch.setattr(view, "_rename_node", lambda node: clicked.append(node.node_id))
    monkeypatch.setattr(view, "_edit_edge_weight", lambda edge: clicked.append("edge"))

    for item in (view.nodes["X"], view.edges["S", "T"].label):
        point = view.mapFromScene(item.scenePos())
        assert view.viewport().rect().contains(point)
        QTest.mouseDClick(view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, point)
    assert clicked == ["X", "edge"]

    assert window.playback.load_run(graph, "astar", {"start": "S", "target": "T"})
    window.playback.seek(window.playback.total)
    table = window.inspector.table
    row = next(i for i in range(table.rowCount()) if table.item(i, 0).text() == "T")
    assert table.item(row, 1).toolTip() == table.item(row, 1).text() == str(weight)
    window.close()


def test_weight_tooltip_changes_within_one_caption(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)
    edge = next(iter(window.graph_view.edges.values()))
    weight = math.nextafter(2.0, 0.0)
    edge.set_weight(weight)
    caption = edge.label._text
    adjacent = math.nextafter(weight, 0.0)
    edge.set_weight(adjacent)
    assert edge.label._text == caption
    assert edge.label.toolTip() == edge.toolTip() == str(adjacent)
    edge.set_weight(2)
    assert edge.label.toolTip() == edge.label._text == "2"


def _triangle(qtbot, xs):
    window = MainWindow()
    qtbot.addWidget(window)
    window.resize(1200, 780)
    window.show()
    qtbot.waitExposed(window)
    graph = Graph(True)
    for name, x in zip("SAT", xs, strict=True):
        graph.add_node(name, x=x, y=0)
    graph.add_edge("S", "A", 1)
    graph.add_edge("A", "T", 0)
    graph.add_edge("S", "T", 1.1)
    original = graph.to_dict()
    window.graph_view.set_graph(graph)
    window.undo_stack.clear()
    return window, original


def _check_targets(view):
    labels = [edge.label for edge in view.edges.values()]
    nodes = list(view.nodes.values())
    for left, right in combinations(nodes + labels, 2):
        assert not left.collidesWithItem(right)
    for item in nodes + labels:
        point = view.mapFromScene(item.scenePos())
        hit = view.itemAt(point)
        assert hit is item or hit.parentItem() is item


@pytest.mark.parametrize("xs", [
    (0, 1.5e-9, 2e-9),
    (0, 0, 0),
    (0.499999999, 0.5000000005, 0.500000001),
    (0, 1.5e-9, 100),
    (0, 150, 300),
])
def test_close_layout_preserves_positions_and_click_targets(qtbot, xs):
    window, original = _triangle(qtbot, xs)
    view = window.graph_view
    for change in (view.reset_zoom, view.fit_to_content):
        change()
        _check_targets(view)
    if xs == (0, 150, 300):
        assert [view.nodes[n].scenePos().x() for n in "SAT"] == list(xs)
    graph = view.get_graph()
    assert window.playback.load_run(graph, "astar", {"start": "S", "target": "T"})
    window.playback.seek(window.playback.total)
    assert window.playback._result.path == ["S", "A", "T"]
    assert window.playback._result.distance == 1
    assert graph.to_dict() == original
    assert window.undo_stack.count() == 0
    window.close()


def test_drag_and_redo_keep_the_right_weight_editable(qtbot, monkeypatch):
    window, before = _triangle(qtbot, (0, 1.5e-9, 2e-9))
    view = window.graph_view
    viewport = view.viewport()
    left = Qt.MouseButton.LeftButton
    plain = Qt.KeyboardModifier.NoModifier
    start = view.mapFromScene(view.nodes["A"].scenePos())
    end = start + QPoint(45, 35)
    QTest.mousePress(viewport, left, plain, start)
    QTest.mouseMove(viewport, end, 20)
    QTest.mouseRelease(viewport, left, plain, end)
    after = view.get_graph().to_dict()
    assert after["nodes"]["A"] != before["nodes"]["A"]
    for name in "ST":
        assert after["nodes"][name] == before["nodes"][name]
    window.undo_stack.undo()
    assert view.get_graph().to_dict() == before
    window.undo_stack.redo()
    assert view.get_graph().to_dict() == after
    clicked = []
    monkeypatch.setattr(view, "_edit_edge_weight", clicked.append)
    for edge in view.edges.values():
        point = view.mapFromScene(edge.label.scenePos())
        QTest.mouseDClick(viewport, left, plain, point)
        assert clicked.pop() is edge
    window.close()
