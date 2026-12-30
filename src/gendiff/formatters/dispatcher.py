from gendiff.formatters.stylish import stylish

FORMATTERS = {
    "stylish": stylish,
}


def format_diff(diff: list[dict], format_name: str) -> str:
    formatter = FORMATTERS.get(format_name)
    if formatter is None:
        raise ValueError(f"Unknown format: {format_name}")
    return formatter(diff)
