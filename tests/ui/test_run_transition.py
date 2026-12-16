"""An unsuccessful search must retire the previous run and allow a retry."""

import sys

from dijkstra_dashboard.core.graph import Graph
from dijkstra_dashboard.ui.main_window import MainWindow


def _window(final):
    w = MainWindow()
    g = Graph(True)
    for i, v in enumerate("SABT"):
        g.add_node(v, x=100 * i)
    g.add_edge("S", "A", sys.float_info.max)
    g.add_edge("A", final, sys.float_info.max)
    w.graph_view.set_graph(g)
    panel = w.controls_panel
    for combo, value in ((panel.start_combo, "S"), (panel.target_combo, "T")):
        combo.setCurrentIndex(combo.findData(value))
    return w


def _run(w, name):
    panel = w.controls_panel
    panel.algorithm_combo.setCurrentIndex(panel.algorithm_combo.findData(name))
    panel.run_button.click()
    w.playback.pause()
    w.playback.seek(w.playback.total)


def test_negative_edge_clears_previous_run(qapp):
    w = _window("T")
    try:
        w.graph_view.get_graph().update_edge("S", "A", -1)
        w.graph_view.get_graph().update_edge("A", "T", 3)
        _run(w, "bfs")
        assert w.playback.is_loaded and w.controls_panel.timeline_slider.isEnabled()
        _run(w, "astar")
        assert (
            not w.playback.is_loaded and "negative" in w.notice_label.text() and not w.notice_label.isHidden()
        )
        assert not w.controls_panel.timeline_slider.isEnabled() and w.inspector.table.rowCount() == 0, (
            "old answer"
        )
        _run(w, "bfs")
        assert w.playback.is_loaded and w.controls_panel.timeline_slider.isEnabled()
        assert w.notice_label.isHidden(), "previous error still visible"
    finally:
        w.close()


def test_successful_run_loads_table(qapp):
    w = _window("T")
    try:
        w.graph_view.get_graph().update_edge("S", "A", 1)
        w.graph_view.get_graph().update_edge("A", "T", 2)
        _run(w, "astar")
        assert w.playback.is_loaded and w.controls_panel.timeline_slider.isEnabled()
        assert w.notice_label.isHidden() and w.inspector.table.rowCount() == 4
    finally:
        w.close()


def test_large_side(qapp):
    w = _window("B")
    try:
        _run(w, "astar")
        table = w.inspector.table
        rows = {table.item(i, 0).text(): table.item(i, 3).text() for i in range(table.rowCount())}
        assert rows["T"] == "unreachable"
        assert rows["B"] == "cost out of range" and w.graph_view.nodes["B"]._state != "unreachable", str(rows)
        assert w.graph_view.nodes["B"].badge.text() == "overflow"
    finally:
        w.close()


def test_range_error_clears_previous_run(qapp):
    w = _window("T")
    try:
        _run(w, "bfs")
        assert w.playback.is_loaded and w.controls_panel.timeline_slider.isEnabled()
        _run(w, "astar")
        assert not w.playback.is_loaded and "range" in w.notice_label.text() and not w.notice_label.isHidden()
        assert not w.controls_panel.timeline_slider.isEnabled() and w.inspector.table.rowCount() == 0, (
            "old answer"
        )
        _run(w, "bfs")
        assert w.playback.is_loaded and w.controls_panel.timeline_slider.isEnabled()
        assert w.notice_label.isHidden(), "previous error still visible"
    finally:
        w.close()
