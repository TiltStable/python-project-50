import json
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

from gendiff import generate_diff
from gendiff.diff_builder import build_diff
from gendiff.formatters import format_diff
from gendiff.parsers import parse
from gendiff.scripts.gendiff import main

TEST_DATA_DIR = Path(__file__).parent / "test_data"

FILE1_DATA = {
    "host": "hexlet.io",
    "timeout": 50,
    "proxy": "123.234.53.22",
    "follow": False,
}
FILE2_DATA = {"timeout": 20, "verbose": True, "host": "hexlet.io"}


def read_expected(name: str) -> str:
    # test data files end with a newline; generate_diff returns the same
    # text without the trailing one
    return (TEST_DATA_DIR / name).read_text(encoding="utf-8")


# Byte-exact tripwires against stock argparse output. Python 3.13 changed
# the rendering of options with a metavar: "-f, --format FORMAT" (short,
# long, metavar once) instead of "-f FORMAT, --format FORMAT" (3.10-3.12,
# as shown in the course sample). The course sample also has a typo:
# "options::" with two colons, while argparse prints "options:".
EXPECTED_HELP_PRE_313 = """\
usage: gendiff [-h] [-f FORMAT] first_file second_file

Compares two configuration files and shows a difference.

positional arguments:
  first_file
  second_file

options:
  -h, --help            show this help message and exit
  -f FORMAT, --format FORMAT
                        set format of output
"""

EXPECTED_HELP_313_PLUS = """\
usage: gendiff [-h] [-f FORMAT] first_file second_file

Compares two configuration files and shows a difference.

positional arguments:
  first_file
  second_file

options:
  -h, --help           show this help message and exit
  -f, --format FORMAT  set format of output
"""

EXPECTED_HELP = (
    EXPECTED_HELP_313_PLUS
    if sys.version_info >= (3, 13)
    else EXPECTED_HELP_PRE_313
)


def run_main(monkeypatch, capsys, *argv):
    monkeypatch.setattr(sys, "argv", ["gendiff", *argv])
    with pytest.raises(SystemExit) as excinfo:
        main()
    return excinfo.value.code, capsys.readouterr().out


def test_help_short_flag(monkeypatch, capsys):
    code, out = run_main(monkeypatch, capsys, "-h")
    assert code == 0
    assert out == EXPECTED_HELP


def test_help_long_flag(monkeypatch, capsys):
    code, out = run_main(monkeypatch, capsys, "--help")
    assert code == 0
    assert out == EXPECTED_HELP


def test_format_long_flag_is_accepted(monkeypatch, capsys):
    first = str(TEST_DATA_DIR / "file1.json")
    second = str(TEST_DATA_DIR / "file2.json")
    monkeypatch.setattr(
        sys, "argv", ["gendiff", "--format", "stylish", first, second]
    )
    main()  # must read, parse and print the diff
    captured = capsys.readouterr()
    assert captured.out == read_expected("expected_nested_diff.txt")
    assert captured.err == ""


def test_format_short_flag_is_accepted(monkeypatch, capsys):
    first = str(TEST_DATA_DIR / "file1.json")
    second = str(TEST_DATA_DIR / "file2.json")
    # -f reaches the formatter dispatcher and selects the output format
    monkeypatch.setattr(
        sys, "argv", ["gendiff", "-f", "stylish", first, second]
    )
    main()
    captured = capsys.readouterr()
    assert captured.out == read_expected("expected_nested_diff.txt")
    assert captured.err == ""


def test_unknown_option_fails_with_usage_error(monkeypatch, capsys):
    # positionals are supplied so the failure is specifically the unknown
    # option, not the missing-required-arguments path
    code, _ = run_main(monkeypatch, capsys, "--nope", "a.json", "b.json")
    assert code == 2


@pytest.mark.parametrize(
    "content, data_format, expected",
    [
        (
            '{"host": "hexlet.io", "timeout": 50,'
            ' "proxy": "123.234.53.22", "follow": false}',
            "json",
            FILE1_DATA,
        ),
        (
            "host: hexlet.io\nfollow: false\n",
            "yaml",
            {"host": "hexlet.io", "follow": False},
        ),
    ],
)
def test_parse_returns_data(content, data_format, expected):
    assert parse(content, data_format) == expected


def test_parse_fails_loud_on_unknown_format():
    with pytest.raises(ValueError):
        parse("{}", "ini")


def test_generate_diff_nested_files():
    first = str(TEST_DATA_DIR / "file1.json")
    second = str(TEST_DATA_DIR / "file2.json")
    assert generate_diff(first, second) + "\n" == read_expected(
        "expected_nested_diff.txt"
    )


def test_generate_diff_identical_files():
    path = str(TEST_DATA_DIR / "file1.json")
    assert generate_diff(path, path) + "\n" == read_expected(
        "expected_nested_same.txt"
    )


