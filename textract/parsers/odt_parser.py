import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from .utils import BaseParser

# Longest run of spaces a single <text:s> may stand for; same as LibreOffice
_MAX_SPACE_RUN = 65_535
# Most extra spaces to generate per document; later runs become single spaces
_MAX_EXPANDED_SPACES = 1_000_000


class Parser(BaseParser):
    """Extract text from open document files."""

    _spaces_left = _MAX_EXPANDED_SPACES

    def extract(self, filename, **kwargs):
        # Inspiration from
        # https://github.com/odoo/odoo/blob/master/addons/document/odt2txt.py
        with Path(filename).open("rb") as stream:
            zip_stream = zipfile.ZipFile(stream)
            self.content = ET.fromstring(zip_stream.read("content.xml"))
        return self.to_string()

    def to_string(self):
        """Converts the document to a string."""
        self._spaces_left = _MAX_EXPANDED_SPACES
        buff = ""
        for child in self.content.iter():
            if child.tag in {self.qn("text:p"), self.qn("text:h")}:
                buff += self.text_to_string(child) + "\n"
        # remove last newline char
        if buff:
            buff = buff[:-1]
        return buff

    def text_to_string(self, element):
        buff = ""
        if element.text is not None:
            buff += element.text
        for child in element:
            if child.tag == self.qn("text:tab"):
                buff += "\t"
                if child.tail is not None:
                    buff += child.tail
            elif child.tag == self.qn("text:s"):
                buff += self.expand_spaces(child)
                if child.tail is not None:
                    buff += child.tail
            else:
                buff += self.text_to_string(child)
        if element.tail is not None:
            buff += element.tail
        return buff

    def expand_spaces(self, element):
        """Convert a ``<text:s>`` element to the spaces it stands for."""
        try:
            count = int(element.get(self.qn("text:c"), 1))
        except ValueError:
            count = 1
        extra = max(0, min(count, _MAX_SPACE_RUN) - 1)
        if extra > self._spaces_left:
            extra = 0
        self._spaces_left -= extra
        return " " * (1 + extra)

    def qn(self, namespace):
        """Connect tag prefix to longer namespace"""
        nsmap = {
            "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0",
        }
        spl = namespace.split(":")
        return f"{{{nsmap[spl[0]]}}}{spl[1]}"
