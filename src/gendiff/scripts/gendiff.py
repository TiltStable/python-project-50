import argparse
from pathlib import Path

from gendiff.diff_builder import build_diff
from gendiff.formatters import format_diff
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


def generate_diff(
    first_path: str, second_path: str, format_name: str = "stylish"
) -> str:
    first = parse(read_file(first_path), detect_format(first_path))
    second = parse(read_file(second_path), detect_format(second_path))
    diff = build_diff(first, second)
    return format_diff(diff, format_name)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="gendiff",
        description="Compares two configuration files and shows a difference.",
    )
    parser.add_argument("first_file")
    parser.add_argument("second_file")
    parser.add_argument(
        "-f",
        "--format",
        help="set format of output",
        default="stylish",
    )
    args = parser.parse_args()
    print(
        generate_diff(
            args.first_file, args.second_file, format_name=args.format
        )
    )


if __name__ == "__main__":
    main()