def test_generate_diff_yaml_files():
    first = str(TEST_DATA_DIR / "file1.yml")
    second = str(TEST_DATA_DIR / "file2.yml")
    assert generate_diff(first, second) + "\n" == read_expected(
        "expected_nested_diff.txt"
    )


def test_generate_diff_mixed_formats():
    first = str(TEST_DATA_DIR / "file1.json")
    second = str(TEST_DATA_DIR / "file2.yaml")
    assert generate_diff(first, second) + "\n" == read_expected(
        "expected_nested_diff.txt"
    )


def test_generate_diff_fails_loud_on_unknown_extension():
    # the format is detected from the extension; unknown ones must crash
    # loudly instead of being guessed
    first = str(TEST_DATA_DIR / "file1.txt")
    second = str(TEST_DATA_DIR / "file2.json")
    with pytest.raises(ValueError):
        generate_diff(first, second)


def test_generate_diff_accepts_format_name_kwarg():
    first = str(TEST_DATA_DIR / "file1.json")
    second = str(TEST_DATA_DIR / "file2.json")
    assert generate_diff(first, second, format_name="stylish") + "\n" == (
        read_expected("expected_nested_diff.txt")
    )


def test_generate_diff_plain_json():
    first = str(TEST_DATA_DIR / "file1.json")
    second = str(TEST_DATA_DIR / "file2.json")
    # positional third argument, as shown in the course library example
    assert generate_diff(first, second, "plain") + "\n" == read_expected(
        "expected_plain_diff.txt"
    )


def test_generate_diff_plain_yaml():
    first = str(TEST_DATA_DIR / "file1.yml")
    second = str(TEST_DATA_DIR / "file2.yml")
    assert generate_diff(first, second, format_name="plain") + "\n" == (
        read_expected("expected_plain_diff.txt")
    )


def test_generate_diff_plain_identical_files_is_empty():
    path = str(TEST_DATA_DIR / "file1.json")
    assert generate_diff(path, path, "plain") == ""


def test_generate_diff_json_format_json_input():
    first = str(TEST_DATA_DIR / "file1.json")
    second = str(TEST_DATA_DIR / "file2.json")
    assert json.loads(generate_diff(first, second, "json")) == (
        EXPECTED_JSON_TREE
    )


def test_generate_diff_json_format_yaml_input():
    first = str(TEST_DATA_DIR / "file1.yml")
    second = str(TEST_DATA_DIR / "file2.yml")
    assert json.loads(generate_diff(first, second, "json")) == (
        EXPECTED_JSON_TREE
    )


@pytest.mark.parametrize(
    "extension, format_name",
    [
        ("json", "stylish"),
        ("json", "plain"),
        ("json", "json"),
        ("json", None),
        ("yml", "stylish"),
        ("yml", "plain"),
        ("yml", "json"),
        ("yml", None),
    ],
)
def test_generate_diff_format_matrix(extension, format_name):
    # course coverage requirement: both input formats, all three output
    # formats, and the call without a format name
    first = str(TEST_DATA_DIR / f"file1.{extension}")
    second = str(TEST_DATA_DIR / f"file2.{extension}")
    if format_name is None:
        result = generate_diff(first, second)
    else:
        result = generate_diff(first, second, format_name)
    assert isinstance(result, str)
    assert result != ""


# The json formatter serializes the internal representation as is, so the
# parsed output must equal the builder's tree. Pinned here as an
# independent literal (same style as EXPECTED_NODES).
EXPECTED_JSON_TREE = [
    {
        "key": "common",
        "type": "nested",
        "children": [
            {"key": "follow", "type": "added", "value": False},
            {"key": "setting1", "type": "unchanged", "value": "Value 1"},
            {"key": "setting2", "type": "removed", "value": 200},
            {
                "key": "setting3",
                "type": "changed",
                "old_value": True,
                "new_value": None,
            },
            {"key": "setting4", "type": "added", "value": "blah blah"},
            {
                "key": "setting5",
                "type": "added",
                "value": {"key5": "value5"},
            },
            {
                "key": "setting6",
                "type": "nested",
                "children": [
                    {
                        "key": "doge",
                        "type": "nested",
                        "children": [
                            {
                                "key": "wow",
                                "type": "changed",
                                "old_value": "",
                                "new_value": "so much",
                            }
                        ],
                    },
                    {"key": "key", "type": "unchanged", "value": "value"},
                    {"key": "ops", "type": "added", "value": "vops"},
                ],
            },
        ],
    },
    {
        "key": "group1",
        "type": "nested",
        "children": [
            {
                "key": "baz",
                "type": "changed",
                "old_value": "bas",
                "new_value": "bars",
            },
            {"key": "foo", "type": "unchanged", "value": "bar"},
            {
                "key": "nest",
                "type": "changed",
                "old_value": {"key": "value"},
                "new_value": "str",
            },
        ],
    },
    {
        "key": "group2",
        "type": "removed",
        "value": {"abc": 12345, "deep": {"id": 45}},
    },
    {
        "key": "group3",
        "type": "added",
        "value": {"deep": {"id": {"number": 45}}, "fee": 100500},
    },
]


