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
from textract.parsers import audio, exceptions, utils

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

    def test_missing_audio_extra(self):
        """The error for audio files must name the extra to install."""
        fixture = Path(__file__).parent / "wav" / "raw_text.wav"
        with pytest.MonkeyPatch.context() as monkeypatch:
            monkeypatch.setitem(sys.modules, "speech_recognition", None)
            for module in ("audio", "wav_parser"):
                monkeypatch.delitem(
                    sys.modules, f"textract.parsers.{module}", raising=False
                )
            with pytest.raises(MissingModuleError) as exc_info:
                textract.process(str(fixture))
        assert 'pip install "textract[audio]"' in str(exc_info.value)

    def test_missing_pocketsphinx_extra(self):
        fixture = Path(__file__).parent / "wav" / "raw_text.wav"
        with pytest.MonkeyPatch.context() as monkeypatch:
            monkeypatch.setattr(audio, "_pocketsphinx", None)
            monkeypatch.setattr(audio, "_POCKETSPHINX_CODESIGN_ISSUE", False)
            with pytest.raises(MissingModuleError) as exc_info:
                audio.Parser().extract(str(fixture), method="sphinx")
        assert 'pip install "textract[pocketsphinx]"' in str(exc_info.value)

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
