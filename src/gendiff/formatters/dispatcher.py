from gendiff.formatters.json_format import json_format
from gendiff.formatters.plain import plain
from gendiff.formatters.stylish import stylish

FORMATTERS = {
    "stylish": stylish,
    "plain": plain,
    "json": json_format,
}


def format_diff(diff: list[dict], format_name: str) -> str:
    formatter = FORMATTERS.get(format_name)
    if formatter is None:
        raise ValueError(f"Unknown format: {format_name}")
    return formatter(diff)
