from gendiff.diff_builder import ADDED, CHANGED, NESTED, REMOVED, UNCHANGED

MARKERS = {
    REMOVED: "- ",
    ADDED: "+ ",
    UNCHANGED: "  ",
}

INDENT_STEP = 4


def to_str(value: object) -> str:
    # JSON-style rendering: booleans lowercase, null for None, everything
    # else via str()
    if isinstance(value, bool):
        return "true" if value else "false"
    if value is None:
        return "null"
    return str(value)


def _indent(level: int) -> str:
    return " " * (level * INDENT_STEP)


def _marker_indent(level: int) -> str:
    # the marker and the space after it take the last two characters of
    # the full level indent
    return " " * (level * INDENT_STEP - 2)


def _format_dict(value: dict, level: int) -> list[str]:
    # a dict stored as a node value is rendered in full, without markers
    # on its keys
    lines = []
    for key in sorted(value.keys()):
        nested_value = value[key]
        if isinstance(nested_value, dict):
            lines.append(f"{_indent(level)}{key}: {{")
            lines.extend(_format_dict(nested_value, level + 1))
            lines.append(f"{_indent(level)}}}")
        else:
            lines.append(f"{_indent(level)}{key}: {to_str(nested_value)}")
    return lines


def _format_value(
    key: str, value: object, level: int, marker: str
) -> list[str]:
    prefix = f"{_marker_indent(level)}{marker}"
    if isinstance(value, dict):
        return [
            f"{prefix}{key}: {{",
            *_format_dict(value, level + 1),
            f"{_indent(level)}}}",
        ]
    return [f"{prefix}{key}: {to_str(value)}"]


def _format_node(node: dict, level: int) -> list[str]:
    if node["type"] == CHANGED:
        return [
            *_format_value(node["key"], node["old_value"], level, "- "),
            *_format_value(node["key"], node["new_value"], level, "+ "),
        ]
    if node["type"] == NESTED:
        return [
            f"{_marker_indent(level)}  {node['key']}: {{",
            *_format_nodes(node["children"], level + 1),
            f"{_indent(level)}}}",
        ]
    marker = MARKERS[node["type"]]
    return _format_value(node["key"], node["value"], level, marker)


def _format_nodes(nodes: list[dict], level: int) -> list[str]:
    lines = []
    for node in nodes:
        lines.extend(_format_node(node, level))
    return lines


def stylish(diff: list[dict]) -> str:
    return "\n".join(["{", *_format_nodes(diff, 1), "}"])
