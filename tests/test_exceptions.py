import subprocess
import sys
import unittest
import uuid
from pathlib import Path

import pytest

import textract
from textract.exceptions import (
    ExtensionNotSupported,
    MissingFileError,
    MissingModuleError,
)
from textract.parsers import exceptions, utils

from . import base


class ExceptionTestCase(base.GenericUtilities, unittest.TestCase):
    """This class contains a bunch of tests to make sure that textract
    fails in expected ways.
    """

    def test_unsupported_extension_cli(self):
        """Make sure unsupported extension exits with non-zero status."""
        filename = self.get_temp_filename(extension="extension")
        try:
            result = subprocess.run(
                ["textract", filename],
                stderr=subprocess.DEVNULL,
                check=False,
            )
        finally:
            Path(filename).unlink(missing_ok=True)
        assert result.returncode == 1

    def test_unsupported_extension_python(self):
        """Make sure unsupported extension raises the correct error."""
        filename = self.get_temp_filename(extension="extension")
        try:
            with pytest.raises(ExtensionNotSupported):
                textract.process(filename)
        finally:
            Path(filename).unlink(missing_ok=True)

    def test_missing_filename_cli(self):
        """Make sure missing files exits with non-zero status."""
        filename = self.get_temp_filename()
        Path(filename).unlink()
        result = subprocess.run(
            ["textract", filename],
            stderr=subprocess.DEVNULL,
            check=False,
        )
        assert result.returncode == 1

    def test_missing_filename_python(self):
        """Make sure missing files raise the correct error."""
        filename = self.get_temp_filename()
        Path(filename).unlink()

        with pytest.raises(MissingFileError):
            textract.process(filename)

    def test_unknown_encoding(self):
        """Unknown codec names raise instead of a bare LookupError."""
        filename = str(Path(__file__).parent / "txt" / "raw_text.txt")
        for argument in ("input_encoding", "output_encoding"):
            with self.subTest(argument), pytest.raises(exceptions.UnknownEncoding):
                textract.process(filename, **{argument: "nonexistent"})

    def test_encoding_argument_warns(self):
        """``encoding`` is silently accepted by parsers, so say it's ignored (#519)."""
        filename = str(Path(__file__).parent / "txt" / "raw_text.txt")
        with pytest.warns(UserWarning, match="use `output_encoding`"):
            textract.process(filename, encoding="ascii")

    def test_ignored_arguments_warn(self):
        """Arguments a parser never reads are reported."""
        docs = Path(__file__).parent
        cases = [
            ("txt", {"langauge": "nor"}),
            ("txt", {"method": "nonsense"}),
            ("docx", {"input_encoding": "utf-16"}),
            ("pdf", {"language": "nor"}),
        ]
        for ext, kwargs in cases:
            filename = str(docs / ext / f"raw_text.{ext}")
            (name,) = kwargs
            with (
                self.subTest(ext=ext, name=name),
                pytest.warns(exceptions.TextractWarning, match=f"{name} is ignored"),
            ):
                textract.process(filename, **kwargs)

    def test_accepted_arguments_do_not_warn(self):
        """The CLI always passes ``method``, so a clean run must stay quiet."""
        filename = str(Path(__file__).parent / "txt" / "raw_text.txt")
        result = subprocess.run(
            ["textract", filename], capture_output=True, check=True, text=True
        )
        assert result.stderr == ""

    def test_shell_parser_run(self):
        """Get a useful error message when a dependency is missing."""
        parser = utils.ShellParser()
        with pytest.raises(exceptions.ShellError) as exc_info:
            # There shouldn't be a command on the path matching a random uuid
            parser.run([str(uuid.uuid4())])
        assert exc_info.value.is_not_installed()

    def test_missing_module_python(self):
        """Make sure a missing third-party dependency of an otherwise
        supported extension raises MissingModuleError, not
        ExtensionNotSupported.
        """
        filename = self.get_temp_filename(extension="docx")
        try:
            # docx_parser depends on docx2txt; simulate it being
            # uninstalled without touching any stdlib module other code
            # relies on during the test. The parser module is dropped
            # from sys.modules too, forcing a fresh import that actually
            # re-executes "import docx2txt" (a cached import would skip
            # that line and never trigger the ImportError).
            with pytest.MonkeyPatch.context() as monkeypatch:
                monkeypatch.setitem(sys.modules, "docx2txt", None)
                monkeypatch.delitem(
                    sys.modules, "textract.parsers.docx_parser", raising=False
                )
                with pytest.raises(MissingModuleError) as exc_info:
                    textract.process(filename)
            assert exc_info.value.missing_module == "docx2txt"
        finally:
            Path(filename).unlink(missing_ok=True)

    def test_shell_parser_run_passes_startupinfo_on_windows(self):
        """On win32, run() must pass a STARTUPINFO that suppresses the console
        window, otherwise every call pops up a cmd window (#180).
        """
        captured_kwargs = {}

        class _FakePipe:
            returncode = 0

            def communicate(self):
                return b"", b""

        def _fake_popen(args, **kwargs):
            captured_kwargs.update(kwargs)
            return _FakePipe()

        with pytest.MonkeyPatch.context() as monkeypatch:
            monkeypatch.setattr(utils.sys, "platform", "win32")
            monkeypatch.setattr(
                utils.subprocess,
                "STARTUPINFO",
                lambda: type("_FakeStartupInfo", (), {"dwFlags": 0})(),
                raising=False,
            )
            fake_show_window_flag = 1
            monkeypatch.setattr(
                utils.subprocess,
                "STARTF_USESHOWWINDOW",
                fake_show_window_flag,
                raising=False,
            )
            monkeypatch.setattr(utils.subprocess, "Popen", _fake_popen)

            parser = utils.ShellParser()
            parser.run(["ignored-on-fake-popen"])

        assert "startupinfo" in captured_kwargs
        startupinfo = captured_kwargs["startupinfo"]
        assert startupinfo is not None
        assert startupinfo.dwFlags & fake_show_window_flag
