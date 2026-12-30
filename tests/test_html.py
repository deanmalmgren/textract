"""Tests for HTML file format."""

import unittest
from pathlib import Path

from textract.parsers import html_parser

from . import base


class HtmlTestCase(base.BaseParserTestCase, unittest.TestCase):
    """Test text extraction from HTML files."""

    extension = "html"

    def test_table_text_python(self):
        """Make sure tables in html look pretty through python."""
        d = Path(self.get_extension_directory())
        self.compare_python_output(str(d / "tables.html"))

    def test_table_text_cli(self):
        """Make sure tables in html look pretty through cli."""
        d = Path(self.get_extension_directory())
        self.compare_cli_output(str(d / "tables.html"))

    def _extract(self, html):
        return html_parser.Parser().extract_from_text(html)

    def test_colspan_is_limited_to_table_width(self):
        """A colspan past the last column is the same as one reaching it."""
        table = (
            "<table><tr><td colspan='{}'>wide</td></tr>"
            "<tr><td>one</td><td>two</td></tr></table>"
        )
        expected = self._extract(table.format(2))
        for colspan in ("3", "1000", "9" * 4000):
            assert self._extract(table.format(colspan)) == expected

    def test_invalid_colspan(self):
        """An invalid colspan is ignored instead of failing the document."""
        table = "<table><tr><td colspan='{}'>a</td><td>b</td></tr></table>"
        expected = self._extract(table.format(1))
        for colspan in ("", "abc", "100%", "0", "-1", "9" * 5000):
            assert self._extract(table.format(colspan)) == expected

    def test_explicit_input_encoding(self):
        """Regression test for #353: an html file encoded as cp1251 must
        be readable when input_encoding is specified explicitly."""
        self.assert_input_encoding_respected("cyrillic_cp1251", "cp1251")

    def test_invalid_input_encoding(self):
        """A valid-but-wrong input_encoding must raise a friendly error
        instead of leaking a raw UnicodeDecodeError."""
        self.assert_invalid_input_encoding_raises("cyrillic_cp1251", "ascii")

    def test_text_directly_in_body(self):
        for html, expected in (
            ("<body>hello</body>", ["hello"]),
            ("<body>lead<p>para</p>tail</body>", ["lead", "para", "tail"]),
            ("<body>some <b>bold</b> text</body>", ["some bold text"]),
            ("<body>one<br>two</body>", ["one two"]),
            ("<body><a href='/'>link</a><p>para</p></body>", ["link", "para"]),
            (
                "<body>a<!-- comment --><script>var x;</script>"
                "<style>p {}</style><p>b</p></body>",
                ["a", "b"],
            ),
        ):
            with self.subTest(html=html):
                text = html_parser.Parser().extract_from_text(html)
                assert [line for line in text.splitlines() if line] == expected
