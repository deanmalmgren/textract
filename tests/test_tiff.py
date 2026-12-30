"""Tests for TIFF image format."""

import shutil
import sys
import unittest

import pytest

from . import base
from .platform_limitations import reason_for

_HAS_TESSERACT = shutil.which("tesseract") is not None


@pytest.mark.skipif(
    not _HAS_TESSERACT,
    reason="tesseract-ocr is not installed (see https://tesseract-ocr.github.io/tessdoc/Installation.html)",
)
@pytest.mark.xfail(
    sys.platform == "darwin",
    reason=reason_for("Images and PDF (Homebrew tesseract)"),
)
class TiffTestCase(base.ShellParserTestCase, unittest.TestCase):
    """Test text extraction from TIFF images."""

    extension = "tiff"
