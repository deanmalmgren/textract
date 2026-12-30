import re

from bs4 import BeautifulSoup
from bs4.element import NavigableString, Tag

from .utils import DecodedParser

# Pad table columns, and cells that span several, to at most this many characters
_MAX_COLUMN_WIDTH = 200
_MAX_CELL_WIDTH = 1000


class Parser(DecodedParser):
    """Extract text from html file using beautifulsoup4. Filter text to
    only show the visible parts of the page. Insipration from `here
    <http://stackoverflow.com/a/1983219/564709>`_.
    """

    _disallowed_names = [
        "style",
        "script",
        "[document]",
        "head",
        "title",
        "html",
        "meta",
        "link",
        "body",
    ]

    _inline_tags = [
        "b",
        "big",
        "i",
        "small",
        "tt",
        "abbr",
        "acronym",
        "cite",
        "code",
        "dfn",
        "em",
        "kbd",
        "strong",
        "samp",
        "var",
        "a",
        "bdo",
        "br",
        "img",
        "map",
        "object",
        "q",
        "script",
        "span",
        "sub",
        "sup",
        "button",
        "input",
        "label",
        "select",
        "textarea",
    ]

    def _visible(self, element) -> bool:
        """Used to filter text elements that have invisible text on the page."""
        if element.name in self._disallowed_names:
            return False
        # so that its text isn't repeated in the elements around it
        element.extract()
        return True

    def _inline(self, element) -> bool:
        """Used to check whether given element can be treated as inline
        element (without new line after).
        """
        return element.name in self._inline_tags

    def _find_any_text(self, tag):
        """Looks for any possible text within given tag."""
        text = ""
        if tag is not None:
            text = str(tag)
            text = re.sub(r"(<[^>]+>)", "", text)
            text = text.replace("\r\n", "\n").replace("\r", "\n")
            text = re.sub(r"\s", " ", text)
            text = text.strip()
        return text

    def _parse_colspan(self, td) -> int:
        """Like browsers, treats a missing or invalid colspan as 1."""
        try:
            return int(td.get("colspan", 1))
        except ValueError:
            return 1

    def _parse_table(self, table):
        """Returns the rows of a table, each a list of ``(cell, text)``."""
        rows = []
        # The row and the cell texts that each element is in
        places: dict[int, tuple] = {id(table): (None, None)}
        for node in table.descendants:
            row, texts = places[id(node.parent)]
            if isinstance(node, Tag):
                if texts is not None:
                    pass  # part of the text of a cell
                elif node.name == "tr":
                    row = []
                    rows.append(row)
                elif node.name in {"td", "th"} and row is not None:
                    texts = []
                    row.append((node, texts))
                places[id(node)] = (row, texts)
            # the exact type leaves out comments, scripts and stylesheets
            elif texts is not None and type(node) is NavigableString:
                texts.append(str(node))
        return [
            # headers first
            [
                (cell, re.sub(r"\s", " ", "".join(texts)).strip())
                for cell, texts in sorted(row, key=lambda item: item[0].name != "th")
            ]
            for row in rows
            if row
        ]

    def _format_table(self, rows, v_separator=" | ", h_separator="-"):
        """Returns the ASCII equivalent of a table."""
        v_sep_len = len(v_separator)
        v_left_sep = v_separator.lstrip()
        col_width = [0] * max((len(row) for row in rows), default=0)
        for row in rows:
            for i, (_, text) in enumerate(row):
                col_width[i] = max(col_width[i], min(len(text), _MAX_COLUMN_WIDTH))

        # Where each column starts, followed by where the last one ends
        starts = [0]
        for width in col_width:
            starts.append(starts[-1] + width + v_sep_len)

        head_foot = (h_separator * (1 + starts[-1])) + "\n"
        lines = [head_foot]
        for row in rows:
            line = v_left_sep
            for i, (cell, text) in enumerate(row):
                # a cell can't span past the last column
                span_end = min(i + max(1, self._parse_colspan(cell)), len(col_width))
                width = min(starts[span_end] - starts[i], _MAX_CELL_WIDTH)
                line += (text + v_separator).rjust(width)
            lines.append(line + "\n")
        lines.append(head_foot)
        return "".join(lines)

    def _replace_tables(self, soup):
        """Replaces <table> elements with its ASCII equivalent.

        A table that contains other tables is only used for the layout of the
        page, so its cells become ordinary blocks of text instead.
        """
        tables = soup.find_all("table")
        layout_parts = set()
        for table in tables:
            # stop at the first part that an inner table already took care of
            for part in table.parents:
                if id(part) in layout_parts:
                    break
                layout_parts.add(id(part))
        for table in tables:
            # a table without any rows is left as it is
            if id(table) in layout_parts or table.find("tr") is None:
                continue
            new_table = soup.new_tag("div")
            new_table.string = self._format_table(self._parse_table(table))
            # the space keeps the text before and after the table apart
            table.replace_with(new_table, " ")
        return soup

    def _join_inlines(self, soup):
        """Unwraps inline elements defined in self._inline_tags."""
        elements = soup.find_all(True)
        for elem in elements:
            if self._inline(elem):
                elem.unwrap()
        return soup

    def _wrap_body_text(self, soup):
        """Puts text that is directly in <body> in elements of its own, so that
        it is extracted in order with the elements around it.
        """
        if soup.body is None:
            return soup
        wrapper = None
        for node in list(soup.body.children):
            # the exact type leaves out comments, scripts and stylesheets
            if type(node) is not NavigableString:
                wrapper = None
                continue
            if wrapper is None:
                wrapper = soup.new_tag("div")
                node.insert_before(wrapper)
            wrapper.append(node.extract())
        return soup

    def extract_from_text(self, text, **kwargs):
        soup = BeautifulSoup(text, "lxml")

        # Convert tables to ASCII ones
        soup = self._replace_tables(soup)

        # Join inline elements
        if soup.body is not None:
            for br in soup.body.find_all("br", recursive=False):
                br.replace_with("\n")
        soup = self._join_inlines(soup)

        # Keep text that isn't in any other element
        soup = self._wrap_body_text(soup)

        # Make HTML
        html = ""
        elements = soup.find_all(True)
        elements = list(filter(self._visible, elements))
        for elem in elements:
            string = elem.string  # type: ignore[attr-defined]
            if string is None:
                string = self._find_any_text(elem)
            string = string.strip()
            if len(string) > 0:
                html += "\n" + string + "\n"
        return html
