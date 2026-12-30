import subprocess
import sys

import pytest

from gendiff.scripts.gendiff import main

# Byte-exact tripwire against stock argparse output (Python 3.10-3.13).
# The sample on the course page pads "-h, --help" to column 24 (the cap
# argparse applies when a parser has long option headers, e.g. the final
# version of the utility with --format); a step-1 parser renders the
# short gap below on every supported Python version.
EXPECTED_HELP = """\
usage: gendiff [-h] first_file second_file

Compares two configuration files and shows a difference.

positional arguments:
  first_file
  second_file

options:
  -h, --help   show this help message and exit
"""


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
