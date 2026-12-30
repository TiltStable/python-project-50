from gendiff.diff_builder import ADDED, CHANGED, NESTED, REMOVED, UNCHANGED


def _format_value(value: object) -> str:
    if isinstance(value, dict):
        return "[complex value]"
    if isinstance(value, bool):
        return "true" if value else "false"
    if value is None:
        return "null"
    if isinstance(value, str):
        return f"'{value}'"
    return str(value)


def _format_node(node: dict, path: str) -> list[str]:
    full_path = f"{path}{node['key']}"
    if node["type"] == NESTED:
        return _format_nodes(node["children"], f"{full_path}.")
    if node["type"] == UNCHANGED:
        return []
    if node["type"] == CHANGED:
        return [
            f"Property '{full_path}' was updated. "
            f"From {_format_value(node['old_value'])} "
            f"to {_format_value(node['new_value'])}"
        ]
    if node["type"] == ADDED:
        return [
            f"Property '{full_path}' was added with value: "
            f"{_format_value(node['value'])}"
        ]
    if node["type"] == REMOVED:
        return [f"Property '{full_path}' was removed"]
    raise ValueError(f"Unknown node type: {node['type']}")


def _format_nodes(nodes: list[dict], path: str) -> list[str]:
    lines = []
    for node in nodes:
        lines.extend(_format_node(node, path))
    return lines


def plain(diff: list[dict]) -> str:
    return "\n".join(_format_nodes(diff, ""))
