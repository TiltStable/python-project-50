import subprocess
import sys

import pytest

from gendiff.scripts.gendiff import main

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
    monkeypatch.setattr(
        sys, "argv", ["gendiff", "--format", "stylish", "a.json", "b.json"]
    )
    main()  # must parse without SystemExit
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


def test_format_short_flag_is_accepted(monkeypatch, capsys):
    monkeypatch.setattr(
        sys, "argv", ["gendiff", "-f", "plain", "a.json", "b.json"]
    )
    main()
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


def test_unknown_option_fails_with_usage_error(monkeypatch, capsys):
    # positionals are supplied so the failure is specifically the unknown
    # option, not the missing-required-arguments path
    code, _ = run_main(monkeypatch, capsys, "--nope", "a.json", "b.json")
    assert code == 2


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
