"""Cost labels shared by graph, playback and narration without a Qt dependency."""


def format_distance(value: float | None) -> str:
    """Keep enough digits to distinguish different projected costs."""
    if value is None or value == float("inf"):
        return "∞"
    if value == 0:
        return "0"
    return str(value).removesuffix(".0")