def test_main_prints_plain_format(monkeypatch, capsys):
    first = str(TEST_DATA_DIR / "file1.json")
    second = str(TEST_DATA_DIR / "file2.json")
    monkeypatch.setattr(
        sys, "argv", ["gendiff", "--format", "plain", first, second]
    )
    main()
    captured = capsys.readouterr()
    assert captured.out == read_expected("expected_plain_diff.txt")
    assert captured.err == ""


# The flat internal representation pins the diff_builder contract on
# non-nested data: sorted keys, four node types, no markers or indentation
# (that is the formatter's job).
EXPECTED_NODES = [
    {"key": "follow", "type": "removed", "value": False},
    {"key": "host", "type": "unchanged", "value": "hexlet.io"},
    {"key": "proxy", "type": "removed", "value": "123.234.53.22"},
    {"key": "timeout", "type": "changed", "old_value": 50, "new_value": 20},
    {"key": "verbose", "type": "added", "value": True},
]


def test_build_diff_flat_files():
    assert build_diff(FILE1_DATA, FILE2_DATA) == EXPECTED_NODES


# The course's small nested example: common exists in both files and its
# value is a dict in both, so it becomes a nested node with children built
# the same way as top-level ones; setting5 has no pair to compare with, so
# its dict value is kept as is.
EXPECTED_NESTED_NODES = [
    {
        "key": "common",
        "type": "nested",
        "children": [
            {"key": "setting1", "type": "unchanged", "value": "Value 1"},
            {"key": "setting2", "type": "removed", "value": 200},
            {"key": "setting3", "type": "added", "value": True},
            {
                "key": "setting5",
                "type": "added",
                "value": {"key5": "value5"},
            },
        ],
    },
    {"key": "host", "type": "unchanged", "value": "hexlet.io"},
]


def test_build_diff_nested_node():
    first = {
        "common": {"setting1": "Value 1", "setting2": 200},
        "host": "hexlet.io",
    }
    second = {
        "common": {
            "setting1": "Value 1",
            "setting3": True,
            "setting5": {"key5": "value5"},
        },
        "host": "hexlet.io",
    }
    assert build_diff(first, second) == EXPECTED_NESTED_NODES


def test_format_diff_stylish():
    diff = build_diff(FILE1_DATA, FILE2_DATA)
    assert format_diff(diff, "stylish") + "\n" == read_expected(
        "expected_diff.txt"
    )


def test_format_diff_unknown_format_fails_loud():
    diff = build_diff(FILE1_DATA, FILE2_DATA)
    with pytest.raises(ValueError):
        format_diff(diff, "nope")


def test_format_diff_json_non_json_type_falls_back_to_str():
    # yaml dates survive into the representation as datetime.date; the
    # json formatter renders them via str(), like the other formatters do
    diff = build_diff({"due": date(2026, 1, 15)}, {"due": "later"})
    assert json.loads(format_diff(diff, "json")) == [
        {
            "key": "due",
            "type": "changed",
            "old_value": "2026-01-15",
            "new_value": "later",
        }
    ]


def test_format_diff_json_nan_fails_loud():
    # nan/inf would serialize into NaN/Infinity tokens that are not valid
    # JSON, so the formatter raises instead of emitting them
    diff = build_diff({"a": float("nan")}, {"a": 1})
    with pytest.raises(ValueError):
        format_diff(diff, "json")


def test_format_diff_plain_number_values():
    # course rule: numbers render bare, without quotes
    diff = build_diff({"a": 1}, {"a": 2})
    assert format_diff(diff, "plain") == (
        "Property 'a' was updated. From 1 to 2"
    )


def test_main_fails_loud_on_unknown_format(monkeypatch):
    # pins the CLI pass-through: -f must reach the formatter dispatcher
    # (a regression to silently ignoring the flag would keep the output
    # identical thanks to the stylish default, so this test is the only
    # guard for it)
    first = str(TEST_DATA_DIR / "file1.json")
    second = str(TEST_DATA_DIR / "file2.json")
    monkeypatch.setattr(
        sys, "argv", ["gendiff", "-f", "nope", first, second]
    )
    with pytest.raises(ValueError):
        main()


def test_main_fails_loud_on_missing_file(monkeypatch):
    # course contract: files are assumed present, so a missing file must
    # crash loudly instead of being silently skipped
    missing = str(TEST_DATA_DIR / "missing.json")
    second = str(TEST_DATA_DIR / "file2.json")
    monkeypatch.setattr(sys, "argv", ["gendiff", missing, second])
    with pytest.raises(FileNotFoundError):
        main()


def test_module_import_is_silent():
    # main() must run only under the __main__ guard: importing the module
    # in a fresh interpreter should print nothing
    result = subprocess.run(
        [sys.executable, "-c", "import gendiff.scripts.gendiff"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert result.stdout == ""
