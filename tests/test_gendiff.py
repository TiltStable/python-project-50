import subprocess
import sys
from pathlib import Path

import pytest

from gendiff import generate_diff
from gendiff.scripts.gendiff import main, read_json

FIXTURES_DIR = Path(__file__).parent / "fixtures"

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

# Byte-exact tripwires for the flat diff format from the course sample:
# keys sorted alphabetically, "  - " / "  + " / "    " markers, values
# rendered JSON-style (lowercase booleans, strings without quotes), and
# the changed pair kept adjacent with the first file's line on top.
EXPECTED_DIFF = """\
{
  - follow: false
    host: hexlet.io
  - proxy: 123.234.53.22
  - timeout: 50
  + timeout: 20
  + verbose: true
}"""

EXPECTED_DIFF_SWAPPED = """\
{
  + follow: false
    host: hexlet.io
  + proxy: 123.234.53.22
  - timeout: 20
  + timeout: 50
  - verbose: true
}"""

EXPECTED_DIFF_SAME = """\
{
    follow: false
    host: hexlet.io
    proxy: 123.234.53.22
    timeout: 50
}"""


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
    first = str(FIXTURES_DIR / "file1.json")
    second = str(FIXTURES_DIR / "file2.json")
    monkeypatch.setattr(
        sys, "argv", ["gendiff", "--format", "stylish", first, second]
    )
    main()  # must read, parse and print the diff
    captured = capsys.readouterr()
    assert captured.out == EXPECTED_DIFF + "\n"
    assert captured.err == ""


def test_format_short_flag_is_accepted(monkeypatch, capsys):
    first = str(FIXTURES_DIR / "file1.json")
    second = str(FIXTURES_DIR / "file2.json")
    monkeypatch.setattr(
        sys, "argv", ["gendiff", "-f", "plain", first, second]
    )
    main()
    captured = capsys.readouterr()
    assert captured.out == EXPECTED_DIFF + "\n"
    assert captured.err == ""


def test_unknown_option_fails_with_usage_error(monkeypatch, capsys):
    # positionals are supplied so the failure is specifically the unknown
    # option, not the missing-required-arguments path
    code, _ = run_main(monkeypatch, capsys, "--nope", "a.json", "b.json")
    assert code == 2


@pytest.mark.parametrize(
    "fixture_name, expected",
    [
        (
            "file1.json",
            {
                "host": "hexlet.io",
                "timeout": 50,
                "proxy": "123.234.53.22",
                "follow": False,
            },
        ),
        (
            "file2.json",
            {"timeout": 20, "verbose": True, "host": "hexlet.io"},
        ),
    ],
)
def test_read_json_parses_config(fixture_name, expected):
    assert read_json(str(FIXTURES_DIR / fixture_name)) == expected


def test_generate_diff_flat_files():
    first = str(FIXTURES_DIR / "file1.json")
    second = str(FIXTURES_DIR / "file2.json")
    assert generate_diff(first, second) == EXPECTED_DIFF


def test_generate_diff_swapped_files():
    first = str(FIXTURES_DIR / "file2.json")
    second = str(FIXTURES_DIR / "file1.json")
    assert generate_diff(first, second) == EXPECTED_DIFF_SWAPPED


def test_generate_diff_identical_files():
    path = str(FIXTURES_DIR / "file1.json")
    assert generate_diff(path, path) == EXPECTED_DIFF_SAME


def test_main_fails_loud_on_missing_file(monkeypatch):
    # course contract: files are assumed present, so a missing file must
    # crash loudly instead of being silently skipped
    missing = str(FIXTURES_DIR / "missing.json")
    second = str(FIXTURES_DIR / "file2.json")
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
