import argparse
import json


def read_json(path: str) -> dict:
    with open(path, encoding="utf-8") as file:
        return json.load(file)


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
    first = read_json(first_path)
    second = read_json(second_path)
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
