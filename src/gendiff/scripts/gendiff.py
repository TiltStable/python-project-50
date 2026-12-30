import argparse
from pathlib import Path

from gendiff.parsers import parse

EXTENSION_FORMATS = {
    "json": "json",
    "yml": "yaml",
    "yaml": "yaml",
}


def read_file(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def detect_format(path: str) -> str:
    extension = Path(path).suffix.removeprefix(".").lower()
    data_format = EXTENSION_FORMATS.get(extension)
    if data_format is None:
        raise ValueError(f"Unsupported file extension: '{extension}'")
    return data_format


def to_str(value: object) -> str:
    # JSON-style rendering: booleans lowercase, everything else via str()
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def build_diff_lines(first: dict, second: dict) -> list[str]:
    lines = []
    for key in sorted(first.keys() | second.keys()):
        if key not in second:
            lines.append(f"  - {key}: {to_str(first[key])}")
        elif key not in first:
            lines.append(f"  + {key}: {to_str(second[key])}")
        elif first[key] == second[key]:
            lines.append(f"    {key}: {to_str(first[key])}")
        else:
            lines.extend([
                f"  - {key}: {to_str(first[key])}",
                f"  + {key}: {to_str(second[key])}",
            ])
    return lines


def generate_diff(first_path: str, second_path: str) -> str:
    first = parse(read_file(first_path), detect_format(first_path))
    second = parse(read_file(second_path), detect_format(second_path))
    lines = build_diff_lines(first, second)
    return "\n".join(["{", *lines, "}"])


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="gendiff",
        description="Compares two configuration files and shows a difference.",
    )
    parser.add_argument("first_file")
    parser.add_argument("second_file")
    parser.add_argument("-f", "--format", help="set format of output")
    args = parser.parse_args()
    print(generate_diff(args.first_file, args.second_file))


if __name__ == "__main__":
    main()
