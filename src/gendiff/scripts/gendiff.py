import argparse
import json


def read_json(path: str) -> dict:
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="gendiff",
        description="Compares two configuration files and shows a difference.",
    )
    parser.add_argument("first_file")
    parser.add_argument("second_file")
    parser.add_argument("-f", "--format", help="set format of output")
    args = parser.parse_args()
    first_data = read_json(args.first_file)
    second_data = read_json(args.second_file)
    # both configs are parsed here; their comparison is added in the
    # following steps of the course


if __name__ == "__main__":
    main()
