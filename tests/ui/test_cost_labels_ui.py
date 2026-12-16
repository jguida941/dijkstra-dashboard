import math

from PyQt6.QtCore import Qt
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
