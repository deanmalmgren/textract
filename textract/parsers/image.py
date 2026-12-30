"""
Process an image file using tesseract.
"""

import re
from pathlib import Path

from textract.exceptions import UnrecognizedImage

from .utils import ShellParser

# Leading bytes of the image formats tesseract can read. This must not accept
# anything tesseract itself wouldn't recognize as an image.
_IMAGE_SIGNATURE = re.compile(
    rb"\x89PNG\r\n\x1a\n"
    rb"|\xff\xd8\xff"  # JPEG
    rb"|II\x2a\x00|MM\x00\x2a"  # TIFF
    rb"|GIF8[79]a"
    rb"|BM"  # BMP
    rb"|RIFF.{4}WEBP"
    rb"|P[1-6]\s"  # PNM (pdftoppm output)
    rb"|\x00\x00\x00\x0cjP  \r\n\x87\n|\xff\x4f\xff\x51",  # JPEG 2000
    re.DOTALL,
)


class Parser(ShellParser):
    """Extract text from various image file formats using tesseract-ocr"""

    def extract(self, filename, **kwargs):
        # tesseract doesn't reject files that aren't images by itself
        with Path(filename).open("rb") as stream:
            if not _IMAGE_SIGNATURE.match(stream.read(16)):
                raise UnrecognizedImage(filename)

        # if language given as argument, specify language for tesseract to use
        if "language" in kwargs:
            args = ["tesseract", filename, "stdout", "-l", kwargs["language"]]
        else:
            args = ["tesseract", filename, "stdout"]

        stdout, _ = self.run(args)
        return stdout
