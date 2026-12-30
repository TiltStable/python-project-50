import json

import yaml

PARSERS = {
    "json": json.loads,
    "yaml": yaml.safe_load,
}


def parse(content: str, format: str) -> dict:
    # pure function: gets file content and format, returns the data;
    # file system and extensions are handled by the caller
    parser = PARSERS.get(format)
    if parser is None:
        raise ValueError(f"Unknown format: {format}")
    return parser(content)
