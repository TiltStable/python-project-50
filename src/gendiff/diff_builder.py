REMOVED = "removed"
ADDED = "added"
UNCHANGED = "unchanged"
CHANGED = "changed"
NESTED = "nested"


def build_diff(first: dict, second: dict) -> list[dict]:
    # builds the internal representation: one node per key of both files,
    # sorted alphabetically. Nodes carry no markers or indentation - that
    # is the formatter's job. A key whose value is a dict in both files
    # becomes a nested node whose children are built recursively.
    nodes = []
    for key in sorted(first.keys() | second.keys()):
        if key not in second:
            nodes.append({
                "key": key,
                "type": REMOVED,
                "value": first[key],
            })
        elif key not in first:
            nodes.append({
                "key": key,
                "type": ADDED,
                "value": second[key],
            })
        elif isinstance(first[key], dict) and isinstance(second[key], dict):
            nodes.append({
                "key": key,
                "type": NESTED,
                "children": build_diff(first[key], second[key]),
            })
        elif first[key] == second[key]:
            nodes.append({
                "key": key,
                "type": UNCHANGED,
                "value": first[key],
            })
        else:
            nodes.append({
                "key": key,
                "type": CHANGED,
                "old_value": first[key],
                "new_value": second[key],
            })
    return nodes
