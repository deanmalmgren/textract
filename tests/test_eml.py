import unittest

from textract.parsers import eml_parser

from . import base


class EmlTestCase(base.BaseParserTestCase, unittest.TestCase):
    extension = "eml"

    def test_explicit_input_encoding(self):
        """Regression test for #353: an eml file encoded as cp1251 must be
        readable when input_encoding is specified explicitly."""
        self.assert_input_encoding_respected("cyrillic_cp1251", "cp1251")

    def test_invalid_input_encoding(self):
        """A valid-but-wrong input_encoding must raise a friendly error
        instead of leaking a raw UnicodeDecodeError."""
        self.assert_invalid_input_encoding_raises("cyrillic_cp1251", "ascii")

    def _extract(self, *lines):
        return eml_parser.Parser().extract_from_text("\n".join(lines)).strip()

    def test_encoded_bodies(self):
        for encoding, charset, body in (
            ("base64", "utf-8", "w5xuaWPDtmRl"),
            ("BASE64", "iso-8859-1", "3G5pY/ZkZQ=="),
            ("quoted-printable", "utf-8", "=C3=9Cnic=C3=B6=\nde"),
            ("quoted-printable", "not-a-charset", "=C3=9Cnic=C3=B6de"),
            ("8bit", "utf-8", "Ünicöde"),
        ):
            with self.subTest(encoding=encoding, charset=charset):
                text = self._extract(
                    f"Content-Type: text/plain; charset={charset}",
                    f"Content-Transfer-Encoding: {encoding}",
                    "",
                    body,
                )
                assert text == "Ünicöde"

    def test_html_only(self):
        text = self._extract(
            "Content-Type: text/html; charset=utf-8",
            "Content-Transfer-Encoding: quoted-printable",
            "",
            "<html><body><p class=3D'a'>caf=C3=A9</p></body></html>",
        )
        assert text == "café"

    def test_plain_text_is_preferred_over_html(self):
        text = self._extract(
            "Content-Type: multipart/alternative; boundary=x",
            "",
            "--x",
            "Content-Type: text/plain",
            "",
            "plain",
            "--x",
            "Content-Type: text/html",
            "",
            "<p>html</p>",
            "--x--",
        )
        assert text == "plain"
