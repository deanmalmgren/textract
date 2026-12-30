import functools
import io
import unittest
import warnings
import zipfile
from urllib.parse import unquote

from bs4 import XMLParsedAsHTMLWarning

from textract.parsers import epub_parser

from . import base


def _ignore_xml_as_html_warning(test_method):
    # epub content documents are XHTML, so BeautifulSoup's lxml HTML parser
    # correctly warns that an XML parser would be more reliable. We keep the
    # lenient HTML parser deliberately: it recovers from the malformed markup
    # found in real-world epubs better than the XML parser does.
    @functools.wraps(test_method)
    def wrapper(*args, **kwargs):
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)
            return test_method(*args, **kwargs)

    return wrapper


class EpubTestCase(base.BaseParserTestCase, unittest.TestCase):
    extension = "epub"

    @_ignore_xml_as_html_warning
    def test_raw_text_python(self):
        super().test_raw_text_python()

    @_ignore_xml_as_html_warning
    def test_standardized_text_python(self):
        super().test_standardized_text_python()

    def _extract(self, chapters):
        """Extract a book with the given ``{href: html}`` chapters."""
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w") as book:
            book.writestr(
                "META-INF/container.xml",
                "<container><rootfiles><rootfile full-path='OPS/content.opf'/>"
                "</rootfiles></container>",
            )
            items = refs = ""
            for i, (href, html) in enumerate(chapters.items()):
                items += (
                    f"<item id='i{i}' href='{href}'"
                    " media-type='application/xhtml+xml'/>"
                )
                refs += f"<itemref idref='i{i}'/>"
                book.writestr(f"OPS/{unquote(href)}", html)
            book.writestr(
                "OPS/content.opf",
                f"<package><manifest>{items}</manifest><spine>{refs}</spine></package>",
            )
        stream.seek(0)
        return epub_parser.Parser().extract(stream).splitlines()

    def test_text_outside_paragraphs(self):
        """Regression test for #455."""
        html = (
            "<html><head><title>Title</title><style>p {}</style></head><body>"
            "<div>in <i>a</i> div<p>paragraph</p>after</div>"
            "<ul><li>item</li></ul><h5>heading</h5>one<br/>two<!-- comment -->"
            "</body></html>"
        )
        assert self._extract({"a.html": html}) == [
            "Title",
            "in a div",
            "paragraph",
            "after",
            "item",
            "heading",
            "one",
            "two",
        ]

    def test_chapter_names(self):
        """Chapters are found by their exact name, in reading order."""
        names = ["21.html", "11.html", "1.html", "with%20space.html", "old.htm"]
        chapters = {name: f"<p>{name}</p>" for name in names}
        assert self._extract(chapters) == names
