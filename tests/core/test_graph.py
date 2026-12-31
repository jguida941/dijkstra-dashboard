import pytest

from dijkstra_dashboard.core.graph import Graph


def test_add_node(empty_graph):
    node_id = empty_graph.add_node('A')
    assert node_id == 'A'
    assert 'A' in empty_graph.get_nodes()


def test_add_node_with_position(empty_graph):
    empty_graph.add_node('A', x=100, y=200)
    assert empty_graph.get_node_position('A') == (100.0, 200.0)


def test_add_duplicate_node_raises(empty_graph):
    empty_graph.add_node('A')
    with pytest.raises(ValueError, match="already exists"):
        empty_graph.add_node('A')


def test_remove_node_removes_edges(sample_graph):
    sample_graph.remove_node('A')
    assert 'A' not in sample_graph.get_nodes()
    edges = sample_graph.get_edges()
    assert not any(edge[0] == 'A' or edge[1] == 'A' for edge in edges)


def test_to_adjacency_dict_undirected(sample_graph):
    adjacency = sample_graph.to_adjacency_dict()
    assert ('B', 5) in adjacency['A']
    assert ('A', 5) in adjacency['B']


def test_set_directed_roundtrip(sample_graph):
    sample_graph.set_directed(True)
    assert sample_graph.directed is True
    sample_graph.set_directed(False)
    assert sample_graph.directed is False


def test_add_edge_rejects_non_finite_weight(empty_graph):
    empty_graph.add_node('A')
    empty_graph.add_node('B')
    for bad in (float('nan'), float('inf'), float('-inf')):
        with pytest.raises(ValueError):
            empty_graph.add_edge('A', 'B', bad)


def test_update_edge_rejects_non_finite_weight(empty_graph):
    empty_graph.add_node('A')
    empty_graph.add_node('B')
    empty_graph.add_edge('A', 'B', 2)
    for bad in (float('nan'), float('inf')):
        with pytest.raises(ValueError):
            empty_graph.update_edge('A', 'B', bad)


@pytest.mark.parametrize("directed, delimiter", [(True, "->"), (False, "--")])
def test_delimiter_ids_distinct_through_mutations(directed, delimiter):
    first = ("A", "B" + delimiter + "C")
    second = ("A" + delimiter + "B", "C")
    graph = Graph(directed=directed)
    for node in first + second:
        graph.add_node(node)
    graph.add_edge(*first, 2)
    with pytest.raises(ValueError, match="Edge not found"):
        graph.update_edge(*second, 9)
    with pytest.raises(ValueError, match="Edge not found"):
        graph.remove_edge(*second)
    assert set(graph.get_edges()) == {(*first, 2.0)}
    graph.add_edge(*second, 5)
    assert set(graph.get_edges()) == {(*first, 2.0), (*second, 5.0)}
    with pytest.raises(ValueError, match="Edge already exists"):
        graph.add_edge(*first, 3)
    if not directed:
        with pytest.raises(ValueError, match="Edge already exists"):
            graph.add_edge(first[1], first[0], 3)
    graph.update_edge(*second, 9)
    assert set(graph.get_edges()) == {(*first, 2.0), (*second, 9.0)}
    graph.remove_edge(*second)
    assert set(graph.get_edges()) == {(*first, 2.0)}


@pytest.mark.parametrize("directed, delimiter", [(True, "->"), (False, "--")])
def test_delimiter_ids_legacy_json_load_and_canonical_roundtrip(directed, delimiter):
    import json
    from dijkstra_dashboard.core.validation import validate_graph_data

    first = ("A", "B" + delimiter + "C")
    second = ("A" + delimiter + "B", "C")
    graph = Graph(directed=directed)
    for node in first + second:
        graph.add_node(node)
    legacy = graph.to_dict()
    assert legacy["version"] == 1
    # Legacy v1 IDs are ambiguous, but endpoint pairs are authoritative.
    legacy["edges"] = [
        {"id": start + delimiter + end, "start": start, "end": end, "weight": weight}
        for (start, end), weight in [(first, 2), (second, 5)]
    ]
    assert not any(i.severity == "error" for i in validate_graph_data(legacy))
    restored = Graph.from_dict(json.loads(json.dumps(legacy)))
    expected = {(*first, 2.0), (*second, 5.0)}
    assert set(restored.get_edges()) == expected
    canonical = restored.to_dict()
    assert canonical["version"] == legacy["version"]
    assert len({edge["id"] for edge in canonical["edges"]}) == 2
    assert not any(i.severity == "error" or i.code == "edge_id_mismatch"
                   for i in validate_graph_data(canonical))
    assert set(Graph.from_dict(json.loads(json.dumps(canonical))).get_edges()) == expected


@pytest.mark.parametrize("initial_directed, delimiter", [(True, "--"), (False, "->")])
def test_delimiter_ids_preserved_when_changing_direction(initial_directed, delimiter):
    first = ("A", "B" + delimiter + "C")
    second = ("A" + delimiter + "B", "C")
    graph = Graph(directed=initial_directed)
    for node in first + second:
        graph.add_node(node)
    graph.add_edge(*first, 2)
    graph.add_edge(*second, 5)
    expected = {(*first, 2.0), (*second, 5.0)}
    graph.set_directed(not initial_directed)
    assert set(graph.get_edges()) == expected
    graph.set_directed(initial_directed)
    assert set(graph.get_edges()) == expected


def test_plain_ids_and_true_reverse_pair_behavior_unchanged():
    from dijkstra_dashboard.core.schema import edge_id

    assert edge_id("A", "B", True) == "A->B"
    assert edge_id("B", "A", False) == "A--B"
    graph = Graph(directed=True)
    graph.add_node("A")
    graph.add_node("B")
    graph.add_edge("A", "B", 5)
    graph.add_edge("B", "A", 2)
    assert set(graph.get_edges()) == {("A", "B", 5.0), ("B", "A", 2.0)}
    graph.set_directed(False)
    assert graph.get_edges() == [("A", "B", 2.0)]
    with pytest.raises(ValueError, match="Edge already exists"):
        graph.add_edge("B", "A", 1)


@pytest.mark.parametrize("directed", [True, False])
def test_escaped_literal_tokens_do_not_collide(directed):
    graph = Graph(directed=directed)
    ids = ("A-B", "A%2DB", "A>B", "A%3EB", "A%B", "A%25B")
    graph.add_node("Z")
    for value in ids:
        graph.add_node(value)
        graph.add_edge(value, "Z", 2)
    assert set(graph.get_edges()) == {(value, "Z", 2.0) for value in ids}
    assert len({edge.id for edge in graph.edges()}) == len(ids)
    assert set(Graph.from_dict(graph.to_dict()).get_edges()) == set(graph.get_edges())
