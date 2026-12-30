from gendiff.diff_builder import ADDED, CHANGED, REMOVED, UNCHANGED

MARKERS = {
    REMOVED: "  - ",
    ADDED: "  + ",
    UNCHANGED: "    ",
}


def to_str(value: object) -> str:
    # JSON-style rendering: booleans lowercase, everything else via str()
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def stylish(diff: list[dict]) -> str:
    lines = []
    for node in diff:
        if node["type"] == CHANGED:
            lines.extend([
                f"  - {node['key']}: {to_str(node['old_value'])}",
                f"  + {node['key']}: {to_str(node['new_value'])}",
            ])
        else:
            marker = MARKERS[node["type"]]
            lines.append(f"{marker}{node['key']}: {to_str(node['value'])}")
    return "\n".join(["{", *lines, "}"])
