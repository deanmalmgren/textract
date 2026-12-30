"""Make sure small inputs can't take a disproportionate amount of resources."""

import subprocess
import sys
import time
import unittest
from pathlib import Path
from typing import Any

import openpyxl
import pytest

from textract.exceptions import ShellTimeoutError
from textract.parsers import html_parser, pdf_parser, xlsx_parser
from textract.parsers.utils import DEFAULT_TIMEOUT, ShellParser


def _html_lines(html):
    text = html_parser.Parser().extract_from_text(html)
    return [line.split() for line in text.splitlines() if line.strip(" -")]


def test_xlsx_sparse_sheet(tmp_path):
    """Only cells that are in the file are visited, not the area they span."""
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    assert sheet is not None
    sheet["A1"] = "first"
    sheet["C1"] = 2
    sheet["XFD1048576"] = "last"
    filename = tmp_path / "sparse.xlsx"
    workbook.save(filename)
    assert xlsx_parser.Parser().extract(filename) == "\nfirst 2.0\nlast\n"


def test_html_layout_tables():
    """Only the innermost tables are formatted as a table."""
    html = (
        "<table><tr><td>before<table><tr><td>a</td><td>b</td></tr></table>after</td>"
        "<td>c</td></tr></table>"
    )
    assert _html_lines(html) == [
        ["before", "after"],
        ["|", "a", "|", "b", "|"],
        ["c"],
    ]


def test_html_deeply_nested_tables():
    depth = 1000
    start = time.monotonic()
    text = html_parser.Parser().extract_from_text("<table><tr><td>a" * depth)
    assert text.count("a") == depth
    assert time.monotonic() - start < 20


def test_html_table_padding_is_limited():
    rows = 1000
    html = "<table><tr><td>" + "w" * 10_000 + "</td></tr>" + "<tr><td>a" * rows
    text = html_parser.Parser().extract_from_text(html)
    assert len(text) < 20_000 + rows * (html_parser._MAX_COLUMN_WIDTH + 10)


class ShellTimeoutTestCase(unittest.TestCase):
    def _parser(self, script):
        class Parser(ShellParser):
            def extract(self, filename, **kwargs):
                assert "timeout" not in kwargs
                return self.run([sys.executable, "-c", script])[0]

        return Parser()

    def _process(self, script, **kwargs):
        return self._parser(script).process(__file__, None, **kwargs)

    def test_default_and_no_limit(self):
        cases: list[tuple[dict[str, Any], bool]] = [
            ({}, True),
            ({"timeout": None}, False),
            ({"timeout": "inf"}, False),
        ]
        for kwargs, limited in cases:
            with self.subTest(**kwargs):
                parser = self._parser("print('done')")
                start = time.monotonic()
                assert parser.process(__file__, None, **kwargs).strip() == b"done"
                assert (parser.deadline is not None) == limited
                if parser.deadline is not None:
                    elapsed = time.monotonic() - start
                    limit = parser.deadline - start
                    assert DEFAULT_TIMEOUT <= limit <= DEFAULT_TIMEOUT + elapsed

    def test_pdf_has_the_same_default(self):
        parser = pdf_parser.Parser()
        parser.extract = lambda *args, **kwargs: b""
        parser.process(__file__, None)
        assert parser.deadline is not None

    def test_fast_enough(self):
        assert self._process("print('done')", timeout="60").strip() == b"done"

    def test_too_slow(self):
        start = time.monotonic()
        with pytest.raises(ShellTimeoutError):
            self._process("import time; time.sleep(60)", timeout=1)
        assert time.monotonic() - start < 30

    def test_programs_started_by_the_program_are_stopped(self):
        """Otherwise this keeps waiting for the grandchild to close stdout."""
        start = time.monotonic()
        with pytest.raises(ShellTimeoutError):
            self._process(
                "import subprocess, sys;"
                "subprocess.run([sys.executable, '-c', 'import time; time.sleep(60)'])",
                timeout=2,
            )
        assert time.monotonic() - start < 30

    def test_command_line(self):
        fixture = Path(__file__).parent / "pdf" / "raw_text.pdf"
        result = subprocess.run(
            ["textract", "--option", "timeout=0", str(fixture)],
            capture_output=True,
            check=False,
        )
        assert result.returncode == 1
        assert b"timeout" in result.stderr
        assert b"Traceback" not in result.stderr
