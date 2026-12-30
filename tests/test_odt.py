import unittest
import xml.etree.ElementTree as ET

from textract.parsers import odt_parser

from . import base

_NS = "urn:oasis:names:tc:opendocument:xmlns:text:1.0"


class OdtTestCase(base.BaseParserTestCase, unittest.TestCase):
    extension = "odt"

    def _extract(self, body):
        parser = odt_parser.Parser()
        parser.content = ET.fromstring(f'<root xmlns:text="{_NS}">{body}</root>')
        return parser.to_string()

    def test_space_runs(self):
        for attribute, expected in (
            ("", 1),
            ('text:c="1"', 1),
            ('text:c="4"', 4),
            ('text:c="0"', 1),
            ('text:c="-5"', 1),
            ('text:c="abc"', 1),
            ('text:c="70000"', odt_parser._MAX_SPACE_RUN),
        ):
            with self.subTest(attribute=attribute):
                text = self._extract(f"<text:p>A<text:s {attribute}/>B</text:p>")
                assert text == "A" + " " * expected + "B"

    def test_total_expanded_spaces_are_limited(self):
        runs = 100
        text = self._extract(
            "<text:p>A" + '<text:s text:c="60000"/>' * runs + "B</text:p>"
        )
        assert text.startswith("A ") and text.endswith(" B")
        assert len(text) <= odt_parser._MAX_EXPANDED_SPACES + runs + 2

    def test_nested_paragraphs_are_extracted_once(self):
        text = self._extract(
            "<text:h>head</text:h><text:p>a<text:p>b</text:p>c</text:p>"
            "<text:list><text:p>d</text:p></text:list>"
        )
        assert text.split() == ["head", "a", "b", "c", "d"]
