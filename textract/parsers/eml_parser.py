from email.parser import Parser as EmailParser

from .html_parser import Parser as HTMLParser
from .utils import DecodedParser

_ENCODED = {"base64", "quoted-printable", "x-uuencode", "uuencode", "uue", "x-uue"}


class Parser(DecodedParser):
    """Extract text from email messages in .eml format. This gets the plain
    text contents, or the text of the HTML contents if there are no plain
    text ones.
    """

    def extract_from_text(self, text, **kwargs):
        # TODO: could make option here to omit all non-original content
        # (forwarded content, quoted content in reply, signature, etc),
        # perhaps using https://github.com/zapier/email-reply-parser

        message = EmailParser().parsestr(text)

        text_content = [
            self._get_text(part)
            for part in message.walk()
            if part.get_content_type() == "text/plain"
        ]
        if any(content.strip() for content in text_content):
            return "\n\n".join(text_content)

        html_content = [
            HTMLParser().extract_from_text(self._get_text(part))
            for part in message.walk()
            if part.get_content_type() == "text/html"
            and part.get_content_disposition() != "attachment"
        ]
        return "\n\n".join(text_content + html_content)

    def _get_text(self, part) -> str:
        """Return the text of a message part, undoing its transfer encoding."""
        encoding = str(part.get("Content-Transfer-Encoding", "")).strip().lower()
        if encoding not in _ENCODED:
            # already decoded along with the rest of the file
            return str(part.get_payload())
        payload = part.get_payload(decode=True)
        charset = part.get_content_charset()
        try:
            return payload.decode(charset or "utf-8")
        except (LookupError, UnicodeDecodeError):
            # missing, unknown or wrong charset: detect it instead
            return self.decode(payload)
