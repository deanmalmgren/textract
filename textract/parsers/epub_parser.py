import posixpath
import zipfile
from urllib.parse import unquote, urlsplit

from bs4 import BeautifulSoup
from bs4.element import NavigableString

from .utils import BaseParser

_CONTENT_TYPES = {"application/xhtml+xml", "text/html"}
_CONTENT_SUFFIXES = (".xhtml", ".html", ".htm")

# Elements that are part of the surrounding line of text. Text in any other
# element is put on a line of its own.
_INLINE_TAGS = set(
    "a abbr acronym b bdi bdo big cite code data del dfn em font i ins kbd label "
    "mark q rb rp rt ruby s samp small span strike strong sub sup time tt u var "
    "wbr".split()
)


class Parser(BaseParser):
    """Extract text from epub"""

    def extract(self, filename, **kwargs):
        result = ""
        with zipfile.ZipFile(filename) as book:
            for text_name in self.__epub_sections(book):
                soup = BeautifulSoup(book.read(text_name), features="lxml")
                for line in self.__get_lines(soup):
                    result += line + "\n"
        return result

    def __get_lines(self, soup):
        """Yield the title and then each block of text in the body."""
        if soup.title and (title := soup.title.text.strip()):
            yield title

        text = ""
        current_block = None
        for node in (soup.body or soup).descendants:
            if node.name == "br":
                text += "\n"
            # the exact type leaves out comments, scripts and stylesheets
            if type(node) is not NavigableString:
                continue
            block = node.parent
            while block is not None and block.name in _INLINE_TAGS:
                block = block.parent
            if block is not current_block:
                if text.strip():
                    yield text.strip()
                text = ""
                current_block = block
            text += node
        if text.strip():
            yield text.strip()

    def __epub_sections(self, book):
        """Return the names of the content documents in reading order."""
        names = set(book.namelist())
        sections = []
        for opf_path in self.__get_opf_paths(book):
            opf_soup = BeautifulSoup(book.read(opf_path), "xml")
            if not opf_soup.spine or not opf_soup.manifest:
                continue
            items = {i.get("id"): i for i in opf_soup.manifest.find_all("item")}
            for itemref in opf_soup.spine.find_all("itemref"):
                item = items.get(itemref.get("idref"))
                if item is None or not item.get("href"):
                    continue
                name = self.__resolve(names, opf_path, item.get("href"))
                is_content = item.get(
                    "media-type"
                ) in _CONTENT_TYPES or name.lower().endswith(_CONTENT_SUFFIXES)
                if is_content and name in names and name not in sections:
                    sections.append(name)
        return sections

    def __resolve(self, names, opf_path, href):
        """Convert a link in the package document to a name in the archive."""
        path = urlsplit(href).path
        base = posixpath.dirname(opf_path)
        for candidate in (unquote(path), path):
            name = posixpath.normpath(posixpath.join(base, candidate)).lstrip("/")
            if name in names:
                return name
        # some books link relative to a different directory than they should
        suffix = "/" + unquote(path).lstrip("/")
        return next((n for n in sorted(names) if ("/" + n).endswith(suffix)), name)

    def __get_opf_paths(self, book):
        meta_soup = BeautifulSoup(book.read("META-INF/container.xml"), "xml")
        if not meta_soup.rootfiles:
            return []
        return [
            f.get("full-path")
            for f in meta_soup.rootfiles.find_all("rootfile")
            if f.get("full-path")
        ]
