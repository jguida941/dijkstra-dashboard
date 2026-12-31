from typing import Any, Dict

GRAPH_SCHEMA_VERSION = 1


def _escape_endpoint(node_id: str) -> str:
    return node_id.replace("%", "%25").replace("-", "%2D").replace(">", "%3E")


def edge_id(start: str, end: str, directed: bool) -> str:
    if directed:
        return f"{_escape_endpoint(start)}->{_escape_endpoint(end)}"
    ordered = sorted([start, end])
    return f"{_escape_endpoint(ordered[0])}--{_escape_endpoint(ordered[1])}"


def new_graph_dict(directed: bool = False,
                   metadata: Dict[str, Any] | None = None) -> Dict[str, Any]:
    return {
        "version": GRAPH_SCHEMA_VERSION,
        "directed": directed,
        "metadata": metadata or {},
        "nodes": {},
        "edges": [],
    }
